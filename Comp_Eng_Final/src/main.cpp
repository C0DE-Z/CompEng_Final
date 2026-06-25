


















#include <Arduino.h>
#include <Wire.h>
#include "config.h"
#include "motors.h"
#include "pid_controller.h"
#include "encoder.h"
#include "imu.h"
#include "mecanum.h"
#include "arm.h"
#include "comms.h"






TalonSRX motorFL, motorFR, motorRL, motorRR;


TalonSRX motorPivot, motorIntake;


IMU imu;
PivotEncoder pivotEncoder(Wire);



PIDController pivotPID(PIVOT_KP, PIVOT_KI, PIVOT_KD,
                       -1.0f, 1.0f, 10.0f);


MecanumDrive mecanum(motorFL, motorFR, motorRL, motorRR);
ArmController arm(motorPivot, motorIntake, pivotEncoder, pivotPID);
Comms comms;




unsigned long lastLoopTime = 0;   
unsigned long lastTelemTime = 0;  




bool enabled   = false;   
bool prevY     = false;   
bool prevBack  = false;   


float smoothed_vx = 0.0f;
float smoothed_vy = 0.0f;
float smoothed_omega = 0.0f;


float applySlewLimit(float target, float current, float limit, float dt) {
    float maxChange = limit * dt;
    float diff = target - current;
    if (diff > maxChange) return current + maxChange;
    if (diff < -maxChange) return current - maxChange;
    return target;
}




void setup() {
    
    
    motorFL.attach(MOTOR_FL_PIN);
    motorFR.attach(MOTOR_FR_PIN);
    motorRL.attach(MOTOR_RL_PIN);
    motorRR.attach(MOTOR_RR_PIN);
    motorPivot.attach(MOTOR_PIVOT_PIN);
    motorIntake.attach(MOTOR_INTAKE_PIN);

    
    Serial.begin(115200);
    delay(500);  

    Serial.println("================================");
    Serial.println("  MecanumBot Firmware v1.0");
    Serial.println("  Comp Eng Final Project 2026");
    Serial.println("================================");

    
    Wire.begin(I2C_SDA, I2C_SCL);
    Wire.setClock(400000);  
    Wire.setTimeOut(10);    
    Serial.println("[INIT] I2C Bus 0 initialized (SDA=21, SCL=22)");

    
    Serial.println("[I2C SCAN] Scanning bus...");
    int nDevices = 0;
    for (uint8_t address = 1; address < 127; address++) {
        Wire.beginTransmission(address);
        uint8_t error = Wire.endTransmission();
        if (error == 0) {
            Serial.printf("[I2C SCAN] Device found at address 0x%02X\n", address);
            nDevices++;
        }
    }
    if (nDevices == 0) {
        Serial.println("[I2C SCAN] No I2C devices found! Check wiring (SDA/SCL) and power.");
    }

    
    Serial.println("[INIT] Starting IMU calibration (hold still for ~2 s)...");
    if (imu.begin()) {
        Serial.println("[INIT] IMU initialized and calibrated successfully");
    } else {
        Serial.println("[ERROR] IMU initialization FAILED — check wiring!");
    }

    
    if (pivotEncoder.begin()) {
        Serial.println("[INIT] Pivot encoder connected (AS5600)");
    } else {
        Serial.println("[ERROR] Pivot encoder NOT detected — check magnet!");
    }
    pivotEncoder.setZeroOffset(PIVOT_ZERO_OFFSET);

    Serial.println("[INIT] All 6 Talon SRX motors attached and locked to neutral at boot");

    
    comms.begin();
    Serial.println("[INIT] WiFi AP: " + String(WIFI_SSID));
    Serial.println("[INIT] WebSocket server on port 81");
    Serial.println("[INIT] IP: 192.168.4.1");

    
    Serial.println();
    Serial.println("[INIT] Robot is DISABLED — waiting for driver station");
    Serial.println("================================\n");

    lastLoopTime = millis();
    lastTelemTime = millis();
}




void loop() {
    
    comms.loop();

    
    unsigned long now = millis();
    if (now - lastLoopTime < LOOP_PERIOD_MS) return;
    float dt = (now - lastLoopTime) / 1000.0f;
    lastLoopTime = now;

    
    ControllerState ctrl = comms.getControllerState();

    
    
    
    if (!comms.isHeartbeatValid()) {
        if (enabled) {
            Serial.println("[SAFETY] Heartbeat lost — DISABLING robot");
        }
        enabled = false;
    } else {
        enabled = ctrl.enabled;
    }

    
    

    
    if (ctrl.y && !prevY) {
        imu.resetHeading();
        Serial.println("[INPUT] IMU heading reset to 0");
    }

    
    if (ctrl.back && !prevBack) {
        mecanum.setFieldOriented(!mecanum.isFieldOriented());
        Serial.printf("[INPUT] Field-oriented drive: %s\n",
                      mecanum.isFieldOriented() ? "ENABLED" : "DISABLED");
    }

    prevY    = ctrl.y;
    prevBack = ctrl.back;

    
    imu.update(dt);

    
    if (enabled) {

        
        float target_vx    = ctrl.lx;    
        float target_vy    = -ctrl.ly;   
        float target_omega = ctrl.rx;    

        
        smoothed_vx = applySlewLimit(target_vx, smoothed_vx, DRIVE_SLEW_LIMIT, dt);
        smoothed_vy = applySlewLimit(target_vy, smoothed_vy, DRIVE_SLEW_LIMIT, dt);
        smoothed_omega = applySlewLimit(target_omega, smoothed_omega, DRIVE_SLEW_LIMIT, dt);

        if (mecanum.isFieldOriented()) {
            mecanum.driveFieldOriented(smoothed_vx, smoothed_vy, smoothed_omega, imu.getHeading());
        } else {
            mecanum.drive(smoothed_vx, smoothed_vy, smoothed_omega);
        }

        
        
        arm.setPivotSetpoint(ctrl.rt * PIVOT_MAX_ANGLE);

        
        float intakeSpeed = 0.0f;
        if (ctrl.rb) intakeSpeed = 1.0f;
        else if (ctrl.lb) intakeSpeed = -1.0f;
        arm.setIntakeSpeed(intakeSpeed);

        
        arm.update(dt);

    } else {
        
        mecanum.stop();
        arm.disable();
        
        
        smoothed_vx = 0.0f;
        smoothed_vy = 0.0f;
        smoothed_omega = 0.0f;
    }

    
    if (now - lastTelemTime >= TELEM_PERIOD_MS) {
        lastTelemTime = now;

        JsonDocument doc;
        doc["type"]    = "telem";
        doc["pAngle"]  = arm.getPivotAngle();
        doc["pSP"]     = arm.getPivotSetpoint();
        doc["heading"] = imu.getHeading();
        doc["en"]      = enabled;
        doc["foc"]     = mecanum.isFieldOriented();
        doc["intake"]  = arm.getIntakeSpeed();
        doc["ms"]      = dt * 1000.0f;  
        doc["up"]      = millis();       
        doc["conn"]    = comms.isConnected();
        doc["ts"]      = ctrl.timestamp;

        
        JsonArray motorsArr = doc["motors"].to<JsonArray>();
        motorsArr.add(motorFL.getSpeed());
        motorsArr.add(motorFR.getSpeed());
        motorsArr.add(motorRL.getSpeed());
        motorsArr.add(motorRR.getSpeed());
        motorsArr.add(motorPivot.getSpeed());
        motorsArr.add(motorIntake.getSpeed());

        comms.sendTelemetry(doc);
    }

    
    static unsigned long lastDebugTime = 0;
    if (now - lastDebugTime >= 500) {
        lastDebugTime = now;
        Serial.printf("[DEBUG] Heading: %6.1f | Pivot: %6.1f (SP: %6.1f) | Wi-Fi clients: %d\n",
                      imu.getHeading(),
                      arm.getPivotAngle(),
                      arm.getPivotSetpoint(),
                      WiFi.softAPgetStationNum());
    }
}

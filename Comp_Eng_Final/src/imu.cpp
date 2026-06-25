#include "imu.h"
#include <Arduino.h>
#include <math.h>

IMU::IMU()
    : _gyroBiasX(0.0f), _gyroBiasY(0.0f), _gyroBiasZ(0.0f),
      _heading(0.0f),
      _accelX(0.0f), _accelY(0.0f), _accelZ(0.0f) {}

bool IMU::begin() {
    
    
    _bmi160.softReset();
    delay(100);

    if (_bmi160.I2cInit(IMU_I2C_ADDR) != BMI160_OK) {
        Serial.println("[IMU] ERROR: BMI160 I2C init failed!");
        return false;
    }

    
    
    
    Serial.println("[IMU] Calibrating gyro — hold still...");

    float sumGx = 0.0f, sumGy = 0.0f, sumGz = 0.0f;
    int validSamples = 0;

    for (int i = 0; i < IMU_CALIBRATION_SAMPLES; i++) {
        int16_t accelGyro[6];
        int result = _bmi160.getAccelGyroData(accelGyro);
        if (result == 0) {
            
            sumGx += static_cast<float>(accelGyro[0]);
            sumGy += static_cast<float>(accelGyro[1]);
            sumGz += static_cast<float>(accelGyro[2]);
            validSamples++;
        }
        delay(IMU_CALIBRATION_DELAY_MS);
    }

    if (validSamples > 0) {
        _gyroBiasX = sumGx / static_cast<float>(validSamples);
        _gyroBiasY = sumGy / static_cast<float>(validSamples);
        _gyroBiasZ = sumGz / static_cast<float>(validSamples);
        Serial.printf("[IMU] Calibration complete (%d samples)\n", validSamples);
        Serial.printf("[IMU] Gyro bias: X=%.2f  Y=%.2f  Z=%.2f\n",
                      _gyroBiasX, _gyroBiasY, _gyroBiasZ);
    } else {
        Serial.println("[IMU] WARNING: No valid calibration samples!");
    }

    _heading = 0.0f;
    return true;
}

void IMU::update(float dt) {
    if (dt <= 0.0f) return;

    
    
    
    Wire.beginTransmission(IMU_I2C_ADDR);
    Wire.write(0x0C); 
    if (Wire.endTransmission(false) != 0) {
        return; 
    }

    if (Wire.requestFrom(IMU_I2C_ADDR, (uint8_t)12) == 12) {
        int16_t gyroX = (int16_t)(Wire.read() | (Wire.read() << 8));
        int16_t gyroY = (int16_t)(Wire.read() | (Wire.read() << 8));
        int16_t gyroZ = (int16_t)(Wire.read() | (Wire.read() << 8));
        int16_t accelX = (int16_t)(Wire.read() | (Wire.read() << 8));
        int16_t accelY = (int16_t)(Wire.read() | (Wire.read() << 8));
        int16_t accelZ = (int16_t)(Wire.read() | (Wire.read() << 8));

        
        
        
        float gyroZ_dps = (static_cast<float>(gyroZ) - _gyroBiasZ) / GYRO_SENSITIVITY;

        
        _heading += gyroZ_dps * dt;

        
        while (_heading > 180.0f)  _heading -= 360.0f;
        while (_heading < -180.0f) _heading += 360.0f;

        
        _accelX = static_cast<float>(accelX);
        _accelY = static_cast<float>(accelY);
        _accelZ = static_cast<float>(accelZ);
    }
}

float IMU::getHeading() const {
    return _heading;
}

void IMU::resetHeading() {
    _heading = 0.0f;
}

float IMU::getPitch() const {
    
    return atan2(_accelX, sqrt(_accelY * _accelY + _accelZ * _accelZ)) * 180.0f / M_PI;
}

float IMU::getRoll() const {
    
    return atan2(_accelY, _accelZ) * 180.0f / M_PI;
}

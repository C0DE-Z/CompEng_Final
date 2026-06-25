#include "arm.h"
#include <Arduino.h>  
#include <math.h>

ArmController::ArmController(TalonSRX& pivotMotor, TalonSRX& intakeMotor,
                             PivotEncoder& encoder, PIDController& pid)
    : _pivotMotor(pivotMotor), _intakeMotor(intakeMotor),
      _encoder(encoder), _pid(pid),
      _pivotSetpoint(0.0f), _pivotRate(0.0f),
      _intakeSpeed(0.0f), _currentAngle(0.0f) {}

void ArmController::setPivotRate(float rate) {
    _pivotRate = rate;
}

void ArmController::setPivotSetpoint(float angle) {
    
    if (angle < PIVOT_MIN_ANGLE) angle = PIVOT_MIN_ANGLE;
    if (angle > PIVOT_MAX_ANGLE) angle = PIVOT_MAX_ANGLE;
    _pivotSetpoint = angle;
}

void ArmController::setIntakeSpeed(float speed) {
    
    if (speed > 1.0f)  speed = 1.0f;
    if (speed < -1.0f) speed = -1.0f;
    _intakeSpeed = speed;
}

void ArmController::update(float dt) {
    

    
    _pivotSetpoint += _pivotRate * dt;

    
    if (_pivotSetpoint < PIVOT_MIN_ANGLE) _pivotSetpoint = PIVOT_MIN_ANGLE;
    if (_pivotSetpoint > PIVOT_MAX_ANGLE) _pivotSetpoint = PIVOT_MAX_ANGLE;

    
    _currentAngle = _encoder.getAngle();

    
    
    
    
    float gravityFF = FF_GRAVITY * cos(_currentAngle * DEG_TO_RAD);
    _pid.setFeedforward(gravityFF);

    
    float pivotOutput = _pid.compute(_pivotSetpoint, _currentAngle, dt);

    
    _pivotMotor.setSpeed(pivotOutput);

    
    _intakeMotor.setSpeed(_intakeSpeed);
}

void ArmController::disable() {
    _pivotMotor.stop();
    _intakeMotor.stop();
    _pid.reset();
    _pivotRate = 0.0f;
    _intakeSpeed = 0.0f;
}

float ArmController::getPivotAngle() const {
    return _currentAngle;
}

float ArmController::getPivotSetpoint() const {
    return _pivotSetpoint;
}

float ArmController::getIntakeSpeed() const {
    return _intakeSpeed;
}

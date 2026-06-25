












#include "pid_controller.h"

PIDController::PIDController(float kp, float ki, float kd,
                             float outputMin, float outputMax,
                             float integralLimit)
    : _kp(kp), _ki(ki), _kd(kd),
      _outputMin(outputMin), _outputMax(outputMax),
      _integralLimit(integralLimit),
      _feedforward(0.0f),
      _integral(0.0f),
      _prevMeasurement(0.0f),
      _firstRun(true),
      _pTerm(0.0f), _iTerm(0.0f), _dTerm(0.0f) {}

float PIDController::compute(float setpoint, float measurement, float dt) {
    
    if (dt <= 0.0f) return _feedforward;

    
    float error = setpoint - measurement;
    _pTerm = _kp * error;

    
    _integral += error * dt;
    
    if (_integral > _integralLimit)  _integral = _integralLimit;
    if (_integral < -_integralLimit) _integral = -_integralLimit;
    _iTerm = _ki * _integral;

    
    if (_firstRun) {
        
        _dTerm = 0.0f;
        _firstRun = false;
    } else {
        
        
        float dMeasurement = (measurement - _prevMeasurement) / dt;
        _dTerm = -_kd * dMeasurement;
    }
    _prevMeasurement = measurement;

    
    float output = _pTerm + _iTerm + _dTerm + _feedforward;

    
    if (output > _outputMax) output = _outputMax;
    if (output < _outputMin) output = _outputMin;

    return output;
}

void PIDController::reset() {
    _integral = 0.0f;
    _prevMeasurement = 0.0f;
    _firstRun = true;
    _pTerm = 0.0f;
    _iTerm = 0.0f;
    _dTerm = 0.0f;
}

void PIDController::setGains(float kp, float ki, float kd) {
    _kp = kp;
    _ki = ki;
    _kd = kd;
}

void PIDController::setFeedforward(float ff) {
    _feedforward = ff;
}

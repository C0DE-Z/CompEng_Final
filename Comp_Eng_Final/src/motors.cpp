




#include "motors.h"

TalonSRX::TalonSRX()
    : _pin(-1), _attached(false), _speed(0.0f) {}

void TalonSRX::attach(int pin) {
    _pin = pin;
    
    _servo.attach(pin, TALON_MIN_PULSE_US, TALON_MAX_PULSE_US);
    _attached = true;
    
    stop();
}

void TalonSRX::setSpeed(float speed) {
    if (!_attached) return;

    
    if (speed > 1.0f)  speed = 1.0f;
    if (speed < -1.0f) speed = -1.0f;

    
    
    if (speed > -DEADZONE && speed < DEADZONE) {
        speed = 0.0f;
    }

    _speed = speed;

    
    
    int pulseWidth = TALON_NEUTRAL_US + static_cast<int>(speed * 500.0f);
    _servo.writeMicroseconds(pulseWidth);
}

void TalonSRX::stop() {
    if (!_attached) return;
    _speed = 0.0f;
    _servo.writeMicroseconds(TALON_NEUTRAL_US);
}

void TalonSRX::detach() {
    if (_attached) {
        _servo.detach();
        _attached = false;
    }
}

bool TalonSRX::isAttached() const {
    return _attached;
}

float TalonSRX::getSpeed() const {
    return _speed;
}

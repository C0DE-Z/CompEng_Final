#include "encoder.h"
#include <Arduino.h>

PivotEncoder::PivotEncoder(TwoWire& wire)
    : _zeroOffset(0.0f) {}

bool PivotEncoder::begin() {
    
    pinMode(ENCODER_ANALOG_PIN, INPUT);
    return true;
}

float PivotEncoder::getRawAngle() {
    
    int raw = analogRead(ENCODER_ANALOG_PIN);
    return (static_cast<float>(raw) / 4095.0f) * 360.0f;
}

float PivotEncoder::getAngle() {
    float raw = getRawAngle();

    
    float angle = raw - _zeroOffset;

    
    while (angle < 0.0f)   angle += 360.0f;
    while (angle >= 360.0f) angle -= 360.0f;

    
    if (angle < PIVOT_MIN_ANGLE) angle = PIVOT_MIN_ANGLE;
    if (angle > PIVOT_MAX_ANGLE) angle = PIVOT_MAX_ANGLE;

    return angle;
}

void PivotEncoder::setZeroOffset(float offset) {
    _zeroOffset = offset;
}

float PivotEncoder::getZeroOffset() const {
    return _zeroOffset;
}

bool PivotEncoder::isConnected() {
    
    return true;
}

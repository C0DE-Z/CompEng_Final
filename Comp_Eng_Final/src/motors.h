#ifndef MOTORS_H
#define MOTORS_H

#include <ESP32Servo.h>
#include "config.h"













class TalonSRX {
public:
    TalonSRX();

    
    void attach(int pin);

    




    void setSpeed(float speed);

    
    void stop();

    
    void detach();

    
    bool isAttached() const;

    
    float getSpeed() const;

private:
    Servo _servo;     
    int   _pin;       
    bool  _attached;  
    float _speed;     
};

#endif 

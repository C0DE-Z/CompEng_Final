#ifndef ARM_H
#define ARM_H

#include "motors.h"
#include "pid_controller.h"
#include "encoder.h"
#include "config.h"

















class ArmController {
public:
    





    ArmController(TalonSRX& pivotMotor, TalonSRX& intakeMotor,
                  PivotEncoder& encoder, PIDController& pid);

    




    void setPivotRate(float rate);

    



    void setPivotSetpoint(float angle);

    



    void setIntakeSpeed(float speed);

    





    void update(float dt);

    



    void disable();

    
    float getPivotAngle() const;
    float getPivotSetpoint() const;
    float getIntakeSpeed() const;

private:
    TalonSRX&       _pivotMotor;
    TalonSRX&       _intakeMotor;
    PivotEncoder&   _encoder;
    PIDController&  _pid;

    float _pivotSetpoint;   
    float _pivotRate;       
    float _intakeSpeed;     
    float _currentAngle;    
};

#endif 

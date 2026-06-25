#ifndef MECANUM_H
#define MECANUM_H

#include "motors.h"
#include "config.h"






















class MecanumDrive {
public:
    





    MecanumDrive(TalonSRX& fl, TalonSRX& fr, TalonSRX& rl, TalonSRX& rr);

    





    void drive(float vx, float vy, float omega);

    








    void driveFieldOriented(float vx, float vy, float omega, float headingDeg);

    
    void stop();

    
    void setFieldOriented(bool enabled);

    
    bool isFieldOriented() const;

private:
    TalonSRX& _fl;  
    TalonSRX& _fr;  
    TalonSRX& _rl;  
    TalonSRX& _rr;  

    bool _fieldOriented;  
};

#endif 

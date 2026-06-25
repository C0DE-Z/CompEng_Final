#include "mecanum.h"
#include <Arduino.h>  
#include <math.h>

MecanumDrive::MecanumDrive(TalonSRX& fl, TalonSRX& fr,
                           TalonSRX& rl, TalonSRX& rr)
    : _fl(fl), _fr(fr), _rl(rl), _rr(rr),
      _fieldOriented(false) {}

void MecanumDrive::drive(float vx, float vy, float omega) {
    
    
    
    
    
    float fl = vx + vy + omega;
    float fr = -vx + vy - omega;
    float rl = -vx + vy + omega;
    float rr = vx + vy - omega;

    
    
    
    
    float maxMag = fabs(fl);
    if (fabs(fr) > maxMag) maxMag = fabs(fr);
    if (fabs(rl) > maxMag) maxMag = fabs(rl);
    if (fabs(rr) > maxMag) maxMag = fabs(rr);

    if (maxMag > 1.0f) {
        fl /= maxMag;
        fr /= maxMag;
        rl /= maxMag;
        rr /= maxMag;
    }

    
    _fl.setSpeed(fl);
    _fr.setSpeed(fr);
    _rl.setSpeed(rl);
    _rr.setSpeed(rr);
}

void MecanumDrive::driveFieldOriented(float vx, float vy,
                                       float omega, float headingDeg) {
    
    
    float rad = -headingDeg * DEG_TO_RAD;
    float cosRad = cos(rad);
    float sinRad = sin(rad);
    float robot_vx = vx * cosRad - vy * sinRad;
    float robot_vy = vx * sinRad + vy * cosRad;
    drive(robot_vx, robot_vy, omega);
}

void MecanumDrive::stop() {
    _fl.stop();
    _fr.stop();
    _rl.stop();
    _rr.stop();
}

void MecanumDrive::setFieldOriented(bool enabled) {
    _fieldOriented = enabled;
}

bool MecanumDrive::isFieldOriented() const {
    return _fieldOriented;
}

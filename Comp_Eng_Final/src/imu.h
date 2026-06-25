#ifndef IMU_H
#define IMU_H

#include <DFRobot_BMI160.h>
#include "config.h"













class IMU {
public:
    IMU();

    




    bool begin();

    




    void update(float dt);

    
    float getHeading() const;

    
    void resetHeading();

    



    float getPitch() const;

    



    float getRoll() const;

private:
    DFRobot_BMI160 _bmi160;   

    
    float _gyroBiasX;
    float _gyroBiasY;
    float _gyroBiasZ;

    
    float _heading;

    
    float _accelX;
    float _accelY;
    float _accelZ;
};

#endif 

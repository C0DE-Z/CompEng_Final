#ifndef ENCODER_H
#define ENCODER_H

#include <Wire.h>
#include "config.h"







class PivotEncoder {
public:
    


    explicit PivotEncoder(TwoWire& wire);

    


    bool begin();

    



    float getRawAngle();

    



    float getAngle();

    


    void setZeroOffset(float offset);

    
    float getZeroOffset() const;

    


    bool isConnected();

private:
    float     _zeroOffset;   
};

#endif 

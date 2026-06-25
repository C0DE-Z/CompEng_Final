#ifndef PID_CONTROLLER_H
#define PID_CONTROLLER_H













class PIDController {
public:
    







    PIDController(float kp, float ki, float kd,
                  float outputMin, float outputMax,
                  float integralLimit);

    






    float compute(float setpoint, float measurement, float dt);

    
    void reset();

    
    void setGains(float kp, float ki, float kd);

    
    void setFeedforward(float ff);

    
    float getProportional() const { return _pTerm; }
    float getIntegral()     const { return _iTerm; }
    float getDerivative()   const { return _dTerm; }

private:
    float _kp, _ki, _kd;
    float _outputMin, _outputMax;
    float _integralLimit;
    float _feedforward;

    float _integral;
    float _prevMeasurement;
    bool  _firstRun;

    
    float _pTerm, _iTerm, _dTerm;
};

#endif 

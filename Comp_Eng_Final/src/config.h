#ifndef CONFIG_H
#define CONFIG_H














constexpr int MOTOR_FL_PIN    = 2;    
constexpr int MOTOR_FR_PIN    = 4;    
constexpr int MOTOR_RL_PIN    = 16;   
constexpr int MOTOR_RR_PIN    = 17;   


constexpr int MOTOR_PIVOT_PIN  = 5;   
constexpr int MOTOR_INTAKE_PIN = 18;  


constexpr int I2C_SDA = 21;
constexpr int I2C_SCL = 22;




constexpr int TALON_MIN_PULSE_US  = 1000;  
constexpr int TALON_MAX_PULSE_US  = 2000;  
constexpr int TALON_NEUTRAL_US    = 1500;  
constexpr int TALON_PWM_FREQ_HZ   = 50;   




constexpr float PIVOT_KP = 3.0f;           
constexpr float PIVOT_KI = 0.05f;          
constexpr float PIVOT_KD = 0.5f;           
constexpr float FF_GRAVITY = 0.15f;        


constexpr float PIVOT_MIN_ANGLE   = 0.0f;    
constexpr float PIVOT_MAX_ANGLE   = 200.0f;  
constexpr float PIVOT_ZERO_OFFSET = 0.0f;    
constexpr float PIVOT_RATE_SCALE  = 60.0f;   




constexpr uint8_t IMU_I2C_ADDR = 0x69;            
constexpr float   GYRO_SENSITIVITY = 16.4f;       
constexpr int     IMU_CALIBRATION_SAMPLES = 100;   
constexpr int     IMU_CALIBRATION_DELAY_MS = 20;   




constexpr uint8_t ENCODER_I2C_ADDR = 0x36;                  
constexpr int ENCODER_ANALOG_PIN = 34;                     





constexpr bool ENABLE_BLUETOOTH    = false; 
constexpr const char* WIFI_SSID     = "MecanumBot_WiFi";
constexpr const char* WIFI_PASSWORD = "comp2026";
constexpr int WEBSOCKET_PORT = 81;




constexpr unsigned long HEARTBEAT_TIMEOUT_MS = 250;  
constexpr unsigned long LOOP_PERIOD_MS       = 20;   
constexpr unsigned long TELEM_PERIOD_MS      = 100;  




constexpr float DEADZONE = 0.08f;  
constexpr float DRIVE_SLEW_LIMIT = 3.0f; 

#endif 

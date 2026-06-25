#ifndef COMMS_H
#define COMMS_H

#include <WiFi.h>
#include <WebSocketsServer.h>
#include <BluetoothSerial.h>
#include <ArduinoJson.h>
#include "config.h"




struct ControllerState {
    bool  enabled = false;           

    
    float lx = 0.0f, ly = 0.0f;     
    float rx = 0.0f, ry = 0.0f;     
    float lt = 0.0f, rt = 0.0f;     

    
    bool a = false, b = false;
    bool x = false, y = false;

    
    bool lb = false, rb = false;

    
    bool back  = false;
    bool start = false;

    unsigned long timestamp = 0;     
};








class Comms {
public:
    Comms();

    


    void begin();

    



    void loop();

    
    bool isConnected() const;

    
    ControllerState getControllerState() const;

    


    void sendTelemetry(JsonDocument& doc);

    


    bool isHeartbeatValid() const;

    
    unsigned long getLastHeartbeat() const;

private:
    WebSocketsServer _webSocket;       
    mutable BluetoothSerial  _serialBT;        
    ControllerState  _controllerState; 
    unsigned long    _lastHeartbeat;   
    bool             _clientConnected; 
    String           _btBuffer;        
    String           _serialBuffer;    

    


    void _handleIncomingPacket(const String& payload);

    


    void _onWebSocketEvent(uint8_t num, WStype_t type,
                           uint8_t* payload, size_t length);

    
    static Comms* _instance;
    static void _staticWebSocketEvent(uint8_t num, WStype_t type,
                                       uint8_t* payload, size_t length);
};

#endif 

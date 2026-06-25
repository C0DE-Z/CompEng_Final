#include "comms.h"
#include <Arduino.h>


Comms* Comms::_instance = nullptr;

Comms::Comms()
    : _webSocket(WEBSOCKET_PORT),
      _lastHeartbeat(0),
      _clientConnected(false),
      _btBuffer(""),
      _serialBuffer("") {
    _instance = this;
}

void Comms::begin() {
    
    WiFi.mode(WIFI_AP);
    WiFi.softAP(WIFI_SSID, WIFI_PASSWORD, 6, 0, 4);
    

    Serial.print("[COMMS] WiFi AP IP: ");
    Serial.println(WiFi.softAPIP());

    
    _webSocket.begin();
    _webSocket.onEvent(_staticWebSocketEvent);
    Serial.println("[COMMS] WebSocket server started");

    
    if (ENABLE_BLUETOOTH) {
        if (_serialBT.begin("MecanumBot")) {
            Serial.println("[COMMS] Bluetooth Serial started (Device Name: MecanumBot)");
        } else {
            Serial.println("[ERROR] Bluetooth Serial initialization FAILED");
        }
    } else {
        Serial.println("[COMMS] Bluetooth Serial is DISABLED in config.h");
    }
}

void Comms::loop() {
    
    _webSocket.loop();

    
    if (ENABLE_BLUETOOTH) {
        while (_serialBT.available()) {
            char c = _serialBT.read();
            if (c == '\n') {
                _btBuffer.trim();
                if (_btBuffer.length() > 0) {
                    _handleIncomingPacket(_btBuffer);
                }
                _btBuffer = "";
            } else if (c != '\r') {
                _btBuffer += c;
            }
        }
    }

    
    while (Serial.available()) {
        char c = Serial.read();
        if (c == '\n') {
            _serialBuffer.trim();
            if (_serialBuffer.length() > 0) {
                _handleIncomingPacket(_serialBuffer);
            }
            _serialBuffer = "";
        } else if (c != '\r') {
            _serialBuffer += c;
        }
    }
}

bool Comms::isConnected() const {
    return _clientConnected || (ENABLE_BLUETOOTH && _serialBT.hasClient()) || (millis() - _lastHeartbeat < 2000);
}

ControllerState Comms::getControllerState() const {
    return _controllerState;
}

void Comms::sendTelemetry(JsonDocument& doc) {
    
    String output;
    serializeJson(doc, output);

    
    if (_clientConnected) {
        _webSocket.broadcastTXT(output);
    }

    
    if (ENABLE_BLUETOOTH && _serialBT.hasClient()) {
        _serialBT.println(output);
    }

    
    Serial.println(output);
}

bool Comms::isHeartbeatValid() const {
    return (millis() - _lastHeartbeat) < HEARTBEAT_TIMEOUT_MS;
}

unsigned long Comms::getLastHeartbeat() const {
    return _lastHeartbeat;
}

void Comms::_handleIncomingPacket(const String& payload) {
    
    JsonDocument doc;
    DeserializationError err = deserializeJson(doc, payload);
    if (err) {
        Serial.printf("[COMMS] JSON parse error: %s\n", err.c_str());
        return;
    }

    
    _lastHeartbeat = millis();

    
    _controllerState.enabled = doc["en"] | false;

    
    _controllerState.lx = doc["lx"] | 0.0f;
    _controllerState.ly = doc["ly"] | 0.0f;
    _controllerState.rx = doc["rx"] | 0.0f;
    _controllerState.ry = doc["ry"] | 0.0f;

    
    if (fabs(_controllerState.lx) < DEADZONE) _controllerState.lx = 0.0f;
    if (fabs(_controllerState.ly) < DEADZONE) _controllerState.ly = 0.0f;
    if (fabs(_controllerState.rx) < DEADZONE) _controllerState.rx = 0.0f;
    if (fabs(_controllerState.ry) < DEADZONE) _controllerState.ry = 0.0f;

    
    _controllerState.lt = doc["lt"] | 0.0f;
    _controllerState.rt = doc["rt"] | 0.0f;

    
    _controllerState.a     = doc["a"]     | false;
    _controllerState.b     = doc["b"]     | false;
    _controllerState.x     = doc["x"]     | false;
    _controllerState.y     = doc["y"]     | false;
    _controllerState.lb    = doc["lb"]    | false;
    _controllerState.rb    = doc["rb"]    | false;
    _controllerState.back  = doc["bk"]    | false;
    _controllerState.start = doc["st"]    | false;

    
    _controllerState.timestamp = doc["ts"] | 0UL;
}


void Comms::_staticWebSocketEvent(uint8_t num, WStype_t type,
                                   uint8_t* payload, size_t length) {
    if (_instance) {
        _instance->_onWebSocketEvent(num, type, payload, length);
    }
}


void Comms::_onWebSocketEvent(uint8_t num, WStype_t type,
                               uint8_t* payload, size_t length) {
    switch (type) {

    case WStype_CONNECTED: {
        IPAddress ip = _webSocket.remoteIP(num);
        Serial.printf("[COMMS] Client #%u connected from %s\n",
                      num, ip.toString().c_str());
        _clientConnected = true;
        break;
    }

    case WStype_DISCONNECTED:
        Serial.printf("[COMMS] Client #%u disconnected\n", num);
        _clientConnected = false;
        
        _controllerState = ControllerState();
        break;

    case WStype_TEXT: {
        String payloadStr((char*)payload, length);
        _handleIncomingPacket(payloadStr);
        break;
    }

    case WStype_PING:
    case WStype_PONG:
    default:
        break;
    }
}

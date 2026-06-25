



import json

import logging

import threading

import time

from typing import Callable, Optional



import websocket  

import serial     



logger = logging.getLogger(__name__)





ROBOT_WS_URL = "ws://192.168.4.1:81"

RECONNECT_INTERVAL_S = 2.0





class RobotConnection:

    



    def __init__(self, url: str = ROBOT_WS_URL) -> None:

        self._url = url

        self._lock = threading.Lock()



        

        self._mode: str = "wifi"  

        self._serial_port: str = ""

        self._serial_baud: int = 115200



        

        self._connected: bool = False

        self._reconnecting: bool = False

        self._latency_ms: float = 0.0

        

        self._ws: Optional[websocket.WebSocketApp] = None

        self._serial: Optional[serial.Serial] = None

        

        self._thread: Optional[threading.Thread] = None

        self._should_run: bool = False  



        

        self.on_telemetry: Optional[Callable[[dict], None]] = None

        self.on_connect:   Optional[Callable[[], None]] = None

        self.on_disconnect: Optional[Callable[[], None]] = None



    



    def get_mode(self) -> str:

        with self._lock:

            return self._mode



    def get_serial_port(self) -> str:

        with self._lock:

            return self._serial_port



    def get_url(self) -> str:

        with self._lock:

            return self._url



    def update_settings(self, mode: str, url: str, port: str) -> None:

        

        with self._lock:

            mode_changed = self._mode != mode

            url_changed = self._url != url

            port_changed = self._serial_port != port

            

            self._mode = mode

            self._url = url

            self._serial_port = port

            

            reconnect = self._should_run and (mode_changed or url_changed or port_changed)



        if reconnect:

            logger.info("Connection settings updated. Reconnecting...")

            self._close_active_connection()



    



    def connect(self) -> None:

        

        if self._should_run:

            return  

        self._should_run = True

        self._thread = threading.Thread(target=self._run_loop, daemon=True,

                                        name="RobotConnection")

        self._thread.start()

        logger.info("Connection thread started in %s mode", self.get_mode())



    def disconnect(self) -> None:

        

        self._should_run = False

        self._close_active_connection()

        logger.info("Connection thread stopped")



    def send_control(self, state: dict, enabled: bool) -> None:

        

        if not self.is_connected():

            return



        packet = {

            "type": "control",

            "en":   enabled,

            "lx":   state.get("lx", 0.0),

            "ly":   state.get("ly", 0.0),

            "rx":   state.get("rx", 0.0),

            "ry":   state.get("ry", 0.0),

            "lt":   state.get("lt", 0.0),

            "rt":   state.get("rt", 0.0),

            "a":    int(state.get("a", False)),

            "b":    int(state.get("b", False)),

            "x":    int(state.get("x", False)),

            "y":    int(state.get("y", False)),

            "lb":   int(state.get("lb", False)),

            "rb":   int(state.get("rb", False)),

            "bk":   int(state.get("back", False)),

            "st":   int(state.get("start", False)),

            "ts":   int(time.time() * 1000),  

        }



        mode = self.get_mode()

        try:

            if mode == "wifi":

                if self._ws is not None:

                    self._ws.send(json.dumps(packet))

            else:  

                if self._serial is not None and self._serial.is_open:

                    payload = json.dumps(packet) + "\n"

                    self._serial.write(payload.encode('utf-8'))

        except Exception as exc:

            logger.debug("Send failed: %s", exc)



    def is_connected(self) -> bool:

        

        with self._lock:

            return self._connected



    def get_latency(self) -> float:

        

        with self._lock:

            return self._latency_ms



    def is_reconnecting(self) -> bool:

        

        with self._lock:

            return self._reconnecting



    



    def _close_active_connection(self) -> None:

        

        try:

            if self._ws is not None:

                self._ws.close()

        except Exception:

            pass

        try:

            if self._serial is not None and self._serial.is_open:

                self._serial.close()

        except Exception:

            pass



    def _run_loop(self) -> None:

        

        while self._should_run:

            mode = self.get_mode()

            with self._lock:

                self._reconnecting = True

                self._connected = False



            if mode == "wifi":

                url = self.get_url()

                logger.info("Attempting Wi-Fi connection to %s …", url)

                try:

                    self._ws = websocket.WebSocketApp(

                        url,

                        on_open=self._on_open,

                        on_message=self._on_message,

                        on_error=self._on_error,

                        on_close=self._on_close,

                    )

                    self._ws.run_forever(

                        ping_interval=0,  

                        reconnect=0,      

                    )

                except Exception as exc:

                    logger.warning("WebSocket exception: %s", exc)

            else:  

                port = self.get_serial_port()

                if not port:

                    logger.warning("No COM port configured for Bluetooth connection")

                    time.sleep(1.0)

                    continue



                logger.info("Attempting Bluetooth connection to %s …", port)

                try:

                    self._serial = serial.Serial(port, self._serial_baud, timeout=0.5)

                    

                    with self._lock:

                        self._connected = True

                        self._reconnecting = False

                    logger.info("Bluetooth Serial connected on %s", port)

                    

                    if self.on_connect:

                        try:

                            self.on_connect()

                        except Exception:

                            pass



                    while self._should_run and self._serial.is_open:

                        try:

                            line = self._serial.readline()

                            if line:

                                self._handle_serial_message(line)

                        except Exception as err:

                            logger.warning("Serial read error: %s", err)

                            break

                except Exception as exc:

                    logger.warning("Serial connection exception on %s: %s", port, exc)



                

                self._close_active_connection()



            

            with self._lock:

                was_connected = self._connected

                self._connected = False

                self._reconnecting = True



            if was_connected and self.on_disconnect:

                try:

                    self.on_disconnect()

                except Exception:

                    pass



            if not self._should_run:

                break



            

            logger.info("Reconnecting in %.1f s …", RECONNECT_INTERVAL_S)

            time.sleep(RECONNECT_INTERVAL_S)



        

        with self._lock:

            self._connected = False

            self._reconnecting = False



    



    def _on_open(self, ws) -> None:

        with self._lock:

            self._connected = True

            self._reconnecting = False

        logger.info("WebSocket connected")

        if self.on_connect:

            try:

                self.on_connect()

            except Exception:

                pass



    def _on_message(self, ws, message: str) -> None:

        

        try:

            data = json.loads(message)

        except json.JSONDecodeError:

            logger.warning("Non-JSON message received: %s", message[:120])

            return



        

        if "ts" in data:

            try:

                sent_ms = int(data["ts"])

                rtt = (time.time() * 1000) - sent_ms

                if 0 <= rtt < 5000:

                    with self._lock:

                        self._latency_ms = rtt

            except (ValueError, TypeError):

                pass



        

        if self.on_telemetry:

            try:

                self.on_telemetry(data)

            except Exception as exc:

                logger.error("on_telemetry callback error: %s", exc)



    def _on_error(self, ws, error) -> None:

        logger.warning("WebSocket error: %s", error)



    def _on_close(self, ws, close_status_code, close_msg) -> None:

        with self._lock:

            self._connected = False

        logger.info("WebSocket closed (code=%s, msg=%s)",

                     close_status_code, close_msg)



    



    def _handle_serial_message(self, line: bytes) -> None:

        try:

            message = line.decode('utf-8', errors='ignore').strip()

            if not message:

                return

            data = json.loads(message)

        except json.JSONDecodeError:

            

            logger.info("[ROBOT SERIAL] %s", message)

            return



        

        if "ts" in data:

            try:

                sent_ms = int(data["ts"])

                rtt = (time.time() * 1000) - sent_ms

                if 0 <= rtt < 5000:

                    with self._lock:

                        self._latency_ms = rtt

            except (ValueError, TypeError):

                pass



        

        if self.on_telemetry:

            try:

                self.on_telemetry(data)

            except Exception as exc:

                logger.error("on_telemetry callback error: %s", exc)


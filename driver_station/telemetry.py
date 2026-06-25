



import logging

import threading

import time

from typing import Dict, Any



logger = logging.getLogger(__name__)





class TelemetryState:

    



    

    _DEFAULTS: Dict[str, Any] = {

        "pivot_angle":    0.0,

        "pivot_setpoint": 0.0,

        "heading":        0.0,

        "motor_outputs":  [0.0, 0.0, 0.0, 0.0, 0.0, 0.0],

        "enabled":        False,

        "field_oriented":  False,

        "loop_ms":        0.0,

        "uptime":         0.0,

    }



    def __init__(self) -> None:

        self._lock = threading.Lock()

        

        self._state: Dict[str, Any] = dict(self._DEFAULTS)

        

        self._latency_ms: float = 0.0

        self._last_rx_time: float = 0.0  



    



    def update(self, data: dict) -> None:

        

        now = time.time()



        

        if not hasattr(self, "_last_debug_print"):

            self._last_debug_print = 0.0

        if now - self._last_debug_print > 5.0:

            logger.info("[TELEMETRY] Received: %s", data)

            self._last_debug_print = now



        with self._lock:

            

            

            p_angle = data.get("pAngle", data.get("pivot_angle"))

            if p_angle is not None:

                self._state["pivot_angle"] = float(p_angle)



            p_sp = data.get("pSP", data.get("pivot_setpoint"))

            if p_sp is not None:

                self._state["pivot_setpoint"] = float(p_sp)



            heading = data.get("heading")

            if heading is not None:

                self._state["heading"] = float(heading)



            motors = data.get("motors")

            if motors is not None and isinstance(motors, list):

                

                motors_floats = [float(v) for v in motors[:6]]

                while len(motors_floats) < 6:

                    motors_floats.append(0.0)

                self._state["motor_outputs"] = motors_floats



            enabled = data.get("en", data.get("enabled"))

            if enabled is not None:

                self._state["enabled"] = bool(enabled)



            foc = data.get("foc", data.get("field_oriented"))

            if foc is not None:

                self._state["field_oriented"] = bool(foc)



            loop_ms = data.get("ms", data.get("loop_ms"))

            if loop_ms is not None:

                self._state["loop_ms"] = float(loop_ms)



            uptime = data.get("up", data.get("uptime"))

            if uptime is not None:

                if "up" in data:

                    

                    self._state["uptime"] = float(uptime) / 1000.0

                else:

                    self._state["uptime"] = float(uptime)



            

            

            if "ts" in data:

                try:

                    sent_ms = int(data["ts"])

                    rtt_ms = (now * 1000) - sent_ms

                    

                    if 0 <= rtt_ms < 5000:

                        self._latency_ms = rtt_ms

                except (ValueError, TypeError):

                    pass



            self._last_rx_time = now



    def get_state(self) -> Dict[str, Any]:

        

        with self._lock:

            snapshot = dict(self._state)

            

            snapshot["motor_outputs"] = list(self._state["motor_outputs"])

            snapshot["latency_ms"] = self._latency_ms

            snapshot["last_rx_time"] = self._last_rx_time

            return snapshot



    def get_latency(self) -> float:

        

        with self._lock:

            return self._latency_ms


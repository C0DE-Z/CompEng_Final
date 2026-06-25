



import os

import logging





os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

os.environ.setdefault("SDL_JOYSTICK_ALLOW_BACKGROUND_EVENTS", "1")



import pygame  



logger = logging.getLogger(__name__)





DEFAULT_DEADZONE = 0.08





_AX_LX = 0

_AX_LY = 1

_AX_RX = 2

_AX_RY = 3

_AX_LT = 4

_AX_RT = 5





_BTN_A     = 0

_BTN_B     = 1

_BTN_X     = 2

_BTN_Y     = 3

_BTN_LB    = 4

_BTN_RB    = 5

_BTN_BACK  = 6

_BTN_START = 7





class GamepadReader:

    



    def __init__(self, deadzone: float = DEFAULT_DEADZONE) -> None:

        

        self._deadzone = deadzone

        self._joystick: pygame.joystick.JoystickType | None = None

        self._name: str = ""



        

        

        

        pygame.init()

        try:

            pygame.display.set_mode((1, 1))

        except pygame.error as exc:

            logger.warning("Failed to initialize pygame dummy display: %s", exc)

        pygame.joystick.init()



        

        self._detect_controller()



    



    def _detect_controller(self) -> None:

        

        try:

            

            pygame.joystick.quit()

            pygame.joystick.init()



            count = pygame.joystick.get_count()

            if count == 0:

                self._joystick = None

                self._name = ""

                return



            

            js = pygame.joystick.Joystick(0)

            js.init()

            self._joystick = js

            self._name = js.get_name()

            logger.info("Controller detected: %s", self._name)



        except pygame.error as exc:

            logger.warning("Joystick detection error: %s", exc)

            self._joystick = None

            self._name = ""



    



    def _apply_deadzone(self, value: float) -> float:

        

        if abs(value) < self._deadzone:

            return 0.0

        return value



    



    @staticmethod

    def _normalise_trigger(raw: float) -> float:

        

        return max(0.0, min(1.0, (raw + 1.0) / 2.0))



    



    def poll(self) -> dict:

        

        

        try:

            pygame.event.pump()

        except pygame.error:

            pass



        

        if self._joystick is None:

            self._detect_controller()



        

        if self._joystick is None:

            return self._disconnected_state()



        try:

            js = self._joystick



            

            if js.get_init() is False:

                raise pygame.error("Joystick no longer initialised")



            

            def safe_axis(idx: int) -> float:

                

                if idx < js.get_numaxes():

                    return js.get_axis(idx)

                return 0.0



            lx = self._apply_deadzone(safe_axis(_AX_LX))

            ly = self._apply_deadzone(safe_axis(_AX_LY))

            rx = self._apply_deadzone(safe_axis(_AX_RX))

            ry = self._apply_deadzone(safe_axis(_AX_RY))

            lt = self._normalise_trigger(safe_axis(_AX_LT))

            rt = self._normalise_trigger(safe_axis(_AX_RT))



            

            def safe_button(idx: int) -> bool:

                if idx < js.get_numbuttons():

                    return bool(js.get_button(idx))

                return False



            return {

                "lx": round(lx, 4),

                "ly": round(ly, 4),

                "rx": round(rx, 4),

                "ry": round(ry, 4),

                "lt": round(lt, 4),

                "rt": round(rt, 4),

                "a":     safe_button(_BTN_A),

                "b":     safe_button(_BTN_B),

                "x":     safe_button(_BTN_X),

                "y":     safe_button(_BTN_Y),

                "lb":    safe_button(_BTN_LB),

                "rb":    safe_button(_BTN_RB),

                "back":  safe_button(_BTN_BACK),

                "start": safe_button(_BTN_START),

                "connected": True,

            }



        except pygame.error:

            

            logger.warning("Controller disconnected during read")

            self._joystick = None

            self._name = ""

            return self._disconnected_state()



    def get_name(self) -> str:

        

        return self._name if self._name else "No Controller"



    def quit(self) -> None:

        

        try:

            pygame.joystick.quit()

            pygame.quit()

        except Exception:

            pass



    



    @staticmethod

    def _disconnected_state() -> dict:

        

        return {

            "lx": 0.0, "ly": 0.0,

            "rx": 0.0, "ry": 0.0,

            "lt": 0.0, "rt": 0.0,

            "a": False, "b": False, "x": False, "y": False,

            "lb": False, "rb": False,

            "back": False, "start": False,

            "connected": False,

        }


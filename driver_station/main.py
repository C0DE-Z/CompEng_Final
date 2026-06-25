



import logging

import sys

import threading

import time





logging.basicConfig(

    level=logging.INFO,

    format="%(asctime)s [%(name)s] %(levelname)s: %(message)s",

    datefmt="%H:%M:%S",

)

logger = logging.getLogger("DriverStation")





from telemetry  import TelemetryState   

from gamepad    import GamepadReader    

from connection import RobotConnection  

from gui        import DriverStationGUI 













def main() -> None:

    



    

    telemetry  = TelemetryState()

    gamepad    = GamepadReader()

    connection = RobotConnection()

    gui        = DriverStationGUI(connection)



    

    connection.on_telemetry = lambda data: telemetry.update(data)



    def _on_connect():

        gui.after(0, gui.log, "Connected to MecanumBot")



    def _on_disconnect():

        gui.after(0, gui.log, "Disconnected from MecanumBot")



    connection.on_connect    = _on_connect

    connection.on_disconnect = _on_disconnect



    

    connection.connect()

    gui.log("Connecting to MecanumBot at 192.168.4.1 …")



    

    running = True



    

    

    _prev_ctrl_connected: bool | None = None

    _prev_conn_state: bool | None = None



    def control_loop() -> None:

        

        nonlocal _prev_ctrl_connected, _prev_conn_state



        while running:

            try:

                

                controller_state = gamepad.poll()

                ctrl_connected = controller_state["connected"]



                

                if ctrl_connected != _prev_ctrl_connected:

                    name = gamepad.get_name()

                    if ctrl_connected:

                        gui.after(0, gui.log,

                                  f"Controller connected: {name}")

                    else:

                        gui.after(0, gui.log, "Controller disconnected")

                    _prev_ctrl_connected = ctrl_connected



                

                gui.after(0, gui.update_controller_status,

                          ctrl_connected, gamepad.get_name(), controller_state)



                

                ws_connected = connection.is_connected()

                if ws_connected:

                    if hasattr(gui, "_calibration_active") and gui._calibration_active:

                        state_to_send = gui.get_calibration_state()

                        enabled_to_send = True

                    else:

                        state_to_send = dict(controller_state)

                        

                        state_to_send["back"] = False

                        state_to_send["y"] = False

                        if getattr(gui, "_foc_toggle_pulse_counter", 0) > 0:

                            state_to_send["back"] = True

                            gui._foc_toggle_pulse_counter -= 1

                        if getattr(gui, "_gyro_reset_pulse_counter", 0) > 0:

                            state_to_send["y"] = True

                            gui._gyro_reset_pulse_counter -= 1

                        enabled_to_send = gui.is_enabled()

                    connection.send_control(state_to_send, enabled_to_send)



                

                if not ws_connected and gui.is_enabled():

                    gui.after(0, gui.emergency_disable)

                    gui.after(0, gui.log,

                              "Connection lost — auto disabled")



                

                if ws_connected != _prev_conn_state:

                    _prev_conn_state = ws_connected



                

                state = telemetry.get_state()

                gui.after(0, gui.update_telemetry, state)

                gui.after(0, gui.update_connection_status,

                          ws_connected, connection.get_latency())



            except Exception as exc:

                logger.error("Control loop error: %s", exc)



            time.sleep(0.02)  



    

    control_thread = threading.Thread(target=control_loop, daemon=True,

                                       name="ControlLoop")

    control_thread.start()

    logger.info("Control loop started at 50 Hz")



    

    try:

        gui.mainloop()

    except KeyboardInterrupt:

        pass

    finally:

        

        logger.info("Shutting down …")

        running = False

        connection.disconnect()

        gamepad.quit()

        logger.info("Goodbye!")







if __name__ == "__main__":

    main()


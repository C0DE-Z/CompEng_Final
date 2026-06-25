



import math

import time

import tkinter as tk

import customtkinter as ctk

from typing import Optional, Any



from .constants import BG_DARK, PANEL_BG, PANEL_BORDER, ACCENT_BLUE, TEXT_SECONDARY, get_font

from .control_panel import ControlPanel

from .status_panel import StatusPanel

from .drivetrain_panel import DrivetrainPanel

from .usb_panel import UsbPanel

from .settings_panel import SettingsPanel

from .console_panel import ConsolePanel



class DriverStationGUI(ctk.CTk):

    



    def __init__(self, connection: Optional[Any] = None) -> None:

        super().__init__()

        self.connection = connection



        

        self.title("FRC Driver Station - Team 4308")

        self.geometry("1100x230")

        self.minsize(1050, 230)

        self.maxsize(1600, 250)

        self.configure(fg_color=BG_DARK)



        

        self._enabled: bool = False

        self._enable_start_time: Optional[float] = None

        self._pressed_keys: set[str] = set()

        self._joystick_state: dict = {}

        self._foc_toggle_pulse_counter: int = 0

        self._gyro_reset_pulse_counter: int = 0

        self._last_foc_click_time: float = 0.0



        

        self._build_layout()



        

        self.bind("<KeyPress>", self._on_key_down)

        self.bind("<KeyRelease>", self._on_key_up)

        self.bind("<FocusOut>", lambda e: self._pressed_keys.clear())



        

        self.log("Driver Station initialized (simplified view)")

        self.log("Keybinds: [ + ] + \\ to Enable · Enter to Disable · Space for Hard Stop")



        

        self._update_timer()



    def _build_layout(self) -> None:

        

        container = ctk.CTkFrame(self, fg_color="transparent")

        container.pack(fill="both", expand=True, padx=8, pady=8)



        

        self.control_panel = ControlPanel(

            container,

            on_enable_toggle=self._set_enabled,

            on_foc_toggle=self._toggle_foc,

            on_gyro_reset=self._reset_gyro,

            width=200

        )

        self.control_panel.pack(side="left", fill="y", padx=4)

        self.control_panel.pack_propagate(False)



        

        self.status_panel = StatusPanel(container, width=220)

        self.status_panel.pack(side="left", fill="y", padx=4)

        self.status_panel.pack_propagate(False)



        

        col4 = ctk.CTkFrame(container, fg_color=PANEL_BG, corner_radius=6, border_width=1, border_color=PANEL_BORDER, width=42)

        col4.pack(side="right", fill="y", padx=4)

        col4.pack_propagate(False)

        self._build_vertical_ribbon(col4)



        

        col3 = ctk.CTkFrame(container, fg_color=PANEL_BG, corner_radius=6, border_width=1, border_color=PANEL_BORDER)

        col3.pack(side="left", fill="both", expand=True, padx=4)

        self._build_tabs_panel(col3)



    def _build_vertical_ribbon(self, parent: ctk.CTkFrame) -> None:

        buttons_spec = [

            ("MSG", "Messages"),

            ("DRV", "Drivetrain/Arm"),

            ("USB", "USB Devices"),

            ("SET", "Settings")

        ]

        self._ribbon_buttons = {}

        for code, tab_name in buttons_spec:

            btn = ctk.CTkButton(

                parent, text=code, font=get_font(10, "bold"), width=34, height=38,

                fg_color="transparent", hover_color=PANEL_BORDER, text_color=TEXT_SECONDARY,

                corner_radius=4, command=lambda t=tab_name: self._tabs.set(t)

            )

            btn.pack(pady=4)

            self._ribbon_buttons[tab_name] = btn



    def _build_tabs_panel(self, parent: ctk.CTkFrame) -> None:

        self._tabs = ctk.CTkTabview(parent, corner_radius=4, fg_color="transparent")

        self._tabs.pack(fill="both", expand=True, padx=4, pady=(0, 4))



        

        self._tab_msg = self._tabs.add("Messages")

        self._tab_drv = self._tabs.add("Drivetrain/Arm")

        self._tab_usb = self._tabs.add("USB Devices")

        self._tab_set = self._tabs.add("Settings")



        

        self.console_panel = ConsolePanel(self._tab_msg)

        self.console_panel.pack(fill="both", expand=True)



        self.drivetrain_panel = DrivetrainPanel(self._tab_drv)

        self.drivetrain_panel.pack(fill="both", expand=True)



        self.usb_panel = UsbPanel(self._tab_usb)

        self.usb_panel.pack(fill="both", expand=True)



        self.settings_panel = SettingsPanel(

            self._tab_set,

            connection=self.connection,

            log_callback=self.log,

            clear_console_callback=self.console_panel.clear

        )

        self.settings_panel.pack(fill="both", expand=True)



        

        self._tabs._segmented_button.grid_forget()

        self._tabs.set("Messages")

        self._update_ribbon_colors()



        

        self._tabs.configure(command=self._update_ribbon_colors)



    def _update_ribbon_colors(self) -> None:

        active = self._tabs.get()

        for tab_name, btn in self._ribbon_buttons.items():

            if tab_name == active:

                btn.configure(fg_color=ACCENT_BLUE, text_color="#ffffff")

            else:

                btn.configure(fg_color="transparent", text_color=TEXT_SECONDARY)



    



    def update_telemetry(self, state: dict) -> None:

        

        

        if self._calibration_active:

            cal_state = self.get_calibration_state()

            vx = cal_state.get("lx", 0.0)

            vy = -cal_state.get("ly", 0.0)

            omega = cal_state.get("rx", 0.0)

        else:

            joy = getattr(self, "_joystick_state", {})

            vx = joy.get("lx", 0.0)

            vy = -joy.get("ly", 0.0)

            omega = joy.get("rx", 0.0)



        

        foc = state.get("field_oriented", False)

        heading = state.get("heading", 0.0)

        if foc:

            rad = -heading * math.pi / 180.0

            cos_rad = math.cos(rad)

            sin_rad = math.sin(rad)

            robot_vx = vx * cos_rad - vy * sin_rad

            robot_vy = vx * sin_rad + vy * cos_rad

            vx, vy = robot_vx, robot_vy



        

        fl = vx + vy + omega

        fr = -vx + vy - omega

        rl = -vx + vy + omega

        rr = vx + vy - omega



        max_mag = max(abs(fl), abs(fr), abs(rl), abs(rr))

        if max_mag > 1.0:

            fl /= max_mag

            fr /= max_mag

            rl /= max_mag

            rr /= max_mag



        state["desired_speeds"] = [fl, fr, rl, rr]

        self.drivetrain_panel.update_telemetry(state)

        

        

        if time.time() - self._last_foc_click_time > 0.5:

            self.control_panel.set_foc_visuals(foc)



    def update_connection_status(self, connected: bool, latency: float) -> None:

        

        is_recon = self.connection.is_reconnecting() if self.connection else False

        self.status_panel.update_connection_status(connected, latency, is_recon)

        self.status_panel.update_banner(connected, self._enabled)



    def update_controller_status(self, connected: bool, name: str, state: dict = None) -> None:

        

        self._joystick_state = state if state is not None else {}

        self.status_panel.update_joystick_status(connected)

        self.usb_panel.update_controller_status(connected, name, state)



    def log(self, message: str) -> None:

        

        self.console_panel.log(message)



    



    @property

    def _calibration_active(self) -> bool:

        

        return self.settings_panel.is_calibration_active()



    def get_calibration_state(self) -> dict:

        

        return self.settings_panel.get_calibration_state()



    def _toggle_foc(self) -> None:

        

        self._foc_toggle_pulse_counter = 5

        self._last_foc_click_time = time.time()

        self.log("FOC toggle clicked. Pulsing toggle command...")



    def _reset_gyro(self) -> None:

        

        self._gyro_reset_pulse_counter = 5

        self.log("Gyro Reset clicked. Pulsing reset command...")



    def is_enabled(self) -> bool:

        

        return self._enabled



    def emergency_disable(self) -> None:

        

        if self._enabled:

            self._set_enabled(False)

            self.log("⚠ EMERGENCY DISABLE")



    def _set_enabled(self, enabled: bool) -> None:

        self._enabled = enabled

        self.control_panel.set_enabled_visuals(enabled)

        

        

        if enabled:

            self._enable_start_time = time.time()

            self.log("Robot ENABLED")

        else:

            self._enable_start_time = None

            self.log("Robot DISABLED")

        

        

        connected = self.connection.is_connected() if self.connection else False

        self.status_panel.update_banner(connected, enabled)



    



    def _on_key_down(self, event: tk.Event) -> None:

        sym = event.keysym.lower()

        self._pressed_keys.add(sym)



        

        if "bracketleft" in self._pressed_keys and "bracketright" in self._pressed_keys and "backslash" in self._pressed_keys:

            if not self._enabled:

                self._set_enabled(True)

                self.log("Robot ENABLED via keyboard shortcut")



        if event.keysym == "Return":  

            if self._enabled:

                self._set_enabled(False)

                self.log("Robot DISABLED via Enter key")

        elif event.keysym == "space":  

            self.emergency_disable()



    def _on_key_up(self, event: tk.Event) -> None:

        sym = event.keysym.lower()

        if sym in self._pressed_keys:

            self._pressed_keys.remove(sym)



    



    def _update_timer(self) -> None:

        

        if self._enabled and self._enable_start_time is not None:

            elapsed = time.time() - self._enable_start_time

            self.control_panel.update_timer(elapsed)

        

        self.after(100, self._update_timer)






import time

import customtkinter as ctk

from .constants import (

    PANEL_BG, PANEL_BORDER, TEXT_PRIMARY, TEXT_SECONDARY,

    ACCENT_GREEN, ACCENT_RED, get_font

)



class ControlPanel(ctk.CTkFrame):

    



    def __init__(self, parent, on_enable_toggle, on_foc_toggle, on_gyro_reset, **kwargs):

        super().__init__(parent, fg_color=PANEL_BG, corner_radius=6, border_width=1, border_color=PANEL_BORDER, **kwargs)

        self.on_enable_toggle = on_enable_toggle

        self.on_foc_toggle = on_foc_toggle

        self.on_gyro_reset = on_gyro_reset



        

        ctk.CTkLabel(

            self, text="Robot Control", font=get_font(11, "bold"), text_color=TEXT_SECONDARY

        ).pack(anchor="w", padx=10, pady=(6, 2))



        

        self._timer_label = ctk.CTkLabel(

            self, text="0:00.0", font=ctk.CTkFont(family="Consolas", size=24, weight="bold"), text_color=TEXT_PRIMARY

        )

        self._timer_label.pack(anchor="center", pady=(2, 6))



        

        btn_frame = ctk.CTkFrame(self, fg_color="transparent")

        btn_frame.pack(fill="both", expand=False, padx=8, pady=(0, 4))

        btn_frame.columnconfigure((0, 1), weight=1, uniform="ctrl_btn")



        self._btn_enable = ctk.CTkButton(

            btn_frame, text="Enable", font=get_font(12, "bold"),

            fg_color="transparent", border_width=1, border_color=ACCENT_GREEN,

            hover_color="#14532d", text_color=ACCENT_GREEN,

            corner_radius=4, command=lambda: self.on_enable_toggle(True)

        )

        self._btn_enable.grid(row=0, column=0, sticky="nsew", padx=2, pady=2)



        self._btn_disable = ctk.CTkButton(

            btn_frame, text="Disable", font=get_font(12, "bold"),

            fg_color=ACCENT_RED, hover_color="#991b1b", text_color="#ffffff",

            corner_radius=4, command=lambda: self.on_enable_toggle(False)

        )

        self._btn_disable.grid(row=0, column=1, sticky="nsew", padx=2, pady=2)



        

        sep = ctk.CTkFrame(self, height=1, fg_color=PANEL_BORDER)

        sep.pack(fill="x", padx=10, pady=(6, 6))



        

        self._foc_var = ctk.BooleanVar(value=False)

        self._foc_switch = ctk.CTkSwitch(

            self, text="Field Oriented (FOC)", font=get_font(10, "bold"), text_color=TEXT_PRIMARY,

            variable=self._foc_var,

            command=self.on_foc_toggle

        )

        self._foc_switch.pack(anchor="w", padx=12, pady=4)



        

        self._btn_gyro_reset = ctk.CTkButton(

            self, text="Reset Gyro (Yaw)", font=get_font(10, "bold"),

            fg_color="transparent", border_width=1, border_color=PANEL_BORDER,

            hover_color=PANEL_BORDER, text_color=TEXT_PRIMARY,

            height=24, corner_radius=4, command=self.on_gyro_reset

        )

        self._btn_gyro_reset.pack(fill="x", padx=12, pady=(4, 8))



    def set_enabled_visuals(self, enabled: bool) -> None:

        

        if enabled:

            self._btn_enable.configure(fg_color=ACCENT_GREEN, text_color="#ffffff")

            self._btn_disable.configure(fg_color="transparent", text_color=ACCENT_RED, border_width=1, border_color=ACCENT_RED)

        else:

            self._btn_enable.configure(fg_color="transparent", text_color=ACCENT_GREEN, border_width=1, border_color=ACCENT_GREEN)

            self._btn_disable.configure(fg_color=ACCENT_RED, text_color="#ffffff")



    def set_foc_visuals(self, active: bool) -> None:

        

        self._foc_var.set(active)



    def update_timer(self, elapsed: float) -> None:

        

        minutes = int(elapsed // 60)

        seconds = int(elapsed % 60)

        tenths = int((elapsed * 10) % 10)

        self._timer_label.configure(text=f"{minutes}:{seconds:02d}.{tenths}")



    def reset_timer(self) -> None:

        

        self._timer_label.configure(text="0:00.0")






import customtkinter as ctk

from .constants import (

    PANEL_BG, PANEL_BORDER, TEXT_PRIMARY, TEXT_SECONDARY, TEXT_DIM,

    ACCENT_GREEN, ACCENT_RED, ACCENT_YELLOW, get_font

)



class StatusPanel(ctk.CTkFrame):

    



    def __init__(self, parent, **kwargs):

        super().__init__(parent, fg_color=PANEL_BG, corner_radius=6, border_width=1, border_color=PANEL_BORDER, **kwargs)



        

        row = ctk.CTkFrame(self, fg_color="transparent")

        row.pack(fill="x", padx=8, pady=(6, 2))



        ctk.CTkLabel(row, text="Team #", font=get_font(10, "bold"), text_color=TEXT_SECONDARY).pack(side="left")

        ctk.CTkLabel(row, text="4308", font=get_font(12, "bold"), text_color=TEXT_PRIMARY).pack(side="left", padx=4)



        

        self._voltage_label = ctk.CTkLabel(row, text="--- V", font=ctk.CTkFont(family="Consolas", size=13, weight="bold"), text_color=ACCENT_YELLOW)

        self._voltage_label.pack(side="right")

        ctk.CTkLabel(row, text="⚡", font=get_font(11), text_color=TEXT_SECONDARY).pack(side="right", padx=2)



        

        indicators = ctk.CTkFrame(self, fg_color="transparent")

        indicators.pack(fill="x", padx=12, pady=4)



        

        comm_row = ctk.CTkFrame(indicators, fg_color="transparent")

        comm_row.pack(fill="x", pady=2)

        self._comm_lamp = ctk.CTkFrame(comm_row, width=12, height=12, corner_radius=6, fg_color=ACCENT_RED)

        self._comm_lamp.pack(side="left", padx=(0, 6))

        ctk.CTkLabel(comm_row, text="Communications", font=get_font(11), text_color=TEXT_SECONDARY).pack(side="left")

        self._latency_label = ctk.CTkLabel(comm_row, text="— ms", font=ctk.CTkFont(family="Consolas", size=10), text_color=TEXT_SECONDARY)

        self._latency_label.pack(side="right")



        

        code_row = ctk.CTkFrame(indicators, fg_color="transparent")

        code_row.pack(fill="x", pady=2)

        self._code_lamp = ctk.CTkFrame(code_row, width=12, height=12, corner_radius=6, fg_color=ACCENT_RED)

        self._code_lamp.pack(side="left", padx=(0, 6))

        ctk.CTkLabel(code_row, text="Robot Code", font=get_font(11), text_color=TEXT_SECONDARY).pack(side="left")



        

        joy_row = ctk.CTkFrame(indicators, fg_color="transparent")

        joy_row.pack(fill="x", pady=2)

        self._joy_lamp = ctk.CTkFrame(joy_row, width=12, height=12, corner_radius=6, fg_color=ACCENT_RED)

        self._joy_lamp.pack(side="left", padx=(0, 6))

        ctk.CTkLabel(joy_row, text="Joysticks", font=get_font(11), text_color=TEXT_SECONDARY).pack(side="left")



        

        self._status_banner = ctk.CTkLabel(

            self, text="No Robot Communication", font=get_font(12, "bold"),

            text_color=ACCENT_RED, height=36, fg_color="#18181b", corner_radius=4

        )

        self._status_banner.pack(fill="x", padx=8, pady=(4, 8))



    def update_connection_status(self, connected: bool, latency: float, is_reconnecting: bool) -> None:

        

        if connected:

            self._comm_lamp.configure(fg_color=ACCENT_GREEN)

            self._code_lamp.configure(fg_color=ACCENT_GREEN)

            self._voltage_label.configure(text="12.4 V", text_color=ACCENT_GREEN)

            self._latency_label.configure(text=f"{latency:.0f} ms")

        elif is_reconnecting:

            self._comm_lamp.configure(fg_color=ACCENT_YELLOW)

            self._code_lamp.configure(fg_color=ACCENT_RED)

            self._voltage_label.configure(text="--- V", text_color=ACCENT_YELLOW)

            self._latency_label.configure(text="— ms")

        else:

            self._comm_lamp.configure(fg_color=ACCENT_RED)

            self._code_lamp.configure(fg_color=ACCENT_RED)

            self._voltage_label.configure(text="--- V", text_color=TEXT_DIM)

            self._latency_label.configure(text="— ms")



    def update_joystick_status(self, connected: bool) -> None:

        

        if connected:

            self._joy_lamp.configure(fg_color=ACCENT_GREEN)

        else:

            self._joy_lamp.configure(fg_color=ACCENT_RED)



    def update_banner(self, connected: bool, enabled: bool) -> None:

        

        if not connected:

            self._status_banner.configure(

                text="No Robot Communication",

                text_color=ACCENT_RED,

                fg_color="#3c181a"

            )

        else:

            if enabled:

                self._status_banner.configure(

                    text="Robot Enabled",

                    text_color=ACCENT_GREEN,

                    fg_color="#143c1a"

                )

            else:

                self._status_banner.configure(

                    text="Robot Disabled",

                    text_color=ACCENT_YELLOW,

                    fg_color="#3c3014"

                )


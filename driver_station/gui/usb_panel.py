



import customtkinter as ctk

from .constants import (

    PANEL_BORDER, TEXT_PRIMARY, TEXT_SECONDARY, TEXT_DIM,

    ACCENT_BLUE, BAR_TRACK, CONSOLE_BG, get_font

)



class UsbPanel(ctk.CTkFrame):

    



    def __init__(self, parent, **kwargs):

        super().__init__(parent, fg_color="transparent", **kwargs)



        container = ctk.CTkFrame(self, fg_color="transparent")

        container.pack(fill="both", expand=True, padx=2, pady=2)



        

        col1 = ctk.CTkFrame(container, fg_color="transparent")

        col1.pack(side="left", fill="both", expand=True, padx=2)



        self._usb_name_label = ctk.CTkLabel(col1, text="No Joystick Connected", font=get_font(11, "bold"), text_color=TEXT_PRIMARY, anchor="w")

        self._usb_name_label.pack(fill="x", pady=(0, 4))



        

        axes_grid = ctk.CTkFrame(col1, fg_color="transparent")

        axes_grid.pack(fill="both", expand=True)

        axes_grid.columnconfigure((0, 1), weight=1)



        self._axis_labels = {}

        axes_spec = [("Left Stick (X, Y)", "lx", "ly"), ("Right Stick (X, Y)", "rx", "ry")]

        for idx, (title, xkey, ykey) in enumerate(axes_spec):

            f = ctk.CTkFrame(axes_grid, fg_color=CONSOLE_BG, corner_radius=4, border_width=1, border_color=PANEL_BORDER)

            f.grid(row=0, column=idx, sticky="nsew", padx=2, pady=2)

            ctk.CTkLabel(f, text=title, font=get_font(9, "bold"), text_color=TEXT_SECONDARY).pack(pady=2)



            lbl = ctk.CTkLabel(f, text="X: 0.00  Y: 0.00", font=ctk.CTkFont(family="Consolas", size=11), text_color=TEXT_PRIMARY)

            lbl.pack(pady=2)

            self._axis_labels[title] = (lbl, xkey, ykey)



        

        t_row = ctk.CTkFrame(col1, fg_color="transparent")

        t_row.pack(fill="x", pady=4)

        ctk.CTkLabel(t_row, text="LT:", font=get_font(10), text_color=TEXT_SECONDARY).pack(side="left")

        self._usb_lt_bar = ctk.CTkProgressBar(t_row, height=8, width=70, fg_color=BAR_TRACK, progress_color=ACCENT_BLUE)

        self._usb_lt_bar.pack(side="left", padx=4)

        self._usb_lt_bar.set(0)



        ctk.CTkLabel(t_row, text="RT:", font=get_font(10), text_color=TEXT_SECONDARY).pack(side="left", padx=(10, 0))

        self._usb_rt_bar = ctk.CTkProgressBar(t_row, height=8, width=70, fg_color=BAR_TRACK, progress_color=ACCENT_BLUE)

        self._usb_rt_bar.pack(side="left", padx=4)

        self._usb_rt_bar.set(0)



        

        col2 = ctk.CTkFrame(container, fg_color="transparent", width=200)

        col2.pack(side="right", fill="y", padx=4)

        col2.pack_propagate(False)



        ctk.CTkLabel(col2, text="Button Mapping", font=get_font(11, "bold"), text_color=TEXT_PRIMARY).pack(anchor="w")



        btn_grid = ctk.CTkFrame(col2, fg_color="transparent")

        btn_grid.pack(fill="both", expand=True, pady=4)

        btn_grid.columnconfigure((0, 1, 2, 3), weight=1)



        self._button_indicators = {}

        buttons = [

            ("A", 0, 0), ("B", 0, 1), ("X", 0, 2), ("Y", 0, 3),

            ("LB", 1, 0), ("RB", 1, 1), ("BK", 1, 2), ("ST", 1, 3)

        ]

        for name, r, c in buttons:

            lbl = ctk.CTkLabel(

                btn_grid, text=name, font=get_font(10, "bold"), width=36, height=20,

                fg_color=BAR_TRACK, text_color=TEXT_DIM, corner_radius=2

            )

            lbl.grid(row=r, column=c, padx=2, pady=2)

            

            key_name = name.lower()

            if name == "BK":

                key_name = "back"

            elif name == "ST":

                key_name = "start"

            self._button_indicators[key_name] = lbl



    def update_controller_status(self, connected: bool, name: str, state: dict = None) -> None:

        

        if connected:

            self._usb_name_label.configure(text=name, text_color=TEXT_PRIMARY)

        else:

            self._usb_name_label.configure(text="No Joystick Connected", text_color=TEXT_DIM)



        if state:

            

            for title, (lbl, xkey, ykey) in self._axis_labels.items():

                lbl.configure(text=f"X: {state.get(xkey, 0.0):+.2f}  Y: {state.get(ykey, 0.0):+.2f}")



            

            self._usb_lt_bar.set(state.get("lt", 0.0))

            self._usb_rt_bar.set(state.get("rt", 0.0))



            

            for key, indicator in self._button_indicators.items():

                is_pressed = state.get(key, False)

                if is_pressed:

                    indicator.configure(fg_color=ACCENT_BLUE, text_color="#ffffff")

                else:

                    indicator.configure(fg_color=BAR_TRACK, text_color=TEXT_DIM)

        else:

            

            for title, (lbl, xkey, ykey) in self._axis_labels.items():

                lbl.configure(text="X: 0.00  Y: 0.00")

            self._usb_lt_bar.set(0)

            self._usb_rt_bar.set(0)

            for key, indicator in self._button_indicators.items():

                indicator.configure(fg_color=BAR_TRACK, text_color=TEXT_DIM)


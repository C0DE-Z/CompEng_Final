



import customtkinter as ctk

from .constants import (

    PANEL_BG, PANEL_BORDER, TEXT_PRIMARY, TEXT_SECONDARY,

    ACCENT_GREEN, ACCENT_RED, ACCENT_YELLOW, ACCENT_BLUE, CONSOLE_BG, get_font

)

from typing import Optional, Callable, Any



class SettingsPanel(ctk.CTkFrame):

    



    def __init__(self, parent, connection: Any, log_callback: Callable[[str], None], clear_console_callback: Callable[[], None], **kwargs):

        super().__init__(parent, fg_color="transparent", **kwargs)

        self.connection = connection

        self.log = log_callback



        

        self._calibration_active: bool = False

        self._calibration_value: float = 0.0

        self._cal_modal: Optional[ctk.CTkToplevel] = None



        container = ctk.CTkFrame(self, fg_color="transparent")

        container.pack(fill="both", expand=True, padx=8, pady=8)



        

        left = ctk.CTkFrame(container, fg_color="transparent")

        left.pack(side="left", fill="both", expand=True, padx=4)



        

        self._conn_type = ctk.CTkSegmentedButton(

            left, values=["Wi-Fi", "Bluetooth"],

            font=get_font(11, "bold"),

            command=self._on_connection_type_changed

        )

        self._conn_type.pack(anchor="w", pady=(0, 6))

        self._conn_type.set("Wi-Fi")



        

        self._config_container = ctk.CTkFrame(left, fg_color="transparent", height=32)

        self._config_container.pack(fill="x", pady=2)

        self._config_container.pack_propagate(False)



        

        self._wifi_frame = ctk.CTkFrame(self._config_container, fg_color="transparent")

        self._wifi_ip_label = ctk.CTkLabel(self._wifi_frame, text="IP:", font=get_font(11, "bold"), text_color=TEXT_SECONDARY)

        self._wifi_ip_label.pack(side="left", padx=(0, 4))

        self._wifi_ip_entry = ctk.CTkEntry(self._wifi_frame, font=ctk.CTkFont(family="Consolas", size=11), height=22, fg_color=CONSOLE_BG, border_color=PANEL_BORDER)

        self._wifi_ip_entry.insert(0, "192.168.4.1")

        self._wifi_ip_entry.pack(side="left", fill="x", expand=True)

        self._wifi_ip_entry.bind("<FocusOut>", lambda e: self._on_config_changed())

        self._wifi_ip_entry.bind("<Return>", lambda e: self._on_config_changed())



        

        self._bt_frame = ctk.CTkFrame(self._config_container, fg_color="transparent")

        self._bt_port_label = ctk.CTkLabel(self._bt_frame, text="Port:", font=get_font(11, "bold"), text_color=TEXT_SECONDARY)

        self._bt_port_label.pack(side="left", padx=(0, 4))

        self._bt_port_combo = ctk.CTkComboBox(

            self._bt_frame, font=ctk.CTkFont(family="Consolas", size=11), height=22,

            fg_color=CONSOLE_BG, border_color=PANEL_BORDER,

            button_color=PANEL_BORDER, button_hover_color=PANEL_BG,

            dropdown_font=ctk.CTkFont(family="Consolas", size=11),

            values=[],

            command=lambda v: self._on_config_changed()

        )

        self._bt_port_combo.pack(side="left", fill="x", expand=True)

        self._bt_scan_btn = ctk.CTkButton(

            self._bt_frame, text="↻", font=get_font(11, "bold"), width=24, height=22,

            fg_color=PANEL_BORDER, hover_color=PANEL_BG,

            command=self._scan_ports

        )

        self._bt_scan_btn.pack(side="right", padx=(4, 0))



        

        self._wifi_frame.pack(fill="both", expand=True)



        

        right = ctk.CTkFrame(container, fg_color="transparent", width=140)

        right.pack(side="right", fill="y", padx=4)

        right.pack_propagate(False)



        self._connect_btn = ctk.CTkButton(

            right, text="Disconnect", font=get_font(11, "bold"),

            height=26, fg_color=PANEL_BORDER, hover_color="#272e36",

            command=self._toggle_connection

        )

        self._connect_btn.pack(fill="x", pady=2)



        self._calibrate_btn = ctk.CTkButton(

            right, text="Calibrate Talons", font=get_font(11, "bold"),

            height=26, fg_color=ACCENT_YELLOW, text_color="#1e1e1e",

            hover_color="#ca8a04",

            command=self._start_calibration

        )

        self._calibrate_btn.pack(fill="x", pady=2)



        self._clear_console_btn = ctk.CTkButton(

            right, text="Clear Log", font=get_font(11),

            height=26, fg_color="transparent", border_width=1, border_color=PANEL_BORDER,

            hover_color=PANEL_BG, text_color=TEXT_SECONDARY,

            command=clear_console_callback

        )

        self._clear_console_btn.pack(fill="x", pady=2)



    def is_calibration_active(self) -> bool:

        

        return self._calibration_active



    def get_calibration_state(self) -> dict:

        

        val = getattr(self, "_calibration_value", 0.0)

        return {

            "lx": 0.0,

            "ly": -val,   

            "rx": 0.0,

            "ry": val,    

            "lt": 1.0 if val < -0.01 else 0.0,

            "rt": 1.0 if val > 0.01 else 0.0,

            "a": False, "b": False, "x": False, "y": False,

            "lb": False, "rb": False, "back": False, "start": False,

            "connected": True

        }



    def _on_connection_type_changed(self, value: str) -> None:

        if value == "Wi-Fi":

            self._bt_frame.pack_forget()

            self._wifi_frame.pack(fill="both", expand=True)

        else:

            self._wifi_frame.pack_forget()

            self._bt_frame.pack(fill="both", expand=True)

            self._scan_ports()

        self._on_config_changed()



    def _scan_ports(self) -> None:

        try:

            import serial.tools.list_ports

            ports = [p.device for p in serial.tools.list_ports.comports()]

            self._bt_port_combo.configure(values=ports)

            if ports:

                current = self._bt_port_combo.get()

                if current not in ports:

                    self._bt_port_combo.set(ports[0])

            else:

                self._bt_port_combo.set("No Ports")

            self.log(f"Scanned serial ports: {ports if ports else 'none found'}")

        except Exception as exc:

            self.log(f"Error scanning ports: {exc}")



    def _on_config_changed(self) -> None:

        if not self.connection:

            return

        

        mode_str = self._conn_type.get()

        mode = "wifi" if mode_str == "Wi-Fi" else "bluetooth"

        

        if mode == "wifi":

            ip = self._wifi_ip_entry.get().strip()

            url = f"ws://{ip}:81"

            port = ""

        else:

            url = ""

            port = self._bt_port_combo.get().strip()

            if port == "No Ports":

                port = ""

        

        self.connection.update_settings(mode, url, port)



    def _toggle_connection(self) -> None:

        if not self.connection:

            return

        

        if self.connection._should_run:

            self.connection.disconnect()

            self._connect_btn.configure(text="Connect", fg_color=ACCENT_GREEN, hover_color="#16a34a")

            self.log("Connection stopped by user")

        else:

            self._on_config_changed()

            self.connection.connect()

            self._connect_btn.configure(text="Disconnect", fg_color=PANEL_BORDER, hover_color="#272e36")

            

            mode_str = self._conn_type.get()

            if mode_str == "Wi-Fi":

                ip = self._wifi_ip_entry.get().strip()

                self.log(f"Connecting to MecanumBot via Wi-Fi at {ip} …")

            else:

                port = self._bt_port_combo.get().strip()

                self.log(f"Connecting to MecanumBot via Bluetooth on {port} …")



    def _start_calibration(self) -> None:

        if not self.connection or not self.connection.is_connected():

            self.log("Cannot calibrate: Not connected to robot")

            return

            

        

        root = self.winfo_toplevel()

        self._cal_modal = ctk.CTkToplevel(self)

        self._cal_modal.title("Talon SRX Calibration")

        self._cal_modal.geometry("400x250")

        self._cal_modal.transient(root)

        self._cal_modal.grab_set()

        

        

        self._cal_modal.update_idletasks()

        width = self._cal_modal.winfo_width()

        height = self._cal_modal.winfo_height()

        x = root.winfo_x() + (root.winfo_width() // 2) - (width // 2)

        y = root.winfo_y() + (root.winfo_height() // 2) - (height // 2)

        self._cal_modal.geometry(f"+{x}+{y}")

        

        

        ctk.CTkLabel(self._cal_modal, text="Talon SRX Calibration Utility", font=get_font(13, "bold"), text_color=ACCENT_YELLOW).pack(pady=(12, 6))

        

        

        instruction_text = (

            "1. Hold down the physical CAL button on your Talon SRX controllers.\n"

            "2. While holding the CAL buttons, click 'Start' below.\n"

            "3. The system will sweep through Forward, Reverse, and Neutral."

        )

        self._cal_info = ctk.CTkLabel(self._cal_modal, text=instruction_text, font=get_font(11), justify="left")

        self._cal_info.pack(padx=16, pady=8)

        

        

        self._cal_status = ctk.CTkLabel(self._cal_modal, text="Waiting to start...", font=get_font(12, "bold"), text_color=TEXT_SECONDARY)

        self._cal_status.pack(pady=8)

        

        

        btn_frame = ctk.CTkFrame(self._cal_modal, fg_color="transparent")

        btn_frame.pack(fill="x", padx=16, pady=8)

        

        self._cal_start_btn = ctk.CTkButton(

            btn_frame, text="Start Calibration", font=get_font(12, "bold"),

            fg_color=ACCENT_GREEN, hover_color="#16a34a", text_color="#ffffff",

            command=self._run_calibration_sequence

        )

        self._cal_start_btn.pack(side="left", fill="x", expand=True, padx=4)

        

        self._cal_close_btn = ctk.CTkButton(

            btn_frame, text="Cancel", font=get_font(12),

            fg_color="transparent", border_width=1, border_color=PANEL_BORDER,

            hover_color=PANEL_BG, text_color=TEXT_SECONDARY,

            command=self._close_calibration

        )

        self._cal_close_btn.pack(side="right", fill="x", expand=True, padx=4)



    def _run_calibration_sequence(self) -> None:

        self._cal_start_btn.configure(state="disabled")

        self._cal_close_btn.configure(state="disabled")

        self._calibration_active = True

        

        def step1_forward():

            self._calibration_value = 1.0

            self._cal_status.configure(text="STEP 1/3: Sending FULL FORWARD (1.0)...", text_color=ACCENT_GREEN)

            self.log("Calibration: Sending FULL FORWARD (1.0)")

            self.after(2000, step2_reverse)

            

        def step2_reverse():

            self._calibration_value = -1.0

            self._cal_status.configure(text="STEP 2/3: Sending FULL REVERSE (-1.0)...", text_color=ACCENT_RED)

            self.log("Calibration: Sending FULL REVERSE (-1.0)")

            self.after(2000, step3_neutral)

            

        def step3_neutral():

            self._calibration_value = 0.0

            self._cal_status.configure(text="STEP 3/3: Sending NEUTRAL (0.0)...", text_color=ACCENT_BLUE)

            self.log("Calibration: Sending NEUTRAL (0.0)")

            self.after(2000, step4_done)

            

        def step4_done():

            self._calibration_active = False

            self._calibration_value = 0.0

            self._cal_status.configure(text="Calibration Complete! Release CAL buttons.", text_color=ACCENT_GREEN)

            self.log("Calibration: Sequence complete")

            self._cal_close_btn.configure(state="normal", text="Close")

            

        step1_forward()



    def _close_calibration(self) -> None:

        self._calibration_active = False

        if self._cal_modal:

            self._cal_modal.destroy()

            self._cal_modal = None






import math

import time

import tkinter as tk

import customtkinter as ctk

from .constants import (

    BG_DARK, PANEL_BG, PANEL_BORDER, TEXT_PRIMARY, TEXT_SECONDARY, TEXT_DIM,

    ACCENT_GREEN, ACCENT_RED, ACCENT_BLUE, ACCENT_YELLOW, BAR_TRACK, get_font

)



class DrivetrainPanel(ctk.CTkFrame):

    



    def __init__(self, parent, **kwargs):

        super().__init__(parent, fg_color="transparent", **kwargs)



        container = ctk.CTkFrame(self, fg_color="transparent")

        container.pack(fill="both", expand=True, padx=2, pady=2)



        

        col1 = ctk.CTkFrame(container, fg_color="transparent", width=250)

        col1.pack(side="left", fill="y", padx=2)

        col1.pack_propagate(False)

        ctk.CTkLabel(col1, text="Drivetrain Output", font=get_font(11, "bold"), text_color=TEXT_PRIMARY).pack(anchor="w")



        self._drive_canvas = tk.Canvas(col1, width=240, height=80, bg=PANEL_BG, highlightthickness=0)

        self._drive_canvas.pack(pady=(4, 2))



        

        self._wheel_angles = [0.0, 0.0, 0.0, 0.0]

        self._last_time = time.time()



        

        col2 = ctk.CTkFrame(container, fg_color="transparent", width=110)

        col2.pack(side="left", fill="y", padx=4)

        col2.pack_propagate(False)



        self._compass = tk.Canvas(col2, width=44, height=44, bg=PANEL_BG, highlightthickness=0)

        self._compass.pack(pady=(4, 2))

        self._draw_compass(0)



        self._heading_label = ctk.CTkLabel(col2, text="Yaw: 0.0°", font=get_font(11), text_color=TEXT_PRIMARY)

        self._heading_label.pack()

        self._loop_label = ctk.CTkLabel(col2, text="Loop: 0.0 ms", font=get_font(9), text_color=TEXT_DIM)

        self._loop_label.pack()



        

        col3 = ctk.CTkFrame(container, fg_color="transparent", width=120)

        col3.pack(side="left", fill="y", padx=4)

        col3.pack_propagate(False)



        self._arm_canvas = tk.Canvas(col3, width=110, height=70, bg=PANEL_BG, highlightthickness=0)

        self._arm_canvas.pack(pady=4)

        self._draw_arm(0, 0)



        self._pivot_label = ctk.CTkLabel(col3, text="Arm: 0.0° / 0.0°", font=get_font(10), text_color=TEXT_PRIMARY)

        self._pivot_label.pack()



        

        col4 = ctk.CTkFrame(container, fg_color="transparent")

        col4.pack(side="left", fill="both", expand=True, padx=2)

        ctk.CTkLabel(col4, text="Aux Mechanism", font=get_font(11, "bold"), text_color=TEXT_PRIMARY).pack(anchor="w")



        

        p_row = ctk.CTkFrame(col4, fg_color="transparent")

        p_row.pack(fill="x", pady=1)

        ctk.CTkLabel(p_row, text="Pivot", width=34, font=get_font(10), text_color=TEXT_SECONDARY).pack(side="left")

        self._pivot_bar = ctk.CTkProgressBar(p_row, height=10, fg_color=BAR_TRACK, progress_color=ACCENT_GREEN)

        self._pivot_bar.pack(side="left", fill="x", expand=True, padx=4)

        self._pivot_bar.set(0.5)

        self._pivot_val = ctk.CTkLabel(p_row, text="0.00", width=36, font=ctk.CTkFont(family="Consolas", size=10), text_color=TEXT_SECONDARY)

        self._pivot_val.pack(side="right")



        

        i_row = ctk.CTkFrame(col4, fg_color="transparent")

        i_row.pack(fill="x", pady=1)

        ctk.CTkLabel(i_row, text="Intake", width=34, font=get_font(10), text_color=TEXT_SECONDARY).pack(side="left")

        self._intake_bar = ctk.CTkProgressBar(i_row, height=10, fg_color=BAR_TRACK, progress_color=ACCENT_BLUE)

        self._intake_bar.pack(side="left", fill="x", expand=True, padx=4)

        self._intake_bar.set(0.5)

        self._intake_val = ctk.CTkLabel(i_row, text="0.00", width=36, font=ctk.CTkFont(family="Consolas", size=10), text_color=TEXT_SECONDARY)

        self._intake_val.pack(side="right")



        self._intake_dir_label = ctk.CTkLabel(col4, text="STOPPED", font=get_font(10, "bold"), text_color=TEXT_DIM)

        self._intake_dir_label.pack(anchor="w", padx=38, pady=2)



    def _draw_drivetrain(self, desired_speeds: list[float], real_speeds: list[float]) -> None:

        c = self._drive_canvas

        c.delete("all")



        cx, cy = 120, 40



        

        c.create_rectangle(cx - 24, cy - 18, cx + 24, cy + 18, fill="#2c2c2e", outline=PANEL_BORDER, width=2)

        

        c.create_line(cx - 20, cy - 18, cx + 20, cy - 18, fill=TEXT_PRIMARY, width=3)

        

        c.create_polygon(cx - 6, cy - 4, cx + 6, cy - 4, cx, cy - 11, fill="#3e3e42", outline=PANEL_BORDER, width=1)



        

        wheel_centers = [(cx - 36, cy - 20), (cx + 36, cy - 20), (cx - 36, cy + 20), (cx + 36, cy + 20)]



        

        now = time.time()

        dt = now - self._last_time

        self._last_time = now

        if dt > 0.5:

            dt = 0.02



        for i, (wx, wy) in enumerate(wheel_centers):

            

            speed = real_speeds[i]

            self._wheel_angles[i] += speed * 360.0 * dt



            

            c.create_rectangle(wx - 7, wy - 11, wx + 7, wy + 11, fill=BAR_TRACK, outline="")



            

            offset = (self._wheel_angles[i] % 360) / 360.0 * 22

            for k in range(-2, 3):

                y = wy + k * 7 - (offset % 7) + 3.5

                if wy - 11 <= y <= wy + 11:

                    if i in (0, 3):  

                        c.create_line(wx - 7, y - 4, wx + 7, y + 4, fill="#4a4a4c", width=1.5)

                    else:  

                        c.create_line(wx + 7, y - 4, wx - 7, y + 4, fill="#4a4a4c", width=1.5)



            

            c.create_rectangle(wx - 7, wy - 11, wx + 7, wy + 11, fill="", outline=PANEL_BORDER, width=1.5)



        

        c.create_text(35, 20, text=f"FL: {real_speeds[0]:+.2f}", fill=TEXT_SECONDARY, font=("Consolas", 8))

        c.create_text(205, 20, text=f"FR: {real_speeds[1]:+.2f}", fill=TEXT_SECONDARY, font=("Consolas", 8))

        c.create_text(35, 60, text=f"RL: {real_speeds[2]:+.2f}", fill=TEXT_SECONDARY, font=("Consolas", 8))

        c.create_text(205, 60, text=f"RR: {real_speeds[3]:+.2f}", fill=TEXT_SECONDARY, font=("Consolas", 8))



        

        

        fl_d, fr_d, rl_d, rr_d = desired_speeds[0], desired_speeds[1], desired_speeds[2], desired_speeds[3]

        vx_des = (fl_d + rr_d - fr_d - rl_d) / 4.0

        vy_des = (fl_d + rr_d + fr_d + rl_d) / 4.0

        omega_des = (fl_d - fr_d + rl_d - rr_d) / 4.0



        

        fl_r, fr_r, rl_r, rr_r = real_speeds[0], real_speeds[1], real_speeds[2], real_speeds[3]

        vx_real = (fl_r + rr_r - fr_r - rl_r) / 4.0

        vy_real = (fl_r + rr_r + fr_r + rl_r) / 4.0

        omega_real = (fl_r - fr_r + rl_r - rr_r) / 4.0



        

        

        

        v_des_mag = math.sqrt(vx_des**2 + vy_des**2)

        if v_des_mag > 0.05:

            dx_d = vx_des * 30

            dy_d = -vy_des * 30

            c.create_line(cx, cy, cx + dx_d, cy + dy_d, fill=ACCENT_BLUE, width=3,

                          arrow="last", arrowshape=(6, 7, 3), dash=(3, 2))



        

        v_real_mag = math.sqrt(vx_real**2 + vy_real**2)

        if v_real_mag > 0.05:

            dx_r = vx_real * 30

            dy_r = -vy_real * 30

            c.create_line(cx, cy, cx + dx_r, cy + dy_r, fill=ACCENT_GREEN, width=3,

                          arrow="last", arrowshape=(6, 7, 3))



        

        

        if abs(omega_des) > 0.05:

            len_d = max(5.0, min(25.0, abs(omega_des) * 25))

            if omega_des > 0:  

                

                c.create_line(cx - len_d, cy - 25, cx + len_d, cy - 25, fill=ACCENT_BLUE, width=2,

                              arrow="last", arrowshape=(4, 5, 2), dash=(3, 2))

                c.create_line(cx + len_d, cy + 25, cx - len_d, cy + 25, fill=ACCENT_BLUE, width=2,

                              arrow="last", arrowshape=(4, 5, 2), dash=(3, 2))

            else:  

                

                c.create_line(cx + len_d, cy - 25, cx - len_d, cy - 25, fill=ACCENT_BLUE, width=2,

                              arrow="last", arrowshape=(4, 5, 2), dash=(3, 2))

                c.create_line(cx - len_d, cy + 25, cx + len_d, cy + 25, fill=ACCENT_BLUE, width=2,

                              arrow="last", arrowshape=(4, 5, 2), dash=(3, 2))



        

        if abs(omega_real) > 0.05:

            len_r = max(5.0, min(25.0, abs(omega_real) * 25))

            if omega_real > 0:  

                c.create_line(cx - len_r, cy - 21, cx + len_r, cy - 21, fill=ACCENT_GREEN, width=2,

                              arrow="last", arrowshape=(4, 5, 2))

                c.create_line(cx + len_r, cy + 21, cx - len_r, cy + 21, fill=ACCENT_GREEN, width=2,

                              arrow="last", arrowshape=(4, 5, 2))

            else:  

                c.create_line(cx + len_r, cy - 21, cx - len_r, cy - 21, fill=ACCENT_GREEN, width=2,

                              arrow="last", arrowshape=(4, 5, 2))

                c.create_line(cx - len_r, cy + 21, cx + len_r, cy + 21, fill=ACCENT_GREEN, width=2,

                              arrow="last", arrowshape=(4, 5, 2))



    def update_telemetry(self, state: dict) -> None:

        

        

        real_speeds = state.get("motor_outputs", [0.0] * 6)

        

        

        desired_speeds = state.get("desired_speeds", [0.0] * 4)



        

        self._draw_drivetrain(desired_speeds, real_speeds)



        

        if len(real_speeds) > 4:

            self._pivot_bar.set((real_speeds[4] + 1.0) / 2.0)

            self._pivot_val.configure(text=f"{real_speeds[4]:+.2f}")

        

        

        if len(real_speeds) > 5:

            speed = real_speeds[5]

            self._intake_bar.set((speed + 1.0) / 2.0)

            self._intake_val.configure(text=f"{speed:+.2f}")

            

            

            if speed > 0.02:

                self._intake_dir_label.configure(text="INTAKE ▶", text_color=ACCENT_BLUE)

            elif speed < -0.02:

                self._intake_dir_label.configure(text="◀ OUTTAKE", text_color=ACCENT_RED)

            else:

                self._intake_dir_label.configure(text="STOPPED", text_color=TEXT_DIM)



        

        heading = state.get("heading", 0.0)

        self._heading_label.configure(text=f"Yaw: {heading:.1f}°")

        self._draw_compass(heading)



        

        loop_ms = state.get("loop_ms", 0.0)

        self._loop_label.configure(text=f"Loop: {loop_ms:.1f} ms")



        

        angle = state.get("pivot_angle", 0.0)

        setpoint = state.get("pivot_setpoint", 0.0)

        self._pivot_label.configure(text=f"Arm: {angle:.1f}° / {setpoint:.1f}°")

        self._draw_arm(angle, setpoint)



    def _draw_compass(self, heading_deg: float) -> None:

        c = self._compass

        c.delete("all")

        cx, cy, r = 22, 22, 18



        

        c.create_oval(cx - r, cy - r, cx + r, cy + r, outline=PANEL_BORDER, width=2)

        c.create_text(cx, cy - r + 5, text="N", fill=TEXT_DIM, font=("Segoe UI", 6, "bold"))



        

        rad = math.radians(heading_deg - 90)

        nx = cx + (r - 4) * math.cos(rad)

        ny = cy + (r - 4) * math.sin(rad)

        c.create_line(cx, cy, nx, ny, fill=ACCENT_GREEN, width=2, arrow="last", arrowshape=(4, 5, 2))



    def _draw_arm(self, angle_deg: float, setpoint_deg: float) -> None:

        c = self._arm_canvas

        c.delete("all")



        

        c.create_rectangle(15, 55, 95, 65, fill=BAR_TRACK, outline=PANEL_BORDER, width=1)

        c.create_oval(25, 60, 37, 72, fill=BG_DARK, outline=PANEL_BORDER)

        c.create_oval(73, 60, 85, 72, fill=BG_DARK, outline=PANEL_BORDER)



        

        px, py = 70, 55



        

        

        

        def deg_to_point(deg: float, length: float):

            rad = math.radians(180.0 - deg)

            x = px + length * math.cos(rad)

            y = py - length * math.sin(rad)

            return x, y



        

        sp_x, sp_y = deg_to_point(setpoint_deg, 38)

        c.create_line(px, py, sp_x, sp_y, fill=ACCENT_BLUE, width=1, dash=(3, 3))



        

        arm_x, arm_y = deg_to_point(angle_deg, 36)



        

        if angle_deg < 15.0:

            arm_color = ACCENT_BLUE

        elif angle_deg > 185.0:

            arm_color = ACCENT_RED

        else:

            arm_color = ACCENT_GREEN



        

        c.create_line(px, py, arm_x, arm_y, fill=arm_color, width=4, capstyle="round")

        c.create_oval(px - 4, py - 4, px + 4, py + 4, fill=ACCENT_YELLOW, outline=PANEL_BORDER)


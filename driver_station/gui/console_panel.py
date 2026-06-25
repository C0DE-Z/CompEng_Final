



import datetime

import customtkinter as ctk

from .constants import CONSOLE_BG, TEXT_SECONDARY, get_font



class ConsolePanel(ctk.CTkFrame):

    



    def __init__(self, parent, max_lines: int = 100, **kwargs):

        super().__init__(parent, fg_color="transparent", **kwargs)

        self._max_lines = max_lines

        self._lines = []



        self._console = ctk.CTkTextbox(

            self, font=ctk.CTkFont(family="Consolas", size=11),

            fg_color=CONSOLE_BG, text_color=TEXT_SECONDARY,

            corner_radius=4, state="disabled", wrap="word"

        )

        self._console.pack(fill="both", expand=True, padx=2, pady=2)



    def log(self, message: str) -> None:

        

        timestamp = datetime.datetime.now().strftime("%H:%M:%S")

        line = f"[{timestamp}]  {message}"

        self._lines.append(line)



        if len(self._lines) > self._max_lines:

            self._lines = self._lines[-self._max_lines:]



        self._console.configure(state="normal")

        self._console.delete("0.0", "end")

        self._console.insert("0.0", "\n".join(self._lines))

        self._console.configure(state="disabled")

        self._console.see("end")



    def clear(self) -> None:

        

        self._lines.clear()

        self._console.configure(state="normal")

        self._console.delete("0.0", "end")

        self._console.configure(state="disabled")






import customtkinter as ctk





BG_DARK        = "#1e1e1e"       

PANEL_BG       = "#2d2d2d"       

PANEL_BORDER   = "#3f3f3f"       

TEXT_PRIMARY   = "#dfdfdf"       

TEXT_SECONDARY = "#aaaaaa"      

TEXT_DIM       = "#666666"       

ACCENT_GREEN   = "#22c55e"       

ACCENT_RED     = "#ef4444"       

ACCENT_YELLOW  = "#eab308"       

ACCENT_BLUE    = "#3b82f6"       

BAR_TRACK      = "#18181b"       

CONSOLE_BG     = "#18181b"       



def get_font(size: int = 12, weight: str = "normal") -> ctk.CTkFont:

    

    return ctk.CTkFont(family="Segoe UI", size=size, weight=weight)


import customtkinter as ctk
from config import COLORS

# Cấu hình theme mặc định
ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")


class StyledButton(ctk.CTkButton):
    """Button hiện đại với rounded corners và hover effect"""
    def __init__(self, master, text, color=COLORS["primary"], hover_color=None,
                 command=None, width=120, height=32, **kwargs):
        if hover_color is None:
            hover_color = COLORS["secondary"]

        super().__init__(
            master,
            text=text,
            command=command,
            fg_color=color,
            hover_color=hover_color,
            text_color="white",
            font=("Segoe UI", 12, "bold"),
            corner_radius=8,
            width=width,
            height=height,
            **kwargs
        )


class SidebarItem(ctk.CTkButton):
    """Sidebar item với style hiện đại"""
    def __init__(self, master, text, command=None, icon=None, **kwargs):
        self.icon = icon
        display_text = f"{icon}  {text}" if icon else text

        super().__init__(
            master,
            text=display_text,
            command=command,
            fg_color="transparent",
            hover_color=COLORS["secondary"],
            text_color="white",
            font=("Segoe UI", 13),
            anchor="w",
            corner_radius=8,
            height=45,
            **kwargs
        )


class CardFrame(ctk.CTkFrame):
    """Frame dạng card với shadow effect"""
    def __init__(self, master, **kwargs):
        super().__init__(
            master,
            fg_color="white",
            corner_radius=12,
            border_width=0,
            **kwargs
        )


class IconButton(ctk.CTkButton):
    """Button dạng icon tròn"""
    def __init__(self, master, text, color, command=None, size=35, **kwargs):
        super().__init__(
            master,
            text=text,
            command=command,
            fg_color=color,
            hover_color=COLORS["secondary"],
            text_color="white",
            font=("Segoe UI", 14, "bold"),
            corner_radius=8,
            width=size,
            height=32,
            **kwargs
        )
import flet as ft
from ui.theme import (
    COLOR_TEXT_PRIMARY, COLOR_TEXT_SECONDARY, COLOR_ACCENT_INDIGO, safe_update
)

class AppHeader(ft.Container):
    """Premium branding header resembling Linear / Raycast interface.
    """

    def __init__(self, on_settings_click=None):
        super().__init__()
        self.on_settings_click = on_settings_click
        self.padding = ft.Padding(24, 16, 24, 16)
        self.height = 90
        
        # Build contents
        self._assemble_header()

    def _assemble_header(self):
        # Logo + Title Row
        logo_title_row = ft.Row(
            spacing=8,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                ft.Icon(name=ft.icons.AUTO_AWESOME_OUTLINED, color=COLOR_ACCENT_INDIGO, size=20),
                ft.Text(
                    value="AI Document Preprocessor",
                    size=16,
                    weight=ft.FontWeight.W_700,
                    color=COLOR_TEXT_PRIMARY,
                )
            ]
        )
        
        # Settings Icon Button (toggles diagnostics panel)
        btn_settings = ft.IconButton(
            icon=ft.icons.SETTINGS_OUTLINED,
            icon_color=COLOR_TEXT_SECONDARY,
            icon_size=16,
            on_click=self.on_settings_click,
            tooltip="System Diagnostics"
        )
        
        # Top Row
        top_row = ft.Row(
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                logo_title_row,
                btn_settings
            ]
        )
        
        # Description
        subtitle = ft.Text(
            value="Convert documents into clean, LLM-ready markdown",
            size=11,
            color=COLOR_TEXT_SECONDARY,
            weight=ft.FontWeight.W_400,
        )
        
        self.content = ft.Column(
            spacing=4,
            controls=[
                top_row,
                subtitle
            ]
        )

    def update(self):
        safe_update(self)

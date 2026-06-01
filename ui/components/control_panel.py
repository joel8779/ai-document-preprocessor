import flet as ft
from ui.theme import (
    COLOR_TEXT_PRIMARY, COLOR_TEXT_SECONDARY, COLOR_TEXT_MUTED, COLOR_ACCENT_INDIGO,
    COLOR_ACCENT_CYAN, COLOR_ACCENT_VIOLET, COLOR_ACCENT_GREEN,
    COLOR_ACCENT_RED, COLOR_SURFACE, COLOR_BORDER_MUTED,
    GRADIENT_BTN_PRIMARY, glass_container_style, ANIM_SMOOTH, ALIGN_CENTER, SHADOW_GLASS, safe_update
)

class ControlPanel(ft.Container):
    """World-class control card containing Convert, Save, and Export Mode dropdowns,
    a unified Status Callout, and cache management controls.
    """

    def __init__(self, on_convert_click, on_save_click, on_clear_cache_click):
        super().__init__()
        self.on_convert_click = on_convert_click
        self.on_save_click = on_save_click
        self.on_clear_cache_click = on_clear_cache_click
        
        self.is_convert_enabled = False
        self.is_save_enabled = False
        self.is_converting = False

        # Status text and style state
        self.status_text = "System Ready. Select a document above to begin."
        self.status_icon = ft.icons.INFO_OUTLINED
        self.status_color = COLOR_ACCENT_INDIGO
        self.status_bg = ft.colors.with_opacity(0.04, COLOR_ACCENT_INDIGO)

        # UI Control References
        self.btn_convert = ft.Container()
        self.btn_save = ft.Container()
        self.status_card = ft.Container()
        
        # Export Mode dropdown
        self.drp_export_mode = ft.Dropdown(
            value="ai_optimized",
            label="Optimized Layout Mode",
            label_style=ft.TextStyle(size=10, color=COLOR_TEXT_SECONDARY, weight=ft.FontWeight.W_600),
            text_style=ft.TextStyle(size=12, color=COLOR_TEXT_PRIMARY, weight=ft.FontWeight.W_700),
            bgcolor="#090E17",
            border_color=ft.colors.with_opacity(0.12, COLOR_TEXT_PRIMARY),
            border_radius=8,
            height=44,
            options=[
                ft.dropdown.Option("raw", "Raw Markdown"),
                ft.dropdown.Option("enhanced", "Clean Markdown"),
                ft.dropdown.Option("ai_optimized", "Optimized Markdown"),
            ],
            expand=True,
            on_select=lambda _: self.update()
        )

        # Cache metrics
        self.lbl_cache_stats = ft.Text("Cache: 0 Files (0.0 KB)", size=11, color=COLOR_TEXT_MUTED, weight=ft.FontWeight.W_600)
        self.btn_clear_cache = ft.IconButton(
            icon=ft.icons.DELETE_SWEEP_ROUNDED,
            icon_color=COLOR_TEXT_MUTED,
            icon_size=18,
            tooltip="Clear document cache",
            on_click=lambda _: self.on_clear_cache_click(),
            style=ft.ButtonStyle(
                overlay_color=ft.colors.with_opacity(0.1, COLOR_ACCENT_RED),
                shape=ft.CircleBorder(),
            )
        )

        # Apply glassmorphic container styles
        self.padding = 12
        self.animate = ANIM_SMOOTH
        self.bgcolor = ft.colors.with_opacity(0.7, COLOR_SURFACE)
        self.border = ft.border.all(1, ft.colors.with_opacity(0.12, COLOR_TEXT_PRIMARY))
        self.border_radius = 16
        self.shadow = [SHADOW_GLASS]

        # Assemble layout
        self._assemble_panel()

    def set_states(self, can_convert: bool, can_save: bool, is_converting: bool = False):
        """Updates button interactive states, active indicators, and conversion states."""
        self.is_convert_enabled = can_convert and not is_converting
        self.is_save_enabled = can_save and not is_converting
        self.is_converting = is_converting
        
        # Redraw button states
        self.btn_convert.content = self._build_convert_btn_content()
        self.btn_convert.clickable = self.is_convert_enabled
        self.btn_convert.gradient = GRADIENT_BTN_PRIMARY if self.is_convert_enabled else None
        self.btn_convert.bgcolor = ft.colors.with_opacity(0.05, COLOR_TEXT_MUTED) if not self.is_convert_enabled else None
        
        self.btn_save.content = self._build_save_btn_content()
        self.btn_save.clickable = self.is_save_enabled
        self.btn_save.border = ft.border.all(1, ft.colors.with_opacity(0.18, COLOR_ACCENT_CYAN)) if self.is_save_enabled else ft.border.all(1, ft.colors.with_opacity(0.04, COLOR_TEXT_PRIMARY))
        self.btn_save.bgcolor = ft.colors.with_opacity(0.08, COLOR_ACCENT_CYAN) if self.is_save_enabled else ft.colors.with_opacity(0.02, COLOR_TEXT_PRIMARY)
        
        # Disable export dropdown during conversion
        self.drp_export_mode.disabled = is_converting
        
        self.update()

    def update_cache_stats(self, count: int, size_str: str):
        """Updates the text representation of cached document files."""
        self.lbl_cache_stats.value = f"Cache: {count} File(s) ({size_str})"
        safe_update(self.lbl_cache_stats)

    def update(self):
        """Safe update that catches and ignores errors when not yet attached to the page."""
        try:
            super().update()
        except (RuntimeError, AssertionError):
            pass

    def get_export_mode(self) -> str:
        """Retrieves active dropdown layout mode."""
        return self.drp_export_mode.value

    def show_status(self, message: str, message_type: str = "info"):
        """Updates the status callout box with custom icons and borders."""
        if message_type == "success":
            self.status_icon = ft.icons.CHECK_CIRCLE_ROUNDED
            self.status_color = COLOR_ACCENT_GREEN
            self.status_bg = ft.colors.with_opacity(0.05, COLOR_ACCENT_GREEN)
        elif message_type == "error":
            self.status_icon = ft.icons.GPP_BAD_ROUNDED
            self.status_color = COLOR_ACCENT_RED
            self.status_bg = ft.colors.with_opacity(0.05, COLOR_ACCENT_RED)
        elif message_type == "running":
            self.status_icon = ft.icons.SYNC_ROUNDED
            self.status_color = COLOR_ACCENT_CYAN
            self.status_bg = ft.colors.with_opacity(0.05, COLOR_ACCENT_CYAN)
        else:
            self.status_icon = ft.icons.INFO_ROUNDED
            self.status_color = COLOR_ACCENT_INDIGO
            self.status_bg = ft.colors.with_opacity(0.04, COLOR_ACCENT_INDIGO)

        self.status_text = message
        self._update_status_card()

    def _update_status_card(self):
        """Updates the inner visual properties of the status card dynamically."""
        self.status_card.content = ft.Row(
            spacing=10,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                ft.Icon(name=self.status_icon, color=self.status_color, size=18),
                ft.Text(
                    value=self.status_text,
                    color=COLOR_TEXT_PRIMARY if self.status_color != COLOR_ACCENT_RED else self.status_color,
                    size=12,
                    weight=ft.FontWeight.W_600,
                    overflow=ft.TextOverflow.ELLIPSIS,
                    max_lines=2,
                    expand=True,
                )
            ]
        )
        self.status_card.border = ft.border.all(1, ft.colors.with_opacity(0.2, self.status_color))
        self.status_card.bgcolor = self.status_bg
        safe_update(self.status_card)

    def _build_convert_btn_content(self) -> ft.Row:
        if self.is_converting:
            return ft.Row(
                spacing=8,
                alignment=ft.MainAxisAlignment.CENTER,
                controls=[
                    ft.ProgressRing(width=14, height=14, stroke_width=2, color=COLOR_TEXT_PRIMARY),
                    ft.Text("Optimizing Context...", size=13, weight=ft.FontWeight.W_800, color=COLOR_TEXT_PRIMARY)
                ]
            )
        else:
            color = COLOR_TEXT_PRIMARY if self.is_convert_enabled else COLOR_TEXT_SECONDARY
            return ft.Row(
                spacing=8,
                alignment=ft.MainAxisAlignment.CENTER,
                controls=[
                    ft.Icon(name=ft.icons.AUTO_AWESOME_ROUNDED, size=16, color=color),
                    ft.Text("CONVERT", size=13, weight=ft.FontWeight.W_800, color=color)
                ]
            )

    def _build_save_btn_content(self) -> ft.Row:
        color = COLOR_ACCENT_CYAN if self.is_save_enabled else COLOR_TEXT_MUTED
        return ft.Row(
            spacing=8,
            alignment=ft.MainAxisAlignment.CENTER,
            controls=[
                ft.Icon(name=ft.icons.SAVE_ROUNDED, size=16, color=color),
                ft.Text("SAVE", size=13, weight=ft.FontWeight.W_800, color=COLOR_TEXT_PRIMARY if self.is_save_enabled else COLOR_TEXT_MUTED)
            ]
        )

    def _assemble_panel(self):
        # Hover effect for Convert button
        def on_convert_hover(e):
            if not self.is_convert_enabled:
                return
            if e.data == "true":
                e.control.scale = 1.02
                e.control.shadow = [ft.BoxShadow(spread_radius=1, blur_radius=20, color=ft.colors.with_opacity(0.35, COLOR_ACCENT_VIOLET))]
            else:
                e.control.scale = 1.0
                e.control.shadow = [ft.BoxShadow(spread_radius=1, blur_radius=15, color=ft.colors.with_opacity(0.4, "#000000"))]
            e.control.update()

        # Hover effect for Save button
        def on_save_hover(e):
            if not self.is_save_enabled:
                return
            if e.data == "true":
                e.control.scale = 1.02
                e.control.border = ft.border.all(1, COLOR_ACCENT_CYAN)
                e.control.shadow = [ft.BoxShadow(spread_radius=1, blur_radius=20, color=ft.colors.with_opacity(0.25, COLOR_ACCENT_CYAN))]
            else:
                e.control.scale = 1.0
                e.control.border = ft.border.all(1, ft.colors.with_opacity(0.18, COLOR_ACCENT_CYAN))
                e.control.shadow = []
            e.control.update()

        # Create Convert container
        self.btn_convert = ft.Container(
            content=self._build_convert_btn_content(),
            alignment=ALIGN_CENTER,
            bgcolor=ft.colors.with_opacity(0.05, COLOR_TEXT_MUTED),
            border_radius=10,
            padding=ft.Padding(0, 10, 0, 10),
            expand=True,
            clickable=False,
            animate=ANIM_SMOOTH,
            on_click=lambda _: self.on_convert_click(),
            on_hover=on_convert_hover,
        )

        # Create Save container
        self.btn_save = ft.Container(
            content=self._build_save_btn_content(),
            alignment=ALIGN_CENTER,
            bgcolor=ft.colors.with_opacity(0.02, COLOR_TEXT_PRIMARY),
            border=ft.border.all(1, ft.colors.with_opacity(0.04, COLOR_TEXT_PRIMARY)),
            border_radius=10,
            padding=ft.Padding(0, 10, 0, 10),
            expand=True,
            clickable=False,
            animate=ANIM_SMOOTH,
            on_click=lambda _: self.on_save_click(),
            on_hover=on_save_hover,
        )

        # Create Status Container
        self.status_card = ft.Container(
            content=ft.Row(
                spacing=10,
                controls=[
                    ft.Icon(name=self.status_icon, color=self.status_color, size=18),
                    ft.Text(value=self.status_text, color=COLOR_TEXT_PRIMARY, size=12, weight=ft.FontWeight.W_600, overflow=ft.TextOverflow.ELLIPSIS, max_lines=2, expand=True)
                ]
            ),
            bgcolor=self.status_bg,
            border=ft.border.all(1, ft.colors.with_opacity(0.2, self.status_color)),
            border_radius=10,
            padding=ft.Padding(14, 10, 14, 10),
            animate=ANIM_SMOOTH,
        )

        # Create Cache Management Control Row
        cache_row = ft.Container(
            content=ft.Row(
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[
                    self.lbl_cache_stats,
                    self.btn_clear_cache
                ]
            ),
            bgcolor=ft.colors.with_opacity(0.1, "#020617"),
            border=ft.border.all(1, ft.colors.with_opacity(0.05, COLOR_TEXT_PRIMARY)),
            border_radius=10,
            padding=ft.Padding(10, 4, 10, 4),
        )

        # Assemble layout
        self.content = ft.Column(
            spacing=12,
            controls=[
                ft.Row(
                    spacing=10,
                    controls=[self.drp_export_mode]
                ),
                ft.Row(
                    spacing=10,
                    controls=[self.btn_convert, self.btn_save]
                ),
                self.status_card,
                cache_row
            ]
        )

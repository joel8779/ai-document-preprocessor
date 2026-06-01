import flet as ft
from ui.theme import (
    COLOR_TEXT_PRIMARY, COLOR_TEXT_SECONDARY, COLOR_TEXT_MUTED,
    COLOR_ACCENT_INDIGO, COLOR_ACCENT_VIOLET, COLOR_ACCENT_GREEN,
    COLOR_SURFACE, COLOR_BORDER_MUTED, ANIM_SMOOTH, SHADOW_GLASS, safe_update
)

class AnalyticsPanel(ft.Container):
    """Premium bottom panel containing three floating, hover-animating metric cards
    representing Quality, Tokens Saved, and Convert Time.
    """

    def __init__(self):
        super().__init__()
        # Internal state metrics
        self.quality_val = "—"
        self.tokens_saved_val = "—"
        self.convert_time_val = "—"

        # Text controls for live metrics
        self.txt_quality = ft.Text(self.quality_val, size=28, weight=ft.FontWeight.W_800, color=COLOR_ACCENT_GREEN)
        self.txt_tokens_saved = ft.Text(self.tokens_saved_val, size=28, weight=ft.FontWeight.W_800, color=COLOR_ACCENT_INDIGO)
        self.txt_convert_time = ft.Text(self.convert_time_val, size=28, weight=ft.FontWeight.W_800, color=COLOR_TEXT_PRIMARY)

        # Base layout properties (no glassmorphism, transparent backing container, side-by-side layout)
        self.bgcolor = None
        self.padding = None
        self.border = None
        self.animate = ANIM_SMOOTH
        
        self._assemble_panel()

    def update_analytics(self, orig_chars: int, clean_chars: int, orig_tokens: int, clean_tokens: int, score: int, duration_ms: float = None):
        """Populates the floating metric cards with real-time conversion analysis."""
        self.quality_val = f"{score}%"
        
        if orig_tokens > 0:
            saved_pct = ((orig_tokens - clean_tokens) / orig_tokens) * 100
            self.tokens_saved_val = f"{saved_pct:.0f}%"
        else:
            self.tokens_saved_val = "0%"

        if duration_ms is not None:
            self.convert_time_val = f"{duration_ms / 1000:.1f} sec"
        else:
            self.convert_time_val = "—"

        # Update controls
        self.txt_quality.value = self.quality_val
        self.txt_tokens_saved.value = self.tokens_saved_val
        self.txt_convert_time.value = self.convert_time_val
        
        self.update()

    def reset_analytics(self):
        """Clears the metrics back to baseline states."""
        self.quality_val = "—"
        self.tokens_saved_val = "—"
        self.convert_time_val = "—"

        self.txt_quality.value = self.quality_val
        self.txt_tokens_saved.value = self.tokens_saved_val
        self.txt_convert_time.value = self.convert_time_val
        
        self.update()

    def _create_metric_card(self, title: str, subtitle: str, value_control: ft.Control, accent_color: str) -> ft.Container:
        """Constructs an individual hover-animating card with 18px corners."""
        
        def on_card_hover(e):
            if e.data == "true":
                e.control.scale = 1.02
                e.control.border = ft.border.all(1, ft.colors.with_opacity(0.15, accent_color))
                e.control.shadow = [ft.BoxShadow(spread_radius=0, blur_radius=12, color=ft.colors.with_opacity(0.08, accent_color))]
            else:
                e.control.scale = 1.0
                e.control.border = ft.border.all(1, COLOR_BORDER_MUTED)
                e.control.shadow = [SHADOW_GLASS]
            e.control.update()

        return ft.Container(
            content=ft.Column(
                spacing=4,
                alignment=ft.MainAxisAlignment.CENTER,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[
                    ft.Text(title, size=11, color=COLOR_TEXT_SECONDARY, weight=ft.FontWeight.W_600),
                    value_control,
                    ft.Text(subtitle, size=9, color=COLOR_TEXT_MUTED, weight=ft.FontWeight.W_500)
                ]
            ),
            bgcolor=COLOR_SURFACE,
            border=ft.border.all(1, COLOR_BORDER_MUTED),
            border_radius=18,
            padding=ft.Padding(24, 16, 24, 16),
            expand=True,
            animate=ANIM_SMOOTH,
            on_hover=on_card_hover,
            shadow=[SHADOW_GLASS]
        )

    def _assemble_panel(self):
        # Create three distinct card components
        card_quality = self._create_metric_card("Quality", "AI Readiness", self.txt_quality, COLOR_ACCENT_GREEN)
        card_tokens = self._create_metric_card("Tokens Saved", "Context Reduction", self.txt_tokens_saved, COLOR_ACCENT_INDIGO)
        card_convert = self._create_metric_card("Convert", "Processing Time", self.txt_convert_time, COLOR_TEXT_PRIMARY)

        # Lay them out side-by-side in a single row
        self.content = ft.Row(
            spacing=24,  # Standard premium spacing
            controls=[
                card_quality,
                card_tokens,
                card_convert
            ]
        )

    def update(self):
        safe_update(self)

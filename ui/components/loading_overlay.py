import flet as ft
from ui.theme import (
    COLOR_TEXT_PRIMARY, COLOR_TEXT_SECONDARY, COLOR_TEXT_MUTED,
    COLOR_ACCENT_CYAN, COLOR_ACCENT_INDIGO, COLOR_ACCENT_GREEN,
    COLOR_BORDER_MUTED, glass_container_style, ALIGN_CENTER, COLOR_SURFACE, SHADOW_GLASS, ANIM_SMOOTH, safe_update
)

class LoadingOverlay(ft.Container):
    """World-class loading workspace displaying a glowing cyan spinner
    and a sequential processing stage checklist.
    Inherits directly from ft.Container for compatibility with Flet 0.21.0+.
    """

    def __init__(self):
        super().__init__()
        # Internal state representing each stage
        # State: 0 = pending, 1 = running, 2 = success
        self.stage_states = [0, 0, 0, 0, 0]
        
        self.stage_names = [
            "Reading input document...",
            "Parsing with Microsoft MarkItDown...",
            "Stripping boilerplate & page noise...",
            "Calculating tiktoken counts & AI score...",
            "Assembling previews & workspace..."
        ]
        
        self.stages_list = ft.Column(spacing=15, alignment=ft.MainAxisAlignment.CENTER)
        self.progress_ring = ft.ProgressRing(
            width=54,
            height=54,
            stroke_width=4,
            color=COLOR_ACCENT_CYAN,
        )

        # Apply glassmorphic container styles
        self.alignment = ALIGN_CENTER
        self.expand = True
        self.padding = 20
        self.animate = ANIM_SMOOTH
        self.bgcolor = ft.colors.with_opacity(0.7, COLOR_SURFACE)
        self.border = ft.border.all(1, ft.colors.with_opacity(0.12, COLOR_TEXT_PRIMARY))
        self.border_radius = 16
        self.shadow = [SHADOW_GLASS]

        # Build contents
        self._assemble_overlay()

    def set_stage(self, index: int, state: int):
        """Sets the state of a specific processing step and refreshes the layout.
        
        Args:
            index: The index of the stage (0-4).
            state: State code: 0 = Pending, 1 = Running, 2 = Success.
        """
        if 0 <= index < len(self.stage_states):
            self.stage_states[index] = state
            self._update_stages_list()

    def reset_stages(self):
        """Resets all steps back to pending state."""
        self.stage_states = [0, 0, 0, 0, 0]
        self._update_stages_list()

    def _get_stage_controls(self, name: str, state: int) -> ft.Row:
        """Constructs an individual stage row with custom indicators based on state."""
        if state == 2:  # Success
            indicator = ft.Icon(
                name=ft.icons.CHECK_CIRCLE_ROUNDED,
                color=COLOR_ACCENT_GREEN,
                size=18,
            )
            text_style = ft.Text(
                value=name,
                color=COLOR_TEXT_SECONDARY,
                size=13,
                weight=ft.FontWeight.W_500,
            )
        elif state == 1:  # Running / Active
            indicator = ft.Container(
                content=ft.ProgressRing(width=12, height=12, stroke_width=2, color=COLOR_ACCENT_CYAN),
                padding=3,
            )
            text_style = ft.Text(
                value=name,
                color=COLOR_TEXT_PRIMARY,
                size=13,
                weight=ft.FontWeight.W_700,
            )
        else:  # Pending
            indicator = ft.Icon(
                name=ft.icons.RADIO_BUTTON_UNCHECKED_ROUNDED,
                color=COLOR_TEXT_MUTED,
                size=16,
            )
            text_style = ft.Text(
                value=name,
                color=COLOR_TEXT_MUTED,
                size=13,
                weight=ft.FontWeight.W_400,
            )

        return ft.Row(
            spacing=12,
            alignment=ft.MainAxisAlignment.START,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[indicator, text_style]
        )

    def _update_stages_list(self):
        """Re-renders the checklist UI items based on the state array."""
        self.stages_list.controls.clear()
        for i, name in enumerate(self.stage_names):
            self.stages_list.controls.append(
                self._get_stage_controls(name, self.stage_states[i])
            )
        try:
            if self.page:
                self.update()
        except Exception:
            pass

    def _assemble_overlay(self):
        self._update_stages_list()
        
        layout = ft.Column(
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            alignment=ft.MainAxisAlignment.CENTER,
            spacing=30,
            expand=True,
            controls=[
                # Glowing Central Spinner
                ft.Container(
                    content=self.progress_ring,
                    alignment=ALIGN_CENTER,
                    # Add a cyan radial backing glow
                    bgcolor=ft.colors.with_opacity(0.03, COLOR_ACCENT_CYAN),
                    border_radius=50,
                    padding=20,
                    shadow=[ft.BoxShadow(spread_radius=1, blur_radius=30, color=ft.colors.with_opacity(0.08, COLOR_ACCENT_CYAN))]
                ),
                # Status title block
                ft.Column(
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=5,
                    controls=[
                        ft.Text(
                            "Optimizing Context Ingestion",
                            size=18,
                            weight=ft.FontWeight.W_800,
                            color=COLOR_TEXT_PRIMARY,
                        ),
                        ft.Text(
                            "Parsing, cleaning and scoring your document",
                            size=12,
                            color=COLOR_TEXT_SECONDARY,
                        ),
                    ]
                ),
                # Sequential Checklist Block
                ft.Container(
                    content=self.stages_list,
                    bgcolor=ft.colors.with_opacity(0.2, "#0D1322"),
                    border=ft.border.all(1, ft.colors.with_opacity(0.06, COLOR_TEXT_PRIMARY)),
                    border_radius=12,
                    padding=25,
                    width=380,
                )
            ]
        )
        self.content = layout

    def update(self):
        """Safe update that catches and ignores errors when not yet attached to the page."""
        try:
            super().update()
        except (RuntimeError, AssertionError):
            pass

import os
import flet as ft
from ui.theme import (
    COLOR_TEXT_PRIMARY, COLOR_TEXT_SECONDARY, COLOR_TEXT_MUTED,
    COLOR_ACCENT_INDIGO, COLOR_ACCENT_VIOLET, COLOR_BORDER_MUTED,
    COLOR_SURFACE, COLOR_SURFACE_LIGHT, COLOR_ACCENT_GREEN,
    ANIM_SMOOTH, ALIGN_CENTER, COLOR_ACCENT_RED, SHADOW_GLASS, safe_update
)

class FileSelector(ft.Container):
    """Premium Single Upload Card with drag-and-drop aesthetics.
    
    Supports Default and Selected states, containing filename details,
    conversion time, detected type, and the Primary Neo Teal Convert button.
    """

    def __init__(self, on_browse_click, on_convert_click):
        super().__init__()
        self.on_browse_click = on_browse_click
        self.on_convert_click = on_convert_click
        
        self.selected_file_path = None
        self.selected_file_size = ""
        self.selected_file_name = ""
        
        self.is_convert_enabled = False
        self.is_converting = False
        self.conversion_time_str = "—"
        
        self.animate = ANIM_SMOOTH
        self.empty_state = self._build_empty_state()
        self.content = self.empty_state

    def set_file(self, file_path: str):
        """Sets the selected file path, calculates its size, and triggers a visual transition."""
        if file_path:
            self.selected_file_path = file_path
            self.selected_file_name = os.path.basename(file_path)
            self.conversion_time_str = "—"
            try:
                size_bytes = os.path.getsize(file_path)
                if size_bytes < 1024:
                    self.selected_file_size = f"{size_bytes} Bytes"
                elif size_bytes < 1024 * 1024:
                    self.selected_file_size = f"{size_bytes / 1024:.1f} KB"
                else:
                    self.selected_file_size = f"{size_bytes / (1024 * 1024):.1f} MB"
            except Exception:
                self.selected_file_size = "Unknown size"
                
            self.is_convert_enabled = True
            self.content = self._build_selected_state()
        else:
            self.clear_file()
        self.update()

    def clear_file(self):
        """Resets the component back to the blank landing upload card."""
        self.selected_file_path = None
        self.selected_file_name = ""
        self.selected_file_size = ""
        self.conversion_time_str = "—"
        self.is_convert_enabled = False
        self.is_converting = False
        self.content = self.empty_state
        self.update()

    def set_states(self, can_convert: bool, is_converting: bool, conversion_time: float = None):
        """Updates Convert button states and shows conversion time when complete."""
        self.is_convert_enabled = can_convert and not is_converting
        self.is_converting = is_converting
        if conversion_time is not None:
            self.conversion_time_str = f"{conversion_time:.2f} sec"
            
        if self.selected_file_path:
            self.content = self._build_selected_state()
        else:
            self.content = self.empty_state
        self.update()

    def _get_file_icon_and_color(self, ext: str) -> tuple[str, str]:
        """Maps file extensions to outline-style icons and brand accents."""
        ext = ext.lower()
        if ext == ".pdf":
            return ft.icons.PICTURE_AS_PDF_OUTLINED, "#EF4444"
        elif ext in (".docx", ".doc"):
            return ft.icons.ARTICLE_OUTLINED, "#00E5FF"
        elif ext in (".pptx", ".ppt"):
            return ft.icons.SLIDESHOW_OUTLINED, "#F59E0B"
        elif ext in (".xlsx", ".xls"):
            return ft.icons.TABLE_VIEW_OUTLINED, "#10B981"
        elif ext == ".html":
            return ft.icons.CODE_OUTLINED, "#4FF2FF"
        else:
            return ft.icons.INSERT_DRIVE_FILE_OUTLINED, "#8FA2B7"

    def _on_btn_hover(self, e):
        if e.data == "true":
            e.control.bgcolor = ft.colors.with_opacity(0.04, COLOR_ACCENT_INDIGO)
            e.control.border = ft.border.all(1.5, COLOR_ACCENT_VIOLET)
        else:
            e.control.bgcolor = None
            e.control.border = ft.border.all(1.5, COLOR_ACCENT_INDIGO)
        e.control.update()

    def _on_convert_hover(self, e):
        if not self.is_convert_enabled:
            return
        if e.data == "true":
            e.control.bgcolor = COLOR_ACCENT_VIOLET
            e.control.shadow = [ft.BoxShadow(spread_radius=0, blur_radius=8, color="rgba(0,229,255,0.15)")]
        else:
            e.control.bgcolor = COLOR_ACCENT_INDIGO
            e.control.shadow = None
        e.control.update()

    def _build_empty_state(self) -> ft.Container:
        """Constructs the premium centered upload area (default state)."""
        content_layout = ft.Column(
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            alignment=ft.MainAxisAlignment.CENTER,
            spacing=16,
            controls=[
                ft.Icon(
                    name=ft.icons.ARROW_UPWARD_ROUNDED,
                    size=36,
                    color=COLOR_ACCENT_INDIGO,
                ),
                ft.Column(
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=4,
                    controls=[
                        ft.Text(
                            value="Drop files here",
                            size=16,
                            weight=ft.FontWeight.W_600,
                            color=COLOR_TEXT_PRIMARY,
                        ),
                        ft.Text(
                            value="PDF · DOCX · PPTX · XLSX",
                            size=12,
                            color=COLOR_TEXT_SECONDARY,
                            weight=ft.FontWeight.W_500,
                        ),
                    ]
                ),
                ft.Container(height=8),
                # [ Select File ] Secondary button (transparent border)
                ft.Container(
                    content=ft.Text("Select File", size=13, weight=ft.FontWeight.W_700, color=COLOR_ACCENT_INDIGO),
                    border=ft.border.all(1.5, COLOR_ACCENT_INDIGO),
                    border_radius=10,
                    padding=ft.Padding(24, 10, 24, 10),
                    on_click=lambda _: self.on_browse_click(),
                    clickable=True,
                    animate=ANIM_SMOOTH,
                    on_hover=self._on_btn_hover,
                )
            ]
        )

        return ft.Container(
            content=content_layout,
            alignment=ALIGN_CENTER,
            bgcolor=COLOR_SURFACE,
            border=ft.border.all(1, COLOR_BORDER_MUTED),
            border_radius=18,
            padding=ft.Padding(24, 48, 24, 48),
            shadow=[SHADOW_GLASS]
        )

    def _create_info_row(self, label: str, value: str, value_color: str) -> ft.Row:
        return ft.Row(
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            controls=[
                ft.Text(label, size=12, color=COLOR_TEXT_SECONDARY, weight=ft.FontWeight.W_500),
                ft.Text(value, size=12, color=value_color, weight=ft.FontWeight.W_700),
            ]
        )

    def _build_convert_btn_content(self) -> ft.Row:
        if self.is_converting:
            return ft.Row(
                spacing=8,
                alignment=ft.MainAxisAlignment.CENTER,
                controls=[
                    ft.ProgressRing(width=14, height=14, stroke_width=2, color="#050A0E"),
                    ft.Text("CONVERTING...", size=13, weight=ft.FontWeight.W_800, color="#050A0E")
                ]
            )
        else:
            color = "#050A0E" if self.is_convert_enabled else COLOR_TEXT_SECONDARY
            return ft.Row(
                spacing=8,
                alignment=ft.MainAxisAlignment.CENTER,
                controls=[
                    ft.Icon(name=ft.icons.PLAY_ARROW_ROUNDED, size=16, color=color),
                    ft.Text("CONVERT", size=13, weight=ft.FontWeight.W_800, color=color)
                ]
            )

    def _build_selected_state(self) -> ft.Container:
        """Constructs the desktop-style uploaded file card and Convert button."""
        _, ext = os.path.splitext(self.selected_file_name)
        ext_clean = ext[1:].upper() if ext else "FILE"
        icon_name, accent_color = self._get_file_icon_and_color(ext)

        # File metadata row
        metadata_row = ft.Row(
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                ft.Row(
                    spacing=12,
                    controls=[
                        # File Icon with subtle colored outline
                        ft.Container(
                            content=ft.Icon(name=icon_name, size=24, color=accent_color),
                            bgcolor=ft.colors.with_opacity(0.04, accent_color),
                            border=ft.border.all(1, ft.colors.with_opacity(0.1, accent_color)),
                            border_radius=10,
                            padding=10,
                        ),
                        ft.Column(
                            spacing=3,
                            controls=[
                                ft.Text(
                                    value=self.selected_file_name,
                                    size=14,
                                    weight=ft.FontWeight.W_700,
                                    color=COLOR_TEXT_PRIMARY,
                                    width=180,
                                    overflow=ft.TextOverflow.ELLIPSIS,
                                    max_lines=1,
                                ),
                                ft.Text(
                                    value=self.selected_file_size,
                                    size=11,
                                    color=COLOR_TEXT_SECONDARY,
                                    weight=ft.FontWeight.W_500,
                                )
                            ]
                        )
                    ]
                ),
                # Close/Cancel button
                ft.IconButton(
                    icon=ft.icons.CLOSE_ROUNDED,
                    icon_color=COLOR_TEXT_SECONDARY,
                    icon_size=16,
                    on_click=lambda _: self.clear_file(),
                    tooltip="Remove file"
                )
            ]
        )

        # Info metrics rows
        info_rows = ft.Column(
            spacing=10,
            controls=[
                self._create_info_row("Detected Type", ext_clean, accent_color),
                self._create_info_row("Conversion Time", self.conversion_time_str, COLOR_ACCENT_INDIGO),
            ]
        )

        # Convert button
        # Primary style: Neo Teal filled
        self.btn_convert = ft.Container(
            content=self._build_convert_btn_content(),
            alignment=ALIGN_CENTER,
            bgcolor=COLOR_ACCENT_INDIGO if self.is_convert_enabled else ft.colors.with_opacity(0.05, COLOR_TEXT_MUTED),
            border_radius=10,
            padding=ft.Padding(0, 12, 0, 12),
            on_click=lambda _: self.on_convert_click() if self.is_convert_enabled else None,
            clickable=self.is_convert_enabled,
            animate=ANIM_SMOOTH,
            on_hover=self._on_convert_hover,
        )

        # Main Column
        content_layout = ft.Column(
            spacing=20,
            controls=[
                metadata_row,
                ft.Divider(height=1, color=COLOR_BORDER_MUTED),
                info_rows,
                ft.Divider(height=1, color=COLOR_BORDER_MUTED),
                self.btn_convert
            ]
        )

        return ft.Container(
            content=content_layout,
            bgcolor=COLOR_SURFACE,
            border=ft.border.all(1, COLOR_BORDER_MUTED),
            border_radius=18,
            padding=ft.Padding(20, 20, 20, 20),
            shadow=[SHADOW_GLASS]
        )

    def update(self):
        safe_update(self)

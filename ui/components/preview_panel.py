import os
import flet as ft
from ui.theme import (
    COLOR_TEXT_PRIMARY, COLOR_TEXT_SECONDARY, COLOR_TEXT_MUTED,
    COLOR_ACCENT_INDIGO, COLOR_ACCENT_VIOLET, COLOR_BORDER_MUTED,
    COLOR_SURFACE, COLOR_SURFACE_LIGHT, COLOR_ACCENT_GREEN,
    ANIM_SMOOTH, ALIGN_CENTER, COLOR_ACCENT_RED, SHADOW_GLASS, safe_update
)

class PreviewPanel(ft.Container):
    """Cursor-style document preview workspace displaying:
    - Raw: Monospace view of original raw document markdown
    - Clean: Monospace view of clean enhanced markdown
    - Rendered: Proper rich markdown rendering
    
    Includes Copy Markdown, Export, and Open Folder actions in the bottom footer.
    """

    def __init__(self, on_export, on_open_folder):
        super().__init__()
        self.on_export = on_export
        self.on_open_folder = on_open_folder
        
        self.cleaned_markdown = ""
        self.original_markdown = ""
        self.has_content = False
        self.file_loaded = False

        # Markdown rich renderer
        self.rendered_markdown_view = ft.Markdown(
            value="",
            selectable=True,
            extension_set=ft.MarkdownExtensionSet.GITHUB_WEB,
            code_theme="atom-one-dark",
            expand=True,
        )
        
        # Monospace TextFields for Raw (Original) and Clean (Preprocessed) resembling Cursor editor
        self.txt_cleaned_raw = ft.TextField(
            value="",
            multiline=True,
            read_only=True,
            text_style=ft.TextStyle(font_family="Consolas", size=13, color=COLOR_TEXT_PRIMARY),
            bgcolor=COLOR_SURFACE,
            border=ft.border.all(1, COLOR_BORDER_MUTED),
            border_radius=10,
            expand=True,
        )

        self.txt_original_raw = ft.TextField(
            value="",
            multiline=True,
            read_only=True,
            text_style=ft.TextStyle(font_family="Consolas", size=13, color=COLOR_TEXT_SECONDARY),
            bgcolor=COLOR_SURFACE,
            border=ft.border.all(1, COLOR_BORDER_MUTED),
            border_radius=10,
            expand=True,
        )

        # Container styling: Premium dark, 18px corners, no glassmorphism
        self.expand = True
        self.padding = 20
        self.animate = ANIM_SMOOTH
        self.bgcolor = COLOR_SURFACE
        self.border = ft.border.all(1, COLOR_BORDER_MUTED)
        self.border_radius = 18
        self.shadow = [SHADOW_GLASS]

        self.content = self._build_empty_state()

    def set_file_loaded(self, loaded: bool):
        """Sets whether a file is loaded but not yet converted."""
        self.file_loaded = loaded
        if not self.has_content:
            self.content = self._build_empty_state()
            self.update()

    def set_content(self, cleaned_md: str, original_md: str):
        """Sets preprocessed markdown contents, switches layout, and renders."""
        self.cleaned_markdown = cleaned_md
        self.original_markdown = original_md
        self.has_content = True
        self.file_loaded = True
        
        self.rendered_markdown_view.value = cleaned_md
        self.txt_cleaned_raw.value = cleaned_md
        self.txt_original_raw.value = original_md
        
        self.content = self._build_workspace()
        self.update()

    def clear_content(self):
        """Resets panel to default landing state."""
        self.cleaned_markdown = ""
        self.original_markdown = ""
        self.has_content = False
        self.file_loaded = False
        
        self.rendered_markdown_view.value = ""
        self.txt_cleaned_raw.value = ""
        self.txt_original_raw.value = ""
        
        self.content = self._build_empty_state()
        self.update()

    def _copy_active_tab_content(self):
        """Copies the markdown from the currently active tab."""
        if not self.has_content:
            return
            
        # Determine content to copy based on Flet Tabs index
        idx = self.tabs_control.selected_index
        if idx == 0:  # Raw (Original)
            text_to_copy = self.original_markdown
            label = "Original Raw"
        elif idx == 1:  # Clean
            text_to_copy = self.cleaned_markdown
            label = "Cleaned"
        else:  # Rendered
            text_to_copy = self.cleaned_markdown
            label = "Rendered"

        if text_to_copy:
            self.page.set_clipboard(text_to_copy)
            snack = ft.SnackBar(
                content=ft.Text(f"{label} markdown copied to clipboard!", color=COLOR_TEXT_PRIMARY),
                bgcolor=COLOR_ACCENT_INDIGO,
                duration=2000
            )
            self.page.overlay.append(snack)
            snack.open = True
            self.page.update()

    def _on_secondary_hover(self, e):
        if e.data == "true":
            e.control.bgcolor = ft.colors.with_opacity(0.04, COLOR_ACCENT_INDIGO)
            e.control.border = ft.border.all(1, COLOR_ACCENT_VIOLET)
        else:
            e.control.bgcolor = None
            e.control.border = ft.border.all(1, COLOR_BORDER_MUTED)
        e.control.update()

    def _on_primary_hover(self, e):
        if e.data == "true":
            e.control.bgcolor = COLOR_ACCENT_VIOLET
            e.control.shadow = [ft.BoxShadow(spread_radius=0, blur_radius=8, color="rgba(0,229,255,0.15)")]
        else:
            e.control.bgcolor = COLOR_ACCENT_INDIGO
            e.control.shadow = None
        e.control.update()

    def _build_empty_state(self) -> ft.Container:
        """Constructs premium centered empty landing views."""
        if self.file_loaded:
            # Uploaded but not preprocessed state
            illustration_icon = ft.Icon(
                name=ft.icons.AUTO_AWESOME_OUTLINED,
                size=48,
                color=COLOR_ACCENT_INDIGO,
            )
            title_text = "Upload a document to begin"
            subtitle_text = "Click Convert on the left to start clean markdown preprocessing"
        else:
            # Welcome landing state (no file uploaded)
            illustration_icon = ft.Icon(
                name=ft.icons.INSERT_DRIVE_FILE_OUTLINED,
                size=48,
                color=COLOR_TEXT_MUTED,
            )
            title_text = "No document loaded"
            subtitle_text = "Select a file on the left to unlock this workspace"

        features_list = ft.Column(
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=10,
            controls=[
                ft.Row(spacing=8, alignment=ft.MainAxisAlignment.CENTER, controls=[
                    ft.Icon(name=ft.icons.CHECK_CIRCLE_OUTLINED, size=14, color=COLOR_ACCENT_GREEN),
                    ft.Text("Converts PDF, DOCX, PPTX & XLSX to pristine Markdown", size=12, color=COLOR_TEXT_SECONDARY, weight=ft.FontWeight.W_500)
                ]),
                ft.Row(spacing=8, alignment=ft.MainAxisAlignment.CENTER, controls=[
                    ft.Icon(name=ft.icons.CHECK_CIRCLE_OUTLINED, size=14, color=COLOR_ACCENT_GREEN),
                    ft.Text("Smart layout reconstruction & noise filtering", size=12, color=COLOR_TEXT_SECONDARY, weight=ft.FontWeight.W_500)
                ]),
                ft.Row(spacing=8, alignment=ft.MainAxisAlignment.CENTER, controls=[
                    ft.Icon(name=ft.icons.CHECK_CIRCLE_OUTLINED, size=14, color=COLOR_ACCENT_GREEN),
                    ft.Text("Optimized output ready for token-efficient LLM ingestion", size=12, color=COLOR_TEXT_SECONDARY, weight=ft.FontWeight.W_500)
                ]),
            ]
        )

        return ft.Container(
            content=ft.Column(
                alignment=ft.MainAxisAlignment.CENTER,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=20,
                controls=[
                    ft.Container(
                        content=illustration_icon,
                        bgcolor=COLOR_SURFACE_LIGHT,
                        border_radius=50,
                        padding=20,
                    ),
                    ft.Column(
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=6,
                        controls=[
                            ft.Text(title_text, size=18, weight=ft.FontWeight.W_700, color=COLOR_TEXT_PRIMARY),
                            ft.Text(subtitle_text, size=13, color=COLOR_TEXT_SECONDARY, text_align=ft.TextAlign.CENTER),
                        ]
                    ),
                    ft.Container(height=10),
                    features_list
                ]
            ),
            alignment=ALIGN_CENTER,
            expand=True,
        )

    def _build_workspace(self) -> ft.Column:
        """Assembles Cursor-style dark tabbed editor layout with actions footer."""
        # Top segment Flet Tabs
        self.tabs_control = ft.Tabs(
            selected_index=1,  # Default to Clean Markdown tab
            length=3,
            animation_duration=180,
            content=ft.Column(
                spacing=0,
                expand=True,
                controls=[
                    # TabBar defines the headers
                    ft.TabBar(
                        indicator_color=COLOR_ACCENT_INDIGO,
                        label_color=COLOR_TEXT_PRIMARY,
                        unselected_label_color=COLOR_TEXT_SECONDARY,
                        divider_color=COLOR_BORDER_MUTED,
                        tabs=[
                            ft.Tab(label="Raw"),
                            ft.Tab(label="Clean"),
                            ft.Tab(label="Rendered"),
                        ]
                    ),
                    # TabBarView defines the tab bodies
                    ft.TabBarView(
                        expand=True,
                        controls=[
                            # Raw tab content
                            ft.Container(
                                content=self.txt_original_raw,
                                bgcolor=COLOR_SURFACE,
                                padding=ft.Padding(0, 14, 0, 0)
                            ),
                            # Clean tab content
                            ft.Container(
                                content=self.txt_cleaned_raw,
                                bgcolor=COLOR_SURFACE,
                                padding=ft.Padding(0, 14, 0, 0)
                            ),
                            # Rendered tab content
                            ft.Container(
                                content=ft.Column(
                                    scroll=ft.ScrollMode.ADAPTIVE,
                                    controls=[self.rendered_markdown_view],
                                    expand=True,
                                ),
                                bgcolor=COLOR_SURFACE,
                                border=ft.border.all(1, COLOR_BORDER_MUTED),
                                border_radius=10,
                                padding=16,
                                margin=ft.Margin(0, 14, 0, 0),
                                expand=True,
                            )
                        ]
                    )
                ]
            ),
            expand=True,
        )

        # Bottom Actions Panel row
        # Copy Markdown: Secondary outline
        btn_copy = ft.Container(
            content=ft.Row(
                spacing=6,
                alignment=ft.MainAxisAlignment.CENTER,
                controls=[
                    ft.Icon(name=ft.icons.CONTENT_COPY_ROUNDED, size=14, color=COLOR_ACCENT_INDIGO),
                    ft.Text("Copy Markdown", size=12, weight=ft.FontWeight.W_700, color=COLOR_ACCENT_INDIGO),
                ]
            ),
            border=ft.border.all(1, COLOR_BORDER_MUTED),
            border_radius=10,
            padding=ft.Padding(16, 10, 16, 10),
            on_click=lambda _: self._copy_active_tab_content(),
            clickable=True,
            animate=ANIM_SMOOTH,
            on_hover=self._on_secondary_hover,
        )

        # Open Folder: Tertiary flat style (borderless, slightly highlights on hover)
        def _on_tertiary_hover(e):
            if e.data == "true":
                e.control.bgcolor = ft.colors.with_opacity(0.04, COLOR_TEXT_SECONDARY)
            else:
                e.control.bgcolor = None
            e.control.update()

        btn_open = ft.Container(
            content=ft.Row(
                spacing=6,
                alignment=ft.MainAxisAlignment.CENTER,
                controls=[
                    ft.Icon(name=ft.icons.FOLDER_OPEN_OUTLINED, size=14, color=COLOR_TEXT_SECONDARY),
                    ft.Text("Open Folder", size=12, weight=ft.FontWeight.W_600, color=COLOR_TEXT_SECONDARY),
                ]
            ),
            border=None,
            border_radius=10,
            padding=ft.Padding(16, 10, 16, 10),
            on_click=lambda _: self.on_open_folder(),
            clickable=True,
            animate=ANIM_SMOOTH,
            on_hover=_on_tertiary_hover,
        )

        # Export: Primary Solid Neo Teal filled
        btn_export = ft.Container(
            content=ft.Row(
                spacing=6,
                alignment=ft.MainAxisAlignment.CENTER,
                controls=[
                    ft.Icon(name=ft.icons.IOS_SHARE_ROUNDED, size=14, color="#050A0E"),
                    ft.Text("Export", size=12, weight=ft.FontWeight.W_800, color="#050A0E"),
                ]
            ),
            bgcolor=COLOR_ACCENT_INDIGO,
            border_radius=10,
            padding=ft.Padding(20, 10, 20, 10),
            on_click=lambda _: self.on_export(),
            clickable=True,
            animate=ANIM_SMOOTH,
            on_hover=self._on_primary_hover,
        )

        footer = ft.Row(
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            controls=[
                btn_copy,
                ft.Row(spacing=10, controls=[btn_open, btn_export])
            ]
        )

        layout = ft.Column(
            spacing=16,
            expand=True,
            controls=[
                self.tabs_control,
                footer
            ]
        )
        return layout

    def update(self):
        safe_update(self)

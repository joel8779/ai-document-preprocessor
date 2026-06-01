import flet as ft
from ui.theme import (
    COLOR_TEXT_PRIMARY, COLOR_TEXT_SECONDARY, COLOR_TEXT_MUTED,
    COLOR_ACCENT_CYAN, COLOR_BORDER_MUTED, COLOR_SURFACE, COLOR_SURFACE_LIGHT,
    COLOR_ACCENT_GREEN, COLOR_ACCENT_INDIGO, COLOR_ACCENT_RED, COLOR_ACCENT_WARNING,
    ANIM_SMOOTH, SHADOW_GLASS, safe_update
)

class DiagnosticsPanel(ft.Container):
    """Simplified high-fidelity settings and diagnostics panel.
    
    Divided into three clean scrollable sections:
    1. Quality (AI Readiness & structural analysis)
    2. Formats (Checks formats & dependencies install commands)
    3. Conversion (Timing breakdown stages & stats)
    """

    def __init__(self, on_clear_cache=None):
        super().__init__()
        self.on_clear_cache = on_clear_cache
        
        # State variables
        self.conv_method = "—"
        self.page_count = "—"
        self.proc_time = "—"
        self.file_size = "—"
        self.token_count = "—"
        self.readiness_score = "—"
        self.recon_score = "—"

        # Benchmarks
        self.benchmarks = {}
        self.stats = {}

        # -------------------------------------------------------------
        # UI controls - Quality
        # -------------------------------------------------------------
        self.lbl_score = ft.Text("—", size=13, weight=ft.FontWeight.W_700, color=COLOR_ACCENT_GREEN)
        self.lbl_recon_score = ft.Text("—", size=13, weight=ft.FontWeight.W_700, color=COLOR_ACCENT_CYAN)
        
        self.lbl_headings = ft.Text("0", size=12, color=COLOR_TEXT_PRIMARY, weight=ft.FontWeight.W_600)
        self.lbl_tables = ft.Text("0", size=12, color=COLOR_TEXT_PRIMARY, weight=ft.FontWeight.W_600)
        self.lbl_lists = ft.Text("0", size=12, color=COLOR_TEXT_PRIMARY, weight=ft.FontWeight.W_600)
        self.lbl_paragraphs = ft.Text("0", size=12, color=COLOR_TEXT_PRIMARY, weight=ft.FontWeight.W_600)

        # -------------------------------------------------------------
        # UI controls - Formats & Dependencies
        # -------------------------------------------------------------
        self.lbl_readiness_score = ft.Text("0%", size=14, weight=ft.FontWeight.W_800, color=COLOR_ACCENT_CYAN)
        self.readiness_progress = ft.ProgressBar(value=0, color=COLOR_ACCENT_CYAN, bgcolor=COLOR_BORDER_MUTED, height=4)
        
        self.lbl_fmt_pdf = ft.Text("✅ PDF", size=11, weight=ft.FontWeight.W_700, color=COLOR_TEXT_PRIMARY)
        self.lbl_fmt_docx = ft.Text("✅ DOCX", size=11, weight=ft.FontWeight.W_700, color=COLOR_TEXT_PRIMARY)
        self.lbl_fmt_pptx = ft.Text("❌ PPTX", size=11, weight=ft.FontWeight.W_700, color=COLOR_TEXT_PRIMARY)
        self.lbl_fmt_xlsx = ft.Text("❌ XLSX", size=11, weight=ft.FontWeight.W_700, color=COLOR_TEXT_PRIMARY)
        self.lbl_fmt_html = ft.Text("✅ HTML", size=11, weight=ft.FontWeight.W_700, color=COLOR_TEXT_PRIMARY)
        self.lbl_fmt_txt = ft.Text("✅ TXT", size=11, weight=ft.FontWeight.W_700, color=COLOR_TEXT_PRIMARY)
        
        self.icon_dep_pptx = ft.Icon(name=ft.icons.HELP_OUTLINE_ROUNDED, size=13, color=COLOR_TEXT_MUTED)
        self.val_dep_pptx = ft.Text("Checking...", size=11, color=COLOR_TEXT_MUTED, weight=ft.FontWeight.W_600)
        
        self.icon_dep_docx = ft.Icon(name=ft.icons.HELP_OUTLINE_ROUNDED, size=13, color=COLOR_TEXT_MUTED)
        self.val_dep_docx = ft.Text("Checking...", size=11, color=COLOR_TEXT_MUTED, weight=ft.FontWeight.W_600)
        
        self.icon_dep_pymupdf = ft.Icon(name=ft.icons.HELP_OUTLINE_ROUNDED, size=13, color=COLOR_TEXT_MUTED)
        self.val_dep_pymupdf = ft.Text("Checking...", size=11, color=COLOR_TEXT_MUTED, weight=ft.FontWeight.W_600)
        
        self.icon_dep_pandas = ft.Icon(name=ft.icons.HELP_OUTLINE_ROUNDED, size=13, color=COLOR_TEXT_MUTED)
        self.val_dep_pandas = ft.Text("Checking...", size=11, color=COLOR_TEXT_MUTED, weight=ft.FontWeight.W_600)
        
        self.icon_dep_openpyxl = ft.Icon(name=ft.icons.HELP_OUTLINE_ROUNDED, size=13, color=COLOR_TEXT_MUTED)
        self.val_dep_openpyxl = ft.Text("Checking...", size=11, color=COLOR_TEXT_MUTED, weight=ft.FontWeight.W_600)
        
        self.icon_dep_markitdown = ft.Icon(name=ft.icons.HELP_OUTLINE_ROUNDED, size=13, color=COLOR_TEXT_MUTED)
        self.val_dep_markitdown = ft.Text("Checking...", size=11, color=COLOR_TEXT_MUTED, weight=ft.FontWeight.W_600)

        self.btn_copy_pptx = self._create_copy_btn("Install PPTX Support", "pip install python-pptx")
        self.btn_copy_xlsx = self._create_copy_btn("Install XLSX Support", "pip install openpyxl pandas")
        self.btn_copy_docx = self._create_copy_btn("Install DOCX Support", "pip install python-docx mammoth")
        self.btn_copy_all = self._create_copy_btn('Install All Extras', 'pip install "markitdown[all]"')
        
        # Cache management controls
        self.lbl_cache = ft.Text("0 File(s) (0.0 KB)", size=11, color=COLOR_TEXT_PRIMARY, weight=ft.FontWeight.W_600)

        # Dependency Warning Callout
        self.lbl_alert_dep = ft.Text("", size=11, color=COLOR_TEXT_PRIMARY)
        self.lbl_alert_cmd = ft.Text("", size=11, font_family="Consolas", color=COLOR_ACCENT_CYAN, weight=ft.FontWeight.W_700)
        
        self.dependency_alert = ft.Container(
            visible=False,
            padding=12,
            border_radius=10,
            bgcolor=ft.colors.with_opacity(0.04, COLOR_ACCENT_RED),
            border=ft.border.all(1, ft.colors.with_opacity(0.15, COLOR_ACCENT_RED)),
            content=ft.Column(
                spacing=4,
                controls=[
                    ft.Row(
                        spacing=6,
                        controls=[
                            ft.Icon(name=ft.icons.WARNING_AMBER_ROUNDED, color=COLOR_ACCENT_RED, size=14),
                            ft.Text("DEPENDENCY WARNING", size=10, weight=ft.FontWeight.W_800, color=COLOR_ACCENT_RED)
                        ]
                    ),
                    self.lbl_alert_dep,
                    self.lbl_alert_cmd
                ]
            )
        )

        # -------------------------------------------------------------
        # UI controls - Conversion
        # -------------------------------------------------------------
        self.lbl_method = ft.Text("—", size=12, weight=ft.FontWeight.W_700, color=COLOR_TEXT_PRIMARY)
        self.lbl_pages = ft.Text("—", size=12, weight=ft.FontWeight.W_700, color=COLOR_TEXT_PRIMARY)
        self.lbl_time = ft.Text("—", size=12, weight=ft.FontWeight.W_700, color=COLOR_ACCENT_CYAN)
        
        self.lbl_t_select = ft.Text("0ms", size=11, color=COLOR_TEXT_SECONDARY, weight=ft.FontWeight.W_600)
        self.lbl_t_open = ft.Text("0ms", size=11, color=COLOR_TEXT_SECONDARY, weight=ft.FontWeight.W_600)
        self.lbl_t_convert = ft.Text("0ms", size=11, color=COLOR_TEXT_SECONDARY, weight=ft.FontWeight.W_600)
        self.lbl_t_clean = ft.Text("0ms", size=11, color=COLOR_TEXT_SECONDARY, weight=ft.FontWeight.W_600)
        self.lbl_t_enhance = ft.Text("0ms", size=11, color=COLOR_TEXT_SECONDARY, weight=ft.FontWeight.W_600)
        self.lbl_t_render = ft.Text("0ms", size=11, color=COLOR_TEXT_SECONDARY, weight=ft.FontWeight.W_600)

        # PPTX metrics inside Conversion
        self.lbl_pptx_slides = ft.Text("—", size=12, color=COLOR_TEXT_PRIMARY, weight=ft.FontWeight.W_600)
        self.lbl_pptx_text = ft.Text("—", size=12, color=COLOR_TEXT_PRIMARY, weight=ft.FontWeight.W_600)
        self.lbl_pptx_diag = ft.Text("—", size=12, color=COLOR_TEXT_PRIMARY, weight=ft.FontWeight.W_600)
        self.lbl_pptx_empty = ft.Text("—", size=12, color=COLOR_TEXT_PRIMARY, weight=ft.FontWeight.W_600)
        
        self.pptx_section = ft.Column(
            spacing=8,
            visible=False,
            controls=[
                ft.Divider(height=10, color=COLOR_BORDER_MUTED),
                ft.Text("PPTX EXTRACTION PROFILE", size=10, weight=ft.FontWeight.W_800, color=COLOR_ACCENT_CYAN),
                self._create_detail_row("Total Slides", self.lbl_pptx_slides),
                self._create_detail_row("Text-Only Slides", self.lbl_pptx_text),
                self._create_detail_row("Diagram-Only Slides", self.lbl_pptx_diag),
                self._create_detail_row("Empty Slides Skipped", self.lbl_pptx_empty),
            ]
        )

        # Set main panel design properties
        self.width = 340
        self.padding = ft.Padding(20, 20, 20, 20)
        self.bgcolor = COLOR_SURFACE
        self.animate = ANIM_SMOOTH

        self._assemble_panel()

    def update_diagnostics(self, method: str, pages: int, duration_ms: int, size_bytes: int, tokens: int, score: int, benchmarks: dict = None, stats: dict = None, recon_score: int = None):
        """Refreshes diagnostics metrics & pipeline timeline."""
        self.lbl_method.value = method
        self.lbl_pages.value = f"{pages} Page(s)"
        self.lbl_time.value = f"{duration_ms / 1000:.2f}s"
        self.lbl_score.value = f"{score}/100"
        
        if score >= 90:
            self.lbl_score.color = COLOR_ACCENT_GREEN
        elif score >= 75:
            self.lbl_score.color = COLOR_ACCENT_INDIGO
        else:
            self.lbl_score.color = COLOR_ACCENT_WARNING

        if recon_score is not None:
            self.lbl_recon_score.value = f"{recon_score}/100"
        else:
            self.lbl_recon_score.value = "—"

        # Structural timings
        if benchmarks:
            self.lbl_t_select.value = f"{benchmarks.get('file_selection', 0):.0f}ms"
            self.lbl_t_open.value = f"{benchmarks.get('pdf_opening', 0):.0f}ms"
            self.lbl_t_convert.value = f"{benchmarks.get('markitdown_convert', 0):.0f}ms"
            self.lbl_t_clean.value = f"{benchmarks.get('cleaning', 0):.0f}ms"
            self.lbl_t_enhance.value = f"{benchmarks.get('enhancement', 0):.0f}ms"
            self.lbl_t_render.value = f"{benchmarks.get('rendering', 0):.0f}ms"

        # Text structure stats
        if stats:
            self.lbl_headings.value = str(stats.get("headings", 0))
            self.lbl_tables.value = str(stats.get("tables", 0))
            self.lbl_lists.value = str(stats.get("lists", 0))
            self.lbl_paragraphs.value = str(stats.get("paragraphs", 0))

            if "slides_processed" in stats:
                self.lbl_pptx_slides.value = str(stats.get("slides_processed", 0))
                self.lbl_pptx_text.value = str(stats.get("slides_text", 0))
                self.lbl_pptx_diag.value = str(stats.get("slides_diagram", 0))
                self.lbl_pptx_empty.value = str(stats.get("slides_empty_removed", 0))
                self.pptx_section.visible = True
            else:
                self.pptx_section.visible = False
        else:
            self.pptx_section.visible = False

        self.update()

    def reset_diagnostics(self):
        """Clears conversion specific stats."""
        self.lbl_method.value = "—"
        self.lbl_pages.value = "—"
        self.lbl_time.value = "—"
        self.lbl_score.value = "—"
        self.lbl_recon_score.value = "—"
        
        self.lbl_headings.value = "0"
        self.lbl_tables.value = "0"
        self.lbl_lists.value = "0"
        self.lbl_paragraphs.value = "0"
        
        self.lbl_t_select.value = "0ms"
        self.lbl_t_open.value = "0ms"
        self.lbl_t_convert.value = "0ms"
        self.lbl_t_clean.value = "0ms"
        self.lbl_t_enhance.value = "0ms"
        self.lbl_t_render.value = "0ms"

        self.pptx_section.visible = False
        self.update()

    def _create_detail_row(self, label: str, val_ctrl: ft.Control) -> ft.Row:
        return ft.Row(
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            controls=[
                ft.Text(label, size=11, color=COLOR_TEXT_SECONDARY, weight=ft.FontWeight.W_500),
                val_ctrl
            ]
        )

    def _create_copy_btn(self, label: str, command: str) -> ft.Container:
        def on_hover(e):
            if e.data == "true":
                e.control.bgcolor = ft.colors.with_opacity(0.04, COLOR_ACCENT_INDIGO)
                e.control.border = ft.border.all(1, COLOR_ACCENT_VIOLET)
            else:
                e.control.bgcolor = COLOR_SURFACE_LIGHT
                e.control.border = ft.border.all(1, COLOR_BORDER_MUTED)
            e.control.update()

        return ft.Container(
            content=ft.Row(
                alignment=ft.MainAxisAlignment.CENTER,
                spacing=6,
                controls=[
                    ft.Icon(name=ft.icons.COPY_ALL_ROUNDED, size=12, color=COLOR_ACCENT_CYAN),
                    ft.Text(label, size=10, weight=ft.FontWeight.W_700, color=COLOR_TEXT_PRIMARY)
                ]
            ),
            bgcolor=COLOR_SURFACE_LIGHT,
            border=ft.border.all(1, COLOR_BORDER_MUTED),
            border_radius=8,
            padding=ft.Padding(0, 8, 0, 8),
            on_click=lambda _: self._copy_installer(command),
            clickable=True,
            animate=ANIM_SMOOTH,
            on_hover=on_hover
        )

    def _copy_installer(self, command: str):
        if self.page:
            self.page.set_clipboard(command)
            snack = ft.SnackBar(
                content=ft.Text(f"Copied: {command}", color=COLOR_TEXT_PRIMARY),
                bgcolor=COLOR_ACCENT_INDIGO,
                duration=2000
            )
            self.page.overlay.append(snack)
            snack.open = True
            self.page.update()

    def _create_clear_cache_btn(self) -> ft.Container:
        def on_hover(e):
            if e.data == "true":
                e.control.bgcolor = ft.colors.with_opacity(0.04, COLOR_ACCENT_RED)
                e.control.border = ft.border.all(1, COLOR_ACCENT_RED)
            else:
                e.control.bgcolor = COLOR_SURFACE_LIGHT
                e.control.border = ft.border.all(1, COLOR_BORDER_MUTED)
            e.control.update()

        return ft.Container(
            content=ft.Row(
                alignment=ft.MainAxisAlignment.CENTER,
                spacing=6,
                controls=[
                    ft.Icon(name=ft.icons.DELETE_SWEEP_ROUNDED, size=12, color=COLOR_ACCENT_RED),
                    ft.Text("Clear Document Cache", size=10, weight=ft.FontWeight.W_700, color=COLOR_TEXT_PRIMARY)
                ]
            ),
            bgcolor=COLOR_SURFACE_LIGHT,
            border=ft.border.all(1, COLOR_BORDER_MUTED),
            border_radius=8,
            padding=ft.Padding(0, 8, 0, 8),
            on_click=lambda _: self.on_clear_cache() if self.on_clear_cache else None,
            clickable=True,
            animate=ANIM_SMOOTH,
            on_hover=on_hover
        )

    def update_cache_stats(self, count: int, size_str: str):
        self.lbl_cache.value = f"{count} File(s) ({size_str})"
        self.update()

    def _assemble_panel(self):
        # 1. Quality Section
        quality_section = ft.Column(
            spacing=8,
            controls=[
                ft.Text("INGESTION QUALITY", size=10, weight=ft.FontWeight.W_800, color=COLOR_ACCENT_CYAN),
                self._create_detail_row("AI Ingestion Score", self.lbl_score),
                self._create_detail_row("Structure Preservation", self.lbl_recon_score),
                self._create_detail_row("Headings Normed", self.lbl_headings),
                self._create_detail_row("Tables Recovered", self.lbl_tables),
                self._create_detail_row("List Items Grouped", self.lbl_lists),
                self._create_detail_row("Paragraphs Cleaned", self.lbl_paragraphs),
            ]
        )

        # 2. Formats Section
        formats_section = ft.Column(
            spacing=8,
            controls=[
                ft.Divider(height=10, color=COLOR_BORDER_MUTED),
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    controls=[
                        ft.Text("SYSTEM CAPABILITY", size=10, weight=ft.FontWeight.W_800, color=COLOR_ACCENT_CYAN),
                        self.lbl_readiness_score
                    ]
                ),
                self.readiness_progress,
                ft.Row(
                    wrap=True,
                    spacing=6,
                    controls=[
                        self.lbl_fmt_pdf, self.lbl_fmt_docx, self.lbl_fmt_pptx,
                        self.lbl_fmt_xlsx, self.lbl_fmt_html, self.lbl_fmt_txt
                    ]
                ),
                ft.Container(height=4),
                ft.Text("DEPENDENCY STATUS", size=10, weight=ft.FontWeight.W_800, color=COLOR_ACCENT_CYAN),
                ft.Row(alignment=ft.MainAxisAlignment.SPACE_BETWEEN, controls=[ft.Text("python-pptx", size=11, color=COLOR_TEXT_SECONDARY), ft.Row([self.icon_dep_pptx, self.val_dep_pptx])]),
                ft.Row(alignment=ft.MainAxisAlignment.SPACE_BETWEEN, controls=[ft.Text("python-docx", size=11, color=COLOR_TEXT_SECONDARY), ft.Row([self.icon_dep_docx])]),
                ft.Row(alignment=ft.MainAxisAlignment.SPACE_BETWEEN, controls=[ft.Text("pymupdf", size=11, color=COLOR_TEXT_SECONDARY), ft.Row([self.icon_dep_pymupdf, self.val_dep_pymupdf])]),
                ft.Row(alignment=ft.MainAxisAlignment.SPACE_BETWEEN, controls=[ft.Text("pandas", size=11, color=COLOR_TEXT_SECONDARY), ft.Row([self.icon_dep_pandas, self.val_dep_pandas])]),
                ft.Row(alignment=ft.MainAxisAlignment.SPACE_BETWEEN, controls=[ft.Text("openpyxl", size=11, color=COLOR_TEXT_SECONDARY), ft.Row([self.icon_dep_openpyxl, self.val_dep_openpyxl])]),
                ft.Row(alignment=ft.MainAxisAlignment.SPACE_BETWEEN, controls=[ft.Text("markitdown", size=11, color=COLOR_TEXT_SECONDARY), ft.Row([self.icon_dep_markitdown, self.val_dep_markitdown])]),
                
                ft.Container(height=4),
                ft.Text("INSTALL TOOLS", size=10, weight=ft.FontWeight.W_800, color=COLOR_ACCENT_CYAN),
                self.btn_copy_pptx,
                self.btn_copy_xlsx,
                self.btn_copy_docx,
                self.btn_copy_all,
                ft.Divider(height=10, color=COLOR_BORDER_MUTED),
                ft.Text("CACHE MANAGEMENT", size=10, weight=ft.FontWeight.W_800, color=COLOR_ACCENT_CYAN),
                self._create_detail_row("Active Cache", self.lbl_cache),
                ft.Container(height=4),
                self._create_clear_cache_btn(),
                self.dependency_alert
            ]
        )

        # 3. Conversion Section
        conversion_section = ft.Column(
            spacing=8,
            controls=[
                ft.Divider(height=10, color=COLOR_BORDER_MUTED),
                ft.Text("CONVERSION PERFORMANCE", size=10, weight=ft.FontWeight.W_800, color=COLOR_ACCENT_CYAN),
                self._create_detail_row("Method Used", self.lbl_method),
                self._create_detail_row("Total Scope", self.lbl_pages),
                self._create_detail_row("E2E Wall Time", self.lbl_time),
                
                ft.Divider(height=10, color=COLOR_BORDER_MUTED),
                ft.Text("STAGE TIMINGS BREAKDOWN", size=10, weight=ft.FontWeight.W_800, color=COLOR_ACCENT_CYAN),
                self._create_detail_row("1. File Selection", self.lbl_t_select),
                self._create_detail_row("2. Engine Init", self.lbl_t_open),
                self._create_detail_row("3. MarkItDown Parse", self.lbl_t_convert),
                self._create_detail_row("4. Structure Promotors", self.lbl_t_clean),
                self._create_detail_row("5. Whitespace Cleaner", self.lbl_t_enhance),
                self._create_detail_row("6. Tab Workspace Render", self.lbl_t_render),
                self.pptx_section
            ]
        )

        self.content = ft.Column(
            scroll=ft.ScrollMode.ADAPTIVE,
            spacing=14,
            controls=[
                ft.Row([
                    ft.Icon(name=ft.icons.TUNE_ROUNDED, color=COLOR_ACCENT_INDIGO, size=16),
                    ft.Text("System Diagnostics", size=14, weight=ft.FontWeight.W_800, color=COLOR_TEXT_PRIMARY)
                ]),
                ft.Container(height=10),
                quality_section,
                formats_section,
                conversion_section
            ]
        )

    def update_dependencies(self, dependencies: dict):
        """Updates dependencies visual icons and installers."""
        mapping = {
            "python-pptx": (self.icon_dep_pptx, self.val_dep_pptx),
            "pymupdf": (self.icon_dep_pymupdf, self.val_dep_pymupdf),
            "pandas": (self.icon_dep_pandas, self.val_dep_pandas),
            "openpyxl": (self.icon_dep_openpyxl, self.val_dep_openpyxl),
            "markitdown": (self.icon_dep_markitdown, self.val_dep_markitdown),
        }

        missing_deps = []
        for key, (icon_ctrl, val_ctrl) in mapping.items():
            info = dependencies.get(key, {"available": False, "install_cmd": f"pip install {key}"})
            if info["available"]:
                icon_ctrl.name = ft.icons.CHECK_CIRCLE_ROUNDED
                icon_ctrl.color = ft.colors.GREEN_ACCENT
                val_ctrl.value = "Active"
                val_ctrl.color = ft.colors.GREEN_ACCENT
            else:
                icon_ctrl.name = ft.icons.CANCEL_ROUNDED
                icon_ctrl.color = ft.colors.RED_ACCENT
                val_ctrl.value = "Missing"
                val_ctrl.color = ft.colors.RED_ACCENT
                missing_deps.append((key, info["install_cmd"]))

        # Check docx
        docx_ok = dependencies.get("python-docx", {}).get("available", False) and dependencies.get("mammoth", {}).get("available", False)
        self.icon_dep_docx.name = ft.icons.CHECK_CIRCLE_ROUNDED if docx_ok else ft.icons.CANCEL_ROUNDED
        self.icon_dep_docx.color = ft.colors.GREEN_ACCENT if docx_ok else ft.colors.RED_ACCENT

        pdf_ok = dependencies.get("pymupdf", {}).get("available", False)
        markitdown_ok = dependencies.get("markitdown", {}).get("available", False)
        pptx_ok = dependencies.get("python-pptx", {}).get("available", False)
        xlsx_ok = dependencies.get("openpyxl", {}).get("available", False)

        supported_formats = sum([pdf_ok, docx_ok, pptx_ok, xlsx_ok, markitdown_ok, 1]) # HTML/TXT default ok
        format_readiness_pct = int((supported_formats / 6) * 100)
        
        self.lbl_readiness_score.value = f"{format_readiness_pct}%"
        self.readiness_progress.value = supported_formats / 6

        self.lbl_fmt_pdf.value = "✅ PDF" if pdf_ok else "❌ PDF"
        self.lbl_fmt_pdf.color = ft.colors.GREEN_ACCENT if pdf_ok else ft.colors.RED_ACCENT
        
        self.lbl_fmt_docx.value = "✅ DOCX" if docx_ok else "❌ DOCX"
        self.lbl_fmt_docx.color = ft.colors.GREEN_ACCENT if docx_ok else ft.colors.RED_ACCENT
        
        self.lbl_fmt_pptx.value = "✅ PPTX" if pptx_ok else "❌ PPTX"
        self.lbl_fmt_pptx.color = ft.colors.GREEN_ACCENT if pptx_ok else ft.colors.RED_ACCENT
        
        self.lbl_fmt_xlsx.value = "✅ XLSX" if xlsx_ok else "❌ XLSX"
        self.lbl_fmt_xlsx.color = ft.colors.GREEN_ACCENT if xlsx_ok else ft.colors.RED_ACCENT

        if missing_deps:
            self.lbl_alert_dep.value = f"Core parser missing: {missing_deps[0][0]}"
            self.lbl_alert_cmd.value = missing_deps[0][1]
            self.dependency_alert.visible = True
        else:
            self.dependency_alert.visible = False

        safe_update(self)

    def update(self):
        safe_update(self)

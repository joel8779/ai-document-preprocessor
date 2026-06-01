import os
import time
import threading
import logging
import asyncio
from concurrent.futures import ThreadPoolExecutor
import flet as ft
import tiktoken

# Import UI components and theme
from ui.theme import (
    COLOR_BG, COLOR_SURFACE, COLOR_TEXT_PRIMARY, COLOR_TEXT_SECONDARY,
    COLOR_ACCENT_CYAN, COLOR_ACCENT_GREEN, COLOR_ACCENT_RED, COLOR_ACCENT_INDIGO
)
from ui.components.header import AppHeader
from ui.components.file_selector import FileSelector
from ui.components.analytics_panel import AnalyticsPanel
from ui.components.diagnostics_panel import DiagnosticsPanel
from ui.components.loading_overlay import LoadingOverlay
from ui.components.preview_panel import PreviewPanel

# Import Services
from services.converter import MarkdownConverterService, log_pipeline_event
from services.cleaner import MarkdownCleanerService
from services.cache_manager import CacheManager

logger = logging.getLogger("AIPreprocessor")

class MainWindow(ft.Row):
    """The central orchestrator for the AI Document Preprocessor application.
    
    Manages global app state, progressive page streaming, high-speed MD5 caches,
    local OCR fallbacks, high-res benchmark profiles, and structured logging.
    """

    def __init__(self, page: ft.Page):
        super().__init__()
        self.main_page = page
        
        # Initialize Core Services
        self.converter_service = MarkdownConverterService()
        self.cleaner_service = MarkdownCleanerService()
        self.cache_manager = CacheManager()
        self.executor = ThreadPoolExecutor(max_workers=1)

        # Document State variables
        self.selected_file_path = None
        self.raw_markdown = ""
        self.cleaned_markdown = ""
        self.active_file_hash = None
        self.file_selection_time = 0.0
        self._diagnostics_open = False

        # Build subcomponents
        self.header = AppHeader(on_settings_click=self._toggle_diagnostics_drawer)
        self.file_selector = FileSelector(
            on_browse_click=self._trigger_file_picker,
            on_convert_click=self._start_conversion_flow
        )
        self.analytics_panel = AnalyticsPanel()
        self.diagnostics_panel = DiagnosticsPanel(on_clear_cache=self._clear_document_cache)
        
        # Workspace overlays & panels
        self.loading_overlay = LoadingOverlay()
        self.preview_panel = PreviewPanel(
            on_export=self._trigger_save_picker,
            on_open_folder=self._open_last_export_folder
        )
        
        # Main dynamic workspace container
        self.workspace_container = ft.Container(
            content=self.preview_panel,
            expand=True,
        )

        # Set up File Pickers
        self.file_picker = ft.FilePicker()
        self.save_picker = ft.FilePicker()
        
        # Register standard FilePickers in services (since Flet treats FilePicker as a service)
        self.main_page.services.append(self.file_picker)
        self.main_page.services.append(self.save_picker)
        
        # Create and register the System Diagnostics settings end_drawer
        self.diagnostics_drawer = ft.NavigationDrawer(
            controls=[self.diagnostics_panel],
            bgcolor=COLOR_SURFACE,
            on_dismiss=self._on_diagnostics_dismiss
        )
        self.main_page.end_drawer = self.diagnostics_drawer

        # Assemble the responsive grid layout
        self._assemble_workspace()
        
        # Refresh cache counts and stats on start
        self._refresh_cache_display()
        
        # Startup dependency validation
        dependencies = self.converter_service.check_dependencies()
        self.diagnostics_panel.update_dependencies(dependencies)
        
        logger.info("AI Preprocessor MainWindow initialized successfully.")

    def _trigger_file_picker(self):
        """Opens the native file browser dialog asynchronously."""
        self.t_file_pick_start = time.perf_counter_ns()
        self.main_page.run_task(self._async_trigger_file_picker)

    async def _async_trigger_file_picker(self):
        allowed = ["pdf", "docx", "pptx", "xlsx", "txt", "html"]
        files = await self.file_picker.pick_files(
            dialog_title="Select Document to Preprocess",
            allow_multiple=False,
            allowed_extensions=allowed
        )
        if files and len(files) > 0:
            picked_file = files[0]
            self.selected_file_path = picked_file.path
            log_pipeline_event("file selected", "SUCCESS", f"Selected file: {self.selected_file_path}")
            
            # Calculate exact file selection wall-clock time
            self.file_selection_time = (time.perf_counter_ns() - self.t_file_pick_start) / 1_000_000.0
            
            # Update File selector display card
            self.file_selector.set_file(self.selected_file_path)
            
            # Reset analytics, diagnostics, and preview panel
            self.analytics_panel.reset_analytics()
            self.diagnostics_panel.reset_diagnostics()
            self.preview_panel.clear_content()
            self.preview_panel.set_file_loaded(True)
            self._show_status("Document loaded. Click 'CONVERT' to begin.", "info")
            logger.info(f"Loaded document for parsing: {self.selected_file_path}")
        else:
            self.file_selection_time = 0.0
            if not self.selected_file_path:
                self._show_status("File selection cancelled.", "info")

    def _toggle_diagnostics_drawer(self, e):
        """Toggles the visibility of the settings/diagnostics Navigation Drawer."""
        if self._diagnostics_open:
            self.main_page.run_task(self.main_page.close_end_drawer)
            self._diagnostics_open = False
        else:
            self.main_page.run_task(self.main_page.show_end_drawer)
            self._diagnostics_open = True

    def _on_diagnostics_dismiss(self, e):
        """Callback triggered when the Navigation Drawer is closed/dismissed."""
        self._diagnostics_open = False

    def _get_last_export_dir(self) -> str:
        """Retrieves last export directory from local settings, defaulting to ~/Downloads."""
        from pathlib import Path
        config_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".last_export_dir.json")
        if os.path.exists(config_path):
            try:
                import json
                with open(config_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    last_dir = data.get("last_export_dir")
                    if last_dir and os.path.isdir(last_dir):
                        return last_dir
            except Exception:
                pass
        return str(Path.home() / "Downloads")

    def _save_last_export_dir(self, directory: str):
        """Saves chosen export directory to local settings JSON file."""
        if not directory:
            return
        config_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".last_export_dir.json")
        try:
            import json
            with open(config_path, "w", encoding="utf-8") as f:
                json.dump({"last_export_dir": directory}, f)
        except Exception:
            pass

    def _get_unique_filename(self, directory: str, base_name_without_ext: str, extension: str) -> str:
        """Generates a unique filename in the directory to prevent overwrites, appending (1), (2), etc."""
        proposed = f"{base_name_without_ext}{extension}"
        counter = 1
        while os.path.exists(os.path.join(directory, proposed)):
            proposed = f"{base_name_without_ext} ({counter}){extension}"
            counter += 1
        return proposed

    def _open_folder_of_file(self, file_path: str):
        """Opens the folder containing the saved file and highlights it in Explorer."""
        folder = os.path.dirname(os.path.abspath(file_path))
        try:
            os.makedirs(folder, exist_ok=True)
            os.startfile(folder)
        except Exception as ex:
            logger.error(f"Failed to open folder: {str(ex)}")

    def _open_last_export_folder(self):
        """Opens the last exported folder or falls back to Downloads."""
        last_dir = self._get_last_export_dir()
        try:
            os.makedirs(last_dir, exist_ok=True)
            os.startfile(last_dir)
            self._show_snack_bar(f"Opening folder: {os.path.basename(last_dir) or last_dir}...", COLOR_ACCENT_INDIGO, 2000)
            logger.info(f"Opened last export folder: {last_dir}")
        except Exception as e:
            self._show_snack_bar(f"Could not open folder: {str(e)}", COLOR_ACCENT_RED, 3000)
            logger.error(f"Failed to open last export directory: {str(e)}")

    def _show_status(self, message: str, message_type: str = "info"):
        """Displays visual toast feedback to the user via SnackBar."""
        color_map = {
            "success": COLOR_ACCENT_GREEN,
            "error": COLOR_ACCENT_RED,
            "running": COLOR_ACCENT_CYAN,
            "info": COLOR_ACCENT_INDIGO
        }
        bgcolor = color_map.get(message_type, COLOR_ACCENT_INDIGO)
        self._show_snack_bar(message, bgcolor, 2500)

    def _trigger_save_picker(self):
        """Opens the native OS file save dialog asynchronously."""
        self.main_page.run_task(self._async_trigger_save_picker)

    async def _async_trigger_save_picker(self):
        if not self.cleaned_markdown:
            return
            
        last_dir = self._get_last_export_dir()
        
        base_name_without_ext = "preprocessed_document_cleaned"
        if self.selected_file_path:
            orig_name = os.path.basename(self.selected_file_path)
            name_part, _ = os.path.splitext(orig_name)
            base_name_without_ext = f"{name_part}_cleaned"

        default_filename = self._get_unique_filename(last_dir, base_name_without_ext, ".md")

        save_path = await self.save_picker.save_file(
            dialog_title="Save Cleaned Markdown File",
            file_name=default_filename,
            initial_directory=last_dir,
            allowed_extensions=["md"]
        )
        if save_path:
            try:
                if not save_path.endswith(".md"):
                    save_path += ".md"
                    
                with open(save_path, "w", encoding="utf-8") as f:
                    f.write(self.cleaned_markdown)
                    
                chosen_dir = os.path.dirname(os.path.abspath(save_path))
                self._save_last_export_dir(chosen_dir)
                
                self._show_status(f"Success! Saved to: {os.path.basename(save_path)}", "success")
                logger.info(f"Successfully saved Markdown export to: {save_path}")
                
                # Format relative display path "Downloads\filename.md" if saved in Downloads
                from pathlib import Path
                downloads_dir = Path.home() / "Downloads"
                display_path = save_path
                try:
                    if Path(chosen_dir).resolve() == downloads_dir.resolve():
                        display_path = f"Downloads\\{os.path.basename(save_path)}"
                except Exception:
                    pass
                
                snack = ft.SnackBar(
                    content=ft.Column(
                        spacing=2,
                        controls=[
                            ft.Text("✓ Markdown exported", size=13, weight=ft.FontWeight.W_700, color="#ffffff"),
                            ft.Text(f"Saved to: {display_path}", size=11, color="#e0e0e0")
                        ],
                        tight=True
                    ),
                    action="Open Folder",
                    on_action=lambda _: self._open_folder_of_file(save_path),
                    bgcolor=COLOR_ACCENT_GREEN,
                    duration=3000
                )
                self.main_page.overlay.append(snack)
                snack.open = True
                self.main_page.update()
                
            except Exception as ex:
                self._show_status(f"Save failed: {str(ex)}", "error")
                logger.error(f"Failed to export Markdown to path {save_path}: {str(ex)}")
        else:
            self._show_status("Save operation cancelled.", "info")

    def _clear_document_cache(self):
        """Purges document cache files and updates indicators."""
        success = self.cache_manager.clear_cache()
        if success:
            self._refresh_cache_display()
            self._show_snack_bar("Cache cleared successfully!", COLOR_ACCENT_INDIGO, 2000)
            logger.info("Cleared cache directory manually via diagnostics drawer.")
        else:
            self._show_snack_bar("Failed to empty cache.", COLOR_ACCENT_RED, 2000)

    def _refresh_cache_display(self):
        count, size_str = self.cache_manager.get_cache_stats()
        if hasattr(self.diagnostics_panel, "update_cache_stats"):
            self.diagnostics_panel.update_cache_stats(count, size_str)

    def _show_snack_bar(self, message: str, bgcolor: str, duration: int = 3000):
        """Displays a beautiful visual SnackBar using page overlays."""
        snack = ft.SnackBar(
            content=ft.Text(message, color=COLOR_TEXT_PRIMARY),
            bgcolor=bgcolor,
            duration=duration,
        )
        self.main_page.overlay.append(snack)
        snack.open = True
        self.main_page.update()

    def _copy_cleaned_to_clipboard(self):
        if self.cleaned_markdown:
            self.main_page.set_clipboard(self.cleaned_markdown)
            self._show_snack_bar("Cleaned Markdown copied to clipboard!", COLOR_ACCENT_INDIGO, 2000)
            logger.info("Copied Cleaned Markdown to system clipboard.")

    def _copy_original_to_clipboard(self):
        if self.raw_markdown:
            self.main_page.set_clipboard(self.raw_markdown)
            self._show_snack_bar("Original Markdown copied to clipboard!", COLOR_TEXT_SECONDARY, 2000)
            logger.info("Copied Raw Original Markdown to system clipboard.")

    def _start_conversion_flow(self):
        """Starts the document optimization flow inside the ThreadPoolExecutor via Flet main event loop task."""
        if not self.selected_file_path or self.is_converting():
            return

        # File-Type Aware Dependency Validation
        _, ext = os.path.splitext(self.selected_file_path.lower())
        ext_clean = ext.lstrip(".")
        
        dependencies = self.converter_service.check_dependencies()
        
        missing_required = []
        if ext_clean in self.converter_service.DEPENDENCIES:
            required_pkgs = self.converter_service.DEPENDENCIES[ext_clean]
            for pkg in required_pkgs:
                if not dependencies.get(pkg, {}).get("available", False):
                    missing_required.append(pkg)
                    
        if missing_required:
            first_missing = missing_required[0]
            format_upper = ext_clean.upper()
            
            # Format clean, helpful error message matching exact requirements
            error_markdown = (
                f"Format unavailable\n\n"
                f"Missing:\n"
                f"{first_missing}\n\n"
                f"Install:\n"
                f"pip install {first_missing}"
            )
            
            # Show error in preview panel and update status card
            self.preview_panel.set_content(
                cleaned_md=error_markdown,
                original_md=""
            )
            self.workspace_container.content = self.preview_panel
            self.workspace_container.update()
            
            self.file_selector.set_states(can_convert=True, is_converting=False)
            self._show_status(f"{format_upper} conversion unavailable. Missing: {first_missing}", "error")
            self.analytics_panel.reset_analytics()
            self.diagnostics_panel.reset_diagnostics()
            
            # Dynamically refresh dependency list to show status on UI
            self.diagnostics_panel.update_dependencies(dependencies)
            
            logger.warning(f"Conversion blocked: Selected format {format_upper} is missing required dependency {first_missing}.")
            return

        self.file_selector.set_states(can_convert=False, is_converting=True)
        self._show_status("Processing file structure...", "running")
        
        # Display Loading Overlay in Right Pane
        self.loading_overlay.reset_stages()
        self.workspace_container.content = self.loading_overlay
        self.workspace_container.update()
        
        # Start absolute wall-clock timer
        self.t_total_start = time.perf_counter_ns()
        
        # Launch conversion task
        log_pipeline_event("conversion started", "START", f"Starting conversion of document: {os.path.basename(self.selected_file_path)}")
        self.main_page.run_task(self._async_conversion_handler)

    def is_converting(self) -> bool:
        return self.file_selector.is_converting

    async def _async_show_status(self, message: str, message_type: str = "info"):
        self._show_status(message, message_type)

    def stop_loading(self):
        """Restores UI states safely on Flet thread to prevent infinite loaders."""
        try:
            self.file_selector.set_states(can_convert=True, is_converting=False)
            self.workspace_container.content = self.preview_panel
            self.workspace_container.update()
        except Exception as e:
            logger.error(f"Error stopping loader: {e}")

    def _apply_failed_conversion_ui(self, error_markdown: str, error_msg: str):
        self.preview_panel.set_content(
            cleaned_md=error_markdown,
            original_md=""
        )
        self.workspace_container.content = self.preview_panel
        self.workspace_container.update()
        
        self.file_selector.set_states(can_convert=True, is_converting=False)
        self._show_status(f"Error: {error_msg}", "error")
        self.analytics_panel.reset_analytics()
        self.diagnostics_panel.reset_diagnostics()

    async def _async_conversion_handler(self):
        import asyncio
        file_path = self.selected_file_path
        export_mode = "ai_optimized"
        
        detect_time = 0.0
        extract_time = 0.0
        clean_time = 0.0
        render_time = 0.0
        
        try:
            # 1. Detect stage
            t_detect_start = time.perf_counter()
            log_pipeline_event("converter selected", "START", "Detecting file extension and choosing converter...")
            _, ext = os.path.splitext(file_path.lower())
            
            # Choose converter name
            converter_name = "Unknown"
            if ext == ".pptx":
                converter_name = "PptxConverter"
            elif ext == ".pdf":
                converter_name = "PdfConverter"
            elif ext == ".docx":
                converter_name = "DocxConverter"
            elif ext == ".xlsx":
                converter_name = "XlsxConverter"
            else:
                converter_name = "MarkItDown"
            
            log_pipeline_event("converter selected", "SUCCESS", f"Converter selected: {converter_name}")
            detect_time = (time.perf_counter() - t_detect_start) * 1000.0
            
            # 2. Extract stage (heavy file reading and streaming in executor)
            t_extract_start = time.perf_counter()
            
            loop = asyncio.get_running_loop()
            
            # Wrap the heavy sync conversion call inside a helper function
            def run_extraction():
                raw_blocks = []
                method_used = "Native Text Extraction"
                total_pages = 1
                
                # Check cache hits first (cache operations are heavy work too!)
                self.active_file_hash = self.cache_manager.calculate_hash(file_path)
                settings = {"mode": export_mode}
                settings_hash = self.cache_manager.calculate_settings_hash(settings)
                self.active_cache_key = f"{self.active_file_hash}_{settings_hash}"
                
                cached_raw, cached_clean = self.cache_manager.get_cached_contents(self.active_cache_key)
                if cached_raw and cached_clean:
                    return {
                        "is_cache_hit": True,
                        "raw_markdown": cached_raw,
                        "cleaned_markdown": cached_clean,
                        "method_used": "Cache Hit",
                        "total_pages": 1,
                        "benchmarks": {}
                    }
                
                # Run the actual conversion stream
                stream = self.converter_service.convert_file_stream(file_path)
                for page_idx, tot_pages, page_text, method, err in stream:
                    if err:
                        raise Exception(err)
                    total_pages = tot_pages
                    method_used = method
                    raw_blocks.append(page_text)
                    
                    if total_pages > 1:
                        # Schedule progressive UI status update thread-safely
                        self.main_page.run_task(
                            self._async_show_status, 
                            f"Parsing page {page_idx}/{total_pages} ({method_used})...", 
                            "running"
                        )
                
                raw_md = "\n\n".join(raw_blocks)
                return {
                    "is_cache_hit": False,
                    "raw_markdown": raw_md,
                    "method_used": method_used,
                    "total_pages": total_pages,
                    "raw_blocks": raw_blocks
                }
            
            # Execute with timeout protection!
            future = loop.run_in_executor(self.executor, run_extraction)
            result = await asyncio.wait_for(future, timeout=60.0)
            
            extract_time = (time.perf_counter() - t_extract_start) * 1000.0
            log_pipeline_event("conversion complete", "SUCCESS", f"Extraction completed. Method used: {result['method_used']}")
            
            # Update stage 1 on Flet main thread
            self.loading_overlay.set_stage(0, 2)
            self.loading_overlay.set_stage(1, 2)
            
            if result.get("is_cache_hit"):
                self.raw_markdown = result["raw_markdown"]
                self.cleaned_markdown = result["cleaned_markdown"]
                
                # Skip cleaning / enhancement, proceed to render
                self.loading_overlay.set_stage(2, 2)
                self.loading_overlay.set_stage(3, 2)
            else:
                self.raw_markdown = result["raw_markdown"]
                
                # 3. Clean stage
                t_clean_start = time.perf_counter()
                self.loading_overlay.set_stage(2, 1)
                
                def run_cleaning():
                    cleaned_md = self.cleaner_service.clean_markdown(result["raw_blocks"], mode=export_mode)
                    # Cache save
                    if self.active_cache_key:
                        self.cache_manager.save_to_cache(self.active_cache_key, self.raw_markdown, cleaned_md)
                    return cleaned_md
                
                future_clean = loop.run_in_executor(self.executor, run_cleaning)
                self.cleaned_markdown = await asyncio.wait_for(future_clean, timeout=60.0)
                
                clean_time = (time.perf_counter() - t_clean_start) * 1000.0
                self.loading_overlay.set_stage(2, 2)
                self.loading_overlay.set_stage(3, 2)
            
            # 4. Render stage
            t_render_start = time.perf_counter()
            self.loading_overlay.set_stage(4, 1)
            
            # Render Markdown (runs on Flet UI thread)
            self.preview_panel.set_content(
                cleaned_md=self.cleaned_markdown,
                original_md=self.raw_markdown
            )
            self.loading_overlay.set_stage(4, 2)
            
            # Set up workspace container to show preview
            self.workspace_container.content = self.preview_panel
            self.workspace_container.update()
            
            render_time = (time.perf_counter() - t_render_start) * 1000.0
            log_pipeline_event("render complete", "SUCCESS", "Document rendered in workspace preview.")
            
            # Stop the total end-to-end timer!
            t_total_end = time.perf_counter_ns()
            total_duration = (t_total_end - self.t_total_start) / 1_000_000.0
            
            # Update file selector state
            self.file_selector.set_states(can_convert=True, is_converting=False, conversion_time=total_duration / 1000)
            self._show_status(f"Conversion complete in {total_duration/1000:.2f}s!", "success")
            
            # Calculate token analytics and diagnostics (in executor to keep UI thread fluid)
            def calculate_diagnostics():
                orig_chars = len(self.raw_markdown)
                clean_chars = len(self.cleaned_markdown)
                orig_tokens = self._count_tokens(self.raw_markdown)
                clean_tokens = self._count_tokens(self.cleaned_markdown)
                cleaned_score = self.cleaner_service.calculate_readiness_score(self.cleaned_markdown, is_cleaned=True)
                recon_score = self.cleaner_service.enhancer.calculate_reconstruction_score(self.cleaned_markdown)
                
                # Form benchmarks dict for the panel
                benchmarks = {
                    "file_selection": self.file_selection_time,
                    "pdf_opening": self.converter_service.timings.get("pdf_open", 0.0),
                    "markitdown_init": self.converter_service.timings.get("markitdown_init", 0.0),
                    "markitdown_convert": self.converter_service.timings.get("markitdown_convert", 0.0),
                    "ocr_fallback": self.converter_service.timings.get("ocr_fallback", 0.0),
                    "cleaning": clean_time,
                    "enhancement": clean_time,
                    "analytics": 0.0,
                    "cache_ops": 0.0,
                    "rendering": render_time
                }
                
                merged_stats = dict(self.cleaner_service.enhancer.stats)
                if hasattr(self.converter_service, "pptx_stats") and self.converter_service.pptx_stats:
                    merged_stats.update(self.converter_service.pptx_stats)
                    
                return orig_chars, clean_chars, orig_tokens, clean_tokens, cleaned_score, recon_score, benchmarks, merged_stats
            
            future_diag = loop.run_in_executor(self.executor, calculate_diagnostics)
            orig_chars, clean_chars, orig_tokens, clean_tokens, cleaned_score, recon_score, benchmarks, merged_stats = await future_diag
            
            # Update UI components with analytics (safely on main thread)
            self.analytics_panel.update_analytics(
                orig_chars=orig_chars,
                clean_chars=clean_chars,
                orig_tokens=orig_tokens,
                clean_tokens=clean_tokens,
                score=cleaned_score,
                duration_ms=total_duration
            )
            
            self.diagnostics_panel.update_diagnostics(
                method=result["method_used"],
                pages=result.get("total_pages", 1),
                duration_ms=total_duration,
                size_bytes=clean_chars,
                tokens=clean_tokens,
                score=cleaned_score,
                benchmarks=benchmarks,
                stats=merged_stats,
                recon_score=recon_score
            )
            
            # Print and log conversion profile
            profile_msg = (
                f"\n--- CONVERSION PROFILE ---\n"
                f"Detect stage:  {detect_time:.2f} ms\n"
                f"Extract stage: {extract_time:.2f} ms\n"
                f"Clean stage:   {clean_time:.2f} ms\n"
                f"Render stage:  {render_time:.2f} ms\n"
                f"--------------------------"
            )
            print(profile_msg)
            log_pipeline_event("conversion profile", "SUCCESS", profile_msg)
            
            # Write pipeline debug validation files (async/non-blocking)
            def write_debug_files():
                try:
                    os.makedirs("debug", exist_ok=True)
                    with open("debug/raw.md", "w", encoding="utf-8") as f:
                        f.write(self.raw_markdown)
                    clean_val = self.cleaner_service.clean_markdown([self.raw_markdown], mode="enhanced")
                    with open("debug/enhanced.md", "w", encoding="utf-8") as f:
                        f.write(clean_val)
                    optimized_val = self.cleaner_service.clean_markdown([self.raw_markdown], mode="ai_optimized")
                    with open("debug/optimized.md", "w", encoding="utf-8") as f:
                        f.write(optimized_val)
                except Exception as d_err:
                    logger.error(f"Failed to write debug files: {d_err}")
                    
            loop.run_in_executor(self.executor, write_debug_files)

        except asyncio.TimeoutError:
            # Handle timeout protection!
            error_markdown = (
                f"# ⚠️ Conversion Timed Out\n\n"
                f"The conversion process exceeded the maximum safety limit of 60 seconds and was automatically cancelled to prevent system freeze.\n\n"
                f"### Troubleshooting Checklist\n"
                f"1. **Is the file too large?** Extremely large documents (e.g., hundreds of pages) may take longer to process.\n"
                f"2. **Is it a scanned document?** Scanned PDFs with complex images trigger local OCR fallback which is CPU intensive.\n"
                f"3. **System resources:** Close other intensive applications and try again."
            )
            self._apply_failed_conversion_ui(error_markdown, "Conversion timed out (>60s).")
            log_pipeline_event("conversion failed", "TIMEOUT", "Conversion timed out after 60 seconds.")
            
        except Exception as e:
            # Handle generic exceptions
            import traceback
            tb_str = traceback.format_exc()
            logger.error(f"Async conversion handler failed: {e}\n{tb_str}")
            
            # Build error MD
            err_md = [
                "# ⚠️ Document Conversion Failed",
                "",
                "The system encountered a critical error while trying to parse the selected file.",
                "",
                "### Error Diagnostics",
                f"* **Exception Type:** `{type(e).__name__}`",
                f"* **Exception Message:** {str(e)}",
                "",
                "### 🔍 Complete Traceback",
                "```python",
                tb_str,
                "```"
            ]
            error_markdown = "\n".join(err_md)
            self._apply_failed_conversion_ui(error_markdown, str(e))
            log_pipeline_event("conversion failed", "ERROR", f"{type(e).__name__}: {str(e)}")

    def _count_tokens(self, text: str) -> int:
        if not text:
            return 0
        try:
            encoding = tiktoken.get_encoding("cl100k_base")
            return len(encoding.encode(text, disallowed_special=()))
        except Exception:
            return max(1, len(text) // 4)

    def _write_benchmark_report(self, method: str, total_ms: float, size_chars: int, clean_tokens: int, benchmarks: dict):
        """Logs a highly-detailed structured benchmark telemetry report to logs/app.log and logs/performance.log."""
        file_name = os.path.basename(self.selected_file_path) if self.selected_file_path else "Unknown"
        
        report = (
            f"\n"
            f"============================================================\n"
            f"                   BENCHMARK METRICS REPORT                 \n"
            f"============================================================\n"
            f"File Target:       {file_name}\n"
            f"Content Size:      {size_chars} chars\n"
            f"Cleaned Tokens:    {clean_tokens}\n"
            f"Conversion Method: {method}\n"
            f"------------------------------------------------------------\n"
            f"STAGE TIMING BREAKDOWN:\n"
            f"  1. File Selection:         {benchmarks.get('file_selection', 0):.1f} ms\n"
            f"  2. PDF Opening:            {benchmarks.get('pdf_opening', 0):.1f} ms\n"
            f"  3. MarkItDown Init:        {benchmarks.get('markitdown_init', 0):.1f} ms\n"
            f"  4. MarkItDown Convert:     {benchmarks.get('markitdown_convert', 0):.1f} ms\n"
            f"  5. OCR Fallback:           {benchmarks.get('ocr_fallback', 0):.1f} ms\n"
            f"  6. Markdown Cleaning:      {benchmarks.get('cleaning', 0):.1f} ms\n"
            f"  7. Enhancement:            {benchmarks.get('enhancement', 0):.1f} ms\n"
            f"  8. Token Analytics:        {benchmarks.get('analytics', 0):.1f} ms\n"
            f"  9. Cache Operations:       {benchmarks.get('cache_ops', 0):.1f} ms\n"
            f"  10. UI Rendering:          {benchmarks.get('rendering', 0):.1f} ms\n"
            f"------------------------------------------------------------\n"
            f"TOTAL PROCESSING TIME:     {total_ms:.1f} ms ({total_ms/1000.0:.2f} seconds)\n"
            f"============================================================\n"
        )
        logger.info(report)
        try:
            os.makedirs("logs", exist_ok=True)
            with open("logs/performance.log", "a", encoding="utf-8") as pf:
                pf.write(report)
        except Exception as e:
            logger.error(f"Failed to write logs/performance.log: {str(e)}")

    def _assemble_workspace(self):
        # Two-column body layout split (Left 35% width, Right 65% width)
        body_row = ft.Row(
            spacing=24,  # Standard Spacing 24px
            controls=[
                ft.Container(content=self.file_selector, expand=35),
                ft.Container(content=self.workspace_container, expand=65)
            ],
            expand=True
        )

        # Main vertical shell layout
        main_layout = ft.Column(
            spacing=24,  # Standard Spacing 24px
            controls=[
                self.header,          # AppHeader
                body_row,             # 2-Column split workspace
                self.analytics_panel  # Floating bottom metric cards row
            ],
            expand=True
        )

        self.spacing = 0
        self.alignment = ft.MainAxisAlignment.START
        self.vertical_alignment = ft.CrossAxisAlignment.START
        self.expand = True
        self.controls = [main_layout]

    def update(self):
        """Safe update that catches and ignores errors when not yet attached to the page."""
        try:
            super().update()
        except (RuntimeError, AssertionError):
            pass

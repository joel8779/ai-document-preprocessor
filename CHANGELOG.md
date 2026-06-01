# Changelog

All notable changes to **AI Document Preprocessor** are documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [1.0.0] — 2025-06-01

### Added
- **Multi-format document conversion** — PDF, DOCX, PPTX, XLSX, HTML, TXT → Markdown
- **Three-panel preview workspace** — Raw, Clean, and Rendered Markdown tabs
- **AI-optimized markdown cleaning** — removes noise, normalises headers, fixes lists
- **Token counter** — real-time token usage display for LLM context budgeting
- **Smart export** — save to Downloads with auto-generated filename (`<name>_cleaned.md`)
- **Duplicate filename handling** — `resume_cleaned (1).md`, `(2).md`, etc.
- **Last-folder memory** — export dialog reopens in the previously used folder
- **Copy to clipboard** — one-click copy of raw or cleaned markdown
- **Open folder** — reveal export destination in Windows Explorer
- **Dark Neo Teal design** — glassmorphism cards, animated loading overlay
- **Standalone installer** — `AI-Document-Preprocessor-Setup.exe` with no Python required
- **Portable build** — single EXE with no installation needed
- **Startup splash screen** — "Initializing…" overlay replaces blank window
- **Global crash handler** — writes `logs/crash.log` and shows popup on unhandled exceptions
- **Pipeline logging** — `logs/startup.log` and `logs/conversion.log` beside the executable
- **Async conversion** — UI thread never blocks; 60-second timeout guard
- **Lazy initialisation** — heavy libraries load on first Convert click, not at startup
- **Extension-based file detection** — no ONNX model required for type detection
- **PDF native text extraction** — fast path via PyMuPDF before OCR fallback
- **GitHub Actions release workflow** — tag push triggers automated build + release

### Fixed
- Flet `Tab(text=…)` compatibility — migrated to `tab_content=ft.Text(…)` for Flet 0.21+
- Conversion deadlock in packaged EXE — eliminated ONNX/Magika threading conflict
- PyInstaller spec deletion during clean — spec files are now preserved across builds
- Log files written beside executable, not CWD, in windowed (console=False) builds

---

## [Unreleased]

_No unreleased changes at this time._

# Release Notes — v1.0.0

**Release Date:** June 1, 2025
**Release Title:** AI Document Preprocessor v1.0 — Initial Public Release

---

## 🚀 What's New

This is the **first public release** of AI Document Preprocessor — a local, privacy-first
desktop application that converts office documents into clean, LLM-ready Markdown.

---

## ✨ Features

### Document Conversion
| Format | Method |
|--------|--------|
| **PDF** | Native text extraction (PyMuPDF) with OCR fallback |
| **DOCX** | python-docx + mammoth for faithful structure extraction |
| **PPTX** | python-pptx slide-by-slide extraction |
| **XLSX** | openpyxl / pandas → Markdown table rendering |
| **HTML** | markitdown HTML parser |
| **TXT** | Direct passthrough with light cleaning |

### Workspace Preview
- **Raw tab** — original extracted Markdown
- **Clean tab** — AI-optimised, noise-removed Markdown
- **Rendered tab** — live Markdown preview with syntax highlighting

### LLM Optimisation
- Real-time token counter (tiktoken cl100k_base)
- Noise removal: headers, footers, page numbers, repeated whitespace
- List and heading normalisation
- Token reduction tracking (before → after)

### Export & Sharing
- **Export** — system save dialog, defaults to `~/Downloads`, pre-fills filename
- **Copy Markdown** — one-click clipboard copy of cleaned output
- **Open Folder** — reveal export location in Windows Explorer
- Duplicate file guard: `resume_cleaned (1).md`, `(2).md`, …
- Last-folder memory across sessions

### Desktop Experience
- Standalone installer — no Python required
- Portable EXE — run from USB drive
- Dark Neo Teal UI with glassmorphism design
- Startup splash screen ("Initializing…")
- Async conversion — UI never freezes
- 60-second timeout guard on conversion
- Global crash handler → `logs/crash.log` + popup dialog

### Privacy
- **100% local processing** — no data ever sent to external servers
- No API keys, no subscriptions, no telemetry

---

## 🐛 Bug Fixes

- Fixed Flet `Tab(text=…)` crash (incompatible with Flet 0.21+)
- Fixed conversion deadlock in PyInstaller EXE (ONNX/Magika threading)
- Fixed spec file deletion during build clean
- Fixed log files writing to wrong directory in windowed builds

---

## 📦 Downloads

| File | Description |
|------|-------------|
| `AI-Document-Preprocessor-Setup.exe` | Windows installer (recommended) |
| `AI-Document-Preprocessor-Portable.zip` | Portable — no installation needed |

---

## 💻 System Requirements

- Windows 10 / 11 (64-bit)
- 4 GB RAM recommended
- 500 MB disk space

---

## ⚠️ Known Limitations

- Windows only in v1.0 (macOS / Linux planned for v1.1)
- Scanned PDFs without embedded text require RapidOCR (bundled)
- Very large files (>50 MB) may take 10–30 seconds to convert
- XLSX rendering is flattened — complex merged cells may lose structure

---

## 🔮 What's Next

See [ROADMAP.md](ROADMAP.md) for planned features.

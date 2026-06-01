# Contributing to AI Document Preprocessor

Thank you for your interest in contributing! This document explains how to get started.

---

## 📋 Table of Contents

- [Code of Conduct](#code-of-conduct)
- [How to Contribute](#how-to-contribute)
- [Development Setup](#development-setup)
- [Project Structure](#project-structure)
- [Submitting Changes](#submitting-changes)
- [Reporting Bugs](#reporting-bugs)
- [Requesting Features](#requesting-features)

---

## Code of Conduct

Be respectful and constructive. We welcome contributors of all experience levels.

---

## How to Contribute

### Good First Issues

Look for issues labelled [`good first issue`](../../issues?q=label%3A%22good+first+issue%22) — these are specifically chosen for new contributors.

### Ways to Help

- 🐛 **Bug fixes** — fix open issues
- ✨ **New converters** — add support for new file formats
- 📖 **Documentation** — improve README, add examples
- 🌍 **Translations** — UI string localisation
- 🧪 **Tests** — add unit tests for conversion logic
- 🎨 **UI polish** — improve theme, animations, accessibility

---

## Development Setup

### Prerequisites

- Python 3.11+ (3.14 recommended)
- Git

### Steps

```bash
# 1. Fork and clone
git clone https://github.com/YOUR_USERNAME/ai-document-preprocessor.git
cd ai-document-preprocessor

# 2. Create virtual environment
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # macOS/Linux

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run in development mode
python app.py
```

---

## Project Structure

```
ai-document-preprocessor/
├── app.py                          # Entry point, splash, crash handler
├── installer.py                    # GUI installer wizard
├── requirements.txt
├── build_release.bat               # Full release build pipeline
├── AI-Document-Preprocessor.spec   # PyInstaller packaging spec
│
├── services/
│   ├── converter.py                # Format detection + conversion pipeline
│   ├── cleaner.py                  # Markdown cleaning & optimisation
│   ├── enhancer.py                 # Token counting, diagnostics
│   └── cache_manager.py            # Conversion result caching
│
├── ui/
│   ├── main_window.py              # Main orchestrator + async pipeline
│   ├── theme.py                    # Design tokens & colour palette
│   └── components/
│       ├── upload_panel.py         # File drop / browse panel
│       ├── preview_panel.py        # Raw/Clean/Rendered tab workspace
│       ├── loading_overlay.py      # Animated conversion overlay
│       └── ...
│
├── assets/                         # Icons, fonts
├── docs/
│   └── screenshots/                # UI screenshots for README
└── .github/
    └── workflows/
        └── release.yml             # GitHub Actions release workflow
```

---

## Submitting Changes

1. **Fork** the repository and create a feature branch:
   ```bash
   git checkout -b feature/my-new-converter
   ```

2. **Make your changes** following the existing code style.

3. **Test** your changes:
   ```bash
   python app.py          # Run in dev mode
   ```

4. **Commit** with a descriptive message:
   ```bash
   git commit -m "feat: add .epub converter via ebooklib"
   ```
   Follow [Conventional Commits](https://www.conventionalcommits.org/):
   - `feat:` — new feature
   - `fix:` — bug fix
   - `docs:` — documentation only
   - `refactor:` — code restructure without behaviour change
   - `chore:` — build/tooling changes

5. **Push** and open a Pull Request against `main`.

---

## Reporting Bugs

Open a [GitHub Issue](../../issues/new?template=bug_report.md) and include:

- OS version (Windows 10/11)
- File format that failed (PDF, DOCX, etc.)
- Error message or screenshot
- Contents of `logs/crash.log` if applicable

---

## Requesting Features

Open a [GitHub Issue](../../issues/new?template=feature_request.md) with the label `enhancement`.

Describe:
- **What** you want
- **Why** it's useful
- Any implementation ideas

---

## Adding a New Converter

1. Open `services/converter.py`
2. Add a new class inheriting from the base converter pattern:
   ```python
   class MyFormatConverter:
       def convert(self, file_path: str) -> str:
           # Return raw markdown string
           ...
   ```
3. Register the extension in `CONVERTER_MAP` inside `MarkdownConverterService`
4. Test with a real file
5. Submit a PR

---

Thank you for contributing! 🎉

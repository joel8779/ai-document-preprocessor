# -*- mode: python ; coding: utf-8 -*-
# AI Document Preprocessor - PyInstaller Spec File
# Auto-restored: includes Magika assets, MarkItDown, Flet, PyMuPDF, tiktoken
from PyInstaller.utils.hooks import collect_all, collect_data_files

# ── Core source directories ────────────────────────────────────────────────
datas    = [('services', 'services'), ('ui', 'ui'), ('assets', 'assets')]
binaries = []
hiddenimports = []

# ── Mandatory runtime packages ─────────────────────────────────────────────
for pkg in ['tiktoken', 'flet', 'pymupdf', 'markitdown']:
    tmp = collect_all(pkg)
    datas         += tmp[0]
    binaries      += tmp[1]
    hiddenimports += tmp[2]

# ── Optional office / analytics packages (skip gracefully if absent) ───────
for pkg in ['docx', 'pptx', 'openpyxl', 'pandas', 'onnxruntime', 'mammoth',
            'rapidocr_onnxruntime']:
    try:
        tmp = collect_all(pkg)
        datas         += tmp[0]
        binaries      += tmp[1]
        hiddenimports += tmp[2]
    except Exception:
        pass

# ── Magika: bundle model assets + Python data files ───────────────────────
# We collect magika data files (models, configs, ONNX weights) so the
# *file-system validation* in app.py passes even in a frozen bundle.
# At runtime the Magika engine itself is STUBBED in services/converter.py
# (_get_markitdown) so ONNX never actually loads — zero deadlock risk.
try:
    datas += collect_data_files('magika', include_py_files=True)
    tmp    = collect_all('magika')
    binaries      += tmp[1]
    hiddenimports += tmp[2]
except Exception:
    pass

# ── Analysis ───────────────────────────────────────────────────────────────
a = Analysis(
    ['app.py'],
    pathex=[],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='AI-Document-Preprocessor',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    # console=False → pure windowed desktop app, no terminal window.
    # All diagnostics are written to logs/startup.log, logs/conversion.log,
    # and logs/crash.log via log_pipeline_event() in app.py / converter.py.
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=['icon.ico'],
)

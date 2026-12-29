# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    [SPECPATH + '/installer.py'],
    pathex=[SPECPATH],
    binaries=[],
    datas=[(SPECPATH + '/installer.html', '.'), (SPECPATH + '/dil.js', '.'), (SPECPATH + '/icon.png', '.'), ('payload.zip', '.')],
    hiddenimports=['ortak', 'winframe'],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=['PySide6', 'PyQt5', 'PyQt6', 'torch', 'matplotlib', 'tkinter', 'onnxruntime', 'numpy', 'PIL', 'cefpython3', 'gi'],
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
    name='Arka Plan Silici Kurulum',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    version=SPECPATH + '/surum.txt',
    icon=[SPECPATH + '/app.ico'],
)

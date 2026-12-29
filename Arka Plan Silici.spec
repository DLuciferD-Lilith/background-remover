# -*- mode: python ; coding: utf-8 -*-
from PyInstaller.utils.hooks import collect_dynamic_libs

binaries = []
binaries += collect_dynamic_libs('onnxruntime')


a = Analysis(
    [SPECPATH + '/app.py'],
    pathex=[SPECPATH],
    binaries=binaries,
    datas=[(SPECPATH + '/editor.html', '.'), (SPECPATH + '/dil.js', '.'), (SPECPATH + '/kaldir.html', '.'), (SPECPATH + '/icon.png', '.'), (SPECPATH + '/birefnet_lite.onnx', '.')],
    hiddenimports=['ortak', 'ai', 'winframe'],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=['PySide6', 'PyQt5', 'PyQt6', 'torch', 'matplotlib', 'tkinter', 'onnx', 'cefpython3', 'gi'],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='Arka Plan Silici',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    version=SPECPATH + '/surum.txt',
    icon=[SPECPATH + '/app.ico'],
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name='Arka Plan Silici',
)

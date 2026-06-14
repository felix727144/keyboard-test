# -*- mode: python ; coding: utf-8 -*-

from PyInstaller.utils.hooks import collect_submodules

# Collect all pynput submodules to handle dynamic imports
pynput_hiddenimports = collect_submodules('pynput')

a = Analysis(
    ['keyboard_tester.py'],
    pathex=[],
    binaries=[
        ('C:/Tools/miniconda3/Library/bin/tcl86t.dll', '.'),
        ('C:/Tools/miniconda3/Library/bin/tk86t.dll', '.'),
        ('C:/Tools/miniconda3/Library/bin/ffi.dll', '.'),
    ],
    datas=[],
    hiddenimports=pynput_hiddenimports + ['six', 'six.moves', 'six.moves.queue'],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=['runtime_hook_pynput.py'],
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
    name='KeyboardTester',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)

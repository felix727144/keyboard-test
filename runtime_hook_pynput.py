"""PyInstaller runtime hook: pre-import pynput platform backends."""
import sys

for name in [
    'pynput._util.win32', 'pynput._util.win32_vks',
    'pynput._util.darwin', 'pynput._util.darwin_vks',
    'pynput._util.xorg', 'pynput._util.uinput',
    'pynput.keyboard._base', 'pynput.keyboard._win32',
    'pynput.keyboard._darwin', 'pynput.keyboard._xorg',
    'pynput.keyboard._uinput', 'pynput.keyboard._dummy',
    'pynput.mouse._base', 'pynput.mouse._win32',
    'pynput.mouse._darwin', 'pynput.mouse._xorg', 'pynput.mouse._dummy',
    'pynput._info',
]:
    try:
        __import__(name)
    except Exception:
        pass

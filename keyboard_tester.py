#!/usr/bin/env python3
"""Keyboard Tester - Visual keyboard with key press counting."""

import tkinter as tk
from tkinter import ttk
from pynput import keyboard as pynput_keyboard
import queue
import threading


class KeyboardTester:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Keyboard Tester")
        self.root.resizable(False, False)

        self.key_counts = {}
        self.key_labels = {}
        self.key_bg_cache = {}
        self.current_pressed = set()

        self.event_queue = queue.Queue()

        self._build_ui()
        self.root.update_idletasks()
        self.root.geometry(f"{self.root.winfo_reqwidth()}x{self.root.winfo_reqheight()}")

        self.listener = pynput_keyboard.Listener(
            on_press=self._on_press, on_release=self._on_release
        )
        self.listener.start()

        self._poll_queue()

        self.root.protocol("WM_DELETE_WINDOW", self._on_close)
        self.root.mainloop()

    # ── key layout definition ──────────────────────────────────────

    @staticmethod
    def _key_map():
        """Returns list of rows, each row is list of (display_label, pynput_id, width)."""
        G = "gray85"  # default background
        W = 5          # normal key width in chars
        W2 = 7         # wider key
        W3 = 10        # extra wide
        WG = 1         # gap
        return [
            # ── row 0: Esc + F-keys + indicators ──
            [
                ("Esc", "esc", W),
                (None, None, WG),
                ("F1", "f1", W), ("F2", "f2", W), ("F3", "f3", W), ("F4", "f4", W),
                (None, None, WG),
                ("F5", "f5", W), ("F6", "f6", W), ("F7", "f7", W), ("F8", "f8", W),
                (None, None, WG),
                ("F9", "f9", W), ("F10", "f10", W), ("F11", "f11", W), ("F12", "f12", W),
                (None, None, WG),
                ("PrtSc", "print_screen", W2),
                ("ScrLk", "scroll_lock", W2),
                ("Pause", "pause", W2),
            ],
            # ── row 1: grave + numbers + backspace ──
            [
                ("~\n`", "grave", W),
                ("1", "1", W), ("2", "2", W), ("3", "3", W), ("4", "4", W),
                ("5", "5", W), ("6", "6", W), ("7", "7", W), ("8", "8", W),
                ("9", "9", W), ("0", "0", W),
                ("-", "-", W), ("=", "=", W),
                ("Bksp", "backspace", W3),
                (None, None, WG),
                ("Ins", "insert", W2), ("Home", "home", W2), ("PgUp", "page_up", W2),
            ],
            # ── row 2: tab + letters (top row) + brackets + backslash ──
            [
                ("Tab", "tab", W2),
                ("Q", "q", W), ("W", "w", W), ("E", "e", W), ("R", "r", W),
                ("T", "t", W), ("Y", "y", W), ("U", "u", W), ("I", "i", W),
                ("O", "o", W), ("P", "p", W),
                ("[", "[", W), ("]", "]", W), ("\\", "\\", W2),
                (None, None, WG),
                ("Del", "delete", W2), ("End", "end", W2), ("PgDn", "page_down", W2),
            ],
            # ── row 3: caps + home row + enter ──
            [
                ("Caps", "caps_lock", W3),
                ("A", "a", W), ("S", "s", W), ("D", "d", W), ("F", "f", W),
                ("G", "g", W), ("H", "h", W), ("J", "j", W), ("K", "k", W),
                ("L", "l", W),
                (";", ";", W), ("'", "'", W),
                ("Enter", "enter", W3),
            ],
            # ── row 4: lshift + bottom row + rshift ──
            [
                ("Shift", "shift_l", W3),
                ("Z", "z", W), ("X", "x", W), ("C", "c", W), ("V", "v", W),
                ("B", "b", W), ("N", "n", W), ("M", "m", W),
                (",", ",", W), (".", ".", W), ("/", "/", W),
                ("Shift", "shift_r", W3),
                (None, None, WG),
                ("\u2191", "up", W2),
            ],
            # ── row 5: modifiers + space ──
            [
                ("Ctrl", "ctrl_l", W2),
                ("Win", "cmd_l", W2),
                ("Alt", "alt_l", W2),
                ("Space", "space", 30),
                ("Alt", "alt_r", W2),
                ("Win", "cmd_r", W2),
                ("Menu", "menu", W2),
                ("Ctrl", "ctrl_r", W2),
                (None, None, WG),
                ("\u2190", "left", W2),
                ("\u2193", "down", W2),
                ("\u2192", "right", W2),
            ],
        ]

    # ── pynput → internal id mapping ───────────────────────────────

    _PYNPUT_MAP = {
        pynput_keyboard.Key.esc: "esc",
        pynput_keyboard.Key.f1: "f1", pynput_keyboard.Key.f2: "f2",
        pynput_keyboard.Key.f3: "f3", pynput_keyboard.Key.f4: "f4",
        pynput_keyboard.Key.f5: "f5", pynput_keyboard.Key.f6: "f6",
        pynput_keyboard.Key.f7: "f7", pynput_keyboard.Key.f8: "f8",
        pynput_keyboard.Key.f9: "f9", pynput_keyboard.Key.f10: "f10",
        pynput_keyboard.Key.f11: "f11", pynput_keyboard.Key.f12: "f12",
        pynput_keyboard.Key.print_screen: "print_screen",
        pynput_keyboard.Key.scroll_lock: "scroll_lock",
        pynput_keyboard.Key.pause: "pause",
        pynput_keyboard.Key.backspace: "backspace",
        pynput_keyboard.Key.insert: "insert",
        pynput_keyboard.Key.home: "home",
        pynput_keyboard.Key.page_up: "page_up",
        pynput_keyboard.Key.delete: "delete",
        pynput_keyboard.Key.end: "end",
        pynput_keyboard.Key.page_down: "page_down",
        pynput_keyboard.Key.tab: "tab",
        pynput_keyboard.Key.caps_lock: "caps_lock",
        pynput_keyboard.Key.enter: "enter",
        pynput_keyboard.Key.shift_l: "shift_l",
        pynput_keyboard.Key.shift_r: "shift_r",
        pynput_keyboard.Key.ctrl_l: "ctrl_l",
        pynput_keyboard.Key.ctrl_r: "ctrl_r",
        pynput_keyboard.Key.cmd_l: "cmd_l",
        pynput_keyboard.Key.cmd_r: "cmd_r",
        pynput_keyboard.Key.alt_l: "alt_l",
        pynput_keyboard.Key.alt_r: "alt_r",
        pynput_keyboard.Key.menu: "menu",
        pynput_keyboard.Key.space: "space",
        pynput_keyboard.Key.up: "up",
        pynput_keyboard.Key.down: "down",
        pynput_keyboard.Key.left: "left",
        pynput_keyboard.Key.right: "right",
        pynput_keyboard.Key.shift: "shift_l",
        pynput_keyboard.Key.ctrl: "ctrl_l",
        pynput_keyboard.Key.alt: "alt_l",
        pynput_keyboard.Key.cmd: "cmd_l",
    }

    @staticmethod
    def _key_to_id(key):
        """Convert pynput key to internal string id."""
        if hasattr(key, "char") and key.char is not None:
            ch = key.char
            if "a" <= ch <= "z":
                return ch
            if "0" <= ch <= "9":
                return ch
            # punctuation etc.
            non_char_map = {"`": "grave"}
            return non_char_map.get(ch, ch)
        if key in KeyboardTester._PYNPUT_MAP:
            return KeyboardTester._PYNPUT_MAP[key]
        return str(key)

    # ── UI construction ────────────────────────────────────────────

    def _build_ui(self):
        main = tk.Frame(self.root, padx=6, pady=6)
        main.pack()

        # Stats bar at top
        stats_frame = tk.Frame(main)
        stats_frame.pack(fill=tk.X, pady=(0, 6))

        self.stats_label = tk.Label(
            stats_frame,
            text="Total key presses: 0  |  Active keys: 0",
            font=("Segoe UI", 10, "bold"),
            fg="#333",
        )
        self.stats_label.pack(side=tk.LEFT)

        tk.Button(
            stats_frame, text="Reset Counts", command=self._reset_counts,
            font=("Segoe UI", 9),
        ).pack(side=tk.RIGHT, padx=4)

        # Keyboard canvas
        key_frame = tk.Frame(main)
        key_frame.pack()

        self.key_labels = {}
        for row_idx, row in enumerate(self._key_map()):
            row_frame = tk.Frame(key_frame)
            row_frame.pack(pady=1)
            for display, key_id, width in row:
                if display is None:
                    # gap
                    tk.Frame(row_frame, width=width * 4).pack(side=tk.LEFT, padx=1)
                    continue
                lbl = tk.Label(
                    row_frame,
                    text=display,
                    width=width,
                    height=2,
                    relief=tk.RAISED,
                    borderwidth=1,
                    font=("Segoe UI", 8),
                    bg="#e0e0e0",
                    fg="#333",
                    anchor=tk.CENTER,
                )
                lbl.pack(side=tk.LEFT, padx=1, pady=1)
                self.key_labels[key_id] = lbl
                self.key_bg_cache[key_id] = "#e0e0e0"

        # Hover label for current pressed key
        self.pressed_label = tk.Label(
            main,
            text="Press any key...",
            font=("Segoe UI", 9),
            fg="#666",
            pady=4,
        )
        self.pressed_label.pack()

    # ── event handling ─────────────────────────────────────────────

    def _on_press(self, key):
        key_id = self._key_to_id(key)
        self.event_queue.put(("press", key_id))

    def _on_release(self, key):
        key_id = self._key_to_id(key)
        self.event_queue.put(("release", key_id))

    def _poll_queue(self):
        processed = 0
        while True:
            try:
                evt, key_id = self.event_queue.get_nowait()
                processed += 1
                if evt == "press":
                    self._handle_press(key_id)
                elif evt == "release":
                    self._handle_release(key_id)
            except queue.Empty:
                break
        if processed == 0:
            # release all currently pressed when no events arrive
            released = set()
            for kid in self.current_pressed:
                if kid in self.key_labels:
                    lbl = self.key_labels[kid]
                    lbl.config(bg=self.key_bg_cache.get(kid, "#e0e0e0"))
                    released.add(kid)
            self.current_pressed -= released

        self.root.after(20, self._poll_queue)

    def _handle_press(self, key_id):
        if key_id not in self.key_labels:
            return

        self.key_counts[key_id] = self.key_counts.get(key_id, 0) + 1
        lbl = self.key_labels[key_id]
        self.key_bg_cache[key_id] = lbl.cget("bg")

        count = self.key_counts[key_id]
        display = self._get_display_text(key_id, count)
        lbl.config(bg="#4caf50", fg="white", text=display)

        self.current_pressed.add(key_id)

        total = sum(self.key_counts.values())
        self.stats_label.config(
            text=f"Total key presses: {total}  |  Active keys: {len(self.current_pressed)}"
        )
        self.pressed_label.config(text=f"  Pressed: {self._get_display_name(key_id)} ({count} times)")

    def _handle_release(self, key_id):
        if key_id not in self.key_labels:
            return
        self.current_pressed.discard(key_id)
        lbl = self.key_labels[key_id]
        count = self.key_counts.get(key_id, 0)
        display = self._get_display_text(key_id, count)
        lbl.config(bg=self.key_bg_cache.get(key_id, "#e0e0e0"), fg="#333", text=display)

        total = sum(self.key_counts.values())
        self.stats_label.config(
            text=f"Total key presses: {total}  |  Active keys: {len(self.current_pressed)}"
        )

    @staticmethod
    def _get_display_name(key_id):
        display_names = {
            "esc": "Esc", "f1": "F1", "f2": "F2", "f3": "F3", "f4": "F4",
            "f5": "F5", "f6": "F6", "f7": "F7", "f8": "F8",
            "f9": "F9", "f10": "F10", "f11": "F11", "f12": "F12",
            "print_screen": "PrtSc", "scroll_lock": "ScrLk", "pause": "Pause",
            "grave": "`", "backspace": "Backspace",
            "insert": "Ins", "home": "Home", "page_up": "PgUp",
            "delete": "Del", "end": "End", "page_down": "PgDn",
            "tab": "Tab", "caps_lock": "Caps Lock", "enter": "Enter",
            "shift_l": "LShift", "shift_r": "RShift",
            "ctrl_l": "LCtrl", "ctrl_r": "RCtrl",
            "cmd_l": "LWin", "cmd_r": "RWin",
            "alt_l": "LAlt", "alt_r": "RAlt",
            "menu": "Menu", "space": "Space",
            "up": "Up", "down": "Down", "left": "Left", "right": "Right",
        }
        return display_names.get(key_id, key_id.upper())

    @staticmethod
    def _get_display_text(key_id, count):
        """Return display text including count."""
        base_names = {
            "esc": "Esc", "f1": "F1", "f2": "F2", "f3": "F3", "f4": "F4",
            "f5": "F5", "f6": "F6", "f7": "F7", "f8": "F8",
            "f9": "F9", "f10": "F10", "f11": "F11", "f12": "F12",
            "print_screen": "PrtSc", "scroll_lock": "ScrLk", "pause": "Pause",
            "grave": "`", "backspace": "Bksp",
            "insert": "Ins", "home": "Home", "page_up": "PgUp",
            "delete": "Del", "end": "End", "page_down": "PgDn",
            "tab": "Tab", "caps_lock": "Caps", "enter": "Enter",
            "shift_l": "Shift", "shift_r": "Shift",
            "ctrl_l": "Ctrl", "ctrl_r": "Ctrl",
            "cmd_l": "Win", "cmd_r": "Win",
            "alt_l": "Alt", "alt_r": "Alt",
            "menu": "Menu", "space": "Space",
            "up": "\u2191", "down": "\u2193", "left": "\u2190", "right": "\u2192",
        }
        base = base_names.get(key_id, key_id.upper())
        if count > 0:
            return f"{base}\n{count}"
        return base

    # ── reset ──────────────────────────────────────────────────────

    def _reset_counts(self):
        self.key_counts.clear()
        for key_id, lbl in self.key_labels.items():
            display = self._get_display_text(key_id, 0)
            lbl.config(bg="#e0e0e0", fg="#333", text=display)
            self.key_bg_cache[key_id] = "#e0e0e0"
        self.stats_label.config(text="Total key presses: 0  |  Active keys: 0")
        self.pressed_label.config(text="Press any key...")
        self.current_pressed.clear()

    # ── close ──────────────────────────────────────────────────────

    def _on_close(self):
        self.listener.stop()
        self.root.destroy()


if __name__ == "__main__":
    KeyboardTester()

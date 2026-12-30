"""Flicker-free double-buffered ANSI terminal renderer for Linux & macOS."""

from __future__ import annotations

import os
import select
import shutil
import signal
import sys
import termios
import tty
from typing import Optional, Tuple

Color = Tuple[int, int, int]  # (R, G, B)


def detect_color_mode() -> str:
    """Detect best supported terminal color mode: truecolor, 256, 16, or none."""
    if os.environ.get("NO_COLOR") is not None:
        return "none"
    colorterm = os.environ.get("COLORTERM", "").lower()
    if colorterm in ("truecolor", "24bit"):
        return "truecolor"
    term = os.environ.get("TERM", "").lower()
    if "256color" in term or "kitty" in term or "alacritty" in term or "ghostty" in term or "wezterm" in term:
        return "truecolor" if term != "xterm-256color" else "256"
    if term in ("dumb", ""):
        return "none"
    return "256"


def _rgb_to_256(r: int, g: int, b: int) -> int:
    """Convert 24-bit RGB to nearest xterm-256 color index."""
    if r == g == b:
        if r < 8:
            return 16
        if r > 248:
            return 231
        return round(((r - 8) / 247) * 24) + 232
    ri = round(r / 255 * 5)
    gi = round(g / 255 * 5)
    bi = round(b / 255 * 5)
    return 16 + 36 * ri + 6 * gi + bi


def _rgb_to_16(r: int, g: int, b: int) -> int:
    """Convert 24-bit RGB to ANSI 16-color foreground code (30-37, 90-97)."""
    bright = max(r, g, b) > 150
    hr = r > 110
    hg = g > 110
    hb = b > 110
    idx = (1 if hr else 0) | (2 if hg else 0) | (4 if hb else 0)
    return (90 if bright else 30) + idx


class Canvas:
    """2D character + color framebuffer with clipping and lighting support."""

    __slots__ = ("width", "height", "chars", "fgs", "bgs", "bolds", "shake_x", "shake_y", "flash_rgb")

    def __init__(self, width: int, height: int) -> None:
        self.width = max(20, width)
        self.height = max(10, height)
        size = self.width * self.height
        self.chars: list[str] = [" "] * size
        self.fgs: list[Optional[Color]] = [None] * size
        self.bgs: list[Optional[Color]] = [None] * size
        self.bolds: list[bool] = [False] * size
        self.shake_x: int = 0
        self.shake_y: int = 0
        self.flash_rgb: Optional[Color] = None

    def clear(self, bg: Optional[Color] = None) -> None:
        size = self.width * self.height
        self.chars = [" "] * size
        self.fgs = [None] * size
        self.bgs = [bg] * size
        self.bolds = [False] * size
        self.shake_x = 0
        self.shake_y = 0
        self.flash_rgb = None

    def put(
        self,
        x: int,
        y: int,
        ch: str,
        fg: Optional[Color] = None,
        bg: Optional[Color] = None,
        bold: bool = False,
        apply_shake: bool = True,
    ) -> None:
        if apply_shake:
            x += self.shake_x
            y += self.shake_y
        if 0 <= x < self.width and 0 <= y < self.height and ch:
            idx = y * self.width + x
            self.chars[idx] = ch[0]
            if fg is not None:
                self.fgs[idx] = fg
            if bg is not None:
                self.bgs[idx] = bg
            self.bolds[idx] = bold

    def put_str(
        self,
        x: int,
        y: int,
        text: str,
        fg: Optional[Color] = None,
        bg: Optional[Color] = None,
        bold: bool = False,
        transparent_space: bool = True,
        apply_shake: bool = True,
    ) -> None:
        if apply_shake:
            x += self.shake_x
            y += self.shake_y
        if y < 0 or y >= self.height:
            return
        row_offset = y * self.width
        w = self.width
        for i, ch in enumerate(text):
            if transparent_space and ch == " ":
                continue
            px = x + i
            if 0 <= px < w:
                idx = row_offset + px
                self.chars[idx] = ch
                if fg is not None:
                    self.fgs[idx] = fg
                if bg is not None:
                    self.bgs[idx] = bg
                self.bolds[idx] = bold

    def draw_sprite(
        self,
        x: int,
        y: int,
        lines: list[str],
        color_map: dict[str, tuple[Color, bool]],
        default_fg: Color = (220, 225, 235),
        default_bold: bool = False,
        transparent: str = " ",
        apply_shake: bool = True,
    ) -> None:
        """Draw multi-line ASCII art with per-character color & bold mapping."""
        for dy, line in enumerate(lines):
            py = y + dy + (self.shake_y if apply_shake else 0)
            if py < 0 or py >= self.height:
                continue
            row_offset = py * self.width
            base_x = x + (self.shake_x if apply_shake else 0)
            w = self.width
            for dx, ch in enumerate(line):
                if ch == transparent:
                    continue
                px = base_x + dx
                if 0 <= px < w:
                    idx = row_offset + px
                    self.chars[idx] = ch
                    if ch in color_map:
                        fg, bold = color_map[ch]
                        self.fgs[idx] = fg
                        self.bolds[idx] = bold
                    else:
                        self.fgs[idx] = default_fg
                        self.bolds[idx] = default_bold

    def fill_rect(
        self,
        x: int,
        y: int,
        w: int,
        h: int,
        ch: str = " ",
        fg: Optional[Color] = None,
        bg: Optional[Color] = None,
    ) -> None:
        for row in range(max(0, y), min(self.height, y + h)):
            row_offset = row * self.width
            for col in range(max(0, x), min(self.width, x + w)):
                idx = row_offset + col
                self.chars[idx] = ch
                if fg is not None:
                    self.fgs[idx] = fg
                if bg is not None:
                    self.bgs[idx] = bg
                self.bolds[idx] = False


class TerminalRenderer:
    """Manages alternate screen buffer, raw input, resize signals, and fast ANSI output."""

    def __init__(self, color_mode: Optional[str] = None) -> None:
        self.color_mode = color_mode or detect_color_mode()
        self._old_termios = None
        self._active = False
        self.resized = False
        self.width, self.height = self._query_size()

    def _query_size(self) -> Tuple[int, int]:
        sz = shutil.get_terminal_size((100, 32))
        return max(40, sz.columns), max(16, sz.lines)

    def _handle_winch(self, _signum: int, _frame: object) -> None:
        self.width, self.height = self._query_size()
        self.resized = True

    def enter(self) -> None:
        if self._active:
            return
        self._active = True
        if sys.stdin.isatty():
            self._old_termios = termios.tcgetattr(sys.stdin.fileno())
            tty.setcbreak(sys.stdin.fileno())
        if hasattr(signal, "SIGWINCH"):
            signal.signal(signal.SIGWINCH, self._handle_winch)
        # Switch to alternate screen, hide cursor, clear screen
        sys.stdout.write("\x1b[?1049h\x1b[?25l\x1b[2J\x1b[H")
        sys.stdout.flush()

    def exit(self) -> None:
        if not self._active:
            return
        self._active = False
        if self._old_termios is not None and sys.stdin.isatty():
            try:
                termios.tcsetattr(sys.stdin.fileno(), termios.TCSADRAIN, self._old_termios)
            except termios.error:
                pass
            self._old_termios = None
        # Reset colors, show cursor, restore main screen buffer
        sys.stdout.write("\x1b[0m\x1b[?25h\x1b[?1049l")
        sys.stdout.flush()

    def poll_key(self) -> Optional[str]:
        """Non-blocking single keypress read."""
        if not sys.stdin.isatty():
            return None
        try:
            r, _, _ = select.select([sys.stdin], [], [], 0)
            if r:
                return os.read(sys.stdin.fileno(), 1).decode("utf-8", errors="ignore")
        except (OSError, ValueError):
            pass
        return None

    def render(self, canvas: Canvas) -> None:
        """Flush the entire canvas in one synchronized ANSI write."""
        out: list[str] = ["\x1b[?2026h\x1b[H"]  # Begin synchronized update + home cursor
        w = canvas.width
        h = canvas.height
        chars = canvas.chars
        fgs = canvas.fgs
        bgs = canvas.bgs
        bolds = canvas.bolds
        flash = canvas.flash_rgb
        mode = self.color_mode

        last_fg: Optional[Color] = None
        last_bg: Optional[Color] = None
        last_bold: bool = False
        out.append("\x1b[0m")

        for y in range(h):
            row_start = y * w
            if y > 0:
                out.append("\r\n")
            for x in range(w):
                idx = row_start + x
                ch = chars[idx]
                fg = fgs[idx]
                bg = bgs[idx]
                bold = bolds[idx]

                if flash is not None:
                    # Blend or override lighting during lightning / impact flash
                    if bg is None:
                        bg = flash
                    else:
                        bg = (
                            min(255, bg[0] + flash[0] // 2),
                            min(255, bg[1] + flash[1] // 2),
                            min(255, bg[2] + flash[2] // 2),
                        )

                if mode == "none":
                    out.append(ch)
                    continue

                if fg != last_fg or bg != last_bg or bold != last_bold:
                    codes: list[str] = []
                    if bold != last_bold:
                        codes.append("1" if bold else "22")
                        last_bold = bold
                    if fg != last_fg:
                        if fg is None:
                            codes.append("39")
                        elif mode == "truecolor":
                            codes.append(f"38;2;{fg[0]};{fg[1]};{fg[2]}")
                        elif mode == "256":
                            codes.append(f"38;5;{_rgb_to_256(*fg)}")
                        else:
                            codes.append(str(_rgb_to_16(*fg)))
                        last_fg = fg
                    if bg != last_bg:
                        if bg is None:
                            codes.append("49")
                        elif mode == "truecolor":
                            codes.append(f"48;2;{bg[0]};{bg[1]};{bg[2]}")
                        elif mode == "256":
                            codes.append(f"48;5;{_rgb_to_256(*bg)}")
                        else:
                            codes.append(str(_rgb_to_16(*bg) + 10))
                        last_bg = bg
                    if codes:
                        out.append(f"\x1b[{';'.join(codes)}m")

                out.append(ch)

        out.append("\x1b[0m\x1b[?2026l")  # Reset attributes + end synchronized update
        sys.stdout.write("".join(out))
        sys.stdout.flush()

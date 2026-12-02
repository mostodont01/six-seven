"""`67`: two hands doing the 6-7 juggle in your terminal."""

import argparse
import curses
import locale
import time

from . import __version__
from .anim import frame

FPS = 30

# id -> (r, g, b) in 0-1000 for curses, plus a basic-8 fallback.
PALETTE = {
    1: ((1000, 0, 800), curses.COLOR_MAGENTA),
    2: ((0, 940, 1000), curses.COLOR_CYAN),
    3: ((470, 1000, 0), curses.COLOR_GREEN),
    4: ((1000, 900, 0), curses.COLOR_YELLOW),
    5: ((600, 0, 1000), curses.COLOR_BLUE),
    6: ((1000, 240, 0), curses.COLOR_RED),
    7: ((1000, 850, 700), curses.COLOR_WHITE),
    8: ((1000, 1000, 1000), curses.COLOR_WHITE),
}


def parse_args(argv=None):
    p = argparse.ArgumentParser(prog="67", description="Six seven. In your terminal.")
    p.add_argument("-d", "--duration", type=float, default=5.0,
                   help="seconds to run (default 5)")
    p.add_argument("-f", "--forever", action="store_true",
                   help="run until q / Esc / Ctrl+C")
    p.add_argument("-a", "--ascii", action="store_true",
                   help="ASCII only (automatic on non-UTF-8 terminals)")
    p.add_argument("--no-color", action="store_true", help="no colours")
    p.add_argument("-V", "--version", action="version", version=f"67 {__version__}")
    return p.parse_args(argv)


def _init_colors(no_color: bool) -> dict[int, int]:
    attrs = {i: curses.A_BOLD for i in PALETTE}
    if no_color or not curses.has_colors():
        return attrs
    curses.start_color()
    try:
        curses.use_default_colors()
        bg = -1
    except curses.error:
        bg = curses.COLOR_BLACK
    custom = curses.can_change_color() and curses.COLORS >= 256
    for i, (rgb, basic) in PALETTE.items():
        fg = basic
        if custom:
            fg = 200 + i
            try:
                curses.init_color(fg, *rgb)
            except curses.error:
                fg = basic
        curses.init_pair(i, fg, bg)
        attrs[i] = curses.color_pair(i) | curses.A_BOLD
    return attrs


def _put(scr, y, x, text, attr):
    h, w = scr.getmaxyx()
    if y < 0 or y >= h:
        return
    if x < 0:
        text, x = text[-x:], 0
    text = text[: max(0, w - x - (1 if y == h - 1 else 0))]
    if text:
        try:
            scr.addstr(y, x, text, attr)
        except curses.error:
            pass


def run(scr, args) -> None:
    curses.curs_set(0)
    scr.nodelay(True)
    attrs = _init_colors(args.no_color)
    ascii_only = args.ascii or "utf" not in (locale.getpreferredencoding() or "").lower()
    start = time.monotonic()
    while True:
        t = time.monotonic() - start
        if not args.forever and t >= args.duration:
            return
        key = scr.getch()
        if key in (ord("q"), 27):
            return
        h, w = scr.getmaxyx()
        scr.erase()
        for y, x, text, color in frame(t, w, h, ascii_only):
            _put(scr, y, x, text, attrs[color])
        scr.refresh()
        time.sleep(1 / FPS)


def main(argv=None) -> int:
    args = parse_args(argv)
    locale.setlocale(locale.LC_ALL, "")
    try:
        curses.wrapper(run, args)
    except KeyboardInterrupt:
        pass
    return 0

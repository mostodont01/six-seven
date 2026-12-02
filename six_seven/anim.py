"""The 6-7 animation as pure functions: time + screen size -> things to draw.

No curses in here, so it's easy to test.
"""

import math

# Open hand, palm towards the viewer. The right hand is the mirror image.
HAND = [
    "   _.-._    ",
    "  | | | |_  ",
    "  | | | | | ",
    "  | | | | | ",
    "/\\|       | ",
    "\\ \\       / ",
    " \\        / ",
    "  \\      /  ",
    "   |    |   ",
]

_MIRROR = str.maketrans("/\\()<>", "\\/)(><")


def mirror(lines: list[str]) -> list[str]:
    return [line[::-1].translate(_MIRROR) for line in lines]


LEFT_HAND = HAND
RIGHT_HAND = mirror(HAND)

BIG = {
    "6": [
        " ████ ",
        "██    ",
        "█████ ",
        "██  ██",
        "██  ██",
        " ████ ",
    ],
    "7": [
        "██████",
        "    ██",
        "   ██ ",
        "  ██  ",
        " ██   ",
        " ██   ",
    ],
}

# Colour ids (the curses side maps them to real colours).
RAVE = [1, 2, 3, 4, 5, 6]  # magenta, cyan, lime, yellow, violet, orange
HAND_COLOR = 7
TEXT_COLOR = 8

BEAT_HZ = 1.6  # up-down juggles per second
CAPTIONS = ["SIX", "SEVEN", "SIX SEVEN", "6 7", "SIIIX SEVEEEN"]


def big(ch: str, ascii_only: bool = False) -> list[str]:
    rows = BIG[ch]
    return [r.replace("█", "#") for r in rows] if ascii_only else rows


def bob(t: float, amp: int) -> int:
    """Vertical offset of the left hand at time t (the right one is -bob)."""
    return round(amp * math.sin(2 * math.pi * BEAT_HZ * t))


def frame(t: float, w: int, h: int, ascii_only: bool = False):
    """Everything to draw at time t on a w x h screen.

    Returns a list of (y, x, text, color_id). Pieces may hang off the screen;
    the caller clips them.
    """
    hand_h = len(HAND)
    digit_h = len(BIG["6"])
    block_h = digit_h + 1 + hand_h  # digit, gap, hand
    spare = max(0, h - block_h - 2)  # 2 rows for the caption
    amp = min(3, spare // 2)

    top = max(0, (h - block_h - 2) // 2)
    cx = w // 2
    half_gap = max(8, min(14, w // 5))
    left_x = cx - half_gap - len(HAND[0]) // 2
    right_x = cx + half_gap - len(HAND[0]) // 2

    dy = bob(t, amp)
    beat = int(t * BEAT_HZ * 2)  # colour changes twice per juggle
    c6 = RAVE[beat % len(RAVE)]
    c7 = RAVE[(beat + 3) % len(RAVE)]

    out = []
    for hand_x, hand, digit, color, off in (
        (left_x, LEFT_HAND, "6", c6, dy),
        (right_x, RIGHT_HAND, "7", c7, -dy),
    ):
        y0 = top + off
        dx = hand_x + (len(HAND[0]) - len(BIG[digit][0])) // 2
        for i, row in enumerate(big(digit, ascii_only)):
            out.append((y0 + i, dx, row, color))
        for i, row in enumerate(hand):
            out.append((y0 + digit_h + 1 + i, hand_x, row, HAND_COLOR))

    caption = CAPTIONS[(beat // 2) % len(CAPTIONS)]
    cy = min(h - 1, top + block_h + amp + 1)
    out.append((cy, cx - len(caption) // 2, caption, TEXT_COLOR))
    return out

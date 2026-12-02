from six_seven.anim import BIG, HAND, LEFT_HAND, RIGHT_HAND, bob, frame, mirror


def test_right_hand_is_mirror():
    assert mirror(mirror(HAND)) == HAND
    assert RIGHT_HAND[4].rstrip().endswith("/\\")
    assert all(len(r) == len(HAND[0]) for r in LEFT_HAND + RIGHT_HAND)


def test_hands_move_in_opposite_directions():
    for t in (0.1, 0.2, 0.4):
        assert bob(t, 3) != 0
    # at the peak the left hand is at one end, the right at the other
    f = frame(0.156, 80, 24)  # quarter period of 1.6 Hz
    six_y = next(y for y, x, s, c in f if s == BIG["6"][0])
    seven_y = next(y for y, x, s, c in f if s == BIG["7"][0])
    assert six_y != seven_y
    assert abs(six_y - seven_y) == 6  # +3 and -3


def test_fits_standard_terminal():
    for t in (0, 0.1, 0.3, 0.7, 1.3):
        for y, x, s, c in frame(t, 80, 24):
            assert 0 <= y < 24
            assert 0 <= x and x + len(s) <= 80


def test_tiny_terminal_does_not_crash():
    assert frame(0.5, 10, 5)


def test_ascii_mode():
    assert all("█" not in s for _, _, s, _ in frame(0, 80, 24, ascii_only=True))


def test_colours_change():
    c1 = [c for _, _, s, c in frame(0.0, 80, 24) if s == BIG["6"][0]]
    c2 = [c for _, _, s, c in frame(0.35, 80, 24) if s == BIG["6"][0]]
    assert c1 != c2

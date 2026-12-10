"""Remembering where the window was (no window needed for these)."""

import pytest

from machinery.gui.placement import current, fits, parse

ONE_SCREEN = (0, 0, 1920, 1080)
TWO_SCREENS = (-1920, 0, 3840, 1080)  # a second monitor on the left


def test_parse():
    assert parse("820x700+100+50") == (820, 700, 100, 50)
    assert parse("820x700+-1500+50") == (820, 700, -1500, 50)  # how Tk writes a negative position
    assert parse("820x700") is None and parse("") is None and parse("junk") is None


@pytest.mark.parametrize("geometry, area, ok", [
    ("820x700+100+50", ONE_SCREEN, True),
    ("820x700+1850+50", ONE_SCREEN, False),       # only 70 px left on screen: can't grab it
    ("820x700+1800+50", ONE_SCREEN, True),        # 120 px: enough to drag it back
    ("820x700+-1500+50", ONE_SCREEN, False),      # was on a monitor that's gone
    ("820x700+-1500+50", TWO_SCREENS, True),      # ...and fine while it's there
    ("820x700+100+-300", ONE_SCREEN, False),      # title bar above the screen
    ("820x700+100+1060", ONE_SCREEN, False),      # title bar at the very bottom edge
    ("bad", ONE_SCREEN, False),
])
def test_fits(geometry, area, ok):
    assert fits(geometry, area) is ok


class FakeRoot:
    def __init__(self, state, geometry):
        self._state, self._geometry = state, geometry

    def state(self):
        return self._state

    def attributes(self, name):
        raise Exception("no such attribute here")

    def update_idletasks(self):
        pass

    def geometry(self):
        return self._geometry


def test_a_normal_window_saves_its_place():
    saved = current(FakeRoot("normal", "700x600+10+20"), {"window_geometry": "", "window_maximized": False})
    assert saved == {"window_geometry": "700x600+10+20", "window_maximized": False}


def test_a_maximized_window_keeps_its_normal_size_for_later():
    old = {"window_geometry": "700x600+10+20", "window_maximized": False}
    saved = current(FakeRoot("zoomed", "1920x1040+0+0"), old)
    assert saved == {"window_geometry": "700x600+10+20", "window_maximized": True}

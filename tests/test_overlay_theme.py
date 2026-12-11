# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 Rouzax
"""The overlay's colours are published on the Home window and read from there.

Kodi expands a colour's $INFO without a window context, so an unqualified
Window.Property() is read from whichever window is on top. When something
redraws the window behind the overlay (a library update during playback),
the accent and background would come back empty for that frame.
test_window_xml.py checks that the XML reads them from there.
"""
from unittest.mock import patch

import xbmcgui

from resources.lib.overlay import THEME_COLORS, create_chapter_overlay
from tests.test_overlay_create import _fake_addon, _parsed


def _create(**settings):
    with patch("resources.lib.overlay.xbmcaddon.Addon",
               return_value=_fake_addon(**settings)):
        return create_chapter_overlay(_parsed(artist="FISHER", track="Ocean"))


def test_colours_are_published_on_the_home_window():
    _create(theme="2", opacity="50")
    home = xbmcgui.Window(10000)
    assert home.getProperty("ChapterNotify.Accent") == THEME_COLORS[2]["accent"]
    assert home.getProperty("ChapterNotify.AccentGlow") == THEME_COLORS[2]["accentglow"]
    assert home.getProperty("ChapterNotify.Background") == "7F0D1117"


def test_unknown_theme_falls_back_to_golden_hour():
    _create(theme="9")
    home = xbmcgui.Window(10000)
    assert home.getProperty("ChapterNotify.Accent") == THEME_COLORS[0]["accent"]

# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 Rouzax
"""From a chapter name and the settings to what is drawn, with the real look."""
import os
from unittest.mock import MagicMock, patch

import xbmcgui

from resources.lib import overlay
from resources.lib.drawing import VIDEO_WINDOW
from resources.lib.overlay import create_chapter_overlay

ADDON_PATH = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _parsed(artist="", track="", label="", raw=""):
    return {"artist": artist, "track": track, "label": label, "raw": raw or f"{artist} - {track}"}


def _fake_addon(show_label="true", **overrides):
    """Return a MagicMock addon whose getSetting returns configurable values."""
    defaults = {
        "position": "0",
        "opacity": "70",
        "animation": "0",
        "theme": "0",
        "show_background": "true",
        "show_label": show_label,
    }
    defaults.update(overrides)
    addon = MagicMock()
    addon.getSetting.side_effect = lambda key: defaults.get(key, "")
    addon.getAddonInfo.return_value = ADDON_PATH
    return addon


def create(parsed, window=None, **settings):
    """Draw a chapter, and give the controls of it, without the empty image that a reload is noticed by."""
    with patch("resources.lib.overlay.xbmcaddon.Addon", return_value=_fake_addon(**settings)):
        create_chapter_overlay(parsed, window)
    controls = getattr(window or xbmcgui.Window(VIDEO_WINDOW), "controls")
    return [control for control in controls if getattr(control, "filename", None) != ""]


def texts(controls):
    """The texts on screen, without their shadows."""
    return [c.text for c in controls if hasattr(c, "text") and c.color != "AA000000"]


FULL = _parsed(artist="FISHER", track="Ocean", label="CATCH & RELEASE")


def test_full_layout_shows_track_artist_and_label():
    assert texts(create(FULL)) == ["Track:", "Ocean", "Artist:", "FISHER", "Label:", "CATCH & RELEASE"]


def test_medium_layout_when_label_setting_off():
    assert texts(create(FULL, show_label="false")) == ["Track:", "Ocean", "Artist:", "FISHER"]


def test_medium_layout_when_parsed_has_no_label():
    assert texts(create(_parsed(artist="FISHER", track="Ocean"))) == ["Track:", "Ocean", "Artist:", "FISHER"]


def test_single_layout_for_raw_chapter():
    assert texts(create(_parsed(raw="Opening ceremony"))) == ["Opening ceremony"]


def test_the_background_can_be_turned_off():
    images = [os.path.basename(c.filename) for c in create(FULL, show_background="false") if hasattr(c, "filename")]
    assert images == ["line_fade.png"]


def test_the_position_setting_places_the_box():
    assert create(FULL, position="4")[0].place == (60, 60, 700, 150)
    xbmcgui.Window(VIDEO_WINDOW).controls.clear()  # type: ignore[attr-defined]
    assert create(FULL, position="99")[0].place == (610, 810, 700, 150)


def _coming_in(**settings):
    return create(FULL, **settings)[0].animations[0][1]


def test_the_animation_comes_from_the_nearest_edge():
    assert "effect=fade" in _coming_in(animation="0")
    xbmcgui.Window(VIDEO_WINDOW).controls.clear()  # type: ignore[attr-defined]
    assert "start=0,80 " in _coming_in(animation="1", position="0")
    xbmcgui.Window(VIDEO_WINDOW).controls.clear()  # type: ignore[attr-defined]
    assert "start=0,-80 " in _coming_in(animation="1", position="3")


def test_fonts_are_those_of_the_active_skin():
    with patch.object(overlay, "fonts_for", side_effect=lambda wanted: {key: "f%d" % key[0] for key in wanted}):
        fonts = {c.text: c.font for c in create(FULL) if hasattr(c, "font")}
    assert (fonts["Ocean"], fonts["FISHER"], fonts["Track:"]) == ("f33", "f30", "f23")


def test_it_can_be_drawn_in_another_window():
    dialog = xbmcgui.WindowDialog()
    assert texts(create(FULL, window=dialog))[1] == "Ocean"
    assert xbmcgui.Window(VIDEO_WINDOW).controls == []  # type: ignore[attr-defined]

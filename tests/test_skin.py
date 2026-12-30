# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 Rouzax
"""The names that a skin uses to draw the notification itself."""
import xbmcgui

from resources.lib import skin
from resources.lib.skin import SkinDrawing


def _properties():
    home = xbmcgui.Window(10000)
    return dict(home._properties)  # type: ignore[attr-defined]


def test_the_published_names_are_an_interface_that_others_rely_on():
    # Renaming or dropping one breaks skins that are not ours. Adding one is fine.
    assert skin.INTERFACE == 1
    assert skin.DRAWN_BY_SKIN == "ChapterNotify.DrawnBySkin"
    assert {"Interface", "Show", "Position", "Layout", "Track", "Artist", "Label", "Raw", "Animation",
            "ShowBackground", "Accent", "AccentGlow", "Background"} <= set(skin.NAMES)


def test_hiding_keeps_the_texts_for_the_animation_and_removing_clears_them():
    drawing = SkinDrawing({"Track": "Ocean", "Artist": "FISHER"})
    drawing.show()
    assert _properties() == {"ChapterNotify.Show": "1", "ChapterNotify.Track": "Ocean",
                             "ChapterNotify.Artist": "FISHER"}
    drawing.hide()
    assert _properties() == {"ChapterNotify.Track": "Ocean", "ChapterNotify.Artist": "FISHER"}
    drawing.remove()
    assert _properties() == {}


def test_a_lone_surrogate_does_not_reach_kodi():
    SkinDrawing({"Track": "a\udcffb"}).show()
    assert _properties()["ChapterNotify.Track"] == "a?b"


def test_the_service_says_that_it_runs_and_takes_that_back():
    SkinDrawing({"Track": "from an earlier run"}).show()
    skin.announce()
    assert _properties() == {"ChapterNotify.Interface": "1"}
    skin.withdraw()
    assert _properties() == {}


def test_what_the_skin_says_is_left_alone():
    xbmcgui.Window(10000).setProperty(skin.DRAWN_BY_SKIN, "skin.estuary")
    skin.announce()
    skin.withdraw()
    assert _properties() == {skin.DRAWN_BY_SKIN: "skin.estuary"}

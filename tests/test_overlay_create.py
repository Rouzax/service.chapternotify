# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 Rouzax
"""From a chapter name and the settings to what is drawn, with the real look."""
import json
import os
from unittest.mock import MagicMock, patch

import pytest
import xbmcgui

from resources.lib import overlay
from resources.lib.drawing import VIDEO_WINDOW
from resources.lib.look import Item, Layout, Look, Margins, load_look
from resources.lib.overlay import create_chapter_overlay
from resources.lib.request import Request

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
        "allow_looks": "true",
    }
    defaults.update(overrides)
    addon = MagicMock()
    addon.getSetting.side_effect = lambda key: defaults.get(key, "")
    addon.getAddonInfo.return_value = ADDON_PATH
    return addon


def create(parsed, window=None, request=None, **settings):
    """Draw a chapter, and give the controls of it, without the empty image that a reload is noticed by."""
    with patch("resources.lib.overlay.xbmcaddon.Addon", return_value=_fake_addon(**settings)):
        create_chapter_overlay(parsed, window, request)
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


def _start(controls):
    return controls[0].animations[0][1].split("start=")[1].split(" ")[0]


@pytest.mark.parametrize("position, start", [
    ("4", "-762,0"), ("1", "-762,0"), ("5", "762,0"), ("2", "762,0"), ("3", "0,-80"), ("0", "0,80")])
def test_the_slide_from_the_side_keeps_the_top_or_bottom_for_the_centre(position, start):
    # The frame sticks out of the box by 2.
    assert _start(create(FULL, animation="2", position=position)) == start


def test_fonts_are_those_of_the_active_skin():
    with patch.object(overlay, "fonts_for", side_effect=lambda wanted: {key: "f%d" % key[0] for key in wanted}):
        fonts = {c.text: c.font for c in create(FULL) if hasattr(c, "font")}
    assert (fonts["Ocean"], fonts["FISHER"], fonts["Track:"]) == ("f30", "f27", "f23")


def test_it_can_be_drawn_in_another_window():
    dialog = xbmcgui.WindowDialog()
    assert texts(create(FULL, window=dialog))[1] == "Ocean"
    assert xbmcgui.Window(VIDEO_WINDOW).controls == []  # type: ignore[attr-defined]


def _other_look(tmp_path, **more):
    """A look with one text and a colour of the user's theme."""
    items = [{"type": "text", "x": 0, "y": 0, "w": 300, "h": 40, "text": "> {track}{raw}", "size": 30,
              "color": "ThemeAccent"}]
    layout = {"width": 300, "height": 40, "items": items}
    data = {"interface": 1, "colors": {}, "layouts": {"medium": layout, "single": layout}, **more}
    (tmp_path / "look.json").write_text(json.dumps(data), encoding="utf-8")
    return load_look(str(tmp_path))


def test_a_request_brings_its_own_look(tmp_path):
    controls = create(FULL, request=Request("script.example", look=_other_look(tmp_path)), theme="2")
    assert [(c.text, c.color) for c in controls] == [("> OceanFISHER - Ocean", "FFF87171")]


def test_the_setting_keeps_our_look_but_not_our_position(tmp_path):
    request = Request("script.example", position="top_right", look=_other_look(tmp_path))
    controls = create(FULL, request=request, allow_looks="false")
    assert texts(controls)[1] == "Ocean"
    assert controls[0].place == (1160, 60, 700, 150)


def test_a_request_without_values_follows_the_settings():
    controls = create(FULL, request=Request("script.example"), position="4", show_label="false")
    assert controls[0].place == (60, 60, 700, 120)


def test_the_label_of_a_request_beats_the_setting():
    assert len(texts(create(FULL, request=Request("script.example", show_label=False)))) == 4
    xbmcgui.Window(VIDEO_WINDOW).controls.clear()  # type: ignore[attr-defined]
    assert len(texts(create(FULL, request=Request("script.example", show_label=True), show_label="false"))) == 6


def test_the_slide_follows_the_position_of_the_request():
    controls = create(FULL, request=Request("script.example", position="top_left"), animation="1", position="0")
    assert "start=0,-80 " in controls[0].animations[0][1]


@pytest.mark.parametrize("slide_from, setting, start", [
    ("side", "1", "-360,0"), ("top_or_bottom", "2", "0,-80"), (None, "1", "0,-80"), (None, "2", "-360,0")])
def test_a_look_chooses_the_slide_and_otherwise_the_user_does(tmp_path, slide_from, setting, start):
    more = {} if slide_from is None else {"slide_from": slide_from}
    request = Request("script.example", look=_other_look(tmp_path, **more))
    assert _start(create(FULL, request=request, animation=setting, position="4")) == start


def test_a_look_does_not_replace_a_fade(tmp_path):
    request = Request("script.example", look=_other_look(tmp_path, slide_from="side"))
    assert "effect=fade" in create(FULL, request=request, animation="0")[0].animations[0][1]


def _skin_draws(skin="skin.estuary"):
    xbmcgui.Window(10000).setProperty("ChapterNotify.DrawnBySkin", skin)


def _published(name):
    return xbmcgui.Window(10000).getProperty("ChapterNotify." + name)


def test_a_skin_that_draws_gets_the_names_and_nothing_is_drawn():
    _skin_draws()
    assert create(FULL, animation="1", position="1", theme="3", opacity="100") == []
    names = ("Show", "Position", "Layout", "Track", "Artist", "Label", "Raw", "Animation", "ShowBackground",
             "Accent", "AccentGlow", "Background")
    assert [_published(name) for name in names] == [
        "1", "bottom_left", "full", "Ocean", "FISHER", "CATCH & RELEASE", "FISHER - Ocean", "slide", "1",
        "FF60A5FA", "FF93C5FD", "FF0D1117"]


@pytest.mark.parametrize("animation, position, published", [
    ("0", "4", ("fade", "")), ("1", "4", ("slide", "top")), ("1", "0", ("slide", "bottom")),
    ("2", "4", ("slide", "left")), ("2", "2", ("slide", "right")), ("2", "3", ("slide", "top"))])
def test_a_skin_that_draws_is_told_which_edge(animation, position, published):
    _skin_draws()
    create(FULL, animation=animation, position=position)
    assert (_published("Animation"), _published("SlideFrom")) == published


def test_a_skin_that_draws_follows_the_values_of_a_request():
    _skin_draws()
    create(FULL, request=Request("script.example", position="top_right", show_label=False))
    assert (_published("Position"), _published("Layout"), _published("Label")) == ("top_right", "medium", "")


def test_the_look_of_an_add_on_beats_the_skin(tmp_path):
    _skin_draws()
    assert len(create(FULL, request=Request("script.example", look=_other_look(tmp_path)))) == 1
    assert _published("Show") == ""


def test_what_another_skin_left_behind_has_no_effect():
    _skin_draws("skin.other")
    assert texts(create(FULL))[1] == "Ocean"


def test_the_sample_is_always_drawn_by_us():
    _skin_draws()
    assert texts(create(FULL, window=xbmcgui.WindowDialog()))[1] == "Ocean"


def _look(text, **extra):
    item = Item("text", 0, 0, 500, 50, "ThemeAccent", text=text, size=30)
    layout = Layout(500, 50, (item,))
    return Look({}, {"medium": layout, "single": layout}, **extra)


@pytest.mark.parametrize("show_label, shown", [("true", "CATCH & RELEASE"), ("false", "")])
def test_a_look_cannot_show_a_record_label_that_the_user_hides(show_label, shown):
    request = Request("script.example", look=_look("{label}"))
    assert texts(create(FULL, request=request, show_label=show_label)) == [shown]


@pytest.mark.parametrize("parsed", [FULL, _parsed(raw="Intro")])
def test_a_look_can_show_the_chapter_number(parsed):
    request = Request("script.example", look=_look("{number} / {total}"))
    assert texts(create({**parsed, "number": "7", "total": "24"}, request=request)) == ["7 / 24"]


def test_the_margins_of_a_look_are_used():
    request = Request("script.example", position="top_left", look=_look("x", margins=Margins(5, 6, 7, 8)))
    assert create(FULL, request=request)[0].place[:2] == (5, 7)


def test_a_skin_gets_the_chapter_number():
    home = xbmcgui.Window(10000)
    home.setProperty("ChapterNotify.DrawnBySkin", "skin.estuary")
    create({**FULL, "number": "7", "total": "24"})
    assert (home.getProperty("ChapterNotify.Number"), home.getProperty("ChapterNotify.Total")) == ("7", "24")


MOVIE = {**_parsed(raw="The Heist"), "name": "The Heist", "number": "5", "total": "24"}
NAMELESS = {**_parsed(raw="Chapter 5"), "name": "", "number": "5", "total": "24"}


@pytest.mark.parametrize("parsed, shown", [
    (MOVIE, ["5 / 24", "The Heist"]), (NAMELESS, ["Chapter 5 / 24"]),
    ({**FULL, "name": "Ocean", "number": "5", "total": "24"},
     ["Track:", "Ocean", "Artist:", "FISHER", "5 / 24", "Label:", "CATCH & RELEASE"])])
def test_the_chapter_number_shows_when_the_user_wants_it(parsed, shown):
    assert texts(create(parsed, show_number="true")) == shown


@pytest.mark.parametrize("parsed, shown", [(MOVIE, ["The Heist"]), (NAMELESS, ["Chapter 5"])])
def test_the_chapter_number_is_off_unless_the_user_wants_it(parsed, shown):
    assert texts(create(parsed)) == shown


def test_a_skin_knows_the_name_and_the_choice_for_the_number():
    home = xbmcgui.Window(10000)
    home.setProperty("ChapterNotify.DrawnBySkin", "skin.estuary")
    create(MOVIE, show_number="true")
    assert (home.getProperty("ChapterNotify.Name"), home.getProperty("ChapterNotify.ShowNumber")) == ("The Heist", "1")
    create(NAMELESS)
    assert (home.getProperty("ChapterNotify.Name"), home.getProperty("ChapterNotify.ShowNumber")) == ("", "")

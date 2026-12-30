# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 Rouzax
"""Drawing a layout as controls in Kodi's fullscreen video window."""
# The stubs in conftest.py have more than the real classes.
# pyright: reportAttributeAccessIssue=false
import re

import pytest
import xbmcgui

from resources.lib import drawing as drawing_module
from resources.lib.drawing import (
    DRAWN_PROPERTY,
    VIDEO_WINDOW,
    ControlsGone,
    Drawing,
    box_origin,
    clear_drawn,
)
from resources.lib.look import Item, Layout

BOX = Item("image", 0, 0, 700, 150, "Bg", file="/look/box.png", with_background=True)
LINE = Item("image", 30, 62, 640, 2, "", file="/look/line.png")
TITLE = Item("text", 130, 14, 540, 45, "Text", text="{track}", size=33)
COLORS = {"Bg": "B20D1117", "Text": "FFFFFFFF"}
TEXTS = {"track": "Ocean", "artist": "FISHER", "label": "", "raw": ""}


def draw(*items, position="top_left", texts=None, show_background=True, animation="fade", window=None):
    drawing = Drawing(Layout(700, 150, items), position, {**TEXTS, **(texts or {})}, COLORS,
                      {(33, False): "font14", (36, True): "Bold36"}, show_background, animation, window)
    drawing.show()
    return drawing


def controls():
    return xbmcgui.Window(VIDEO_WINDOW).controls


def drawn():
    return xbmcgui.Window(10000).getProperty(DRAWN_PROPERTY)


@pytest.mark.parametrize("position, height, origin", [
    ("bottom_center", 150, (610, 810)), ("bottom_left", 150, (60, 810)), ("bottom_right", 150, (1160, 810)),
    ("top_center", 150, (610, 60)), ("top_left", 150, (60, 60)), ("top_right", 150, (1160, 60)),
    ("bottom_left", 80, (60, 880)), ("nowhere", 150, (610, 810))])
def test_the_box_goes_to_its_position(position, height, origin):
    assert box_origin(position, 700, height) == origin


def test_items_are_drawn_in_their_order_in_the_video_window():
    draw(BOX, LINE, TITLE)
    box, line, title = controls()
    assert (box.place, box.filename, box.color) == ((60, 60, 700, 150), "/look/box.png", "B20D1117")
    assert (line.place, line.color) == ((90, 122, 640, 2), None)
    assert (title.place, title.text, title.font, title.color) == ((190, 74, 540, 45), "Ocean", "font14", "FFFFFFFF")


def test_everything_scales_with_the_window():
    xbmcgui.Window(VIDEO_WINDOW).size = (1280, 720)
    draw(BOX)
    assert controls()[0].place == (40, 40, 467, 100)


def test_a_thin_line_does_not_vanish_in_a_small_window():
    xbmcgui.Window(VIDEO_WINDOW).size = (320, 180)
    draw(LINE)
    assert controls()[0].place[3] == 1


def test_the_background_can_be_left_out():
    draw(BOX, LINE, show_background=False)
    assert [c.filename for c in controls()] == ["/look/line.png"]


@pytest.mark.parametrize("template, texts, shown", [
    ("{artist}: {track}", {}, "FISHER: Ocean"),
    ("{track}", {"track": "{raw}", "raw": "no"}, "{raw}"),
    ("{track}", {"track": "a\udce9b"}, "a?b"),
    ("100% {track}", {}, "100% Ocean")])
def test_texts_are_filled_in(template, texts, shown):
    draw(TITLE._replace(text=template), texts=texts)
    assert controls()[0].text == shown


def test_capitals_are_made_of_the_text_that_was_filled_in():
    draw(TITLE._replace(upper=True))
    assert controls()[0].text == "OCEAN"


def test_a_shadow_is_the_same_text_just_below():
    draw(TITLE._replace(shadow=True))
    shadow, title = controls()
    assert (shadow.text, shadow.color, shadow.place) == ("Ocean", "AA000000", (191, 75, 540, 45))
    assert title.color == "FFFFFFFF"


def test_long_texts_can_scroll():
    draw(TITLE._replace(scroll=True), TITLE)
    assert [type(c) for c in controls()] == [xbmcgui.ControlFadeLabel, xbmcgui.ControlLabel]
    assert controls()[0].text == "Ocean"


@pytest.mark.parametrize("scroll", [True, False])
@pytest.mark.parametrize("align, flags", [("left", 4), ("center", 6), ("right", 5)])
def test_texts_are_centred_in_their_height(align, flags, scroll):
    draw(TITLE._replace(align=align, scroll=scroll))
    assert controls()[0].alignment == flags


def test_the_font_is_that_of_the_size_and_weight():
    draw(TITLE._replace(size=36, bold=True))
    assert controls()[0].font == "Bold36"


def test_a_drawing_is_visible_only_under_its_own_id():
    first = draw(BOX)
    own = drawn()
    assert controls()[0].condition == (
        "String.IsEqual(Window(Home).Property(ChapterNotify.Drawn),%s) + Player.HasVideo" % own)
    assert controls()[0].visible
    first.remove()
    draw(BOX)
    assert drawn() and drawn() != own


@pytest.mark.parametrize("animation, coming, going", [
    ("fade", "effect=fade start=0 end=100 time=500", "effect=fade start=100 end=0 time=500"),
    ("slide_up", "effect=slide start=0,80 end=0,0 time=400 tween=sine easing=out",
     "effect=slide start=0,0 end=0,80 time=400 tween=sine easing=in"),
    ("slide_down", "effect=slide start=0,-80 end=0,0 time=400 tween=sine easing=out",
     "effect=slide start=0,0 end=0,-80 time=400 tween=sine easing=in")])
def test_animations(animation, coming, going):
    draw(BOX, animation=animation)
    (event, effect), leaving = controls()[0].animations
    assert event == "conditional"
    assert effect == ("%s reversible=false condition=String.IsEqual(Window(Home).Property(ChapterNotify.Drawn),%s)"
                      % (coming, drawn()))
    assert leaving == ("Hidden", going)


def test_animations_scale_with_the_window():
    xbmcgui.Window(VIDEO_WINDOW).size = (1280, 720)
    draw(BOX, animation="slide_up")
    assert "start=0,53 " in controls()[0].animations[0][1]


def test_controls_appear_as_the_last_step():
    """Until then a frame could show them without their animation or condition."""
    draw(BOX)
    assert controls()[0].calls == ["setVisible", "setAnimations", "setVisibleCondition", "setVisible"]


def test_hiding_calls_nothing_on_a_control():
    """After a reload of the skin the control behind it is gone, and a setter would crash Kodi."""
    drawing = draw(BOX, TITLE._replace(scroll=True))
    before = [list(c.calls) for c in controls()]
    drawing.hide()
    assert drawn() == ""
    assert [c.calls for c in controls()] == before


def test_hiding_leaves_a_newer_drawing_alone():
    old = draw(BOX)
    draw(BOX)
    newer = drawn()
    old.hide()
    old.remove()
    assert drawn() == newer


def test_removing_takes_the_controls_away_once():
    drawing = draw(BOX, TITLE)
    drawing.remove()
    drawing.remove()
    assert controls() == [] and drawn() == ""


@pytest.mark.parametrize("lost_after", range(6))
def test_a_reload_of_the_skin_while_drawing_ends_it(monkeypatch, lost_after):
    """Kodi has deleted the controls then, and a setter on one would crash it."""
    window = xbmcgui.Window(VIDEO_WINDOW)
    calls = []

    def setter(name):
        def _set(self, *args):
            if not (name == "setVisible" and args == (False,)):
                assert self in window.controls, "a setter on a control that is gone"
                calls.append(name)
            if len(calls) == lost_after:
                window.controls.clear()
        return _set
    for name in ("setAnimations", "setVisibleCondition", "setVisible"):
        monkeypatch.setattr(xbmcgui.ControlImage, name, setter(name))
    if lost_after == 0:
        monkeypatch.setattr(window, "addControls", lambda controls: None, raising=False)
    with pytest.raises(ControlsGone):
        draw(BOX, LINE)
    assert len(calls) == lost_after
    assert drawn() == ""


def test_a_reload_that_follows_at_once_is_noticed(monkeypatch):
    """Kodi can add the controls and start on the reload in one go."""
    monkeypatch.setattr(drawing_module.xbmc, "sleep", lambda ms: controls().clear())
    monkeypatch.setattr(xbmcgui.ControlImage, "setAnimations", lambda *args: pytest.fail("a setter"))
    with pytest.raises(ControlsGone):
        draw(BOX)


def test_removing_survives_a_reload_of_the_skin():
    drawing = draw(BOX)
    controls().clear()
    drawing.remove()
    assert drawn() == ""


def test_an_error_while_drawing_leaves_nothing_behind(monkeypatch):
    def fail(self, animations):
        raise RuntimeError("no")
    monkeypatch.setattr(xbmcgui.ControlImage, "setAnimations", fail)
    with pytest.raises(RuntimeError, match="no"):
        draw(BOX)
    assert controls() == [] and drawn() == ""


def test_in_a_dialog_it_shows_without_a_video():
    dialog = xbmcgui.WindowDialog()
    draw(BOX, window=dialog)
    assert controls() == []
    assert re.fullmatch(r"String\.IsEqual\(Window\(Home\)\.Property\(ChapterNotify\.Drawn\),\w+\)",
                        dialog.controls[0].condition)


def test_what_an_earlier_run_left_is_hidden():
    draw(BOX)
    clear_drawn()
    assert drawn() == ""


def test_an_error_halfway_through_adding_leaves_nothing_behind(monkeypatch):
    window = xbmcgui.Window(VIDEO_WINDOW)

    def add_one(controls):
        window.controls.append(controls[0])
        raise RuntimeError("no")
    monkeypatch.setattr(window, "addControls", add_one, raising=False)
    with pytest.raises(RuntimeError, match="no"):
        draw(BOX, LINE)
    assert controls() == [] and drawn() == ""

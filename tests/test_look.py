# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 Rouzax
"""Reading and checking a look: a folder with look.json and images."""
import copy
import json
import os

import pytest

from resources.lib.look import LookError, Margins, load_look, pick_layout

OWN = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "resources", "look")

IMAGE = {"type": "image", "x": 0, "y": 0, "w": 700, "h": 120, "file": "box.png", "color": "Bg"}
TEXT = {"type": "text", "x": 70, "y": 14, "w": 600, "h": 45, "text": "{track}", "size": 36, "color": "Text"}
VALID = {
    "interface": 1,
    "colors": {"Bg": "FF191B1C", "Text": "FFF5F4ED"},
    "layouts": {
        "medium": {"width": 700, "height": 120, "items": [IMAGE, TEXT]},
        "single": {"width": 700, "height": 80, "items": [TEXT]},
    },
}


@pytest.fixture
def write(tmp_path):
    """Write a look, after a change to a copy of the valid one, and give its folder."""
    def _write(change=lambda data: None):
        data = copy.deepcopy(VALID)
        change(data)
        (tmp_path / "look.json").write_text(json.dumps(data), encoding="utf-8")
        (tmp_path / "box.png").write_bytes(b"png")
        return str(tmp_path)
    return _write


def _image(data):
    return data["layouts"]["medium"]["items"][0]


def _text(data):
    return data["layouts"]["medium"]["items"][1]


def test_a_valid_look_loads(write, tmp_path):
    look = load_look(write())
    image, text = look.layouts["medium"].items
    assert look.colors == VALID["colors"]
    assert (look.layouts["medium"].width, look.layouts["medium"].height) == (700, 120)
    assert (image.kind, image.x, image.y, image.w, image.h) == ("image", 0, 0, 700, 120)
    assert (image.file, image.color, image.conditions) == (str(tmp_path / "box.png"), "Bg", ())
    assert (text.kind, text.text, text.size, text.color) == ("text", "{track}", 36, "Text")
    assert (text.bold, text.align, text.upper, text.scroll, text.shadow) == (False, "left", False, False, False)


def test_options_are_read(write):
    def change(data):
        _text(data).update(bold=True, align="center", upper=True, scroll=True, shadow=True)
        _image(data)["if"] = "background"
        del _image(data)["color"]
    image, text = load_look(write(change)).layouts["medium"].items
    assert (text.bold, text.align, text.upper, text.scroll, text.shadow) == (True, "center", True, True, True)
    assert image.conditions == ("background",) and image.color == ""


def test_the_newer_options_are_off_when_they_are_left_out(write):
    look = load_look(write())
    image, text = look.layouts["medium"].items
    assert (look.margins, image.aspect, text.wrap) == (Margins(60, 60, 60, 120), "stretch", False)


@pytest.mark.parametrize("given, conditions", [
    ("number", ("number",)), ("no_background", ("no_background",)), (["number", "no_name"], ("number", "no_name"))])
def test_an_item_can_depend_on_the_users_choices_and_the_name(write, given, conditions):
    assert load_look(write(lambda data: _image(data).update({"if": given}))).layouts["medium"].items[0].conditions == conditions


@pytest.mark.parametrize("given", ["", "no_", "label", 1, [1], ["number", "x"], {}, [[]]])
def test_an_unknown_condition_is_refused(write, given):
    with pytest.raises(LookError, match="if"):
        load_look(write(lambda data: _image(data).update({"if": given})))


@pytest.mark.parametrize("given, margins", [
    ({}, (60, 60, 60, 120)), ({"bottom": 200}, (60, 60, 60, 200)),
    ({"left": 0, "right": 0, "top": 0, "bottom": 0}, (0, 0, 0, 0))])
def test_a_look_can_have_its_own_margins(write, given, margins):
    assert load_look(write(lambda data: data.update(margins=given))).margins == margins


@pytest.mark.parametrize("given", [None, 60, {"left": -1}, {"top": "60"}, {"bottom": 1.5}, {"right": True}, {"left": 10001}])
def test_wrong_margins_are_refused(write, given):
    with pytest.raises(LookError):
        load_look(write(lambda data: data.update(margins=given)))


@pytest.mark.parametrize("aspect", ["stretch", "keep", "crop"])
def test_an_image_can_keep_its_proportions(write, aspect):
    assert load_look(write(lambda data: _image(data).update(aspect=aspect))).layouts["medium"].items[0].aspect == aspect


@pytest.mark.parametrize("aspect", ["", "fit", None, 2, []])
def test_a_wrong_aspect_is_refused(write, aspect):
    with pytest.raises(LookError, match="aspect"):
        load_look(write(lambda data: _image(data).update(aspect=aspect)))


def test_a_text_can_wrap(write):
    assert load_look(write(lambda data: _text(data).update(wrap=True))).layouts["medium"].items[1].wrap


@pytest.mark.parametrize("other", [{"align": "center"}, {"align": "right"}, {"scroll": True}, {"wrap": 1}])
def test_kodi_wraps_only_at_the_left_and_without_scrolling(write, other):
    with pytest.raises(LookError, match="wrap"):
        load_look(write(lambda data: _text(data).update({"wrap": True, **other})))


@pytest.mark.parametrize("name", ["medium", "single"])
def test_the_chapter_number_can_be_used_in_every_layout(write, name):
    def change(data):
        data["layouts"][name]["items"][-1]["text"] = "{number} / {total}"
    assert load_look(write(change)).layouts[name].items[-1].text == "{number} / {total}"


def test_an_unknown_extra_field_is_ignored(write):
    def change(data):
        data["author"] = "someone"
        _text(data)["later"] = 1
    assert load_look(write(change)).layouts["medium"].items[1].size == 36


def test_the_users_theme_colours_can_be_used(write):
    look = load_look(write(lambda data: _image(data).update(color="ThemeAccent")))
    assert look.layouts["medium"].items[0].color == "ThemeAccent"


def _set(find, **values):
    return lambda data: find(data).update(values)


FAULTS = [
    ("interface", lambda d: d.update(interface=2)),
    ("interface", lambda d: d.update(interface=True)),
    ("colors", lambda d: d.update(colors=[])),
    ("layouts", lambda d: d.update(layouts=[])),
    ("medium", lambda d: d["layouts"].pop("medium")),
    ("single", lambda d: d["layouts"].pop("single")),
    ("items", lambda d: d["layouts"]["medium"].update(items={})),
    ("width", lambda d: d["layouts"]["medium"].update(width=0)),
    ("video", _set(_image, type="video")),
    ("w", lambda d: _image(d).pop("w")),
    ("x", _set(_image, x="3")),
    ("w", _set(_image, w=True)),
    ("w", _set(_image, w=0)),
    ("gone.png", _set(_image, file="gone.png")),
    ("../x.png", _set(_image, file="../x.png")),
    ("/etc/x.png", _set(_image, file="/etc/x.png")),
    ("Nope", _set(_image, color="Nope")),
    ("FFF", lambda d: d["colors"].update(Bg="FFF")),
    ("middle", _set(_text, align="middle")),
    ("title", _set(_text, text="{title}")),
    ("text", _set(_text, text=5)),
    ("size", _set(_text, size=0)),
    ("upper", _set(_text, upper="yes")),
    ("color", lambda d: _text(d).pop("color")),
    ("rain", lambda d: _text(d).update({"if": "rain"})),
    ("left", lambda d: d.update(slide_from="left")),
    ("slide_from", lambda d: d.update(slide_from=["side"])),
]


@pytest.mark.parametrize("named, change", FAULTS)
def test_a_fault_is_refused_and_named(write, named, change):
    with pytest.raises(LookError, match=named):
        load_look(write(change))


def test_a_missing_file_is_refused(tmp_path):
    with pytest.raises(LookError, match="look.json"):
        load_look(str(tmp_path))


@pytest.mark.parametrize("content", [b"{", b"[]", b"\xff\xfe", b"[" * 100000])
def test_a_file_that_is_no_json_object_is_refused(tmp_path, content):
    (tmp_path / "look.json").write_bytes(content)
    with pytest.raises(LookError, match="look.json"):
        load_look(str(tmp_path))


def test_without_a_full_layout_the_medium_one_is_used(write):
    look = load_look(write())
    assert [pick_layout(look, name) for name in ("full", "medium", "single")] == ["medium", "medium", "single"]


def test_a_full_layout_is_used_when_there_is_one():
    assert pick_layout(load_look(OWN), "full") == "full"


def test_own_look_has_todays_sizes():
    layouts = load_look(OWN).layouts
    assert {name: (layout.width, layout.height) for name, layout in layouts.items()} == {
        "full": (700, 150), "medium": (700, 120), "single": (700, 80)}
    places = [(i.text or os.path.basename(i.file), i.x, i.w, i.size) for i in layouts["full"].items
              if "number" not in i.conditions]
    assert places == [
        ("background_150.png", 0, 700, 0), ("frame_150.png", -2, 704, 0),
        ("Track:", 30, 100, 23), ("{track}", 130, 540, 30), ("line_fade.png", 30, 640, 0),
        ("Artist:", 30, 100, 23), ("{artist}", 130, 540, 27),
        ("Label:", 30, 100, 23), ("{label}", 130, 540, 23)]


def _own_items():
    return [item for layout in load_look(OWN).layouts.values() for item in layout.items]


def test_every_image_of_the_own_look_is_used():
    used = {os.path.basename(item.file) for item in _own_items() if item.file}
    assert used == {name for name in os.listdir(OWN) if name.endswith(".png")}


def test_captions_of_the_own_look_are_quieter_than_their_values():
    for name in ("full", "medium"):
        items = [item for item in load_look(OWN).layouts[name].items
                 if item.kind == "text" and "number" not in item.conditions]
        for caption, value in zip(items[::2], items[1::2]):
            assert caption.size <= value.size and caption.color == "Caption" != value.color


@pytest.mark.parametrize("change", [
    lambda data: _image(data).update(color=[]),
    lambda data: _text(data).update(color={}),
    lambda data: _image(data).update(x=10 ** 400),
    lambda data: _image(data).update(w=10001),
    lambda data: _text(data).update(size=10001),
    lambda data: _text(data).update(text="\ud800"),
    lambda data: _image(data).update(file="\udcff.png"),
])
def test_values_that_kodi_or_python_would_fail_on_are_refused(write, change):
    with pytest.raises(LookError):
        load_look(write(change))


def test_colours_from_outside_fill_and_replace_those_of_the_look(write):
    look = load_look(write(lambda data: _image(data).update(color="Set")), {"Set": "FF00FF00", "Text": "FF000000"})
    assert look.colors == {"Bg": "FF191B1C", "Text": "FF000000", "Set": "FF00FF00"}


def test_a_wrong_colour_from_outside_is_refused(write):
    with pytest.raises(LookError):
        load_look(write(), {"Bg": "red"})

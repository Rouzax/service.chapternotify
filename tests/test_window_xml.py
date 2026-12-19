# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 Rouzax
"""Structural rules for the shipped overlay XML.

The overlay renders inside whichever skin is active. Kodi looks a texture up in
that skin before the add-on's own media, so a file name the skin also ships
silently replaces ours; a folder named after the add-on keeps them apart.
"""
import re
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

SKIN_DIR = Path(__file__).resolve().parent.parent / "resources/skins/default/1080i"
MEDIA_DIR = SKIN_DIR.parent / "media"
WINDOWS = sorted(SKIN_DIR.glob("*.xml"))

# A named colour resolves against the active skin's colors.xml and differs per
# skin, so only ARGB literals and the published Home window colours are allowed.
_COLOUR = re.compile(
    r"^(?:[0-9A-Fa-f]{8}|\$INFO\[Window\(Home\)\.Property\(ChapterNotify\.[A-Za-z]+\)\])$")
_COLOUR_TAGS = {"textcolor", "focusedcolor", "selectedcolor", "disabledcolor",
                "shadowcolor", "invalidcolor", "colordiffuse"}


def _textures(path):
    return [(el.text or "").strip() for el in ET.parse(path).getroot().iter()
            if el.tag.startswith("texture")]


def test_windows_are_found():
    assert WINDOWS


@pytest.mark.parametrize("path", WINDOWS, ids=lambda p: p.name)
def test_colours_are_literals_or_theme_properties(path):
    values = []
    for element in ET.parse(path).getroot().iter():
        if element.tag in _COLOUR_TAGS:
            values.append((element.text or "").strip())
        if element.get("colordiffuse") is not None:
            values.append(element.get("colordiffuse", "").strip())
    assert values
    for value in values:
        assert _COLOUR.match(value), value


@pytest.mark.parametrize("path", WINDOWS, ids=lambda p: p.name)
def test_textures_are_namespaced_and_ship(path):
    names = _textures(path)
    assert names
    for name in names:
        assert name.startswith("chapternotify/"), name
        assert (MEDIA_DIR / name).is_file(), name


def test_every_shipped_texture_is_used():
    used = {name for path in WINDOWS for name in _textures(path)}
    shipped = {p.relative_to(MEDIA_DIR).as_posix() for p in MEDIA_DIR.rglob("*") if p.is_file()}
    assert shipped == used


# Pixels a caption sits below its value, per value font, so that both share a
# baseline: centred in equal boxes, the smaller font's baseline is higher.
_CAPTION_DROP = {"font14": 3, "font13": 2, "font10": 0}


def _caption_pairs():
    """Each caption control with the value control that follows it."""
    for group in ET.parse(SKIN_DIR / "chapternotify.xml").getroot().iter("control"):
        labels = [c for c in group.findall("control") if c.get("type") == "label"]
        for caption, value in zip(labels, labels[1:]):
            match = re.search(r"Property\(prefix_(\w+)\)", caption.findtext("label", ""))
            if match:
                yield match.group(1), caption, value


def test_every_caption_is_paired_with_its_value():
    pairs = list(_caption_pairs())
    text = (SKIN_DIR / "chapternotify.xml").read_text(encoding="utf-8")
    assert pairs
    assert len(pairs) == text.count("Property(prefix_")
    for name, _caption, value in pairs:
        assert value.findtext("label") == "$INFO[Window.Property({})]".format(name)


def test_captions_are_quieter_than_their_values():
    for name, caption, value in _caption_pairs():
        assert caption.findtext("font") == "font10", name
        assert caption.findtext("textcolor") == "80FFFFFF", name
        assert int(value.findtext("textcolor", "")[:2], 16) > 0x80, name


def test_captions_share_their_values_baseline():
    for name, caption, value in _caption_pairs():
        drop = int(caption.findtext("top", "")) - int(value.findtext("top", ""))
        assert drop == _CAPTION_DROP[value.findtext("font", "")], name
        assert caption.findtext("height") == value.findtext("height"), name


def test_rows_with_two_fonts_do_not_inherit_the_skins_alignment():
    # A label without <aligny> takes the active skin's default, which is top in
    # one skin and centre in another, and only one of them fits the offsets.
    for name, caption, value in _caption_pairs():
        if caption.findtext("font") != value.findtext("font"):
            assert caption.findtext("aligny") == "center", name
            assert value.findtext("aligny") == "center", name


def _position_groups():
    """(position name, its group, the layout groups inside it)."""
    controls = ET.parse(SKIN_DIR / "chapternotify.xml").getroot().find("controls")
    assert controls is not None
    for group in controls.findall("control"):
        match = re.search(r"Property\(position\),(\w+)\)", group.findtext("visible", ""))
        assert match
        layouts = [c for c in group.findall("control") if c.get("type") == "group"]
        yield match.group(1), group, layouts


def test_bottom_positions_are_anchored_to_the_bottom():
    # Kodi stretches a group with <bottom> but no <height> up to the top of the
    # screen, and its content then draws from there.
    seen = 0
    for name, group, layouts in _position_groups():
        if not name.startswith("bottom_"):
            continue
        seen += 1
        heights = [int(layout.findtext("height", "0")) for layout in layouts]
        assert group.findtext("bottom") == "120", name
        assert int(group.findtext("height", "0")) == max(heights), name
        assert [layout.findtext("bottom") for layout in layouts] == ["0"] * len(layouts), name
    assert seen

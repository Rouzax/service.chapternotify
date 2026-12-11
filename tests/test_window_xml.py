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

# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 Rouzax
"""The examples that makers copy work with the code as it is."""
import importlib.util
import os
import re
import xml.etree.ElementTree as ElementTree
from unittest.mock import MagicMock, patch

import pytest
import xbmcgui

from resources.lib import request as request_module
from resources.lib.look import load_look
from resources.lib.request import claim
from resources.lib.skin import DRAWN_BY_SKIN, NAMES

EXAMPLES = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "docs", "examples")
LOOK = os.path.join(EXAMPLES, "add-on", "look")
SKIN = os.path.join(EXAMPLES, "skin", "VideoFullScreen.xml")


def _add_on():
    spec = importlib.util.spec_from_file_location("example", os.path.join(EXAMPLES, "add-on", "chapter_notify.py"))
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_the_look_can_be_used():
    assert set(load_look(LOOK).layouts) == {"full", "medium", "single"}


@pytest.mark.parametrize("name", ["cinema", "festival", "record-card"])
def test_the_other_looks_can_be_used(name):
    look = load_look(os.path.join(EXAMPLES, "looks", name))
    assert set(look.layouts) == {"medium", "single"}


def test_the_request_is_claimed_without_a_warning():
    module = _add_on()
    addon = MagicMock()
    addon.getAddonInfo.return_value = "script.example"
    addon.getSetting.return_value = "true"
    with patch.object(module.xbmcaddon, "Addon", return_value=addon), \
            patch.object(module.xbmc.Player, "play", create=True) as play, \
            patch.object(request_module, "load_look", side_effect=lambda folder, colors, within: load_look(LOOK, colors)), \
            patch.object(request_module, "_requires_us", return_value=True), \
            patch.object(request_module, "log") as log:
        item = MagicMock()
        assert module.play("smb://nas/a.mkv", item, start=30)
        request = claim("smb://nas/a.mkv")
    play.assert_called_once_with("smb://nas/a.mkv", item)
    item.setProperty.assert_called_once_with("StartOffset", "30")
    log.warning.assert_not_called()
    assert request is not None and request.look is not None
    assert (request.addon, request.start, request.position) == ("script.example", 30, "bottom_left")


def test_only_the_own_request_is_taken_back():
    module = _add_on()
    home = xbmcgui.Window(10000)
    with patch.object(module.xbmcaddon, "Addon"), patch.object(module.json, "dumps", return_value='{"id": "a"}'):
        module.write_request("a.mkv")
    module.withdraw_request("b")
    assert home.getProperty(module.PROPERTY)
    module.withdraw_request("a")
    assert not home.getProperty(module.PROPERTY)
    module.withdraw_request("a")


def test_the_skin_example_uses_published_names_only():
    # In the fullscreen video window Kodi hides whatever has no id.
    ids = [control.get("id") for control in ElementTree.parse(SKIN).iter("control")]
    assert all(ids) and len(ids) == len(set(ids))
    with open(SKIN, encoding="utf-8") as file:
        used = set(re.findall(r"ChapterNotify\.(\w+)", file.read()))
    assert used - {DRAWN_BY_SKIN.partition(".")[2]} <= set(NAMES)

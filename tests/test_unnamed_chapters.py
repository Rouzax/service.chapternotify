# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 Rouzax
"""A chapter without a name shows its number: Kodi gives no names for a Blu-ray or a DVD."""
from unittest.mock import MagicMock, patch

import pytest

from resources.lib import chapters
from resources.lib import player as player_module
from resources.lib.player import ChapterPlayer


@pytest.fixture
def player():
    addon = MagicMock()
    addon.getSetting.return_value = ""
    with patch.object(player_module, "log"), \
            patch.object(player_module.xbmcaddon, "Addon", return_value=addon), \
            patch.object(player_module.keymap, "sync"), \
            patch.object(chapters.xbmc, "getLocalizedString", return_value="Kapitel {0:d}"):
        yield ChapterPlayer()


def _parsed(player, name, trigger=False):
    info = {"chapter": 5, "count": 24, "name": name}
    with patch.object(player_module, "get_current_chapter", return_value=info), \
            patch.object(player, "_show_overlay") as show:
        if trigger:
            player._on_manual_trigger()
        else:
            player._poll_chapter_change()
    return show.call_args[0][0]


def _shown(player, name, trigger=False):
    return _parsed(player, name, trigger)["raw"]


@pytest.mark.parametrize("trigger", (False, True))
@pytest.mark.parametrize("name", ("", "The Heist", "FISHER - Ocean"))
def test_the_number_and_the_total_go_along(player, name, trigger):
    parsed = _parsed(player, name, trigger)
    assert (parsed["number"], parsed["total"]) == ("5", "24")


@pytest.mark.parametrize("trigger", (False, True))
@pytest.mark.parametrize("name", ("", "  ", "en:"))
def test_the_number_is_shown_in_the_language_of_kodi(player, name, trigger):
    assert _shown(player, name, trigger) == "Kapitel 5"


def test_a_name_stays_as_it_is(player):
    assert _shown(player, "The Heist") == "The Heist"


def test_a_translation_without_the_number_is_not_used(player):
    with patch.object(chapters.xbmc, "getLocalizedString", return_value=""):
        assert _shown(player, "") == "Chapter 5"

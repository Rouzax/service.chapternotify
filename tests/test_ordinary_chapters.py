# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 Rouzax
"""Movies, series and discs: which videos count, and how their names are read."""
from unittest.mock import MagicMock, patch
from urllib.parse import quote

import pytest

from resources.lib import chapters
from resources.lib import player as player_module
from resources.lib.player import ChapterPlayer
from resources.lib.request import Request

MUSIC, MOVIES = "smb://nas/Music/", "smb://nas/Movies/"
SETTINGS = {"path1": MUSIC, "path2": MOVIES, "names2": "1"}
NAME = "Part 1 - The Beginning"


@pytest.fixture
def make():
    settings = {}

    def _make(**more):
        settings.update({**SETTINGS, **more})
        return ChapterPlayer()
    addon = MagicMock()
    addon.getSetting.side_effect = lambda key: settings.get(key, "")
    with patch.object(player_module, "log"), patch.object(player_module.keymap, "sync"), \
            patch.object(player_module.xbmcaddon, "Addon", return_value=addon), \
            patch.object(chapters.xbmc, "getLocalizedString", return_value="Chapter {0:d}"):
        yield _make


def _parsed(player, file, name=NAME, request=None, tags=None):
    player._playing_file, player._request = file, request
    info = {"chapter": 5, "count": 24, "name": name}
    with patch.object(player_module, "get_current_chapter", return_value=info), \
            patch.object(player_module, "read_mkv_chapter_tags", return_value=tags or {}) as read, \
            patch.object(player, "_show_overlay") as show:
        player._poll_chapter_change()
    return {**show.call_args[0][0], "read": read.called}


@pytest.mark.parametrize("file, artist", [
    (MUSIC + "a.mkv", "Part 1"), (MOVIES + "a.mkv", ""), ("smb://nas/Other/a.mkv", "Part 1"),
    ("bluray://" + quote(MOVIES + "Film/", safe="") + "/BDMV/PLAYLIST/00800.mpls", "")])
def test_each_folder_has_its_own_way_to_read_names(make, file, artist):
    parsed = _parsed(make(), file)
    assert (parsed["artist"], parsed["raw"]) == (artist, NAME)


def test_videos_outside_the_folders_have_a_choice_too(make):
    assert _parsed(make(names_other="1"), "smb://nas/Other/a.mkv")["artist"] == ""


def test_the_music_details_in_the_file_are_not_used_for_a_name_as_written(make):
    tags = {5: "Someone - Something [X]"}
    movie = _parsed(make(), MOVIES + "a.mkv", tags=tags)
    assert (movie["raw"], movie["read"]) == (NAME, False)
    assert _parsed(make(), MUSIC + "a.mkv", tags=tags)["artist"] == "Someone"


@pytest.mark.parametrize("names, file, artist", [
    ("as_written", MUSIC + "a.mkv", ""), ("artist_track", MOVIES + "a.mkv", "Part 1"), (None, MOVIES + "a.mkv", "")])
def test_an_add_on_can_choose_for_its_video(make, names, file, artist):
    assert _parsed(make(), file, request=Request("script.example", names=names))["artist"] == artist


@pytest.mark.parametrize("name, raw, own", [
    ("", "Chapter 5", ""), ("00:12:31.000", "Chapter 5", ""), ("Chapter 05", "Chapter 5", ""),
    ("1984", "1984", "1984"), ("en:The Heist", "The Heist", "The Heist")])
@pytest.mark.parametrize("folder", [MUSIC, MOVIES])
def test_a_name_that_says_nothing_becomes_the_number(make, name, raw, own, folder):
    parsed = _parsed(make(), folder + "a.mkv", name)
    assert (parsed["raw"], parsed["name"]) == (raw, own)


def test_the_name_from_the_file_counts_when_kodi_has_none(make):
    assert _parsed(make(), MUSIC + "a.mkv", "", tags={5: "FISHER - Ocean"})["name"] == "FISHER - Ocean"


@pytest.mark.parametrize("everywhere, counts", [("true", True), ("false", False), ("", False)])
def test_all_videos_can_count(make, everywhere, counts):
    player = make(all_videos=everywhere)
    assert player._is_monitored("smb://nas/Other/a.mkv") is counts
    assert player._is_monitored(MOVIES + "a.mkv")


@pytest.mark.parametrize("settings", [
    {"path1": "smb://nas/", "names1": "0", "path2": MOVIES, "names2": "1"},
    {"path1": MOVIES, "names1": "1", "path2": "smb://nas/", "names2": "0"}])
def test_the_most_specific_folder_decides(make, settings):
    player = make(**settings)
    assert _parsed(player, MOVIES + "a.mkv")["artist"] == ""
    player._current_chapter = -1
    assert _parsed(player, MUSIC + "a.mkv")["artist"] == "Part 1"


@pytest.mark.parametrize("name", ["9" * 5000, "99:99", "12:75", "1:60:00"])
def test_a_number_or_time_that_cannot_be_one_is_a_name(make, name):
    assert _parsed(make(), MOVIES + "a.mkv", name)["raw"] == name


@pytest.mark.parametrize("name", ["5", "0005", "95:30", "1:02:03,500"])
def test_a_number_or_time_is_no_name(make, name):
    assert _parsed(make(), MOVIES + "a.mkv", name)["raw"] == "Chapter 5"


def test_the_name_from_the_file_counts_when_kodi_has_only_a_number(make):
    assert _parsed(make(), MUSIC + "a.mkv", "05", tags={5: "FISHER - Ocean"})["name"] == "FISHER - Ocean"


@pytest.mark.parametrize("name", ["Hoofdstuk 05", "Capitolo 5", "第 05 章", "Kapitel 5", "(05)00:25:36:868"])
def test_a_number_in_another_language_is_no_name(make, name):
    assert _parsed(make(), MOVIES + "a.mkv", name)["raw"] == "Chapter 5"


@pytest.mark.parametrize("name", ["Hoofdstuk 7", "Part 5", "Chapter 5: Alone", "(5) The Heist"])
def test_other_words_and_numbers_stay(make, name):
    assert _parsed(make(), MOVIES + "a.mkv", name)["raw"] == name

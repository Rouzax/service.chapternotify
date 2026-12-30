# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 Rouzax
"""An address of a video can hold a login or a token, so the log gets only its kind."""
import json
import time
from unittest.mock import MagicMock, patch
from urllib.parse import quote

import pytest
import xbmc
import xbmcgui

from resources.lib import chapters, log
from resources.lib import player as player_module
from resources.lib.player import ChapterPlayer
from resources.lib.request import REQUEST_PROPERTY

SHARE = "smb://someone:hunter2@nas/Sets/"
ADDRESSES = (
    SHARE + "a.mkv",
    "bluray://" + quote(SHARE + "Film/", safe="") + "/BDMV/PLAYLIST/1.mpls",
    "https://example.com/a.mkv?token=hunter2|Authorization=hunter2",
)


@pytest.mark.parametrize("address, kind", (
    (SHARE, "smb"), ("/media/a.mkv", "local"), ("C:\\a.mkv", "local"), ("", "local")))
def test_only_the_kind_is_given(address, kind):
    assert log.scheme(address) == kind


@pytest.mark.parametrize("address", ADDRESSES)
@pytest.mark.parametrize("asked", (False, True))
def test_no_line_of_a_playback_holds_the_login(address, asked):
    addon = MagicMock()
    addon.getSetting.side_effect = lambda key: SHARE if key == "path1" else "true" if key == "debug" else ""
    if asked:
        xbmcgui.Window(10000).setProperty(REQUEST_PROPERTY, json.dumps(
            {"interface": 1, "addon": "script.example", "file": SHARE + "other.mkv", "time": time.time()}))
    info = {"chapter": 1, "count": 9, "name": "A - B"}
    with patch.object(player_module.xbmcaddon, "Addon", return_value=addon), \
            patch.object(player_module.keymap, "sync"), \
            patch.object(player_module, "get_current_chapter", return_value=info), \
            patch.object(log, "_debug_enabled", False), \
            patch.object(xbmc, "log") as written:
        log.init()
        player = ChapterPlayer()
        with patch.object(player, "getPlayingFile", return_value=address, create=True), \
                patch.object(player, "_show_overlay"):
            player.onAVStarted()
            player._poll_chapter_change()
            player._resolve_chapter_name(1, address, "A")
    lines = [call[0][0] for call in written.call_args_list]
    assert lines
    assert not [line for line in lines if "hunter2" in line]


def test_an_error_of_the_file_reader_does_not_hold_it():
    with patch.object(chapters.xbmcvfs, "File", create=True,
                      side_effect=OSError(2, "No such file", ADDRESSES[0])), \
            patch.object(xbmc, "log") as written:
        chapters.read_mkv_chapter_tags(ADDRESSES[0])
    assert "hunter2" not in str(written.call_args_list)

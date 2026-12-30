# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 Rouzax
"""Kodi wraps the address of a Blu-ray; the folder of the user still counts."""
from unittest.mock import MagicMock, patch
from urllib.parse import quote

import pytest

from resources.lib import player as player_module
from resources.lib.player import ChapterPlayer

FOLDER = "smb://nas/Movies/"
DISC = quote(FOLDER + "Film (2020)/", safe="")
IMAGE = quote("udf://" + quote(FOLDER + "Film.iso", safe="") + "/", safe="")


@pytest.mark.parametrize("playing, counts", (
    (FOLDER + "Film.mkv", True),
    ("bluray://" + DISC + "/BDMV/PLAYLIST/00800.mpls", True),
    ("bluray://" + IMAGE + "/BDMV/PLAYLIST/00800.mpls", True),
    ("bluray://" + quote("smb://nas/Other/Film/", safe="") + "/BDMV/PLAYLIST/00800.mpls", False),
    ("bluray://", False),
))
def test_a_disc_in_the_folder_counts(playing, counts):
    addon = MagicMock()
    addon.getSetting.side_effect = lambda key: FOLDER if key == "path1" else ""
    with patch.object(player_module, "log"), patch.object(player_module.keymap, "sync"), \
            patch.object(player_module.xbmcaddon, "Addon", return_value=addon):
        assert ChapterPlayer()._matches_configured_path(playing) is counts

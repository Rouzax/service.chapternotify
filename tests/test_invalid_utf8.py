# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 Rouzax
"""Text that is not valid UTF-8 must never travel back into the Kodi API.

Kodi decodes strings for Python with surrogateescape, so an invalid byte in a
chapter name or path arrives as a lone surrogate. Kodi does not check the NULL
that PyUnicode_AsUTF8 returns for one, so passing it to any API call, xbmc.log
included, crashes Kodi.
"""
from unittest.mock import patch

from resources.lib import log
from resources.lib.chapters import get_current_chapter, read_mkv_chapter_tags

BAD = b"Ti\xebsto - Adagio".decode("utf-8", "surrogateescape")


def _labels(name):
    return {"Player.Chapter": "1", "Player.ChapterCount": "3",
            "Player.ChapterName": name}.get


def test_log_line_is_always_encodable():
    with patch("resources.lib.log.xbmc.log") as sink:
        log.info("Playback started", event="playback.start", file=BAD)
    line = sink.call_args[0][0]
    line.encode("utf-8")  # raises if a surrogate survived
    assert "file=Ti?sto - Adagio" in line


def test_log_keeps_valid_non_ascii():
    with patch("resources.lib.log.xbmc.log") as sink:
        log.info("Chapter changed", name="Tiësto ☃")
    assert "name=Tiësto ☃" in sink.call_args[0][0]


def test_chapter_name_gets_replacement_character():
    with patch("resources.lib.chapters.xbmc.getInfoLabel", side_effect=_labels(BAD)):
        chapter = get_current_chapter()
    assert chapter is not None
    assert chapter["name"] == "Ti�sto - Adagio"


def test_valid_chapter_name_is_unchanged():
    with patch("resources.lib.chapters.xbmc.getInfoLabel", side_effect=_labels("Tiësto ☃")):
        chapter = get_current_chapter()
    assert chapter is not None
    assert chapter["name"] == "Tiësto ☃"


def test_unencodable_path_is_never_opened():
    with patch("resources.lib.chapters.xbmcvfs") as vfs:
        assert read_mkv_chapter_tags("/music/" + BAD + ".mkv") == {}
    vfs.File.assert_not_called()

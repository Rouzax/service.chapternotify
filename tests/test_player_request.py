# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 Rouzax
"""What a request changes for the video it was claimed for, and only for that one."""
from unittest.mock import MagicMock, patch

import pytest

from resources.lib import player as player_module
from resources.lib.player import MODE_AUTO, MODE_MANUAL, ChapterPlayer
from resources.lib.request import Request


class _Scene:
    def __init__(self):
        self.now = 100.0
        self.position = 0.0
        self.chapter = 1
        self.file = "/sets/a.mkv"
        self.folder = ""
        self.allow = "true"
        self.request = None
        self.shown = []
        self.fail = 0
        self.player = ChapterPlayer()
        self.player._trigger_mode = MODE_AUTO

    def create(self, parsed, request=None):
        if self.fail:
            self.fail -= 1
            raise RuntimeError("no such image")
        self.shown.append((self.chapter, request))
        return MagicMock()

    def start(self, request=None, file="/sets/a.mkv"):
        self.request, self.file = request, file
        self.player.onAVStarted()

    def tick(self, after=1.0):
        """Give what this tick showed."""
        self.now += after
        before = len(self.shown)
        self.player.tick()
        return self.shown[before:]


@pytest.fixture
def scene():
    addon = MagicMock()
    with patch.object(player_module, "log") as log, \
            patch.object(player_module.xbmcaddon, "Addon", return_value=addon), \
            patch.object(player_module.keymap, "sync"), \
            patch.object(player_module.keymap, "parse_mode", return_value=MODE_AUTO), \
            patch.object(player_module.keymap, "normalize_key", return_value="i"):
        made = _Scene()
        made.log = log  # type: ignore[attr-defined]
        addon.getSetting.side_effect = lambda key: {"path1": made.folder, "duration": "10", "allow_looks": made.allow}.get(key, "")
        with patch.object(player_module, "create_chapter_overlay", side_effect=made.create), \
                patch.object(player_module, "claim", side_effect=lambda playing: made.request), \
                patch.object(player_module.time, "monotonic", side_effect=lambda: made.now), \
                patch.object(made.player, "getPlayingFile", side_effect=lambda: made.file), \
                patch.object(made.player, "getTime", side_effect=lambda: made.position), \
                patch.object(player_module, "get_current_chapter",
                             side_effect=lambda: {"chapter": made.chapter, "count": 9, "name": "A - B"}):
            yield made


ASKED = Request("script.example")


def test_a_request_needs_no_folder(scene):
    scene.start(ASKED)
    assert scene.tick() == [(1, ASKED)]


def test_without_a_request_the_folder_decides(scene):
    scene.start()
    assert scene.tick() == []
    scene.folder = "/sets"
    scene.start()
    assert scene.tick() == [(1, None)]


def test_a_video_that_replaces_another_does_not_inherit_its_request(scene):
    scene.start(ASKED)
    scene.tick()
    # Kodi does not always report the end of a video that another one replaces.
    scene.start(None, "/films/b.mkv")
    scene.chapter = 2
    assert scene.tick() == []


def test_a_replaced_video_in_a_folder_gets_our_own_look(scene):
    scene.folder = "/sets"
    scene.start(ASKED)
    scene.tick()
    scene.start(None)
    assert scene.tick() == [(1, None)]


def test_the_request_ends_with_playback(scene):
    scene.start(ASKED)
    scene.tick()
    scene.player.onPlayBackStopped()
    scene.tick()
    scene.player._on_manual_trigger()
    assert scene.shown[-1] == (1, None)


def test_a_file_that_cannot_be_read_ends_the_previous_request_too(scene):
    scene.start(ASKED)
    with patch.object(scene.player, "getPlayingFile", side_effect=RuntimeError):
        scene.player.onAVStarted()
    assert scene.tick() == []


@pytest.mark.parametrize("mode, automatic, shows", [
    (MODE_AUTO, None, True), (MODE_AUTO, False, False), (MODE_MANUAL, None, False), (MODE_MANUAL, True, True)])
def test_automatic_beats_the_mode(scene, mode, automatic, shows):
    scene.player._trigger_mode = mode
    scene.start(ASKED._replace(automatic=automatic))
    assert bool(scene.tick()) == shows


def test_the_trigger_key_shows_the_look_of_the_request(scene):
    asked = ASKED._replace(automatic=False)
    scene.start(asked)
    scene.player._on_manual_trigger()
    assert scene.shown == [(1, asked)]


def test_the_duration_of_the_request_counts(scene):
    scene.start(ASKED._replace(duration=3))
    scene.tick()
    overlay = scene.player._overlay
    scene.tick(2.9)
    overlay.hide.assert_not_called()
    scene.tick(0.2)
    overlay.hide.assert_called_once()


def test_after_a_jump_the_track_before_it_is_not_named(scene):
    scene.start(ASKED._replace(start=100.0))
    scene.position = 99.35
    assert scene.tick(0.25) == []
    scene.chapter, scene.position = 2, 100.6
    assert [chapter for chapter, _ in scene.tick(0.25)] == [2]
    # Later jumps back by the user are not held.
    scene.chapter, scene.position = 1, 5.0
    assert [chapter for chapter, _ in scene.tick()] == [1]


def test_it_does_not_wait_for_ever_for_the_start(scene):
    scene.start(ASKED._replace(start=100.0))
    scene.position = 40.0
    assert scene.tick(4.9) == []
    assert len(scene.tick(0.2)) == 1


def test_a_look_that_cannot_be_drawn_is_replaced_by_ours_for_the_rest_of_the_video(scene):
    asked = ASKED._replace(look=MagicMock(), position="top_left")
    scene.start(asked)
    scene.fail = 1
    assert scene.tick() == []
    ours = asked._replace(look=None)
    assert scene.tick(0.25) == [(1, ours)]
    scene.chapter = 2
    assert scene.tick() == [(2, ours)]
    scene.log.warning.assert_called_once()
    scene.log.error.assert_not_called()


def test_nothing_is_named_between_the_start_of_the_player_and_of_the_video(scene):
    scene.start(ASKED)
    scene.tick()
    # The player already reports the chapter of the next video, while its request is not claimed yet.
    scene.player.onPlayBackStarted()
    scene.chapter = 2
    assert scene.tick() == []
    scene.start(ASKED)
    assert scene.tick() == [(2, ASKED)]


def test_it_looks_more_often_while_it_waits_for_the_start(scene):
    scene.start(ASKED._replace(start=100.0))
    assert scene.player.get_tick_interval_ms() == 250
    scene.position = 101.0
    scene.tick()
    assert scene.player.get_tick_interval_ms() == 1000


def test_two_quick_starts_do_not_lose_the_request(scene):
    # The first onAVStarted already finds the second request, because the file is the same.
    scene.player.onPlayBackStarted()
    scene.start(ASKED)
    scene.player.onPlayBackStarted()
    scene.now += 60
    scene.start(None)
    assert scene.tick() == [(1, ASKED)]


def test_a_request_is_not_carried_to_another_file_or_a_later_start(scene):
    scene.start(ASKED)
    scene.player.onPlayBackStarted()
    scene.start(None, "/films/b.mkv")
    assert scene.tick() == []
    scene.start(None)
    assert scene.tick() == []
    scene.start(ASKED)
    scene.tick(6)
    scene.player.onPlayBackStarted()
    scene.start(None)
    assert scene.tick() == []


def test_it_does_not_look_more_often_for_ever(scene):
    scene.start(ASKED._replace(start=100.0, automatic=False))
    scene.tick(6)
    assert scene.player.get_tick_interval_ms() == 1000


def test_a_look_that_is_not_allowed_is_not_blamed(scene):
    scene.allow = "false"
    scene.start(ASKED._replace(look=MagicMock()))
    assert "look.not_allowed" in str(scene.log.info.call_args_list)
    scene.fail = 1
    scene.tick()
    scene.log.warning.assert_not_called()
    scene.log.error.assert_called_once()


def test_addresses_are_not_logged_at_info_for_a_request(scene):
    scene.start(ASKED, "smb://user:pw@nas/a.mkv")
    scene.tick()
    assert "nas" not in str(scene.log.info.call_args_list)

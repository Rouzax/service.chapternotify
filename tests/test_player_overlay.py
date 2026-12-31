# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 Rouzax
"""When the player shows, hides and removes the notification."""
from unittest.mock import MagicMock, patch

import pytest

from resources.lib import player as player_module
from resources.lib.drawing import ControlsGone
from resources.lib.player import MODE_AUTO, MODE_BOTH, ChapterPlayer


class _Scene:
    """A player on a monitored video, with a clock and a list of what was done to the drawings."""

    def __init__(self):
        self.now = 100.0
        self.chapter = 1
        self.done = []
        self.shown = 0
        self.requests = []
        self.player = ChapterPlayer()
        self.player._active = True
        self.player._duration = 5
        self.player._trigger_mode = MODE_AUTO

    def create(self, parsed, request=None):
        self.requests.append(request)
        self.shown += 1
        number = self.shown
        self.done.append("show %d" % number)
        drawing = MagicMock()
        drawing.hide.side_effect = lambda: self.done.append("hide %d" % number)
        drawing.remove.side_effect = lambda: self.done.append("remove %d" % number)
        return drawing

    def tick(self, after=0.0):
        """Let time pass and tick; give what this did."""
        self.now += after
        self.done.clear()
        self.player.tick()
        return list(self.done)


@pytest.fixture
def scene():
    with patch.object(player_module, "log"), \
            patch.object(player_module.xbmcaddon, "Addon") as addon, \
            patch.object(player_module.keymap, "sync"), \
            patch.object(player_module.keymap, "parse_mode", return_value=MODE_AUTO), \
            patch.object(player_module.keymap, "normalize_key", return_value="i"):
        addon.return_value.getSetting.return_value = ""
        made = _Scene()
        with patch.object(player_module, "create_chapter_overlay", side_effect=made.create), \
                patch.object(player_module.time, "monotonic", side_effect=lambda: made.now), \
                patch.object(player_module, "get_current_chapter",
                             side_effect=lambda: {"chapter": made.chapter, "count": 9, "name": "A - B"}):
            yield made


def test_it_hides_after_its_duration_and_is_removed_after_the_animation(scene):
    assert scene.tick() == ["show 1"]
    assert scene.tick(4.9) == []
    assert scene.tick(0.1) == ["hide 1"]
    assert scene.tick(0.25) == []
    assert scene.tick(0.25) == ["remove 1"]
    assert scene.tick(10) == []


def test_a_new_chapter_replaces_the_one_on_screen(scene):
    scene.tick()
    scene.chapter = 2
    assert scene.tick(1) == ["remove 1", "show 2"]


def test_a_new_chapter_replaces_one_that_is_leaving(scene):
    scene.tick()
    scene.tick(5)
    scene.chapter = 2
    assert scene.tick(0.1) == ["remove 1", "show 2"]


def test_the_trigger_key_replaces_the_one_on_screen(scene):
    scene.tick()
    scene.done.clear()
    scene.player._on_manual_trigger()
    assert scene.done == ["remove 1", "show 2"]


def test_the_trigger_key_shows_it_again_while_it_is_leaving(scene):
    scene.player._trigger_mode = MODE_BOTH
    scene.tick()
    scene.tick(5)
    scene.done.clear()
    scene.player._on_manual_trigger()
    assert scene.done == ["remove 1", "show 2"]
    assert scene.tick(1) == []


@pytest.mark.parametrize("event", ["onPlayBackStopped", "onPlayBackEnded"])
def test_after_the_video_the_next_tick_removes_it(scene, event):
    scene.tick()
    scene.done.clear()
    getattr(scene.player, event)()
    assert scene.done == []
    assert scene.tick() == ["remove 1"]


def test_after_the_video_one_that_was_leaving_goes_too(scene):
    scene.tick()
    scene.tick(5)
    scene.player.onPlayBackStopped()
    assert scene.tick() == ["remove 1"]


def test_a_summoned_one_goes_with_a_video_that_is_not_monitored(scene):
    scene.player._active = False
    scene.player._on_manual_trigger()
    scene.player.onPlayBackStopped()
    assert scene.tick() == ["remove 1"]


def test_the_next_video_shows_its_first_chapter(scene):
    """Kodi can report the end of one video and the start of the next between two ticks."""
    scene.tick()
    scene.player.onPlayBackEnded()
    with patch.object(scene.player, "getPlayingFile", return_value="/x.mkv", create=True), \
            patch.object(scene.player, "_is_monitored", return_value=True):
        scene.player.onAVStarted()
    scene.player._duration = 5
    assert scene.tick() == ["remove 1", "show 2"]
    assert scene.tick(1) == []


def test_the_service_ending_hides_it(scene):
    """Removing waits for Kodi's own thread, which can be the one that waits for the service."""
    scene.tick()
    scene.done.clear()
    scene.player.cleanup()
    assert scene.done == ["hide 1"]


def test_controls_are_only_removed_while_the_video_is_fullscreen(scene, fullscreen):
    """A reload of the skin leaves the video first, and deletes controls that Kodi then still has to remove."""
    fullscreen.return_value = True
    scene.tick()
    fullscreen.return_value = False
    assert scene.tick(5) == ["hide 1"]
    assert scene.tick(1) == []
    scene.player.onPlayBackStopped()
    assert scene.tick(1) == []
    fullscreen.return_value = True
    assert scene.tick(1) == ["remove 1"]
    assert scene.tick(1) == []


def test_a_hidden_one_goes_before_a_new_one_is_drawn(scene, fullscreen):
    """After a reload of the window a new one gets the numbers of the old one, and
    removing the old one afterwards would make Kodi delete the new controls twice."""
    fullscreen.return_value = True
    scene.tick()
    fullscreen.return_value = False
    scene.tick(5)
    scene.chapter = 2

    def back_during_the_read(*_):
        fullscreen.return_value = True
        return "Artist - Track"

    with patch.object(scene.player, "_resolve_chapter_name", side_effect=back_during_the_read):
        assert scene.tick(1) == ["remove 1", "show 2"]
    assert scene.tick(1) == []


def test_after_a_stop_it_hides_at_once_and_goes_with_the_next_video(scene, fullscreen):
    fullscreen.return_value = True
    scene.tick()
    scene.player.onPlayBackStopped()
    fullscreen.return_value = False
    assert scene.tick() == ["hide 1"]
    scene.chapter = 2
    scene.player._active = True
    fullscreen.return_value = True
    assert scene.tick(9) == ["remove 1", "show 2"]


@pytest.mark.parametrize("value, seconds", [("15", 15), ("", 5), ("x", 5)])
def test_the_duration_is_read_when_the_service_starts(value, seconds):
    addon = MagicMock()
    addon.getSetting.side_effect = lambda key: value if key == "duration" else ""
    with patch.object(player_module.xbmcaddon, "Addon", return_value=addon), \
            patch.object(player_module.keymap, "sync"):
        assert ChapterPlayer()._duration == seconds


def test_one_that_was_lost_in_a_skin_reload_is_drawn_again(scene):
    with patch.object(player_module, "create_chapter_overlay", side_effect=ControlsGone("no")):
        assert scene.tick() == []
    assert scene.tick(1) == ["show 1"]
    assert scene.tick(1) == []


@pytest.fixture
def fullscreen():
    with patch.object(player_module.xbmc, "getCondVisibility", return_value=False) as condition:
        yield condition


def test_nothing_is_drawn_while_the_video_is_not_fullscreen(scene, fullscreen):
    assert scene.tick() == []
    fullscreen.assert_called_with("Window.IsActive(fullscreenvideo)")


def test_coming_back_within_its_time_shows_it(scene, fullscreen):
    scene.tick()
    fullscreen.return_value = True
    assert scene.tick(4) == ["show 1"]
    assert scene.tick(4.9) == []
    assert scene.tick(0.2) == ["hide 1"]


def test_coming_back_later_does_not(scene, fullscreen):
    scene.tick()
    fullscreen.return_value = True
    assert scene.tick(5) == []


def test_only_the_last_chapter_waits(scene, fullscreen):
    scene.tick()
    scene.chapter = 2
    scene.tick(1)
    fullscreen.return_value = True
    assert scene.tick(1) == ["show 1"]
    assert scene.tick(1) == []


@pytest.mark.parametrize("event", ["onPlayBackStopped", "onPlayBackEnded"])
def test_one_that_waits_goes_with_its_video(scene, fullscreen, event):
    scene.tick()
    getattr(scene.player, event)()
    fullscreen.return_value = True
    assert scene.tick() == []


def test_a_failure_to_draw_is_logged_and_does_not_stop_the_service(scene):
    with patch.object(player_module, "create_chapter_overlay", side_effect=RuntimeError("no")):
        assert scene.tick() == []
    assert scene.tick(1) == []
    scene.chapter = 2
    assert scene.tick(1) == ["show 1"]

# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 Rouzax
from unittest.mock import MagicMock, patch

import pytest
import xbmcgui

from resources.lib import actions


def test_show_sets_the_trigger_property():
    actions.main(["default.py", "show"])
    assert xbmcgui.Window(10000).getProperty(actions.TRIGGER_PROPERTY).isdigit()


def test_unknown_or_missing_action_does_nothing():
    actions.main(["default.py"])
    actions.main(["default.py", "nonsense"])
    assert xbmcgui.Window(10000).getProperty(actions.TRIGGER_PROPERTY) == ""


def _remove_keymap(installed, removed=True):
    addon = MagicMock()
    addon.getAddonInfo.return_value = "Chapter Notify"
    addon.getLocalizedString.side_effect = lambda string_id: "#{}".format(string_id)
    dialog = MagicMock()
    with patch("resources.lib.keymap.is_installed", return_value=installed), \
            patch("resources.lib.keymap.remove", return_value=removed) as remove, \
            patch("resources.lib.log.init"), \
            patch("xbmcaddon.Addon", return_value=addon), \
            patch.object(actions.xbmcgui, "Dialog", return_value=dialog):
        actions.main(["default.py", "remove_keymap"])
    return remove, dialog.notification.call_args.args


def test_remove_keymap_reports_success():
    remove, args = _remove_keymap(installed=True)
    remove.assert_called_once_with()
    assert args[:2] == ("Chapter Notify", "#32200")


def test_remove_keymap_reports_failure():
    _, args = _remove_keymap(installed=True, removed=False)
    assert args[1] == "#32201"
    assert args[2] == xbmcgui.NOTIFICATION_ERROR


def test_remove_keymap_when_absent_removes_nothing():
    remove, args = _remove_keymap(installed=False)
    remove.assert_not_called()
    assert args[1] == "#32202"


def _test_overlay(waits, key_at=None):
    """Run "Test overlay". `waits` answers waitForAbort, `key_at` is the wait during which a key comes."""
    dialogs, seen = [], []
    drawing = MagicMock()

    def create(parsed, window):
        dialogs.append(window)
        seen.append((parsed["artist"], parsed["track"], parsed["label"], window.shown))
        return drawing

    def wait(seconds):
        waited.append(seconds)
        if len(waited) == key_at:
            dialogs[0].onAction(MagicMock())
        return waits
    waited: list = []
    monitor = MagicMock()
    monitor.waitForAbort.side_effect = wait
    with patch("resources.lib.overlay.create_chapter_overlay", side_effect=create), \
            patch("resources.lib.log.init"), patch.object(actions.xbmc, "Monitor", return_value=monitor):
        actions.main(["default.py", "test_overlay"])
    return dialogs[0], drawing, seen, sum(waited)


def test_test_overlay_shows_a_track_and_then_a_movie_chapter():
    dialog, drawing, seen, waited = _test_overlay(waits=False)
    assert seen == [("FISHER & AR/CO", "Ocean", "CATCH & RELEASE", True), ("", "", "", True)]
    assert 8 <= waited < 10
    assert drawing.hide.call_count == drawing.remove.call_count == 2
    assert not dialog.shown


def test_test_overlay_closes_on_any_key():
    dialog, drawing, _, waited = _test_overlay(waits=False, key_at=3)
    assert waited < 1
    drawing.remove.assert_called_once_with()
    assert not dialog.shown


def test_test_overlay_ends_with_kodi():
    dialog, drawing, _, waited = _test_overlay(waits=True)
    assert waited < 1
    drawing.remove.assert_called_once_with()
    assert not dialog.shown


def test_test_overlay_leaves_no_window_open_after_an_error():
    opened = []

    def fail(parsed, window):
        opened.append(window)
        raise RuntimeError("no")
    with patch("resources.lib.overlay.create_chapter_overlay", side_effect=fail), \
            patch("resources.lib.log.init"), pytest.raises(RuntimeError, match="no"):
        actions.main(["default.py", "test_overlay"])
    assert not opened[0].shown

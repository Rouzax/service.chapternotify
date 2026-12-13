# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 Rouzax
from unittest.mock import MagicMock, patch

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

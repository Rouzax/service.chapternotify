# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 Rouzax
"""Pytest configuration: mock the xbmc* modules so addon code can be imported
in a non-Kodi environment for unit testing.

Real Kodi behavior is verified via the manual smoke test matrix in
docs/plans/2026-04-08-button-trigger-design.md.
"""
# pyright: reportAttributeAccessIssue=false
import sys
import types
from unittest.mock import MagicMock

import pytest


def _make_module(name):
    mod = types.ModuleType(name)
    sys.modules[name] = mod
    return mod


class _FakePlayer:
    """Stub for xbmc.Player so addon classes can subclass it without a real Kodi."""

    def __init__(self, *args, **kwargs):
        pass

    def isPlaying(self):
        return False

    def getPlayingFile(self):
        return ""

    def getTotalTime(self):
        return 0.0

    def getTime(self):
        return 0.0


class _FakeWindow:
    """Stub for xbmcgui.Window with dict-backed property storage.

    Real Kodi behavior: Window(id) is a singleton per window_id - any two
    calls with the same id return the same backing store. This stub matches
    that behavior so tests that set a property on Window(10000) in one call
    and read it from a separate Window(10000) call see the same value.
    """

    _instances: dict = {}

    def __new__(cls, window_id=0):
        if window_id not in cls._instances:
            instance = super().__new__(cls)
            instance._window_id = window_id
            instance._properties = {}
            instance.controls = []
            instance.size = (1920, 1080)
            cls._instances[window_id] = instance
        return cls._instances[window_id]

    def __init__(self, window_id=0):
        pass  # already initialised in __new__

    def getProperty(self, key):
        return self._properties.get(key, "")

    def setProperty(self, key, value):
        self._properties[key] = value

    def clearProperty(self, key):
        self._properties.pop(key, None)

    def getWidth(self):
        return self.size[0]

    def getHeight(self):
        return self.size[1]

    def addControls(self, controls):
        for control in controls:
            control.number = len(self.controls) + 3001
            self.controls.append(control)

    def getControl(self, number):
        for control in self.controls:
            if control.number == number:
                return control
        raise RuntimeError("Non-Existent Control %d" % number)

    def removeControls(self, controls):
        """Like Kodi, which looks for the number only and then deletes what it was given."""
        for control in controls:
            if control.number not in [other.number for other in self.controls]:
                raise RuntimeError("Control does not exist in window")
            control.crash_if_deleted()
            self.controls.remove(control)

    def reload_skin(self):
        for control in self.controls:
            control.deleted = True
        self.controls.clear()


class _FakeWindowDialog(_FakeWindow):
    """Stub for xbmcgui.WindowDialog: every one is a window of its own."""

    def __new__(cls):
        instance = object.__new__(cls)
        instance._properties = {}
        instance.controls = []
        instance.size = (1920, 1080)
        instance.shown = False
        return instance

    def __init__(self):
        pass

    def show(self):
        self.shown = True

    def close(self):
        self.shown = False


class _FakeControl:
    """Stub for the controls. `calls` holds the name of every setter that was called."""

    def __init__(self, x, y, width, height):
        self.place = (x, y, width, height)
        self.calls = []
        self.number = 0
        self.deleted = False
        self.visible = True
        self.condition = ""
        self.animations = []

    def crash_if_deleted(self):
        assert not self.deleted, "Kodi would crash: this control was deleted"

    def getId(self):
        return self.number

    def getX(self):
        return self.place[0]

    def getY(self):
        return self.place[1]

    def getWidth(self):
        return self.place[2]

    def getHeight(self):
        return self.place[3]

    def setVisible(self, visible):
        self.crash_if_deleted()
        self.calls.append("setVisible")
        self.visible = visible

    def setVisibleCondition(self, condition, allowHiddenFocus=False):
        self.crash_if_deleted()
        self.calls.append("setVisibleCondition")
        self.condition = condition

    def setAnimations(self, animations):
        self.crash_if_deleted()
        self.calls.append("setAnimations")
        self.animations = animations


class _FakeControlImage(_FakeControl):
    def __init__(self, x, y, width, height, filename, aspectRatio=0, colorDiffuse=None):
        super().__init__(x, y, width, height)
        self.filename = filename
        self.aspect = aspectRatio
        self.color = colorDiffuse


class _FakeControlLabel(_FakeControl):
    def __init__(self, x, y, width, height, label, font=None, textColor=None, disabledColor=None, alignment=0):
        super().__init__(x, y, width, height)
        self.text = label
        self.font = font
        self.color = textColor
        self.alignment = alignment


class _FakeControlFadeLabel(_FakeControl):
    def __init__(self, x, y, width, height, font=None, textColor=None, _alignment=0):
        super().__init__(x, y, width, height)
        self.text = ""
        self.font = font
        self.color = textColor
        self.alignment = _alignment

    def addLabel(self, label):
        self.calls.append("addLabel")
        self.text = label


class _FakeControlTextBox(_FakeControl):
    def __init__(self, x, y, width, height, font=None, textColor=None):
        super().__init__(x, y, width, height)
        self.text = ""
        self.font = font
        self.color = textColor

    def setText(self, text):
        self.calls.append("setText")
        self.text = text


# xbmc
xbmc = _make_module("xbmc")
xbmc.log = MagicMock()
xbmc.LOGDEBUG = 0
xbmc.LOGINFO = 1
xbmc.LOGWARNING = 2
xbmc.LOGERROR = 3
xbmc.LOGFATAL = 4
xbmc.executebuiltin = MagicMock()
xbmc.getInfoLabel = MagicMock(return_value="")
xbmc.getCondVisibility = MagicMock(return_value=True)
xbmc.getLocalizedString = MagicMock(return_value="")
xbmc.Player = _FakePlayer
xbmc.Monitor = MagicMock
xbmc.sleep = MagicMock()
xbmc.getSkinDir = MagicMock(return_value="skin.estuary")
xbmc.executeJSONRPC = MagicMock(return_value="{}")


# xbmcgui
xbmcgui = _make_module("xbmcgui")
xbmcgui.Window = _FakeWindow
xbmcgui.WindowDialog = _FakeWindowDialog
xbmcgui.ControlImage = _FakeControlImage
xbmcgui.ControlLabel = _FakeControlLabel
xbmcgui.ControlFadeLabel = _FakeControlFadeLabel
xbmcgui.ControlTextBox = _FakeControlTextBox
xbmcgui.Dialog = MagicMock
xbmcgui.NOTIFICATION_INFO = "info"
xbmcgui.NOTIFICATION_WARNING = "warning"
xbmcgui.NOTIFICATION_ERROR = "error"


# xbmcaddon
xbmcaddon = _make_module("xbmcaddon")
xbmcaddon.Addon = MagicMock


# xbmcvfs
xbmcvfs = _make_module("xbmcvfs")
xbmcvfs.translatePath = MagicMock(side_effect=lambda p: p)
xbmcvfs.exists = MagicMock(return_value=False)
xbmcvfs.mkdirs = MagicMock(return_value=True)
xbmcvfs.delete = MagicMock(return_value=True)


@pytest.fixture(autouse=True)
def _reset_kodi_mocks():
    """Reset cumulative mock state between tests."""
    _FakeWindow._instances.clear()
    yield
    xbmc.executebuiltin.reset_mock()
    xbmc.log.reset_mock()
    xbmc.getInfoLabel.reset_mock()
    xbmcvfs.translatePath.reset_mock()
    xbmcvfs.exists.reset_mock()
    xbmcvfs.mkdirs.reset_mock()
    xbmcvfs.delete.reset_mock()
    _FakeWindow._instances.clear()

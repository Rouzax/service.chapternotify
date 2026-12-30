# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 Rouzax
"""Reading and claiming what another add-on asks for a video."""
import json
import os
import time
from unittest.mock import patch

import pytest
import xbmcgui

from resources.lib import request as request_module
from resources.lib.request import REQUEST_PROPERTY, claim, same_address

FILE = "nfs://server/Festivals/set.mkv"
OWN_LOOK = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "resources", "look")


@pytest.fixture(autouse=True)
def log():
    with patch.object(request_module, "log") as fake:
        yield fake


def ask(**fields):
    data = {"interface": 1, "addon": "script.example", "file": FILE, "time": time.time(), **fields}
    write(json.dumps({key: value for key, value in data.items() if value != "absent"}))


def write(raw):
    xbmcgui.Window(10000).setProperty(REQUEST_PROPERTY, raw)


def left():
    return bool(xbmcgui.Window(10000).getProperty(REQUEST_PROPERTY))


def test_nothing_was_asked():
    assert claim(FILE) is None


def test_a_request_is_claimed_once_and_absent_values_stay_open(log):
    ask()
    request = claim(FILE)
    assert request is not None
    assert request == ("script.example", None, None, None, None, None, None)
    assert not left()
    assert claim(FILE) is None
    log.warning.assert_not_called()


def test_all_values_are_read():
    ask(id="x", start=1834.5, automatic=False, position="bottom_right", duration=5, show_label=False,
        look={"folder": OWN_LOOK, "colors": {"Text": "FF000000"}}, later="unknown fields are ignored")
    request = claim(FILE)
    assert request is not None and request.look is not None
    assert request[:6] == ("script.example", 1834.5, False, "bottom_right", 5, False)
    assert request.look.colors["Text"] == "FF000000"


def test_a_request_for_another_video_stays():
    ask()
    assert claim("nfs://server/Festivals/other.mkv") is None
    assert left()
    assert claim(FILE) is not None


@pytest.mark.parametrize("age, claimed", [(179, True), (-179, True), (181, False), (-181, False)])
def test_an_old_request_is_dropped(age, claimed):
    ask(time=time.time() - age)
    assert (claim(FILE) is not None) == claimed
    assert not left()


def test_an_old_request_for_another_video_is_dropped_too():
    ask(time=time.time() - 200)
    assert claim("other.mkv") is None
    assert not left()


@pytest.mark.parametrize("fields", [
    {"interface": "absent"}, {"interface": 2}, {"interface": True}, {"interface": []},
    {"addon": "absent"}, {"addon": ""}, {"addon": 5},
    {"file": "absent"}, {"file": None}, {"file": ""},
    {"time": "absent"}, {"time": "now"}, {"time": True}, {"time": 10 ** 400}, {"time": float("nan")},
])
def test_a_request_without_what_is_required_is_ignored_with_one_warning(log, fields):
    ask(**fields)
    assert claim(FILE) is None
    assert not left()
    log.warning.assert_called_once()


@pytest.mark.parametrize("raw", ["{", "[]", "5", "null", '"text"', "[" * 100000, "\udcff"])
def test_no_valid_json_is_ignored_with_one_warning(log, raw):
    write(raw)
    assert claim(FILE) is None
    assert not left()
    log.warning.assert_called_once()


@pytest.mark.parametrize("name, value", [
    ("start", -1), ("start", "5"), ("start", float("inf")), ("start", 10 ** 400), ("start", True),
    ("automatic", 1), ("automatic", "true"),
    ("position", "middle"), ("position", []), ("position", 4),
    ("duration", 2), ("duration", 16), ("duration", "5"), ("duration", True),
    ("show_label", 0), ("show_label", "no"),
    ("look", "folder"), ("look", {}), ("look", {"folder": 5}), ("look", {"folder": "/nowhere"}),
    ("look", {"folder": "\ud800"}), ("look", {"folder": OWN_LOOK, "colors": []}),
    ("look", {"folder": OWN_LOOK, "colors": {"Text": "red"}}),
])
def test_a_wrong_value_counts_as_absent_with_one_warning(log, name, value):
    ask(**{name: value})
    request = claim(FILE)
    assert request is not None
    assert getattr(request, name) is None
    log.warning.assert_called_once()


def test_null_means_absent(log):
    ask(start=None, automatic=None, position=None, duration=None, show_label=None, look=None)
    assert claim(FILE) is not None
    log.warning.assert_not_called()


def test_the_address_is_logged_at_debug_only(log):
    ask(position="middle")
    claim(FILE)
    for call in log.info.call_args_list + log.warning.call_args_list:
        assert "Festivals" not in str(call)


@pytest.mark.parametrize("one, other, same", [
    ("smb://User:pw@NAS/Sets/a.mkv", "smb://nas/Sets/a.mkv", True),
    ("SMB://nas/Sets/a.mkv", "smb://nas/Sets/a.mkv", True),
    ("smb://nas/Sets/a.mkv", "smb://nas/sets/a.mkv", False),
    ("smb://nas/Sets/a@b/c.mkv", "smb://nas/Sets/c.mkv", False),
    ("C:\\Sets\\a.mkv", "c:/Sets/a.mkv", True),
    ("\\\\NAS\\Sets\\a.mkv", "\\\\nas\\Sets\\a.mkv", True),
    ("/video/a.mkv", "/video/a.mkv", True),
    ("/video/a.mkv", "/video/A.mkv", False),
    ("/video/a\\b.mkv", "/video/a/b.mkv", False),
])
def test_addresses_are_compared_as_kodi_means_them(one, other, same):
    assert same_address(one, other) == same

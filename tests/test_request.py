# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 Rouzax
"""Reading and claiming what another add-on asks for a video."""
import json
import os
import shutil
import time
from unittest.mock import MagicMock, patch

import pytest
import xbmcgui

from resources.lib import request as request_module
from resources.lib.request import REQUEST_PROPERTY, claim, same_address

FILE = "nfs://server/Festivals/set.mkv"
OWN_LOOK = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "resources", "look")


@pytest.fixture(autouse=True)
def log():
    with patch.object(request_module, "log") as fake, patch.object(request_module, "looks_allowed", return_value=True), \
            patch.object(request_module.xbmcaddon, "Addon", side_effect=_addon), \
            patch.object(request_module.xbmc, "executeJSONRPC", return_value=_details(US)):
        yield fake


US = {"addonid": "service.chapternotify", "version": "0.9.2", "optional": False}


def _details(*dependencies):
    """What Kodi answers about an add-on."""
    return json.dumps({"id": 1, "jsonrpc": "2.0", "result": {"addon": {
        "addonid": "script.example", "type": "xbmc.python.script", "dependencies": dependencies}}})


def _addon(addon_id):
    """The add-on that asks, whose folder is that of our own look."""
    if addon_id not in ("script.example", request_module.ADDON_ID):
        raise RuntimeError("Unknown addon id '%s'." % addon_id)
    addon = MagicMock()
    addon.getAddonInfo.side_effect = {"path": OWN_LOOK, "profile": "/profile/script.example/"}.get
    return addon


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
    assert request == ("script.example", None, None, None, None, None, None, None)
    assert not left()
    assert claim(FILE) is None
    log.warning.assert_not_called()


def test_all_values_are_read():
    ask(id="x", start=1834.5, automatic=False, position="bottom_right", duration=5, show_label=False, names="as_written",
        look={"folder": OWN_LOOK, "colors": {"Text": "FF000000"}}, later="unknown fields are ignored")
    request = claim(FILE)
    assert request is not None and request.look is not None
    assert request[:6] == ("script.example", 1834.5, False, "bottom_right", 5, False)
    assert request.names == "as_written"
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
    ("names", "music"), ("names", 1), ("names", []),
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


def test_a_look_is_not_read_when_the_user_does_not_allow_it(log):
    ask(position="top_left", look={"folder": OWN_LOOK})
    with patch.object(request_module, "looks_allowed", return_value=False), \
            patch.object(request_module, "load_look") as load:
        request = claim(FILE)
    load.assert_not_called()
    assert request is not None and request.look is None and request.position == "top_left"
    assert "look.not_allowed" in str(log.info.call_args_list)
    log.warning.assert_not_called()


@pytest.fixture
def folders(tmp_path):
    """An add-on with a look in its own folder and in its data, and a look elsewhere."""
    made = {}
    for name in ("addon", "data", "other", "addon-2"):
        made[name] = tmp_path / name / "look"
        shutil.copytree(OWN_LOOK, made[name])
    info = {"path": str(tmp_path / "addon"), "profile": str(tmp_path / "data") + "/"}
    with patch.object(request_module.xbmcaddon, "Addon") as addon:
        addon.return_value.getAddonInfo.side_effect = info.get
        yield made


@pytest.mark.parametrize("name", ("addon", "data"))
def test_a_look_in_a_folder_of_the_add_on_is_read(log, folders, name):
    ask(look={"folder": str(folders[name])})
    request = claim(FILE)
    assert request is not None and request.look is not None
    log.warning.assert_not_called()


def _outside(folders):
    link = folders["addon"].parent / "link"
    link.symlink_to(folders["other"])
    return (str(folders["other"]), str(folders["addon-2"]), str(link),
            str(folders["addon"].parent / ".." / "other" / "look"), "a\0b")


@pytest.mark.parametrize("which", range(5))
def test_a_look_elsewhere_is_refused_before_a_file_is_opened(log, folders, which):
    ask(position="top_left", look={"folder": _outside(folders)[which]})
    with patch("builtins.open") as opened:
        request = claim(FILE)
    opened.assert_not_called()
    assert request is not None and request.look is None and request.position == "top_left"
    assert "not inside" in str(log.warning.call_args)


@pytest.mark.parametrize("addon", ("script.unknown", "script.\udcff", "../x"))
def test_a_look_of_an_add_on_that_is_not_there_is_refused(log, addon):
    ask(addon=addon, look={"folder": OWN_LOOK})
    with patch.object(request_module.xbmcaddon, "Addon", side_effect=_addon) as asked:
        request = claim(FILE)
    assert request is not None and request.look is None
    log.warning.assert_called_once()
    assert {call[0][0] for call in asked.call_args_list} <= {request_module.ADDON_ID, "script.unknown"}


def test_an_add_on_without_folders_brings_no_look(log):
    with patch.object(request_module.xbmcaddon, "Addon") as addon:
        addon.return_value.getAddonInfo.return_value = ""
        ask(look={"folder": OWN_LOOK})
        request = claim(FILE)
    assert request is not None and request.look is None


@pytest.mark.parametrize("answer", (
    _details(), _details({**US, "optional": True}), _details({**US, "addonid": "script.other"}),
    _details({"addonid": "service.chapternotify"}), _details(None, 5),
    '{"error": {"code": -32602, "message": "Invalid params."}, "id": 1}',
    "", "[]", '{"result": null}', '{"result": {"addon": {"dependencies": null}}}'))
def test_an_add_on_that_does_not_require_us_brings_no_look(log, answer):
    """Kodi's rules allow reading the files of an add-on that requires us without asking the user."""
    ask(position="top_left", look={"folder": OWN_LOOK})
    with patch.object(request_module.xbmc, "executeJSONRPC", return_value=answer), \
            patch.object(request_module, "load_look") as load:
        request = claim(FILE)
    load.assert_not_called()
    assert request is not None and request.look is None and request.position == "top_left"
    assert "does not require" in str(log.warning.call_args)


def test_kodi_is_asked_about_the_add_on_that_asks():
    ask(look={"folder": OWN_LOOK})
    with patch.object(request_module.xbmc, "executeJSONRPC", return_value=_details(None, US)) as asked:
        request = claim(FILE)
    assert request is not None and request.look is not None
    call = json.loads(asked.call_args[0][0])
    assert call["method"] == "Addons.GetAddonDetails"
    assert call["params"] == {"addonid": "script.example", "properties": ["dependencies"]}

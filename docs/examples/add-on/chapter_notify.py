"""Play a video with your own look for Chapter Notify's notification.

Copy this file and the folder "look" into your add-on. You may use, change and
share both without mentioning where they come from.
"""
import json
import time
import uuid

import xbmc
import xbmcaddon
import xbmcgui

PROPERTY = "ChapterNotify.Request"


def play(url, listitem=None, start=None):
    """Play a video, from `start` seconds if you give that.

    Returns the id of the request, for withdraw_request().
    """
    if listitem is None:
        listitem = xbmcgui.ListItem(path=url)
    if start is not None:
        listitem.setProperty("StartOffset", str(start))
    request_id = write_request(url, start)
    xbmc.Player().play(url, listitem)
    return request_id


def write_request(url, start=None):
    """Tell Chapter Notify what to do with the video that you start next."""
    addon_id = xbmcaddon.Addon().getAddonInfo("id")
    request = {
        # These four are required.
        "interface": 1,
        "addon": addon_id,
        "file": url,
        "time": time.time(),
        # Leave out what should follow the user's own settings.
        "id": uuid.uuid4().hex,
        "automatic": True,
        "position": "bottom_left",
        "look": {
            "folder": "special://home/addons/%s/resources/look" % addon_id,
            "colors": {"Accent": "FFFFDA00"},
        },
    }
    if start is not None:
        request["start"] = start
    xbmcgui.Window(10000).setProperty(PROPERTY, json.dumps(request))
    return request["id"]


def withdraw_request(request_id):
    """Take your own request back, for when the video could not be started."""
    home = xbmcgui.Window(10000)
    try:
        ours = json.loads(home.getProperty(PROPERTY))["id"] == request_id
    except (ValueError, KeyError, TypeError):
        return
    if ours:
        home.clearProperty(PROPERTY)

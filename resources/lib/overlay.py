# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 Rouzax
import os

import xbmcaddon

from resources.lib.drawing import Drawing
from resources.lib.log import ADDON_ID
from resources.lib.look import load_look, pick_layout
from resources.lib.skin_fonts import fonts_for

THEME_COLORS = {
    0: {  # Golden Hour
        'accent': 'FFF5A623',
        'accentglow': 'FFF5C564',
    },
    1: {  # Ultraviolet
        'accent': 'FFA78BFA',
        'accentglow': 'FFC4B5FD',
    },
    2: {  # Ember
        'accent': 'FFF87171',
        'accentglow': 'FFFCA5A5',
    },
    3: {  # Nightfall
        'accent': 'FF60A5FA',
        'accentglow': 'FF93C5FD',
    },
}

# The colour of the box. Its opacity is a setting.
_BACKGROUND = "0D1117"


def _decide_layout(parsed_name, show_label_setting):
    """Return 'full', 'medium', or 'single' based on parser result + setting.

    - 'single': parser did not match the festival format; show the raw name only.
    - 'full': parser matched AND the user wants the label AND the chapter
      name actually included a [Label] tag.
    - 'medium': parser matched but either the user disabled the label or
      there was no [Label] tag to show.
    """
    has_parsed = bool(parsed_name["artist"])
    if not has_parsed:
        return "single"
    has_label_text = bool(parsed_name["label"])
    if show_label_setting and has_label_text:
        return "full"
    return "medium"


def _get_position_key(setting_value):
    positions = {
        0: "bottom_center",
        1: "bottom_left",
        2: "bottom_right",
        3: "top_center",
        4: "top_left",
        5: "top_right",
    }
    return positions.get(setting_value, "bottom_center")


def create_chapter_overlay(parsed_name, window=None):
    """Draw the notification for a chapter and return its Drawing.

    The caller hides it when its time is over, and removes it. `window` is
    another window than that of the video, such as a dialog.
    """
    addon = xbmcaddon.Addon(ADDON_ID)
    position = _get_position_key(int(addon.getSetting("position") or "0"))
    opacity = min(100, max(0, int(addon.getSetting("opacity") or "70")))
    theme = THEME_COLORS.get(int(addon.getSetting("theme") or "0"), THEME_COLORS[0])
    animation = "fade"
    if int(addon.getSetting("animation") or "0") != 0:
        animation = "slide_down" if position.startswith("top_") else "slide_up"

    look = load_look(os.path.join(addon.getAddonInfo("path"), "resources", "look"))
    wanted = _decide_layout(parsed_name, addon.getSetting("show_label") == "true")
    layout = look.layouts[pick_layout(look, wanted)]
    colors = {
        **look.colors,
        "ThemeAccent": theme["accent"],
        "ThemeGlow": theme["accentglow"],
        "ThemeBackground": "{:02X}".format(int(opacity * 255 / 100)) + _BACKGROUND,
    }
    fonts = fonts_for({(item.size, item.bold) for item in layout.items if item.kind == "text"})
    drawing = Drawing(layout, position, parsed_name, colors, fonts,
                      addon.getSetting("show_background") == "true", animation, window)
    drawing.show()
    return drawing

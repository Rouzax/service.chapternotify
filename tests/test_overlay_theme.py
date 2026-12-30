# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 Rouzax
"""The theme and the opacity the user chose reach the images."""
import os

import pytest

from resources.lib.overlay import THEME_COLORS
from tests.test_overlay_create import FULL, create


def _colors(**settings):
    return {os.path.basename(c.filename).split("_")[0]: c.color
            for c in create(FULL, **settings) if hasattr(c, "filename")}


@pytest.mark.parametrize("theme", sorted(THEME_COLORS))
def test_every_theme_colours_the_frame_and_the_line(theme):
    colors = _colors(theme=str(theme))
    assert (colors["frame"], colors["line"]) == (THEME_COLORS[theme]["accent"], THEME_COLORS[theme]["accentglow"])


def test_unknown_theme_falls_back_to_golden_hour():
    assert _colors(theme="9")["frame"] == THEME_COLORS[0]["accent"]


@pytest.mark.parametrize("opacity, background", [
    ("70", "B20D1117"), ("50", "7F0D1117"), ("0", "000D1117"), ("250", "FF0D1117")])
def test_opacity_is_that_of_the_background(opacity, background):
    assert _colors(opacity=opacity)["background"] == background

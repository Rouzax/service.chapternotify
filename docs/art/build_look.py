#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 Rouzax
"""Render the background and the frame of the notification for every box size.

Run from the repository root, with Pillow installed:

    python3 docs/art/build_look.py

Kodi cannot stretch an image with fixed corners for a control that an add-on
adds to a window, so resources/look needs one image per size. The sources in
docs/art/look have corners of 12 pixels, which are copied; the rest stretches.
"""
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1] / "resources" / "look"
CORNER = 12
WIDTH = 700
HEIGHTS = (150, 120, 80)
# The frame lies this far outside the box, on every side.
OUTSIDE = 2


def stretch(source: Image.Image, width: int, height: int) -> Image.Image:
    out = Image.new("RGBA", (width, height))

    def spans(old: int, new: int):
        return (((0, CORNER), (0, CORNER)), ((CORNER, old - CORNER), (CORNER, new - CORNER)),
                ((old - CORNER, old), (new - CORNER, new)))

    for (left, right), (to_left, to_right) in spans(source.width, width):
        for (top, bottom), (to_top, to_bottom) in spans(source.height, height):
            part = source.crop((left, top, right, bottom))
            out.paste(part.resize((to_right - to_left, to_bottom - to_top)), (to_left, to_top))
    return out


def main() -> None:
    for name, source, outside in (("background", "white_rounded.png", 0), ("frame", "border_rounded.png", OUTSIDE)):
        image = Image.open(HERE / "look" / source).convert("RGBA")
        for height in HEIGHTS:
            stretch(image, WIDTH + 2 * outside, height + 2 * outside).save(
                OUT / f"{name}_{height}.png", optimize=True)


if __name__ == "__main__":
    main()

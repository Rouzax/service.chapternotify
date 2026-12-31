#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 Rouzax
"""Draw the images of the example looks in docs/examples/looks.

Run from the repository root, with Pillow installed:

    python3 docs/art/build_example_looks.py
"""
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

OUT = Path(__file__).resolve().parents[1] / "examples" / "looks"
# Everything is drawn larger and then made smaller, for smooth edges.
SCALE = 4


def smaller(image: Image.Image) -> Image.Image:
    return image.resize((image.width // SCALE, image.height // SCALE), Image.Resampling.LANCZOS)


def across(width: int, height: int, left, right) -> Image.Image:
    """A flow from one colour to another, from left to right."""
    row = Image.new("RGBA", (width, 1))
    for x in range(width):
        part = x / (width - 1)
        row.putpixel((x, 0), tuple(round(a + (b - a) * part) for a, b in zip(left, right)))
    return row.resize((width, height))


def cinema() -> None:
    # Clear at the top, dark at the bottom. As wide as the screen: Kodi pads a
    # narrow image, and that shows at the edge when it is stretched this far.
    width, height = 1920, 320
    shade = Image.new("RGBA", (1, height))
    for y in range(height):
        part = y / (height - 1)
        alpha = round(225 * part * part * (3 - 2 * part))
        shade.putpixel((0, y), (0, 0, 0, alpha))
    shade.resize((width, height)).save(OUT / "cinema" / "shade.png", optimize=True)
    Image.new("RGBA", (8, 8), "white").save(OUT / "cinema" / "white.png", optimize=True)


def slanted(name: str, width: int, height: int, slant: int, left, right) -> None:
    size = (width * SCALE, height * SCALE)
    shape = Image.new("L", size)
    ImageDraw.Draw(shape).polygon(
        [(0, 0), (size[0] - 1, 0), (size[0] - slant * SCALE, size[1]), (0, size[1])], fill=255)
    image = across(*size, left, right)
    image.putalpha(shape)
    smaller(image).save(OUT / "festival" / name, optimize=True)


def festival() -> None:
    slanted("banner.png", 980, 104, 56, (255, 0, 122, 255), (255, 138, 0, 255))
    slanted("strip.png", 700, 54, 29, (26, 8, 54, 255), (58, 16, 92, 255))

    side = 200 * SCALE
    middle = side / 2
    sun = Image.new("RGBA", (side, side))
    draw = ImageDraw.Draw(sun)
    draw.ellipse((0, 0, side - 1, side - 1), fill=(26, 8, 54, 255))
    rays = 16
    for ray in range(rays):
        angle, half = 2 * math.pi * ray / rays, math.pi / rays * 0.55
        draw.polygon([(middle + math.cos(angle + turn) * length * side, middle + math.sin(angle + turn) * length * side)
                      for turn, length in ((-half, .27), (0, .44), (half, .27))], fill=(255, 214, 0, 255))
    draw.ellipse((side * .27, side * .27, side * .73, side * .73), fill=(255, 0, 122, 255))
    draw.polygon([(side * .43, side * .37), (side * .43, side * .63), (side * .64, side * .5)], fill="white")
    smaller(sun).save(OUT / "festival" / "logo.png", optimize=True)


def record_card() -> None:
    width, height, room = 440, 600, 30
    size = ((width + 2 * room) * SCALE, (height + 2 * room) * SCALE)
    inside = (room * SCALE, room * SCALE, (room + width) * SCALE, (room + height) * SCALE)
    card = Image.new("RGBA", size)
    ImageDraw.Draw(card).rounded_rectangle(inside, 22 * SCALE, fill=(0, 0, 0, 150))
    card = card.filter(ImageFilter.GaussianBlur(9 * SCALE))
    ImageDraw.Draw(card).rounded_rectangle(inside, 22 * SCALE, fill=(244, 236, 220, 255))
    smaller(card).save(OUT / "record-card" / "card.png", optimize=True)

    side = 340 * SCALE
    record = Image.new("RGBA", (side, side))
    draw = ImageDraw.Draw(record)

    def disc(radius: float, **colors) -> None:
        draw.ellipse((side / 2 - radius * side, side / 2 - radius * side,
                      side / 2 + radius * side, side / 2 + radius * side), **colors)

    disc(.5, fill=(24, 22, 24, 255))
    for groove in range(22):
        disc(.475 - groove * .0125, outline=(52, 48, 52, 255), width=SCALE)
    shine = Image.new("RGBA", record.size)
    for start in (-62, 118):
        ImageDraw.Draw(shine).pieslice((side * .02, side * .02, side * .98, side * .98), start, start + 30,
                                       fill=(255, 255, 255, 46))
    record.alpha_composite(shine.filter(ImageFilter.GaussianBlur(10 * SCALE)))
    disc(.175, fill=(226, 84, 56, 255))
    disc(.15, outline=(244, 236, 220, 255), width=2 * SCALE)
    disc(.02, fill=(244, 236, 220, 255))
    smaller(record).save(OUT / "record-card" / "record.png", optimize=True)


def main() -> None:
    for name, draw in (("cinema", cinema), ("festival", festival), ("record-card", record_card)):
        (OUT / name).mkdir(parents=True, exist_ok=True)
        draw()


if __name__ == "__main__":
    main()

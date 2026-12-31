#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 Rouzax
"""Render Chapter Notify's art: the icon, the symbol for the documentation site,
the add-on fanart, the README banner and the GitHub social preview.

Run from the repository root:

    python3 docs/art/build_art.py [--frames DIR] [--fonts DIR]

Writes icon.png (512x512 without transparency, as Kodi's add-on rules ask),
docs/assets/icon.png (the same with round corners), fanart.jpg (1920x1080, the
size Kodi's add-on rules ask for),
docs/assets/banner.png (1600x400, the README and forum banner) and
docs/assets/social-preview.png (1280x640; GitHub has no API for it, so upload
it by hand under Settings > General > Social preview).

The banner and the preview show what the add-on is for: a movie, a concert and
a DJ set side by side, each with a notification in another look. Two of those
looks are drawn from docs/examples/looks, so a change there shows up here.

The fanart shows one festival set beside the name and the tagline, as a wall of
frames, one per chapter in playing order, running off to the right in
perspective and dimmed. A few chapters are lit in the accent and tagged with their track, and the chapter playing is a large tile holding the
README's overlay screenshot (docs/assets/screenshot-overlay.png, a real Kodi
capture with the real overlay). It is dimmed, because Kodi draws the add-on's
details over it.

Inputs that are not in the repository:

- Frames (--frames, default _temp/art-frames): 01.jpg, 02.jpg, ... one still
  per chapter of the set in the screenshot, taken from the middle of each
  chapter with ffmpeg (-ss <time> -frames:v 1 -vf scale=640:-1). Beside them
  movie.jpg (Master and Commander, 0:04:04, without the black bars),
  concert.jpg (Coldplay: A Head Full of Dreams, 0:06:40) and set.jpg (Kaskade
  at Coachella 2026, 0:25:00, without the logo at the bottom), 1920 wide. They
  are other people's footage, so they are not committed.
- Fonts (--fonts, default _temp/icon-assets/fonts): Outfit.ttf, the variable
  font of the wordmark (ofl/outfit in github.com/google/fonts), and
  NotoSans-Regular.ttf, which Kodi's own skin uses. Both are under the SIL Open
  Font License. The text is rendered into the images, so no font ships.

PLAYING and LIT name chapters of that set (Tiesto, Atomium Open Air);
retaking the screenshot on another set means updating them.

Needs Pillow. This folder is under docs/, which the release zip leaves out, so
none of it ships with the add-on.
"""
from __future__ import annotations

import argparse
import glob
import json
import os
from collections.abc import Sequence

from PIL import (
    Image,
    ImageChops,
    ImageDraw,
    ImageEnhance,
    ImageFilter,
    ImageFont,
    ImageOps,
    ImageStat,
)

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
ASSETS = os.path.join(ROOT, "docs", "assets")
LOOKS = os.path.join(ROOT, "docs", "examples", "looks")

# The Ultraviolet theme, the overlay's default (resources/lib/overlay.py).
ACCENT = (167, 139, 250)
INK = (16, 12, 30)
BACKDROP = (10, 9, 16)
WHITE = (246, 246, 248)
GREY = (150, 148, 162)
# The icon: its background lit from the middle, the second line of the
# notification and the chapters that are not playing.
RAISED = (43, 34, 74)
DEEP = (98, 78, 168)
REST = (108, 96, 150)
CAPTION = (136, 134, 140)

# The chapter playing, its overlay as Chapter Notify shows it, and the
# chapters lit with their track.
PLAYING = 58
CARD = (("Track:", "Sunrise (Here I Am) (Ti\u00ebsto Remix)"), ("Artist:", "Ratty"), ("Label:", "SHEFFIELD TUNES (KONTOR)"))
PANEL = (16, 14, 26)
GLOW = (196, 181, 253)
# The set's chapter starts in seconds, its length, and the moment shown
# (2:54:00, inside PLAYING): the seek bar on the playing tile places the
# current chapter and the playhead where they really are in the set.
SET_CHAPTERS = (
    0, 235, 452, 666, 866, 1035, 1375, 1517, 1596, 1723, 1865, 2059, 2217, 2374, 2596,
    2840, 3077, 3247, 3457, 3722, 3847, 4152, 4319, 4596, 4844, 5031, 5204, 5494, 5687,
    5880, 6180, 6376, 6445, 6568, 6734, 6915, 7055, 7191, 7397, 7553, 7765, 7868, 8022,
    8276, 8495, 8673, 8780, 8880, 9030, 9188, 9399, 9537, 9629, 9772, 9893, 10036,
    10167, 10388, 10596,
)
SET_LENGTH = 10775
PLAYHEAD = 10440
TRACK = (70, 66, 86)
LIT = {13: "Flight 643", 16: "Obsession", 21: "Solara", 36: "Kernkraft 400", 44: "Feel It In My Bones"}


# The three scenes of the banner and the preview, with their real chapters.
SCENES = {"Movies": "movie.jpg", "Concerts": "concert.jpg", "DJ sets": "set.jpg"}
MOVIE = ("3 / 36", "A Shape in the Fog")
CONCERT = {"number": "6", "total": "21", "raw": "Rocking performance"}
SET = {"track": "Atmosphere", "artist": "Kaskade"}


class Fonts:
    def __init__(self, folder: str) -> None:
        self.brand = os.path.join(folder, "Outfit.ttf")
        self.card = os.path.join(folder, "NotoSans-Regular.ttf")
        for path in (self.brand, self.card):
            if not os.path.isfile(path):
                raise SystemExit(f"font not found: {path}")

    def big(self, size: int) -> ImageFont.FreeTypeFont:
        return self._outfit(size, 700)

    def small(self, size: int) -> ImageFont.FreeTypeFont:
        return self._outfit(size, 600)

    def _outfit(self, size: int, weight: int) -> ImageFont.FreeTypeFont:
        font = ImageFont.truetype(self.brand, size)
        font.set_variation_by_axes([weight])
        return font

    def text(self, size: int) -> ImageFont.FreeTypeFont:
        return ImageFont.truetype(self.card, size)


def _solve(rows: list[list[float]], rhs: list[float]) -> list[float]:
    """Gaussian elimination with partial pivoting; Pillow's perspective
    transform needs the eight coefficients and numpy is not a dependency."""
    n = len(rhs)
    m = [row[:] + [rhs[i]] for i, row in enumerate(rows)]
    for col in range(n):
        pivot = max(range(col, n), key=lambda r: abs(m[r][col]))
        m[col], m[pivot] = m[pivot], m[col]
        for r in range(n):
            if r != col:
                f = m[r][col] / m[col][col]
                m[r] = [a - f * b for a, b in zip(m[r], m[col])]
    return [m[i][n] / m[i][i] for i in range(n)]


def _perspective(src: Sequence[tuple[float, float]], dst: Sequence[tuple[float, float]]) -> list[float]:
    """Coefficients mapping output points (dst) back to input points (src)."""
    rows: list[list[float]] = []
    rhs: list[float] = []
    for (x, y), (u, v) in zip(dst, src):
        rows.append([x, y, 1, 0, 0, 0, -u * x, -u * y])
        rhs.append(u)
        rows.append([0, 0, 0, x, y, 1, -v * x, -v * y])
        rhs.append(v)
    return _solve(rows, rhs)


def _wall(frames: dict[int, str], playing_frame: str, fonts: Fonts, cols: int, rows: int, width: int,
          playing: tuple[int, int], span: int, dim: float) -> Image.Image:
    """The set's chapters column by column in playing order, the chapter
    playing as a span x span tile with its top left at `playing` (column,
    row). When the wall has fewer cells than the set has chapters, the darkest
    unlit frames are left out."""
    height = round(width * 9 / 16)
    gap = max(4, width // 18)
    wall = Image.new("RGB", (cols * (width + gap), rows * (height + gap)), BACKDROP)
    draw = ImageDraw.Draw(wall)
    pc, pr = playing
    tile = {(pc + dc, pr + dr) for dc in range(span) for dr in range(span)}
    cells = [(c, r) for c in range(cols) for r in range(rows) if (c, r) not in tile]

    others = [n for n in sorted(frames) if n != PLAYING]
    spare = len(others) - len(cells)
    if spare > 0:
        darkest = sorted((n for n in others if n not in LIT),
                         key=lambda n: ImageStat.Stat(Image.open(frames[n]).convert("L")).mean[0])
        others = [n for n in others if n not in darkest[:spare]]

    bar = int(height * 0.27)
    for (c, r), n in zip(cells, others):
        frame = Image.open(frames[n]).convert("RGB").resize((width, height), Image.Resampling.LANCZOS)
        x, y = c * (width + gap), r * (height + gap)
        if n not in LIT:
            frame = ImageEnhance.Color(frame).enhance(0.5)
            frame = ImageEnhance.Brightness(frame).enhance(dim)
        wall.paste(frame, (x, y))
        if n in LIT:
            draw.rectangle([x - 3, y - 3, x + width + 2, y + height + 2], outline=ACCENT, width=5)
            draw.rectangle([x, y + height - bar, x + width, y + height], fill=ACCENT)
            tag = f"{n}  {LIT[n]}"
            size = int(height * 0.19)
            while fonts.small(size).getlength(tag) > width - 8:
                size -= 1
            draw.text((x + width // 2, y + height - bar // 2), tag, font=fonts.small(size), fill=INK, anchor="mm")

    x, y = pc * (width + gap), pr * (height + gap)
    big_w, big_h = span * width + (span - 1) * gap, span * height + (span - 1) * gap
    shot = Image.open(playing_frame).convert("RGB").resize((big_w, big_h), Image.Resampling.LANCZOS)
    wall.paste(shot, (x, y))
    draw.rectangle([x - 5, y - 5, x + big_w + 4, y + big_h + 4], outline=ACCENT, width=8)
    _seekbar(wall, fonts, x, y, big_w, big_h)
    return wall


def _seekbar(wall: Image.Image, fonts: Fonts, x: int, y: int, width: int, height: int) -> None:
    """Kodi's playback bar over the bottom of the playing tile, kept sparse:
    a darkening gradient, the played part, the current chapter in the accent
    between two markers, the playhead and the chapter count."""
    shade_h = round(height * 0.3)
    shade = Image.new("L", (1, shade_h))
    for i in range(shade_h):
        shade.putpixel((0, i), round(225 * (i / shade_h) ** 1.2))
    wall.paste(Image.new("RGB", (width, shade_h), BACKDROP), (x, y + height - shade_h), shade.resize((width, shade_h)))
    draw = ImageDraw.Draw(wall)

    pad = round(width * 0.04)
    left, right = x + pad, x + width - pad
    thick = max(4, round(width / 120))
    bar_y = y + height - round(height * 0.08)

    def at(seconds: float) -> float:
        return left + (right - left) * seconds / SET_LENGTH

    current = max(i for i, start in enumerate(SET_CHAPTERS) if start <= PLAYHEAD)
    begin = at(SET_CHAPTERS[current])
    end = at(SET_CHAPTERS[current + 1] if current + 1 < len(SET_CHAPTERS) else SET_LENGTH)
    draw.rectangle([left, bar_y, right, bar_y + thick], fill=TRACK)
    draw.rectangle([left, bar_y, at(PLAYHEAD), bar_y + thick], fill=tuple(round(a * 0.55) for a in ACCENT))
    draw.rectangle([begin, bar_y, end, bar_y + thick], fill=ACCENT)
    for edge in (begin, end):
        draw.rectangle([edge - 1, bar_y - thick, edge + 1, bar_y + 2 * thick], fill=GLOW)
    px, rad = at(PLAYHEAD), thick * 1.5
    draw.ellipse([px - rad, bar_y + thick / 2 - rad, px + rad, bar_y + thick / 2 + rad], fill=WHITE)

    label = fonts.small(round(height * 0.07))
    draw.text((left, bar_y - round(thick * 2)), f"Chapter {PLAYING} of {len(SET_CHAPTERS)}",
              font=label, fill=GLOW, anchor="ls")


def _scene(size: tuple[int, int], wall: Image.Image, quad: list[tuple[float, float]],
           fade: tuple[float, float]) -> Image.Image:
    """The wall in perspective, its lit frames glowing, faded out to the left
    where the text goes and at the top and bottom edges."""
    w, h = size
    src = [(0, 0), (wall.width, 0), (wall.width, wall.height), (0, wall.height)]
    dst = [(x * w, y * h) for x, y in quad]
    scene = wall.transform(size, Image.Transform.PERSPECTIVE, _perspective(src, dst),
                           Image.Resampling.BICUBIC, fillcolor=BACKDROP)
    lift = [max(0, v - 120) * 2 for v in range(256)] * 3
    glow = scene.point(lift).filter(ImageFilter.GaussianBlur(w / 60))
    scene = ImageChops.add(scene, glow)
    ramp = Image.new("L", (w, 1))
    for x in range(w):
        t = max(0.0, min(1.0, (x / w - fade[0]) / fade[1]))
        ramp.putpixel((x, 0), int(255 * t ** 1.4))
    plain = Image.new("RGB", size, BACKDROP)
    scene = Image.composite(scene, plain, ramp.resize(size))
    edges = Image.new("L", size, 0)
    ImageDraw.Draw(edges).rectangle([0, int(h * 0.06), w, int(h * 0.94)], fill=255)
    return Image.composite(scene, plain, edges.filter(ImageFilter.GaussianBlur(h / 12)))


def _card(canvas: Image.Image, fonts: Fonts, x: int, y: int, width: int) -> None:
    """The overlay in the full layout as Kodi draws it in Estuary (the
    proportions of resources/look/look.json), flat and
    large in front of the wall, with a shadow and an accent halo to lift it."""
    scale = width / 700
    height = round(150 * scale)
    box = (x, y, x + width, y + height)
    shade = Image.new("L", canvas.size, 0)
    ImageDraw.Draw(shade).rounded_rectangle((x + 10 * scale, y + 18 * scale, box[2] + 10 * scale, box[3] + 18 * scale),
                                            radius=int(14 * scale), fill=200)
    canvas.paste(Image.composite(Image.new("RGB", canvas.size, (0, 0, 0)), canvas,
                                 shade.filter(ImageFilter.GaussianBlur(22 * scale))))
    halo = Image.new("L", canvas.size, 0)
    ImageDraw.Draw(halo).rounded_rectangle(box, radius=int(14 * scale), fill=150)
    canvas.paste(Image.composite(Image.new("RGB", canvas.size, ACCENT), canvas,
                                 halo.filter(ImageFilter.GaussianBlur(26 * scale))))
    draw = ImageDraw.Draw(canvas)
    draw.rounded_rectangle(box, radius=int(12 * scale), fill=PANEL, outline=ACCENT, width=max(2, round(3 * scale)))
    rows = ((12, 28, WHITE), (60, 24, WHITE), (100, 21, GREY))
    caption = fonts.text(round(21 * scale))
    for (prefix, value), (dy, size, colour) in zip(CARD, rows):
        font = fonts.text(round(size * scale))
        baseline = y + (dy + 1) * scale + font.getmetrics()[0]
        draw.text((x + 24 * scale, baseline), prefix, font=caption, fill=CAPTION, anchor="ls")
        draw.text((x + 124 * scale, y + (dy + 1) * scale), value, font=font, fill=colour)
    rule = round(640 * scale)
    for i in range(rule):
        fade = max(0.0, 1 - abs(i / rule - 0.35) / 0.65)
        draw.point((x + 24 * scale + i, y + 56 * scale), fill=tuple(round(p + (g - p) * fade * 0.8) for p, g in zip(PANEL, GLOW)))


def _symbol(size: int) -> Image.Image:
    """The symbol: a notification that comes out of the chapter playing. Few and
    heavy shapes, because Kodi's lists show it at the size of a line of text."""
    unit = size * 4 / 100
    image = Image.new("RGBA", (size * 4, size * 4))
    draw = ImageDraw.Draw(image)

    def box(x: float, y: float, w: float, h: float, radius: float, colour: tuple[int, int, int]) -> None:
        draw.rounded_rectangle([round(v * unit) for v in (x, y, x + w, y + h)], radius=radius * unit, fill=colour)

    box(9, 11, 82, 47, 9, ACCENT)
    draw.polygon([(x * unit, y * unit) for x, y in ((38, 56), (62, 56), (50, 69))], fill=ACCENT)
    box(20, 22, 50, 8.5, 4.25, INK)
    box(20, 38, 31, 8.5, 4.25, DEEP)
    for x, w, colour in ((3, 27, REST), (34, 32, WHITE), (70, 27, REST)):
        box(x, 77, w, 12, 4, colour)
    return image.resize((size, size), Image.Resampling.LANCZOS)


def icons() -> None:
    light = Image.radial_gradient("L").resize((1100, 1100)).crop((294, 220, 806, 732))
    icon = Image.composite(Image.new("RGB", (512, 512), BACKDROP), Image.new("RGB", (512, 512), RAISED), light)
    symbol = _symbol(420)
    icon.paste(symbol, (46, 46), symbol)
    icon.save(os.path.join(ROOT, "icon.png"), optimize=True)
    # Rounded for the site. It keeps its background, because the white chapter
    # would be lost on a light browser tab.
    corners = Image.new("L", (2048, 2048))
    ImageDraw.Draw(corners).rounded_rectangle((0, 0, 2047, 2047), radius=440, fill=255)
    icon.putalpha(corners.resize((512, 512), Image.Resampling.LANCZOS))
    icon.save(os.path.join(ASSETS, "icon.png"), optimize=True)


def _brand(canvas: Image.Image, fonts: Fonts, at: tuple[int, int], size: int, tag: int, symbol: int, beside: bool = False) -> None:
    """The symbol and the name on two lines, with the tagline under them. The
    symbol goes above the name, or to the left of it where the height is short."""
    draw = ImageDraw.Draw(canvas)
    (x, y), font = at, fonts.big(size)
    mark = _symbol(symbol)
    canvas.paste(mark, (x - (0 if beside else round(symbol * 0.03)), y), mark)
    if beside:
        left, first = x + symbol + round(size * 0.4), y + round(symbol * 0.09) + round(size * 0.72)
    else:
        left, first = x, y + symbol + round(size * 0.86)
    for text, colour, baseline in (("Chapter", WHITE, first), ("Notify", ACCENT, first + round(size * 0.96))):
        for letter in text:
            draw.text((left, baseline), letter, font=font, fill=colour, anchor="ls")
            left += font.getlength(letter) - size * 0.02
        left = x + symbol + round(size * 0.4) if beside else x
    below = y + symbol + round(tag * 2) if beside else first + round(size * 0.96) + round(tag * 2.4)
    small = fonts.small(tag)
    draw.text((x, below), "See what's playing.", font=small, fill=WHITE, anchor="ls")
    draw.text((x + small.getlength("See what's playing. "), below), "Every chapter.", font=small, fill=GREY, anchor="ls")


def fanart(frames: dict[int, str], playing: str, fonts: Fonts) -> None:
    wall = _wall(frames, playing, fonts, 8, 5, 240, (4, 1), 3, dim=0.3)
    canvas = _scene((1920, 1080), wall, [(0.30, 0.10), (1.06, -0.06), (1.06, 1.06), (0.30, 0.90)], (0.27, 0.30))
    _brand(canvas, fonts, (110, 250), 176, 44, 240)
    _card(canvas, fonts, 1030, 215, 740)
    canvas.save(os.path.join(ROOT, "fanart.jpg"), "JPEG", quality=88, optimize=True)


def _draw_look(fonts: Fonts, folder: str, layout: str, texts: dict[str, str], scale: float) -> Image.Image:
    """An example look as Kodi draws it, from its own look.json and images,
    with room around the box for items that stick out."""
    with open(os.path.join(folder, "look.json"), encoding="utf-8") as handle:
        look = json.load(handle)
    plan, room = look["layouts"][layout], 40
    image = Image.new("RGBA", (round((plan["width"] + 2 * room) * scale), round((plan["height"] + 2 * room) * scale)))
    for item in plan["items"]:
        x, y, w, h = (round(v * scale) for v in (item["x"] + room, item["y"] + room, item["w"], item["h"]))
        layer = Image.new("RGBA", image.size)
        if item["type"] == "image":
            art = Image.open(os.path.join(folder, item["file"])).convert("RGBA")
            layer.paste(art.resize((w, h), Image.Resampling.LANCZOS), (x, y))
        else:
            text = item["text"].format(**texts)
            text = text.upper() if item.get("upper") else text
            font = fonts.text(round(item["size"] * scale))
            lines = [""]
            for word in text.split():
                longer = f"{lines[-1]} {word}".strip()
                if item.get("wrap") and font.getlength(longer) > w:
                    lines.append(word)
                else:
                    lines[-1] = longer
            colour = look["colors"][item["color"]]
            ImageDraw.Draw(layer).multiline_text((x, y), "\n".join(lines), font=font, spacing=2 * scale,
                                                 fill="#" + colour[2:] + colour[:2],
                                                 stroke_width=0.7 * scale if item.get("bold") else 0)
        image = Image.alpha_composite(image, layer)
    return image


def _movie_card(fonts: Fonts, scale: float) -> Image.Image:
    """Our own look for a movie, with the chapter number on, on a narrower panel."""
    (number, name), room = MOVIE, 40
    width = 185 + round(fonts.text(33).getlength(name))
    size = (round((width + 2 * room) * scale), round((80 + 2 * room) * scale))
    image = Image.new("RGBA", size)
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((room * scale, room * scale, (room + width) * scale, (room + 80) * scale),
                           radius=12 * scale, fill=(*PANEL, 235), outline=ACCENT, width=max(2, round(3 * scale)))
    middle = (room + 40) * scale
    draw.text(((room + 30) * scale, middle), number, font=fonts.text(round(23 * scale)), fill=GREY, anchor="lm")
    draw.text(((room + 145) * scale, middle), name, font=fonts.text(round(33 * scale)), fill=WHITE, anchor="lm")
    return image


def _place(canvas: Image.Image, card: Image.Image, at: tuple[int, int], blur: float) -> None:
    """A look in front of the scenes, lifted off them by a soft shadow."""
    shadow = Image.new("L", canvas.size)
    shadow.paste(card.getchannel("A"), (at[0], at[1] + round(blur / 2)))
    shadow = shadow.filter(ImageFilter.GaussianBlur(blur)).point([round(v * 0.85) for v in range(256)])
    canvas.paste(BACKDROP, (0, 0), shadow)
    canvas.paste(card, at, card)


def _scenes(size: tuple[int, int], stills: dict[str, str], fonts: Fonts, edges: Sequence[int], slant: int,
            centres: Sequence[float], tag: int) -> Image.Image:
    """A movie, a concert and a DJ set side by side, with slanted edges in the
    accent. `edges` holds the left edge of each scene at the bottom."""
    w, h = size
    canvas = Image.new("RGB", size, BACKDROP)
    ends = [*edges[1:], w + slant]
    for (kind, path), left, right, centre in zip(stills.items(), edges, ends, centres):
        still = ImageOps.autocontrast(Image.open(path).convert("RGB"), cutoff=(0, 0.2), preserve_tone=True)
        width = right - left + slant
        still = ImageOps.fit(still, (width, h), Image.Resampling.LANCZOS, centering=(centre, 0.5))
        shade = Image.linear_gradient("L").resize((width, h)).point([max(0, v - 130) * 2 * 85 // 100 for v in range(256)])
        still.paste(BACKDROP, (0, 0), shade)
        mask = Image.new("L", (size[0] * 2, h * 2))
        ImageDraw.Draw(mask).polygon([((left + slant) * 2, 0), ((right + slant) * 2, 0), (right * 2, h * 2), (left * 2, h * 2)],
                                     fill=255)
        layer = Image.new("RGB", size, BACKDROP)
        layer.paste(still, (left, 0))
        canvas.paste(layer, (0, 0), mask.resize(size, Image.Resampling.LANCZOS))
        ImageDraw.Draw(canvas).text((left + round(tag * 1.1), h - round(tag * 0.8)), kind, font=fonts.small(tag), fill=WHITE, anchor="ls")
    lines = Image.new("RGBA", (w * 2, h * 2))
    for left in edges:
        ImageDraw.Draw(lines).line([((left + slant) * 2, 0), (left * 2, h * 2)], fill=ACCENT, width=round(h / 50))
    lines = lines.resize(size, Image.Resampling.LANCZOS)
    canvas.paste(lines, (0, 0), lines)
    return canvas


def social_preview(stills: dict[str, str], fonts: Fonts) -> None:
    canvas = _scenes((1280, 640), stills, fonts, (480, 745, 1010), 90, (0.62, 0.535, 0.56), 34)
    _brand(canvas, fonts, (56, 120), 116, 27, 150)
    _place(canvas, _movie_card(fonts, 0.8), (505, 40), 14)
    _place(canvas, _draw_look(fonts, os.path.join(LOOKS, "record-card"), "single", CONCERT, 0.52), (862, 135), 14)
    _place(canvas, _draw_look(fonts, os.path.join(LOOKS, "festival"), "medium", SET, 0.5), (880, 425), 14)
    canvas.save(os.path.join(ASSETS, "social-preview.png"), optimize=True)


def banner(stills: dict[str, str], fonts: Fonts) -> None:
    canvas = _scenes((1600, 400), stills, fonts, (730, 1030, 1310), 60, (0.64, 0.64, 0.5), 28)
    _brand(canvas, fonts, (56, 78), 98, 30, 200, beside=True)
    _place(canvas, _movie_card(fonts, 0.62), (735, 25), 10)
    _place(canvas, _draw_look(fonts, os.path.join(LOOKS, "record-card"), "single", CONCERT, 0.42), (1130, 15), 10)
    _place(canvas, _draw_look(fonts, os.path.join(LOOKS, "festival"), "medium", SET, 0.38), (1275, 230), 10)
    canvas.save(os.path.join(ASSETS, "banner.png"), optimize=True)


def main() -> None:
    parser = argparse.ArgumentParser(description="Render Chapter Notify's fanart, README banner and social preview.")
    parser.add_argument("--frames", default=os.path.join(ROOT, "_temp", "art-frames"))
    parser.add_argument("--fonts", default=os.path.join(ROOT, "_temp", "icon-assets", "fonts"))
    args = parser.parse_args()
    frames = {int(os.path.basename(p)[:-4]): p for p in glob.glob(os.path.join(args.frames, "[0-9][0-9].jpg"))}
    if PLAYING not in frames or not set(LIT) <= set(frames):
        raise SystemExit(f"need one frame per chapter in {args.frames}, including {PLAYING} and {sorted(LIT)}")
    playing = os.path.join(args.frames, "playing.jpg")
    if not os.path.isfile(playing):
        raise SystemExit(f"need {playing}: the frame of the chapter playing, without the overlay")
    fonts = Fonts(args.fonts)
    stills = {kind: os.path.join(args.frames, name) for kind, name in SCENES.items()}
    if missing := [path for path in stills.values() if not os.path.isfile(path)]:
        raise SystemExit(f"need {', '.join(missing)}")
    icons()
    fanart(frames, playing, fonts)
    banner(stills, fonts)
    social_preview(stills, fonts)


if __name__ == "__main__":
    main()

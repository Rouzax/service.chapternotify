# Make a look

A look is a folder with a file `look.json` and the images it uses. Chapter Notify
draws it and fills in the texts. It also takes care of the position, the animation
and long names that scroll.

## Examples

Pick the one that is closest to what you want, copy its folder and change it step by
step. You may use, change and share them freely.

### Panel

![A dark panel with a yellow bar at the left, with a track, an artist and a label](../screenshots/example-look.png)

The simplest one, and the one in the [quick start](add-ons.md#quick-start): plain
areas made of one small white image.
[`look.json`](../examples/add-on/look/look.json) ·
[`white.png`](../examples/add-on/look/white.png)

### Cinema

![A chapter number and a chapter name in the middle at the bottom, on a dark flow without a box](../screenshots/look-cinema.jpg)

For movies. No box, only text on a dark flow over the full width, with the number of
the chapter. Ask for the position `bottom_center`. *Picture: 28 Days Later
(2002).*
[`look.json`](../examples/looks/cinema/look.json) ·
[`shade.png`](../examples/looks/cinema/shade.png) ·
[`white.png`](../examples/looks/cinema/white.png)

### Festival

![A slanted pink and orange banner against the left edge, with a round logo over it](../screenshots/look-festival.jpg)

Loud: slanted images, capitals and a round logo that sticks out. It touches the left
edge of the screen and slides in from there, so ask for `top_left` or `bottom_left`.
*Picture: Kaskade at Coachella 2026.*
[`look.json`](../examples/looks/festival/look.json) ·
[`banner.png`](../examples/looks/festival/banner.png) ·
[`strip.png`](../examples/looks/festival/strip.png) ·
[`logo.png`](../examples/looks/festival/logo.png)

### Record card

![A tall light card with a drawn record, and a title on two lines below it](../screenshots/look-record-card.jpg)

A tall, light card with a drawing and a title over two lines. *Picture: Coldplay: A
Head Full of Dreams (2018).*
[`look.json`](../examples/looks/record-card/look.json) ·
[`card.png`](../examples/looks/record-card/card.png) ·
[`record.png`](../examples/looks/record-card/record.png)

!!! note "Newer than 0.9.3"
    Cinema, Festival and Record card use options that Chapter Notify 0.9.3 and older
    do not have. Require the version after 0.9.3 in your `addon.xml` if you use one
    of them. The same goes for everything marked "newer than 0.9.3" on this page.

## The file

```json
{
  "interface": 1,
  "colors": {
    "Panel": "E6191B1C",
    "Accent": "FFFFDA00",
    "Text": "FFF5F4ED"
  },
  "layouts": {
    "medium": {
      "width": 760, "height": 124,
      "items": [
        {"type": "image", "x": 0, "y": 0, "w": 760, "h": 124, "file": "white.png", "color": "Panel"},
        {"type": "text", "x": 40, "y": 14, "w": 690, "h": 54, "text": "{track}", "size": 36, "bold": true, "color": "Text", "scroll": true},
        {"type": "text", "x": 40, "y": 68, "w": 690, "h": 42, "text": "{artist}", "size": 27, "color": "Accent", "scroll": true}
      ]
    },
    "single": {
      "width": 760, "height": 82,
      "items": [
        {"type": "image", "x": 0, "y": 0, "w": 760, "h": 82, "file": "white.png", "color": "Panel"},
        {"type": "text", "x": 40, "y": 14, "w": 690, "h": 54, "text": "{raw}", "size": 36, "bold": true, "color": "Text", "scroll": true}
      ]
    }
  }
}
```

All sizes and places are whole numbers, for a screen of 1920 x 1080. Chapter Notify
fits them to the size that the user's skin works with. With a skin that is made for
wider screens, your box gets wider too.

## Layouts

| Layout | Used when | Required |
|---|---|---|
| `full` | there is a track, an artist and a label | no; without it `medium` is used and the label does not show |
| `medium` | there is a track and an artist, but no label or the user hides it | yes |
| `single` | the chapter name has no artist, such as "Intro" | yes |

`width` and `height` are the size of the box. Chapter Notify puts that box in the
position the user or the request chose, so one look works in all six.

## Margins

*Newer than 0.9.3.* Optional: `"margins"` sets how far the box stays from the edges of
the screen. It stands next to `"interface"`. A side that you leave out keeps its
normal value:

```json
{
  "interface": 1,
  "margins": {"left": 60, "right": 60, "top": 60, "bottom": 120},
```

These are the normal values. Only the edges of the chosen position count: `top_left`
uses `top` and `left`. A center position is always in the middle, so `left` and
`right` do nothing there.

With 0 the box touches the edge. A box of 1920 wide with `left` and `right` at 0
covers the full width in every position.

## Slide

Optional: `"slide_from"` chooses where a slide comes from. It stands next to
`"interface"`, not inside a layout:

```json
{
  "interface": 1,
  "slide_from": "side",
```

| Value | Left and right positions | Center positions |
|---|---|---|
| `"top_or_bottom"` | from the top or bottom of the screen | from the top or bottom |
| `"side"` | from the left or right edge | from the top or bottom |

The notification leaves the way it came.

- Without this field, the user's setting decides.
- If the user chose Fade, it always fades.
- With any other value the look is not used, and Kodi's log says why.
- Chapter Notify 0.9.2 and older ignore the field and slide from the top or bottom.

## Items

A layout has a list of `items`. They are drawn in that order, so the last one is on
top. `x` and `y` count from the top left corner of the box. An item may stick out of
the box, for a glow for example.

Every item has:

| Field | Value |
|---|---|
| `type` | `image` or `text` |
| `x`, `y`, `w`, `h` | Place and size. `w` and `h` are above 0. |
| `color` | The name of a colour. Required for text; optional for an image, which it tints. |
| `if` | Optional. Only draw this when something is the case. [See below](#only-in-some-cases). |

### Only in some cases

| `"if"` | The item is drawn when |
|---|---|
| `"background"` | the user has **Show background** on |
| `"number"` | the user has **Show chapter number** on. *Newer than 0.9.3.* |
| `"name"` | the chapter has a name of its own. Without one, `{raw}` is its number, such as "Chapter 5". *Newer than 0.9.3.* |

*Newer than 0.9.3:* put `no_` in front for the opposite, such as `"no_name"`. A list,
such as `["number", "no_name"]`, means that all of them have to be so.

Many movies have no real chapter names. Use `"name"` and `"no_name"` to show
"5 / 24" above a name, but only "Chapter 5 / 24" when there is none. Cinema does it
that way.

### Image

| Field | Value |
|---|---|
| `file` | The name of an image in the folder of the look, such as `white.png` or `parts/bar.png`. |
| `aspect` | Optional, *newer than 0.9.3*. `stretch` (default) fills `w` and `h`. `keep` shows the whole image in its own proportions, in the middle of that place. `crop` fills the place and cuts off what does not fit. |

Use `keep` for a logo. With `stretch`, a circle becomes an oval in skins that are made
for wider screens.

An image is stretched to `w` and `h`. A plain area needs only one small white image,
tinted with `color`. Rounded corners would be stretched too, so make that image in the
exact size.

Make an image that covers a large part of the screen about as large as it is drawn.
A very small one that is not one plain colour can get a wrong edge.

### Text

| Field | Value |
|---|---|
| `text` | Your own words and `{track}`, `{artist}`, `{label}` or `{raw}` (the whole chapter name). *Newer than 0.9.3:* `{number}` and `{total}`, the number of the chapter and how many there are. |
| `size` | The size of the letters. |
| `bold` | Optional, `true` for bold. |
| `align` | Optional: `left` (default), `center` or `right`. |
| `scroll` | Optional, `true` to let a text scroll that does not fit. |
| `wrap` | Optional, *newer than 0.9.3*. `true` to let a text go on at the next line. See below. |
| `upper` | Optional, `true` for capitals. |
| `shadow` | Optional, `true` for a dark shadow. |

Only use a name in a layout where it has a value: `{label}` in `full`, `{artist}` and
`{track}` in `full` and `medium`, and `{raw}` in `single`. `{number}` and `{total}`
work in every layout. `{raw}` is the name as it is in the video, so it can hold a
record label that the user chose to hide.

**Text over more lines.** With `wrap`, the text starts at the top left of its place.
It cannot be combined with `scroll`, or with `align` at `center` or `right`; the look is
then not used. What does not fit is cut off, so give it a height of 1.4 times `size`
for each line: 84 for two lines of size 30. Put such a text last in your box. Then a
short name leaves no gap in the middle.

!!! warning "Leave room around the text"
    The letters come from the user's skin, in the size nearest to yours. So they
    can turn out larger. Make `h` about one and a half times `size`, and test in
    more than one skin.

## Colours

A colour is eight characters: two for how solid it is, then red, green and blue.
`FFFFDA00` is solid yellow and `80000000` is half see-through black.

Give your colours a name under `colors` and use that name in the items. `colors` has
to be there, but may be empty (`{}`). Three names
are already there and follow the user's theme. You cannot give these another value:

| Name | Colour |
|---|---|
| `ThemeAccent` | the border of Chapter Notify's own look |
| `ThemeGlow` | a lighter version of it |
| `ThemeBackground` | the dark panel, with the opacity the user chose |

## What is not possible

- your own fonts
- a box that grows with its text
- another path, distance or speed for the slide
- text over more lines that is centered or at the right
- images that stretch while their corners stay the same
- blur of the video behind the notification

A skin can do more, because it [draws the notification itself](skins.md).

## Test it

Play a video with chapters through your add-on. If your look does not appear, Kodi's
log says why, for example `color is not known: 'Acent'`, or that your add-on
[does not require Chapter Notify](add-ons.md#quick-start). After changing an image,
restart Kodi to see the new one.

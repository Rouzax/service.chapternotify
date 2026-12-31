# Make a look

A look is a folder with a file `look.json` and the images it uses. Chapter Notify
draws it and fills in the texts. It also takes care of the position, the animation
and long names that scroll.

Start from the
[`look.json` of the example](../examples/add-on/look/look.json) and change it step by
step.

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
scales them to the real screen.

## Layouts

| Layout | Used when | Required |
|---|---|---|
| `full` | there is a track, an artist and a label | no; without it `medium` is used and the label does not show |
| `medium` | there is a track and an artist, but no label or the user hides it | yes |
| `single` | the chapter name has no artist, such as "Intro" | yes |

`width` and `height` are the size of the box. Chapter Notify puts that box in the
position the user or the request chose, so one look works in all six.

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
| `if` | Optional. `"background"`: only draw this when the user has **Show background** on. |

### Image

| Field | Value |
|---|---|
| `file` | The name of an image in the folder of the look, such as `white.png` or `parts/bar.png`. |

An image is stretched to `w` and `h`. A plain area needs only one small white image,
tinted with `color`. Rounded corners would be stretched too, so make that image in the
exact size.

### Text

| Field | Value |
|---|---|
| `text` | Your own words and `{track}`, `{artist}`, `{label}` or `{raw}` (the whole chapter name). |
| `size` | The size of the letters. |
| `bold` | Optional, `true` for bold. |
| `align` | Optional: `left` (default), `center` or `right`. |
| `scroll` | Optional, `true` to let a text scroll that does not fit. |
| `upper` | Optional, `true` for capitals. |
| `shadow` | Optional, `true` for a dark shadow. |

Only use a name in a layout where it has a value: `{label}` in `full`, `{artist}` and
`{track}` in `full` and `medium`, and `{raw}` in `single`.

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
- images that stretch while their corners stay the same
- blur of the video behind the notification

A skin can do more, because it [draws the notification itself](skins.md).

## Test it

Play a video with chapters through your add-on. If your look does not appear, Kodi's
log says why, for example `color is not known: 'Acent'`, or that your add-on
[does not require Chapter Notify](add-ons.md#quick-start). After changing an image,
restart Kodi to see the new one.

# How it looks

Everything on this page is in the add-on's settings, under **Display**.

To see the result without starting a video, choose **OK** first to save your
changes, open the settings again and choose **Test overlay**. The sample uses the
saved settings: first a track, then a chapter of a movie. Press a button to close it
earlier.

## Theme

The theme colours the border and the line under the track name.

| Ultraviolet (default) | Golden Hour |
|---|---|
| ![The Ultraviolet theme, violet](screenshots/theme-ultraviolet.png) | ![The Golden Hour theme, amber](screenshots/theme-golden-hour.png) |

| Ember | Nightfall |
|---|---|
| ![The Ember theme, red](screenshots/theme-ember.png) | ![The Nightfall theme, blue](screenshots/theme-nightfall.png) |

## Position

Six places: the left, the centre or the right, at the top or the bottom. The
default is **Top left**. The bottom positions leave some room below them, for
subtitles or the progress bar.

## Background

- **Background opacity** makes the dark panel more or less see-through: 0% is
  invisible, 100% is solid. The default is 70%.
- **Show background** off removes the panel and its border. Only the text and
  the line remain.

![The notification without a background](screenshots/without-background.png)

## Record label

With **Show record label** on, a third line shows the label if the chapter has
one. With it off, the notification has two lines and is a little smaller.

![The notification without the label line](screenshots/without-label.png)

## Chapter number

With **Show chapter number** on, you also see which chapter it is and how many there
are. It is off by default.

![A panel with 6 / 32 and the chapter name The Neighbor](screenshots/with-number.png)
*28 Days Later (2002)*

## Animation

- **Slide** (default) moves the notification in from the top or bottom of the
  screen, whichever is nearest.
- **Slide from the side** moves it in from the left or right edge. In a center
  position it comes from the top or bottom. New in 0.9.3.
- **Fade** makes it appear and disappear in place.

With both slides it leaves the way it came.

## Looks from other add-ons

An add-on that starts a video can show the notification in its own style for that
video, and choose the position, how long it stays and
[whether it comes by itself](when-it-appears.md). Your settings do not change:
every other video looks as you set it. The style can also choose where a slide comes
from, but if you chose Fade, it still fades. To keep add-ons from changing the style,
switch off **Allow add-ons to change the look**.

A skin can also draw the notification itself. It then decides how it looks.

## Text

The text uses the fonts of your Kodi skin, so its size and shape differ a little
from skin to skin. A name that does not fit scrolls past.

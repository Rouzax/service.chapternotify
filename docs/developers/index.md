# For developers

Chapter Notify can show its notification in your style. There are two ways, and
which one you need depends on what you make.

| You make | What you can do | Start here |
|---|---|---|
| **An add-on that plays videos** | Give the videos that *your add-on* starts their own look, position and duration. For the look, your `addon.xml` has to require Chapter Notify. | [For add-ons](add-ons.md) |
| **A skin** | Draw the notification yourself, for every video, as part of your skin. | [For skins](skins.md) |

Both need Chapter Notify 0.9.0 or newer.

![A slanted pink and orange banner with a round logo, over a festival stage](../screenshots/look-festival.jpg)
*One of the [example looks](looks.md#examples) that you can copy, here at Kaskade's set
at Coachella 2026.*

## Who decides what

For each video, Chapter Notify picks the first of these that applies:

1. the look of the add-on that started the video, unless the user switched off
   **Allow add-ons to change the look**
2. the active skin, if it draws the notification itself
3. Chapter Notify's own look, with the theme the user chose

What you do never changes the user's settings. When the video ends, everything is
back to how the user had it.

## What you can rely on

The names and values in this guide are **interface 1**. Within interface 1 nothing
is removed and nothing gets another meaning. New optional names can be added, so
ignore what you do not know. An incompatible change would become interface 2, and
interface 1 would keep working next to it.

## Something missing?

[Open an issue](https://github.com/Rouzax/service.chapternotify/issues/new/choose)
and describe what you want to make.

# For skins

Your skin can draw the notification itself, with everything a skin can do.
Chapter Notify then draws nothing, and gives you the texts and the moment to show
them.

You need two parts in your `VideoFullScreen.xml`. Copy them from the
[example](../examples/skin/VideoFullScreen.xml).

## 1. Say that your skin draws it

```xml
<onload>SetProperty(ChapterNotify.DrawnBySkin,skin.example,home)</onload>
```

Replace `skin.example` by the id of your skin. Chapter Notify compares it with the
active skin, so it has no effect after the user switches to another one.

## 2. Draw it

Show your controls while `ChapterNotify.Show` is `1`:

```xml
<control type="group" id="9100">
    <visible>String.IsEqual(Window(Home).Property(ChapterNotify.Show),1)</visible>
    <animation effect="fade" start="0" end="100" time="300">Visible</animation>
    <animation effect="fade" start="100" end="0" time="300">Hidden</animation>
    <control type="label" id="9101">
        <width>700</width>
        <height>54</height>
        <label>$INFO[Window(Home).Property(ChapterNotify.Track)]</label>
    </control>
</control>
```

!!! warning "Give every control an id"
    In this window Kodi hides all controls without an `id`. Use numbers above
    12 that your skin does not use here yet.

This short example shows a track only. A chapter without an artist, as in most movies,
has its name in `Raw`; the [complete example](../examples/skin/VideoFullScreen.xml)
shows both.

Use no buttons or lists. Without them the remote keeps working for the video.

## What you get

All of these are properties of the Home window, with `ChapterNotify.` in front.

| Name | Value |
|---|---|
| `Interface` | `1` while Chapter Notify is running |
| `Show` | `1` while the notification should be visible, otherwise empty |
| `Track`, `Artist`, `Label` | The texts. Empty when there is none. `Label` is also empty when the user hides it. |
| `Raw` | The whole chapter name. It can hold a record label that the user hides. |
| `Number`, `Total` | The number of the chapter and how many there are, such as `7` and `24`. Empty in Chapter Notify 0.9.3 and older. |
| `Name` | The name of the chapter as it is in the video. Empty when it has none; `Raw` is then its number, such as "Chapter 5". Also empty in Chapter Notify 0.9.3 and older. |
| `ShowNumber` | `1` when the user wants to see the chapter number, otherwise empty |
| `Layout` | `full`: track, artist and label. `medium`: track and artist. `single`: only `Raw`, because the name has no artist. |
| `Position` | `bottom_left`, `bottom_center`, `bottom_right`, `top_left`, `top_center` or `top_right` |
| `Animation` | `slide` or `fade` |
| `SlideFrom` | The edge of the screen to slide from: `top`, `bottom`, `left` or `right`. Empty with `fade`, and in Chapter Notify 0.9.2 and older. |
| `ShowBackground` | `1` when the user wants a background, otherwise empty |
| `Accent`, `AccentGlow` | The colours of the user's theme, such as `FFA78BFA` |
| `Background` | The dark panel with the opacity the user chose |

After `Show` becomes empty, the other values stay until the next notification, so
your closing animation keeps its texts. Always use `Show` to decide whether to draw.

You decide what to follow. The example ignores `Position` and is always at the
bottom left. If you can, follow the user's choices, because the settings are still
there for them.

## Good to know

- An add-on can bring its own look for a video it starts. That look goes first, and
  `Show` then stays empty.
- **Test overlay** in the settings always shows Chapter Notify's own look.
- `Position` and `Label` can differ per video, because an add-on can ask for them.

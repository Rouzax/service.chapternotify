# For add-ons

When your add-on starts a video, it can ask Chapter Notify to show the track names
in your style. You add a folder with your look and a few lines of Python.

![The example look: a dark panel with a yellow bar](../screenshots/example-look.png)

The user needs no folder in Chapter Notify's settings for these videos. What you
ask applies to this one video only.

## Quick start

1. Require Chapter Notify in your `addon.xml`. Kodi then installs it together with
   your add-on, and Chapter Notify only accepts a look from an add-on that does this:

    ```xml
    <import addon="service.chapternotify" version="0.9.0"/>
    ```

2. Copy the example into your add-on:

    | File | Put it in |
    |---|---|
    | [`chapter_notify.py`](../examples/add-on/chapter_notify.py) | next to your own Python files |
    | [`look.json`](../examples/add-on/look/look.json) and [`white.png`](../examples/add-on/look/white.png) | `resources/look/` |

3. Start your video with it:

    ```python
    import chapter_notify

    chapter_notify.play("smb://nas/Festivals/set.mkv")
    ```

At the first chapter, the notification appears in the look of the picture above.
Change `look.json` to make it yours: [Make a look](looks.md).

!!! tip "No requirement wanted?"
    Without step 1, or with `optional="true"` in it, you cannot bring your own
    look: the notification has the user's normal look. The rest of your request
    still counts, such as the position. If Chapter Notify is not installed,
    nothing reads the request and your video plays as usual.

## The request

Just before you start the video, write one JSON object to the property
`ChapterNotify.Request` of Kodi's Home window (10000). The example does this for
you.

```json
{
  "interface": 1,
  "addon": "script.example",
  "file": "smb://nas/Festivals/set.mkv",
  "time": 1798630000.5,
  "position": "bottom_left",
  "look": {
    "folder": "special://home/addons/script.example/resources/look",
    "colors": {"Accent": "FFFFDA00"}
  }
}
```

### Required

| Field | Value |
|---|---|
| `interface` | `1` |
| `addon` | The id of your add-on. Your look has to be in a folder of this add-on, and the id shows up in the log. |
| `file` | The address of the video itself, exactly as Kodi gets it to play. If your add-on answers a `plugin://` address with `setResolvedUrl`, use the address you resolve to. |
| `time` | The time at which you write the request, from `time.time()`. |

### Optional

Leave out a field to follow the user's own settings.

| Field | Value | What it does |
|---|---|---|
| `look` | object | Your look: `folder` with [`look.json`](looks.md) and its images, and optionally `colors` that fill or replace colours of `look.json` for this video. The folder has to be inside your add-on's own folder or its `addon_data` folder, and your `addon.xml` has to require Chapter Notify. |
| `automatic` | `true` or `false` | `true`: show at every new chapter, also when the user's mode is Manual. `false`: never by itself. If the user has chosen a button, that keeps working either way. |
| `position` | `bottom_left`, `bottom_center`, `bottom_right`, `top_left`, `top_center` or `top_right` | Where the notification appears. |
| `duration` | 3 to 15 | How many seconds it stays. |
| `show_label` | `true` or `false` | Whether the record label shows. |
| `names` | `artist_track` or `as_written` | *Newer than 0.9.3.* How to read the chapter names. `artist_track`: for music, `Artist - Track [Label]` is split. `as_written`: for movies and series, a name such as "Part 1 - The Beginning" stays whole. |
| `start` | seconds | Where in the video your add-on starts playing. See below. |
| `id` | text | For yourself, to recognise your own request. Chapter Notify does not use it. |

Whether the notification slides or fades always follows the user's setting. Your look
can choose [where a slide comes from](looks.md#slide).

### Starting in the middle

Kodi starts a little before the time you ask for. If you jump to the start of a
track, that is still the previous one, and its name would flash by. Pass the same
time as `start`: Chapter Notify then waits until the video has reached it, for five
seconds at most.

`start` in the request does not make the video begin there; you do that yourself,
for example with the property `StartOffset` of the list item. `play()` in the
example does both:

```python
chapter_notify.play("smb://nas/Festivals/set.mkv", start=1834)
```

### How a request is used

- **One request, one playback.** Write a new one for every start, also when you
  jump within the video that is already playing. Only when the same file starts again
  within five seconds does the last request still count.
- **Within three minutes.** A request that is older when the video starts is
  dropped.
- **Only for this file.** A request for another file stays until its video starts
  or it is too old. A login in the address and capitals in the server name make no
  difference; capitals in the path do.
- **Take it back when the start fails.** Otherwise it can apply if the user starts
  the same file within three minutes. In the example, `play()` returns an id;
  give that to `withdraw_request()`, which only removes your own request.
- **Keep the folder of your look in place** while the video plays. Your images are
  read when they are drawn.

## If something is wrong

Chapter Notify never disturbs the video because of a request. It writes one warning
to Kodi's log and carries on:

| What is wrong | What happens |
|---|---|
| No valid JSON, or a required field is missing or wrong | The whole request is ignored. |
| An optional field has a wrong value | That field follows the user's settings. |
| The look cannot be used | The rest of the request counts, with the user's normal look. |

Search `kodi.log` for `[ChapterNotify]`. `Request claimed` with `look=True` means
that your request and your look were read. With `look=False`, your
request had no look, or a line just before it says why it was not used: the user does
not allow other looks, or something is wrong with yours. Seeing
nothing? Then the request was not used. Switch on **Advanced > Debug logging**: the
line `Request is for another video` means that `file` is not exactly what you play.

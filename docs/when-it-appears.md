# When it appears

You decide whether notifications come by themselves, only when you ask, or both.
You find the choice in the add-on's settings, under **General > Trigger > Mode**.

| Mode | A notification appears | In which videos |
|---|---|---|
| **Auto** (default) | when a video starts and at every new chapter | videos in your folders, or all videos |
| **Manual** | when you press your button | any video with chapters |
| **Both** | in both cases | by itself in your folders or all videos, with the button in any video with chapters |

For all videos instead of only your folders, switch on **General > All videos**.

!!! note "Videos you start from another add-on"
    An add-on such as CrateDigger can ask for notifications in the videos it
    starts. It then decides whether they come by themselves, also in Manual and
    for videos outside your folders. Your button keeps working as you set it.

A notification stays for 10 seconds and then leaves by itself. **Display >
Display duration** changes that to anything from 3 to 15 seconds.

## While it is on screen

- **Your remote does what it always does.** You can pause, skip, change the
  volume or open a menu. No button closes the notification early.
- **It belongs to the fullscreen video.** You do not see it while you browse
  Kodi with the video in the background, and Kodi's own menus appear on top of
  it.
- **A new one replaces the old one,** for example when you skip to the next
  chapter.

## Choose a button

In Manual and Both, one button shows the notification for the chapter that is
playing. Pressing it again shows it anew.

1. Set **Mode** to **Manual** or **Both**.
2. Select **Button** and type the name Kodi uses for the button. The default is
   `f1`.
3. Choose **OK**. It works straight away.

Good choices:

- **`f1` to `f7`, or `f12`:** on a normal keyboard, Kodi does not use these
  during a video. Handy for a remote you can program, such as a Logitech Harmony
  or Flirc: let it send one of these keys. Some remotes that come with a Kodi
  box, such as OSMC's, use a few of them already.
- **`red`, `green`, `yellow` or `blue`:** the coloured buttons on many TV
  remotes. Not every remote passes them on to Kodi.

!!! warning "Your button takes over during fullscreen video"
    If Kodi already uses the button while a video plays, showing the
    notification replaces that. Everywhere else in Kodi the button keeps its
    normal job. Better not to use `f8`, `f9` and `f10` (mute and volume) or `f11`
    (HDR).

### Find the name of a button

1. In Kodi, switch on **Settings > System > Logging > Enable debug logging**.
2. Press the button.
3. Open Kodi's log file and look for the newest line with `Keyboard`. It
   contains the name of the key. The Kodi wiki explains
   [where to find the log file](https://kodi.wiki/view/Log_file).
4. Switch debug logging off again.

If no line appears, Kodi does not receive that button and it cannot be used.

## What it saves on your device

For the button, Chapter Notify writes one file:
`userdata/keymaps/service.chapternotify.xml`. It rewrites the file when you
change the mode or the button, and deletes it when you go back to **Auto**. It
does not touch other files with button settings.

!!! note "Before you uninstall"
    Kodi does not delete that file when it removes the add-on. Choose **General >
    Trigger > Remove keymap binding** first, or your button keeps pointing to an
    add-on that is no longer there.

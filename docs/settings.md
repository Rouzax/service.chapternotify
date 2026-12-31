# Settings and troubleshooting

## Settings

Open **Settings > Add-ons > My add-ons**, find Chapter Notify and choose
**Configure**. A change counts from the next notification. A change of the library
paths or **All videos** counts from the next video.

### General

| Setting | Default | What it does |
|---|---|---|
| **Library path 1, 2 and 3** | empty | The folders in which notifications appear by themselves. Folders inside them count too. |
| **Chapter names in path 1, 2 and 3** | Artist and track | How to read the names in that folder. **Artist and track** splits a name such as `Artist - Track [Label]`. **As written** leaves every name whole, for movies and series. [More](chapter-names.md#movies-and-series) |
| **All videos** | Off | Lets notifications appear by themselves in every video with chapters, not only in your folders. |
| **Chapter names in other videos** | Artist and track | The same choice for videos outside your folders. |
| **Mode** | Auto | Whether notifications come by themselves, with a button, or both. [More](when-it-appears.md) |
| **Button** | `f1` | The button that shows a notification, in Manual and Both. [Choose a button](when-it-appears.md#choose-a-button) |
| **Remove keymap binding** | | Deletes the file that connects your button to Chapter Notify. Use it before you uninstall. |

### Display

| Setting | Default | What it does |
|---|---|---|
| **Display duration (seconds)** | 10 | How long a notification stays, from 3 to 15 seconds. |
| **Animation style** | Slide | Slide, Slide from the side (new in 0.9.3) or Fade. [What they do](how-it-looks.md#animation) |
| **Position** | Top left | One of six places on the screen. |
| **Background opacity (%)** | 70 | How solid the dark panel is, from 0 to 100. |
| **Theme** | Ultraviolet | The colour of the border and the line. [See all four](how-it-looks.md#theme) |
| **Show background** | On | Off removes the panel and the border. |
| **Show record label** | On | Shows the label on a third line if the chapter has one. |
| **Show chapter number** | Off | Shows which chapter it is and how many there are, such as "5 / 24". |
| **Allow add-ons to change the look** | On | Lets an add-on that starts a video, such as CrateDigger, use its own style for that video. When off, add-ons cannot change the style, but they can still choose the position, the duration and whether notifications appear. |
| **Test overlay** | | Shows two samples with your saved settings: a track, and a chapter of a movie. Choose **OK** first if you changed something. |

### Advanced

| Setting | Default | What it does |
|---|---|---|
| **Debug logging** | Off | Writes more detail to Kodi's log file, for when you report a problem. |

## Troubleshooting

### Nothing appears

Check these in order:

1. **Does Test overlay work?** If you see the sample, the add-on works and the
   cause is one of the points below.
2. **Is the video fullscreen?** Notifications only show there.
3. **Does the video have at least two chapters?**
   [How to check](chapter-names.md#does-my-video-have-chapters)
4. **Is the mode Auto or Both?** In Manual nothing appears until you press your
   button.
5. **Is the video in one of your folders?** With **All videos** on it does not have
   to be. Set the mode to **Both** and press
   your button while the video plays. If a notification appears now, the folder
   is the problem: choose it again, through the same source that you play the
   video from.
6. **Did another add-on start the video?** Look in the settings of that add-on
   too: it can decide whether notifications appear in its videos.

### My button does nothing

- The button only works while a video with chapters plays fullscreen, and only
  in **Manual** and **Both**.
- Check the name of the button. A name that Kodi does not know does nothing.
  [Find the name of a button](when-it-appears.md#find-the-name-of-a-button)
- Another add-on or your skin may use the same button. Try `f1` to see whether
  that is it.

### The whole name is on one line

Either Chapter Notify reads the names in this folder as written, or the name is not
written as `Artist - Track`.

- Set **Chapter names in path** for that folder, or **Chapter names in other videos**,
  to **Artist and track**.
- Check that there is a space on both sides of the dash. [How to write a chapter name](chapter-names.md#how-to-write-a-chapter-name)

### A movie chapter is split into a track and an artist

The name has a dash in it. Set **Chapter names in path** for that folder, or **Chapter
names in other videos**, to **As written**.

### Artist and track are swapped

Chapter Notify takes what comes before the first dash as the artist. In this
video the names are the other way around; only changing the chapter names helps.

### Another button no longer works during a video

You probably chose a button that Kodi already used there. Choose another one, or
set the mode to **Auto**; the button then gets its old job back.

### Report a problem

1. Switch on **Advanced > Debug logging** and make the problem happen again.
2. [Open an issue on GitHub](https://github.com/Rouzax/service.chapternotify/issues/new/choose)
   and add the log file. Look through it first: it contains the names and
   folders of the videos you played.

You can also ask on the
[Kodi forum](https://forum.kodi.tv/showthread.php?tid=385354).

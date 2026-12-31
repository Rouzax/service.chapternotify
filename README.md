![Chapter Notify: See what's playing. Every chapter.](docs/assets/banner.png)

# Chapter Notify

**The name of every chapter on screen while you watch in Kodi. In our style, or in yours.**

When a new chapter starts, Chapter Notify shows its name over the video for a few seconds. Your remote keeps working while it is there.

It works with every video that has chapters: movies, concerts, DJ sets, Blu-rays and DVDs. In a concert or a set you see the track, the artist and the record label. In a movie you see the name of the scene, or "Chapter 5" if the chapters have no names. If you like, it also shows how far you are, such as "6 / 32".

Use it as it is, or build it into your own work: an add-on or a skin can show the same notification in its own style.

| As it is | In your add-on | In your skin |
|:---:|:---:|:---:|
| ![A dark panel with a blue border showing track, artist and label](docs/screenshots/style-own.png) | ![A flat panel with a yellow bar showing the same track](docs/screenshots/style-add-on.png) | ![A slim panel with a blue bar showing the same track](docs/screenshots/style-skin.png) |
| Install it and choose your folders | Bring your own look for the videos you start | Draw it yourself, with all your skin can do |
| **[Get started](https://rouzax.github.io/service.chapternotify/get-started/)** | **[Guide for add-ons](https://rouzax.github.io/service.chapternotify/developers/add-ons/)** | **[Guide for skins](https://rouzax.github.io/service.chapternotify/developers/skins/)** |

*The same track three times. The second and third are the examples from the guides.*

## For watching

- **See where you are** at every new chapter, when you press a button on your remote, or both.
- **Choose how it looks:** four color themes, six positions, a slide from the top, bottom or side, or a fade, and a panel you can make see-through or leave out.
- **Choose where it appears:** by itself in up to three folders you pick, such as your concerts but not your series, or in all your videos.
- **Music and movies each in their own way:** choose per folder whether a name is split into artist and track, or stays as it is written.

### Install

You need **Kodi 21 (Omega)** or newer, and videos with chapters. Many movies already have them. For festival sets, [CrateDigger](https://github.com/Rouzax/CrateDigger) can add them with the artist, track and label, and you can [add them yourself](https://rouzax.github.io/service.chapternotify/chapter-names/) to any MKV file.

1. In Kodi, open **Settings > Add-ons > Search**, search for `Chapter Notify` and install it.
2. Open its settings and choose the folder with your videos as **Library path 1**, or switch on **All videos**. Until you do, nothing appears by itself.
3. Play a video from that folder.

Kodi keeps it up to date. The [Rouzax Repository](https://github.com/Rouzax/repository.rouzax/releases) gets new versions first; [Get started](https://rouzax.github.io/service.chapternotify/get-started/) explains every way to install.

**Before you uninstall:** if you chose a button in Manual or Both mode, select **Remove keymap binding** in the settings first. Kodi does not remove that file itself.

## For add-ons and skins

You do not have to read chapters, watch the playback or draw over the video. Chapter Notify does that, and you decide how it looks.

**Your add-on plays videos?** Describe your look in one `look.json` with your own images, and ask for it when you start a video. With the [example](docs/examples/add-on/) copied into your add-on, that is:

```python
import chapter_notify

chapter_notify.play("smb://nas/Festivals/set.mkv")
```

You can also choose the position, how long it stays and whether it appears by itself. This counts for that one video, which does not have to be in one of the user's folders. The user's own settings never change.

**Start from an example.** Copy one of these looks and change it step by step. You may use them freely.

| Cinema | Festival | Record card |
|:---:|:---:|:---:|
| ![A chapter number and name in the middle at the bottom, over a skyline](docs/screenshots/look-cinema.jpg) | ![A slanted pink and orange banner with a round logo, over a festival stage](docs/screenshots/look-festival.jpg) | ![A tall light card with a drawn record and a title on two lines](docs/screenshots/look-record-card.jpg) |
| Quiet text for movies | Loud, from the edge of the screen | A card with a title on two lines |

*Pictures: 28 Days Later (2002), Kaskade at Coachella 2026, Coldplay: A Head Full of Dreams (2018). These looks need a version newer than 0.9.3.* **[Make a look](https://rouzax.github.io/service.chapternotify/developers/looks/)**

**You make a skin?** Say that your skin draws the notification, and show your own controls with the texts from Chapter Notify. The [example](docs/examples/skin/VideoFullScreen.xml) has the two parts to copy into your `VideoFullScreen.xml`.

**You can rely on it.** The names in the guides are a fixed interface: within a version of it, nothing is removed or gets another meaning. The user keeps the last word on style, with a setting to keep add-ons from changing it.

**[Read the guide for developers](https://rouzax.github.io/service.chapternotify/developers/)**. Building this in needs Chapter Notify 0.9.0 or newer.

## Help

- [Documentation](https://rouzax.github.io/service.chapternotify/), with [settings and troubleshooting](https://rouzax.github.io/service.chapternotify/settings/)
- [Report a bug or ask for something](https://github.com/Rouzax/service.chapternotify/issues/new/choose)
- [Kodi forum thread](https://forum.kodi.tv/showthread.php?tid=385354)
- [Changelog](changelog.txt) and [how to contribute](CONTRIBUTING.md)

## Support

Building tools that solve my own problems and sharing them in the hope they solve yours too. If Chapter Notify has saved you from pausing a set to look up a track, a coffee is always welcome.

[![ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/O0W221GBUG)

## License

[GPL-3.0-only](LICENSE). The examples for add-ons and skins may be used, changed and shared freely.

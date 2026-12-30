# Videos and chapter names

Chapter Notify shows what is in the chapters of your video. It does not look
anything up on the internet, and it never changes your video files.

## Does my video have chapters?

Play the video in Kodi and skip to the next chapter. If your remote has no button
for that, open the video's on-screen menu: a video with chapters usually shows
the chapter there. No chapters, or only one? Then Chapter Notify has nothing to
show.

Any video in which Kodi finds chapters works, such as MKV and MP4.

## How to write a chapter name

```
Artist - Track [Label]
```

| Chapter name | What you see |
|---|---|
| `Ratty - Sunrise (Here I Am) [KONTOR]` | Track, artist and label |
| `Ratty - Sunrise (Here I Am)` | Track and artist |
| `Intro` | One line: Intro |

The dash needs a space on both sides. With more than one such dash, the first
one separates the artist from the track.

## Let CrateDigger do it

[CrateDigger](https://rouzax.github.io/CrateDigger/docs/) is a separate, free
program for your computer. It finds your set on 1001Tracklists and adds the
chapters to the MKV file, with the artist, track and label of each one. Chapter
Notify reads those details from the file, so the names come out right even when
the chapter name itself is shorter.

## Add chapters yourself

For an MKV file you can use the free
[MKVToolNix](https://mkvtoolnix.download/). Its program has a chapter editor. If
you prefer the command line:

1. Make a text file, for example `chapters.txt`, with a time and a name for each
   chapter:

    ```
    CHAPTER01=00:00:00.000
    CHAPTER01NAME=Intro
    CHAPTER02=00:03:55.000
    CHAPTER02NAME=Ratty - Sunrise (Here I Am) [KONTOR]
    ```

2. Add them to the video:

    ```
    mkvpropedit "My set.mkv" --chapters chapters.txt
    ```

!!! warning "This changes the video file"
    The command replaces all chapters that are already in the file. Keep a copy
    if you may want them back.

# Videos and chapter names

Chapter Notify shows what is in the chapters of your video. It does not look
anything up on the internet, and it never changes your video files.

## Does my video have chapters?

Play the video in Kodi and skip to the next chapter. If your remote has no button
for that, open the video's on-screen menu: a video with chapters usually shows
the chapter there. No chapters, or only one? Then Chapter Notify has nothing to
show.

Any video in which Kodi finds chapters works: movies, concerts and sets, in files
such as MKV and MP4, and Blu-rays and DVDs.

## What you see

| The chapter | What you see |
|---|---|
| has a name, such as "The Heist" | that name |
| has a name written as `Artist - Track [Label]` | track, artist and label, each on its own line |
| has no name, or only its number or a time | its number, such as "Chapter 5" |

Kodi gets no chapter names from a Blu-ray or DVD, so there you always see the
number. A movie you converted to MKV can have names.

## Movies and series

With **Show chapter number** on, in the settings under **Display**, you also see which
chapter it is and how many there are:

![A panel with 6 / 32 and the chapter name The Neighbor](screenshots/with-number.png)
*28 Days Later (2002)*

Chapter Notify normally reads names as music. A name with a dash, such as
"1996 - Foundation year", is then split into an artist and a track. For a folder with
movies or series, set **Chapter names in path** to **As written**, and every name stays
as it is. [All settings](settings.md#general)

## How to write a chapter name

For music, write the name like this to get the artist and the label too:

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

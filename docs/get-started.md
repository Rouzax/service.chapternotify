# Get started

After these three steps, Chapter Notify shows its first notification.

You need Kodi 21 (Omega) or newer, and at least one video with chapters.
Not sure whether yours has them? See
[Videos and chapter names](chapter-names.md#does-my-video-have-chapters).

## 1. Install

Choose one of these ways. The first is best for most people.

=== "Kodi's own repository"

    1. In Kodi, open **Settings > Add-ons > Search**.
    2. Search for `Chapter Notify` and install it.

    Kodi keeps it up to date. A new version arrives here after the Kodi team
    has reviewed it.

=== "Rouzax repository"

    This gets new versions as soon as they are released.

    1. Download the latest `repository.rouzax-x.y.z.zip` from the
       [Rouzax repository releases](https://github.com/Rouzax/repository.rouzax/releases).
    2. In Kodi, open **Settings > Add-ons > Install from zip file** and choose
       that file.
    3. Open **Install from repository > Rouzax Repository**, find Chapter Notify
       and install it.

    Kodi keeps it up to date.

=== "Zip file"

    Use this to install one specific version.

    1. Download `service.chapternotify-vX.Y.Z.zip` from the
       [releases page](https://github.com/Rouzax/service.chapternotify/releases).
    2. In Kodi, open **Settings > Add-ons > Install from zip file** and choose
       that file.

!!! note "Kodi refuses the zip file?"
    Kodi only installs zip files when **Settings > System > Add-ons > Unknown
    sources** is switched on.

## 2. Choose your folder

Until you choose a folder, or switch on **All videos**, no notification appears by
itself, except in a video that another add-on starts and wants them for.

1. Open **Settings > Add-ons > My add-ons**, find Chapter Notify and choose
   **Configure**.
2. Under **General**, select **Library path 1** and choose the folder that holds
   your videos. Folders inside it count too.
3. Movies or series in that folder? Set **Chapter names in path 1** to **As written**.
   For music, leave it at **Artist and track**. [The difference](chapter-names.md#movies-and-series)
4. Choose **OK**.

![The General settings with a folder for festivals and one for movies](screenshots/settings-general.png)

There is room for three folders. Choose them through the same source that you
play the videos from: Kodi sees `smb://nas/Festivals/` and
`nfs://nas/Festivals/` as different places, even when they are the same folder.

## 3. See it work

- **Without a video:** in the settings, open **Display** and choose **Test
  overlay**. Two samples appear, one after the other.
- **With a video:** play one from your folder. The first notification appears
  within a second or so, and then one at every new chapter.

Nothing there? See [Troubleshooting](settings.md#troubleshooting).

## Next

- [Show the track name with a button on your remote](when-it-appears.md)
- [Change the colours and the position](how-it-looks.md)

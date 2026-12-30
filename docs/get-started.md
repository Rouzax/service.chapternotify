# Get started

After these three steps, Chapter Notify shows its first notification.

You need Kodi 21 (Omega) or newer, and at least one video with named chapters.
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

Until you choose a folder, no notification appears by itself.

1. Open **Settings > Add-ons > My add-ons**, find Chapter Notify and choose
   **Configure**.
2. Under **General**, select **Library path 1** and choose the folder that holds
   your concerts or sets. Folders inside it count too.
3. Choose **OK**.

![The General settings with a folder chosen](screenshots/settings-general.png)

There is room for three folders. Choose them through the same source that you
play the videos from: Kodi sees `smb://nas/Festivals/` and
`nfs://nas/Festivals/` as different places, even when they are the same folder.

## 3. See it work

- **Without a video:** in the settings, open **Display** and choose **Test
  overlay**. A sample appears.
- **With a video:** play one from your folder. The first notification appears
  within a second or so, and then one at every new chapter.

Nothing there? See [Troubleshooting](settings.md#troubleshooting).

## Next

- [Show the track name with a button on your remote](when-it-appears.md)
- [Change the colours and the position](how-it-looks.md)

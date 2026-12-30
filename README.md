<img src="assets/bleed.png" width="128" alt="Bleed icon: a lowercase b with the letters tv cut out of it, dripping red">

# Bleed

An extremely fast, lightweight IPTV player for Windows. No account, no ads, no tracking.

Bleed plays the M3U playlist or Xtream login you already have. It comes with no channels, so you'll need to bring your own. Everything runs locally on your PC.

![Live TV in Bleed: groups and channels on the left, the playing channel behind them, and a card showing what is on now and next](assets/screenshots/live.png)

## Install

1. Download the zip from the [latest release](https://github.com/SafwanSipai/bleed-tv/releases/latest) and unzip it anywhere.
2. Run `Bleed.exe`.
3. Add an Xtream login, a playlist link or an M3U file.

The program is not code signed, so Windows may show a SmartScreen warning the first time.

Settings, lists and artwork are kept in `%LOCALAPPDATA%\Bleed`. Logins are encrypted for your Windows account. Recordings go to `Videos\Bleed`. To uninstall, delete the unzipped folder and `%LOCALAPPDATA%\Bleed`.

## What it does

- Live TV, movies and series from M3U and Xtream sources
- TV guide from XMLTV, with reminders, and replay on channels that support it
- Search across channels, titles and what is on now and next
- Recording, mini player, full screen, sleep timer, audio and subtitle tracks
- Favourites, recently watched, continue watching
- A filter for long group lists, hidden countries (the globe button), and hidden groups (right-click a group)
- 4K, HDR and high frame rate streams at the full quality the provider sends; interlaced channels at 50 or 60 frames a second
- Automatic reconnection when a channel drops

| Player | Guide | Movies |
| --- | --- | --- |
| [![The player with its controls showing](assets/screenshots/player.png)](assets/screenshots/player.png) | [![The TV guide as a timeline of channels](assets/screenshots/guide.png)](assets/screenshots/guide.png) | [![Movies as a wall of posters](assets/screenshots/movies.png)](assets/screenshots/movies.png) |

The channels, titles and artwork in these pictures are made up.

## Performance

Bleed 1.2.0 with a real provider's list of 298,000 channels, movies and series, and a guide of 197,000 programmes:

| | Typical time |
| --- | --- |
| Window opens | 0.23 seconds |
| Saved channel list on screen | 2 seconds |
| Search all 298,000 names | 5 to 20 ms |
| Read the 166 MB list | 0.3 seconds |
| Read the 72 MB TV guide | 0.2 seconds |

With all of that loaded and nothing playing, Bleed used about 300 MB of memory and around 1% of one CPU core or less.

Measured on a Ryzen 7 8845HS laptop with 16 GB of memory and Windows 11, after Bleed had been opened before. List and guide times leave out downloading and decrypting. The search, list and guide timings come from `src/bench.blood`.

## Keys

| Key | Action |
| --- | --- |
| Up, Down | Change channel while watching, or move in a list |
| Enter | Play, or show the list while watching |
| Escape | Browse while watching, or go back |
| Home | Stop, and return to the main menu |
| 0 to 9 | Go to a channel number |
| Backspace | Previous channel |
| Space | Pause |
| Left, Right | Seek 10 seconds |
| `-`, `=`, M | Volume down, volume up, mute |
| F or F11 | Full screen |
| P | Mini player |
| R | Record |
| S | Favourite |
| C, A | Next subtitles, next audio track |
| G | Guide |
| I | Stream details |
| `/` or Ctrl+K | Search |
| Shift+/ | All shortcuts |

## Build

Bleed is written in [Blood](https://blood-lang.org) 0.0.28. `env.sh` expects the Blood toolchain in `.toolchain/` and LLVM in `.toolchain/llvm/`. The DLLs belong in `vendor/bin/`. `licences/README.txt` says where each one comes from.

```sh
. ./env.sh
blood test
blood build bleed.main --dev -o build/bleed.exe   # copy vendor/bin/*.dll and assets/fonts next to it
bash tools/release.sh                             # makes the zip in dist/
```

`tools/mock.py` is a pretend provider for testing. `tools/quality.py` compares player settings on a video file. Set `BLEED_HOME` to keep a test run's files in their own folder, and `BLEED_SILENT=1` to send no sound to the speakers.

## Licence

Bleed is free under the [MIT licence](LICENSE).

Video is played by mpv and FFmpeg under the LGPL. The licences of everything bundled with Bleed are in `licences/`.

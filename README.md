# Right-Click Tools for Linux

![Right-Click Tools](docs/screenshots/banner.png)

**Useful right-click menu actions for your Linux file manager.** Send files anywhere, open them in any app, convert videos, audio and images, turn SVGs into icons, make PDFs from images, and hide files. Everything happens in the right-click menu, so you never need a terminal.

Works with **GNOME Files (Nautilus)**, **Nemo (Cinnamon)**, **Dolphin (KDE)** and **Thunar (Xfce)**.


## Features

| Menu | What it does |
|---|---|
| **Send to ▸** | Copy to Desktop, Documents, Home or any folder · Compress to zip · Email as attachment · Send by Bluetooth |
| **Send to app ▸** | Open files in an app you choose (GIMP, VLC, HandBrake…). Use **＋ Add or remove apps…** to pick from every installed app, including Windows programs installed with Wine or Bottles |
| **Convert to ▸** | **Video:** MP4 · Smaller MP4 · WebM · Animated GIF · MP3 · WAV<br>**Audio:** MP3 · WAV<br>**Images and SVG:** JPG · PNG · WebP · **ICO** |
| **Create PDF from images** | Combines the selected images into one PDF, in natural order (1, 2, 10) |
| **Hide / Unhide** | Hides a file or folder without renaming it |

**Details:**
- **SVG → ICO** makes one icon file with 16, 24, 32, 48, 64, 128 and 256 px sizes. Each size is drawn from the vector, so small icons stay sharp.
- **Long conversions** show a progress bar with a Cancel button.
- **Nothing is overwritten.** New files are saved next to the original, e.g. `video.mp4` → `video (small).mp4`.
- **Only matching options show.** The menu lists the formats that fit your selection, so you won't see "MP3" on a picture.

## Screenshots

| Convert videos | SVG → ICO |
|---|---|
| ![Convert to menu on a video](docs/screenshots/convert-video.png) | ![Convert an SVG to a multi-size ICO icon](docs/screenshots/svg-to-ico.png) |
| **Send to** | **Send to app** |
| ![Send to menu](docs/screenshots/send-to.png) | ![Send to app menu](docs/screenshots/send-to-app.png) |
| **Images → one PDF** | |
| ![Create PDF from 6 images](docs/screenshots/images-to-pdf.png) | |

<sub>Screens show GNOME Files with the dark theme.</sub>

## Install

### Option 1: Installer (any distro, any supported file manager)

```bash
wget https://github.com/AbubkerDawood/rightclick-tools/releases/latest/download/rightclick-tools.tar.gz
tar -xzf rightclick-tools.tar.gz && cd rightclick-tools
./install.sh
nautilus -q   # restart Files (Nemo: nemo -q · Thunar: thunar -q · Dolphin: reopen it)
```

It installs for your user only, so no `sudo` is needed. It also tells you which optional helpers are missing.

### Option 2: `.deb` package (Ubuntu, Debian, Linux Mint, Pop!_OS, Zorin…)

Download `rightclick-tools_*.deb` from the [latest release](https://github.com/AbubkerDawood/rightclick-tools/releases/latest), then:

```bash
sudo apt install ./rightclick-tools_*.deb
nautilus -q
```

`apt` also installs the helpers (ffmpeg, librsvg, python3-nautilus…). The `.deb` covers GNOME Files, Nemo and Dolphin. For **Thunar**, use the installer instead.

> Use one method, not both, or the menu items will show up twice.

### Helpers

Install the helpers yourself if you used the installer:

```bash
# Ubuntu / Debian / Mint
sudo apt install python3-nautilus ffmpeg librsvg2-bin img2pdf python3-pil zenity libnotify-bin
# Fedora
sudo dnf install nautilus-python ffmpeg librsvg2-tools python3-pillow zenity libnotify
# Arch
sudo pacman -S python-nautilus ffmpeg librsvg python-pillow zenity libnotify
```

| Helper | Needed for |
|---|---|
| `python3-nautilus` | Showing the options directly in GNOME Files' menu. Without it, they appear under **Scripts ▸** |
| `ffmpeg` | Video and audio conversion |
| `librsvg2-bin` | SVG → ICO / PNG / JPG / WebP |
| `img2pdf` or `python3-pil` | Create PDF and image conversion |
| `zenity` (KDE: `kdialog`) | Folder picker, app picker, progress bar |
| `libnotify-bin` | "Done" notifications |

## Uninstall

```bash
./install.sh --uninstall        # if you used the installer
sudo apt remove rightclick-tools  # if you used the .deb
```

## How it works

- **Hide** adds the item's name to a `.hidden` file in its folder. All supported file managers respect this, and the real name stays the same. Press **Ctrl+H** to show hidden items, then right-click one and choose **Unhide**. Unhide also works on classic dot-files (`.name`) by removing the dot. Terminal `ls` doesn't read `.hidden`.
- **Send to app** keeps its list in `~/.config/rightclick-tools/apps.list`.
- The actions are plain scripts in `bin/`, so you can run them from a terminal too:
  ```bash
  rcm-convert ico logo.svg
  rcm-convert small "holiday video.mov"
  rcm-images-to-pdf *.jpg
  ```

## Troubleshooting

- **The menu doesn't show up.** Fully restart the file manager with `nautilus -q` (or `killall nautilus`) and open it again.
- **The options are under "Scripts" in GNOME Files.** Install `python3-nautilus`, run `./install.sh` again and restart Files.
- **"Convert to" is missing.** It only appears for video, audio, image and SVG files, and not for folders or mixed selections.

## License

[MIT](LICENSE) © 2026 Theraw3D

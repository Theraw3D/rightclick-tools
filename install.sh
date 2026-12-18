#!/usr/bin/env bash
# Right-Click Tools installer (per-user, no sudo needed).
#   ./install.sh            install for every detected file manager
#   ./install.sh --uninstall
set -e
SRC="$(cd "$(dirname "$(readlink -f "$0")")" && pwd)"
DATA="${XDG_DATA_HOME:-$HOME/.local/share}"
CONF="${XDG_CONFIG_HOME:-$HOME/.config}"
PREFIX="$DATA/rightclick-tools"
BIN="$PREFIX/bin"

NAUTILUS_EXT="$DATA/nautilus-python/extensions/rightclick_tools.py"
NEMO_DIR="$DATA/nemo/actions"
DOLPHIN_DIRS=("$DATA/kio/servicemenus" "$DATA/kservices5/ServiceMenus")
THUNAR_UCA="$CONF/Thunar/uca.xml"

NAUTILUS_SCRIPTS="$DATA/nautilus/scripts"

have() { command -v "$1" >/dev/null 2>&1; }

mkscript() {  # "menu/path" command args...
    local path="$NAUTILUS_SCRIPTS/$1"; shift
    mkdir -p "$(dirname "$path")"
    printf '#!/bin/sh\nexec %s "$@"\n' "$*" > "$path"
    chmod +x "$path"
}

install_nautilus_scripts() {
    mkscript "Send to/Desktop"               "\"$BIN/rcm-send-to\" desktop"
    mkscript "Send to/Documents"             "\"$BIN/rcm-send-to\" documents"
    mkscript "Send to/Home folder"           "\"$BIN/rcm-send-to\" home"
    mkscript "Send to/Choose folder…"        "\"$BIN/rcm-send-to\" folder"
    mkscript "Send to/Compressed (zip)"      "\"$BIN/rcm-send-to\" zip"
    mkscript "Send to/Email"                 "\"$BIN/rcm-send-to\" email"
    mkscript "Send to/Bluetooth"             "\"$BIN/rcm-send-to\" bluetooth"
    mkscript "Create PDF from images"        "\"$BIN/rcm-images-to-pdf\""
    mkscript "Hide or Unhide"                "\"$BIN/rcm-toggle-hidden\" --toggle"
    mkscript "Convert to/MP4 video"              "\"$BIN/rcm-convert\" mp4"
    mkscript "Convert to/Smaller MP4 (compress)" "\"$BIN/rcm-convert\" small"
    mkscript "Convert to/WebM video"             "\"$BIN/rcm-convert\" webm"
    mkscript "Convert to/Animated GIF"           "\"$BIN/rcm-convert\" gif"
    mkscript "Convert to/MP3 audio"              "\"$BIN/rcm-convert\" mp3"
    mkscript "Convert to/WAV audio"              "\"$BIN/rcm-convert\" wav"
    mkscript "Convert to/JPG image"              "\"$BIN/rcm-convert\" jpg"
    mkscript "Convert to/PNG image"              "\"$BIN/rcm-convert\" png"
    mkscript "Convert to/WebP image"             "\"$BIN/rcm-convert\" webp"
    mkscript "Convert to/ICO icon"               "\"$BIN/rcm-convert\" ico"
}

if [ "${1:-}" = "--uninstall" ]; then
    rm -rf "$NAUTILUS_SCRIPTS/Send to" "$NAUTILUS_SCRIPTS/Send to app" "$NAUTILUS_SCRIPTS/Convert to" "$NAUTILUS_SCRIPTS/Create PDF from images" "$NAUTILUS_SCRIPTS/Hide or Unhide"
    rm -rf "$CONF/rightclick-tools"
    rm -f "$NAUTILUS_EXT" "$NEMO_DIR"/rcm-*.nemo_action
    for d in "${DOLPHIN_DIRS[@]}"; do rm -f "$d"/rcm-*.desktop; done
    [ -f "$THUNAR_UCA" ] && python3 "$PREFIX/integrations/generate.py" thunar-remove "$THUNAR_UCA" 2>/dev/null || true
    rm -rf "$PREFIX"
    echo "Right-Click Tools removed. Restart your file manager (e.g. 'nautilus -q')."
    exit 0
fi

echo "Installing Right-Click Tools to $PREFIX"
mkdir -p "$BIN" "$PREFIX/integrations"
cp "$SRC"/bin/* "$BIN/"
chmod +x "$BIN"/rcm-send-to "$BIN"/rcm-images-to-pdf "$BIN"/rcm-toggle-hidden "$BIN"/rcm-apps "$BIN"/rcm-convert
cp "$SRC/integrations/generate.py" "$PREFIX/integrations/"

found=0
if have nautilus; then
    found=1
    mkdir -p "$(dirname "$NAUTILUS_EXT")"
    sed "s|@BIN@|$BIN|g" "$SRC/integrations/nautilus/rightclick_tools.py" > "$NAUTILUS_EXT"
    rm -rf "$NAUTILUS_SCRIPTS/Send to" "$NAUTILUS_SCRIPTS/Send to app" "$NAUTILUS_SCRIPTS/Convert to" "$NAUTILUS_SCRIPTS/Create PDF from images" "$NAUTILUS_SCRIPTS/Hide or Unhide"
    if [ -n "$(find /usr/lib /usr/lib64 -name 'libnautilus-python.so' 2>/dev/null | head -n1)" ] && [ "${1:-}" != "--scripts" ]; then
        echo "  ✓ GNOME Files (Nautilus) — options appear directly in the right-click menu"
    else
        install_nautilus_scripts
        echo "  ✓ GNOME Files (Nautilus) — options are under right-click ▸ Scripts"
        echo "    Tip: for options directly in the menu: sudo apt install python3-nautilus && ./install.sh"
    fi
fi
if have nemo; then
    found=1; python3 "$SRC/integrations/generate.py" nemo "$BIN" "$NEMO_DIR"; echo "  ✓ Nemo (Cinnamon)"
fi
if have dolphin; then
    found=1
    for d in "${DOLPHIN_DIRS[@]}"; do python3 "$SRC/integrations/generate.py" dolphin "$BIN" "$d"; done
    echo "  ✓ Dolphin (KDE)"
fi
if have thunar; then
    found=1; python3 "$SRC/integrations/generate.py" thunar "$BIN" "$THUNAR_UCA"; echo "  ✓ Thunar (Xfce)"
fi
"$BIN/rcm-apps" seed && "$BIN/rcm-apps" sync
apps_found="$("$BIN/rcm-apps" list | cut -f1 | paste -sd, - | sed 's/,/, /g')"
[ -n "$apps_found" ] && echo "  ✓ Send to app: $apps_found" || echo "  ✓ Send to app: pick apps with right-click ▸ Send to app ▸ ＋ Add or remove apps…"
[ $found -eq 1 ] || echo "  ! No supported file manager found (Nautilus, Nemo, Dolphin, Thunar)."

echo
echo "Checking helpers:"
if have img2pdf || have magick || have convert || python3 -c "import PIL" 2>/dev/null; then
    echo "  ✓ PDF maker found"
else
    echo "  ! For 'Create PDF': sudo apt install img2pdf   (or python3-pil)"
fi
if have zenity || have kdialog; then echo "  ✓ Dialogs (zenity/kdialog)"
else echo "  ! For 'Choose folder…': sudo apt install zenity   (KDE: kdialog)"; fi
have ffmpeg && echo "  ✓ ffmpeg (video/audio conversion)" || echo "  ! For video/audio conversion: sudo apt install ffmpeg"
have rsvg-convert && echo "  ✓ librsvg (SVG conversion)" || echo "  ! For SVG → ICO/PNG: sudo apt install librsvg2-bin"
have notify-send && echo "  ✓ Notifications" || echo "  ! For notifications: sudo apt install libnotify-bin"

echo
echo "Done. Restart your file manager to see the menu:"
have nautilus && echo "  nautilus -q"
have nemo && echo "  nemo -q"
have thunar && echo "  thunar -q"
have dolphin && echo "  (Dolphin: just close and reopen it)"

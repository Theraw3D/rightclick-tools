#!/usr/bin/env bash
# Builds the release files into dist/:
#   rightclick-tools.tar.gz        (installer package)
#   rightclick-tools_VERSION_all.deb
# Usage: packaging/build-release.sh [VERSION]
set -euo pipefail
ROOT="$(cd "$(dirname "$(readlink -f "$0")")/.." && pwd)"
VERSION="${1:-$(sed -n 's/^## \([0-9][0-9.]*\).*/\1/p' "$ROOT/CHANGELOG.md" | head -n1)}"
DIST="$ROOT/dist"
rm -rf "$DIST" && mkdir -p "$DIST"

# ---------- installer tarball ----------
STAGE="$(mktemp -d)"
mkdir "$STAGE/rightclick-tools"
cp -r "$ROOT/bin" "$ROOT/integrations" "$ROOT/install.sh" "$ROOT/README.md" "$ROOT/LICENSE" "$ROOT/CHANGELOG.md" "$STAGE/rightclick-tools/"
find "$STAGE" -name __pycache__ -prune -exec rm -rf {} +
chmod +x "$STAGE"/rightclick-tools/install.sh "$STAGE"/rightclick-tools/bin/rcm-*
tar -C "$STAGE" --owner=0 --group=0 -czf "$DIST/rightclick-tools.tar.gz" rightclick-tools

# ---------- .deb ----------
PKG="$STAGE/deb"
SHARE="$PKG/usr/share/rightclick-tools"
BIN="/usr/share/rightclick-tools/bin"
mkdir -p "$SHARE/bin" "$SHARE/integrations" "$PKG/usr/bin" "$PKG/DEBIAN" \
         "$PKG/usr/share/nautilus-python/extensions" "$PKG/usr/share/doc/rightclick-tools"
cp "$ROOT"/bin/* "$SHARE/bin/"
chmod 755 "$SHARE"/bin/rcm-*; chmod 644 "$SHARE/bin/rcm-common.sh"
cp "$ROOT/integrations/generate.py" "$SHARE/integrations/"
for s in rcm-send-to rcm-apps rcm-convert rcm-images-to-pdf rcm-toggle-hidden; do
    ln -s "$BIN/$s" "$PKG/usr/bin/$s"
done
sed "s|@BIN@|$BIN|g" "$ROOT/integrations/nautilus/rightclick_tools.py" \
    > "$PKG/usr/share/nautilus-python/extensions/rightclick_tools.py"
python3 "$ROOT/integrations/generate.py" nemo "$BIN" "$PKG/usr/share/nemo/actions"
python3 "$ROOT/integrations/generate.py" dolphin "$BIN" "$PKG/usr/share/kio/servicemenus"
python3 "$ROOT/integrations/generate.py" dolphin "$BIN" "$PKG/usr/share/kservices5/ServiceMenus"
cp "$ROOT/README.md" "$ROOT/CHANGELOG.md" "$PKG/usr/share/doc/rightclick-tools/"
cat > "$PKG/usr/share/doc/rightclick-tools/copyright" <<EOF
Format: https://www.debian.org/doc/packaging-manuals/copyright-format/1.0/
Upstream-Name: rightclick-tools
Source: https://github.com/AbubkerDawood/rightclick-tools

Files: *
Copyright: 2026 Theraw3D
License: MIT
$(sed 's/^$/./; s/^/ /' "$ROOT/LICENSE" | tail -n +4)
EOF
find "$PKG/usr/share" -type d -exec chmod 755 {} +

SIZE="$(du -sk "$PKG/usr" | cut -f1)"
cat > "$PKG/DEBIAN/control" <<EOF
Package: rightclick-tools
Version: $VERSION
Section: utils
Priority: optional
Architecture: all
Maintainer: Theraw3D <https://github.com/AbubkerDawood>
Installed-Size: $SIZE
Depends: python3
Recommends: python3-nautilus, ffmpeg, librsvg2-bin, img2pdf, python3-pil, zenity | kdialog, libnotify-bin
Homepage: https://github.com/AbubkerDawood/rightclick-tools
Description: Useful right-click menu actions for Linux file managers
 Adds Send to, Send to app, Convert to (video, audio, images, SVG to ICO),
 Create PDF from images, and Hide/Unhide to the right-click menu of
 GNOME Files (Nautilus), Nemo and Dolphin.
EOF
cat > "$PKG/DEBIAN/postinst" <<'EOF'
#!/bin/sh
set -e
if [ "$1" = "configure" ]; then
    echo "Right-Click Tools installed. Restart your file manager to see the menu (e.g. 'nautilus -q')."
fi
exit 0
EOF
chmod 755 "$PKG/DEBIAN/postinst"
dpkg-deb --root-owner-group --build "$PKG" "$DIST/rightclick-tools_${VERSION}_all.deb" >/dev/null
rm -rf "$STAGE"
echo "Built in $DIST:"; ls -1 "$DIST"

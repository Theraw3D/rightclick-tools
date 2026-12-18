# Right-Click Tools — GNOME Files (Nautilus) extension. Needs python3-nautilus.
import os
import shutil
import subprocess

import gi

try:
    gi.require_version("Nautilus", "4.0")
except ValueError:
    gi.require_version("Nautilus", "3.0")
from gi.repository import GObject, Nautilus  # noqa: E402

BIN = "@BIN@"

_VIDEO = {"mp4", "mkv", "webm", "avi", "mov", "wmv", "flv", "m4v", "mpg", "mpeg", "3gp", "ts", "mts", "m2ts", "ogv"}
_AUDIO = {"mp3", "wav", "flac", "ogg", "oga", "opus", "m4a", "aac", "wma", "aiff", "aif", "amr"}
_IMAGE = {"jpg", "jpeg", "png", "webp", "bmp", "tif", "tiff", "heic", "heif", "avif", "ico"}
CONVERT = [  # (format, label, accepted kinds)
    ("mp4", "MP4 video", {"video", "gif"}),
    ("small", "Smaller MP4 (compress)", {"video"}),
    ("webm", "WebM video", {"video", "gif"}),
    ("gif", "Animated GIF", {"video"}),
    ("mp3", "MP3 audio", {"video", "audio"}),
    ("wav", "WAV audio", {"video", "audio"}),
    ("jpg", "JPG image", {"image", "gif", "svg"}),
    ("png", "PNG image", {"image", "gif", "svg"}),
    ("webp", "WebP image", {"image", "gif", "svg"}),
    ("ico", "ICO icon", {"image", "gif", "svg"}),
]


def _kind(path):
    ext = os.path.splitext(path)[1][1:].lower()
    if ext == "gif":
        return "gif"
    if ext in ("svg", "svgz"):
        return "svg"
    for k, s in (("video", _VIDEO), ("audio", _AUDIO), ("image", _IMAGE)):
        if ext in s:
            return k
    return None


def _run(script, args, paths):
    subprocess.Popen([os.path.join(BIN, script), *args, *paths], start_new_session=True)


def _is_hidden(path):
    folder, name = os.path.split(path.rstrip("/"))
    if name.startswith("."):
        return True
    try:
        with open(os.path.join(folder, ".hidden"), encoding="utf-8") as fh:
            return name in (line.strip() for line in fh)
    except OSError:
        return False


class RightClickTools(GObject.GObject, Nautilus.MenuProvider):
    def _item(self, name, label, icon, script, args, paths):
        item = Nautilus.MenuItem(name=f"RCM::{name}", label=label, icon=icon)
        item.connect("activate", lambda *_: _run(script, args, paths))
        return item

    def get_file_items(self, *args):  # Nautilus 4: (files); Nautilus 3: (window, files)
        files = args[-1]
        if not files or any(f.get_uri_scheme() != "file" for f in files):
            return []
        paths = [f.get_location().get_path() for f in files]
        items = []

        # Send to ▸
        send = Nautilus.MenuItem(name="RCM::SendTo", label="Send to", icon="document-send")
        sub = Nautilus.Menu()
        send.set_submenu(sub)
        targets = [
            ("desktop", "Desktop", "user-desktop"),
            ("documents", "Documents", "folder-documents"),
            ("home", "Home folder", "user-home"),
            ("folder", "Choose folder…", "folder"),
            ("zip", "Compressed (zip)", "package-x-generic"),
        ]
        if shutil.which("xdg-email"):
            targets.append(("email", "Email (as attachment)", "mail-send"))
        if any(shutil.which(b) for b in ("bluetooth-sendto", "bluedevil-sendfile", "blueman-sendto")):
            targets.append(("bluetooth", "Bluetooth device", "bluetooth"))
        for key, label, icon in targets:
            sub.append_item(self._item(f"SendTo::{key}", label, icon, "rcm-send-to", [key], paths))
        items.append(send)

        # Send to app ▸ (read fresh each time, so changes show immediately)
        app_menu = Nautilus.MenuItem(name="RCM::SendToApp", label="Send to app", icon="document-open")
        app_sub = Nautilus.Menu()
        app_menu.set_submenu(app_sub)
        conf = os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config")
        list_path = os.path.join(conf, "rightclick-tools", "apps.list")
        if not os.path.exists(list_path):  # first use (e.g. installed from the .deb): add common apps
            try:
                subprocess.run([os.path.join(BIN, "rcm-apps"), "seed"], timeout=5)
            except Exception:
                pass
        try:
            with open(list_path, encoding="utf-8") as fh:
                rows = [l.rstrip("\n").split("\t") for l in fh if "\t" in l]
        except OSError:
            rows = []
        for i, (name, path) in enumerate(rows):
            if os.path.exists(path):
                app_sub.append_item(self._item(f"SendToApp::{i}", name, "application-x-executable",
                                               "rcm-apps", ["open", path], paths))
        manage = Nautilus.MenuItem(name="RCM::SendToApp::manage", label="＋ Add or remove apps…")
        manage.connect("activate", lambda *_: _run("rcm-apps", ["manage"], []))
        app_sub.append_item(manage)
        items.append(app_menu)

        # Convert to ▸ (only formats that fit every selected file)
        kinds = {_kind(p) for p in paths}
        if None not in kinds:
            options = [(f, l) for f, l, ok in CONVERT if kinds <= ok]
            if options:
                conv = Nautilus.MenuItem(name="RCM::Convert", label="Convert to", icon="view-refresh")
                csub = Nautilus.Menu()
                conv.set_submenu(csub)
                for fmt, label in options:
                    csub.append_item(self._item(f"Convert::{fmt}", label, "view-refresh",
                                                "rcm-convert", [fmt], paths))
                items.append(conv)

        # Create PDF from images
        if all((f.get_mime_type() or "").startswith("image/") and "svg" not in (f.get_mime_type() or "") for f in files):
            n = len(files)
            label = "Create PDF from image" if n == 1 else f"Create PDF from {n} images"
            items.append(self._item("ImagesToPdf", label, "application-pdf", "rcm-images-to-pdf", [], paths))

        # Hide / Unhide
        hidden = all(_is_hidden(p) for p in paths)
        items.append(self._item("ToggleHidden", "Unhide" if hidden else "Hide",
                                "view-visible" if hidden else "view-hidden",
                                "rcm-toggle-hidden", ["--unhide" if hidden else "--hide"], paths))
        return items

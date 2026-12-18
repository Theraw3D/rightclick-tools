#!/usr/bin/env python3
"""Writes Dolphin, Nemo and Thunar menu entries.
Usage: generate.py {dolphin|nemo|thunar} BIN_DIR OUT
"""
import os
import sys
import xml.etree.ElementTree as ET

SEND = [
    ("desktop", "Desktop", "user-desktop"),
    ("documents", "Documents", "folder-documents"),
    ("home", "Home folder", "user-home"),
    ("folder", "Choose folder…", "folder"),
    ("zip", "Compressed (zip)", "package-x-generic"),
    ("email", "Email (as attachment)", "mail-send"),
    ("bluetooth", "Bluetooth device", "bluetooth"),
]


VIDEO_MIME = "video/*;"
CONVERT = [  # (format, label, kde/nemo mimetypes, thunar patterns, thunar types)
    ("mp4", "MP4 video", "video/*;image/gif;", "VIDEO;*.gif", ["video-files", "image-files"]),
    ("small", "Smaller MP4 (compress)", "video/*;", "VIDEO", ["video-files"]),
    ("webm", "WebM video", "video/*;image/gif;", "VIDEO;*.gif", ["video-files", "image-files"]),
    ("gif", "Animated GIF", "video/*;", "VIDEO", ["video-files"]),
    ("mp3", "MP3 audio", "video/*;audio/*;", "VIDEO;AUDIO", ["video-files", "audio-files"]),
    ("wav", "WAV audio", "video/*;audio/*;", "VIDEO;AUDIO", ["video-files", "audio-files"]),
    ("jpg", "JPG image", "image/*;", "IMAGE", ["image-files", "other-files", "text-files"]),
    ("png", "PNG image", "image/*;", "IMAGE", ["image-files", "other-files", "text-files"]),
    ("webp", "WebP image", "image/*;", "IMAGE", ["image-files", "other-files", "text-files"]),
    ("ico", "ICO icon", "image/*;", "IMAGE", ["image-files", "other-files", "text-files"]),
]
_PAT = {
    "VIDEO": "*.mp4;*.mkv;*.webm;*.avi;*.mov;*.wmv;*.flv;*.m4v;*.mpg;*.mpeg;*.3gp;*.ts;*.mts;*.ogv;*.MP4;*.MOV;*.MKV",
    "AUDIO": "*.mp3;*.wav;*.flac;*.ogg;*.oga;*.opus;*.m4a;*.aac;*.wma;*.aiff;*.amr;*.MP3;*.WAV",
    "IMAGE": "*.jpg;*.jpeg;*.png;*.webp;*.bmp;*.gif;*.tif;*.tiff;*.heic;*.avif;*.ico;*.svg;*.svgz;*.JPG;*.JPEG;*.PNG;*.SVG",
}


def thunar_patterns(spec):
    return ";".join(_PAT.get(part, part) for part in spec.split(";"))


def dolphin(bin_dir, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    files = {
        "rcm-sendto.desktop": ("all/all;", "Send to", "document-send",
                               [(k, n, i, f"{bin_dir}/rcm-send-to {k} %F") for k, n, i in SEND]),
        "rcm-images-to-pdf.desktop": ("image/*;", None, None,
                                      [("topdf", "Create PDF from images", "application-pdf",
                                        f"{bin_dir}/rcm-images-to-pdf %F")]),
        "rcm-hide.desktop": ("all/all;", None, None,
                             [("hide", "Hide", "view-hidden", f"{bin_dir}/rcm-toggle-hidden --hide %F"),
                              ("unhide", "Unhide", "view-visible", f"{bin_dir}/rcm-toggle-hidden --unhide %F")]),
    }
    files["rcm-sendto-apps-manage.desktop"] = ("all/all;", "Send to app", "document-open",
        [("manage", "＋ Add or remove apps…", "preferences-desktop", f"{bin_dir}/rcm-apps manage")])
    for fmt, label, mime, _, _ in CONVERT:
        files[f"rcm-convert-{fmt}.desktop"] = (mime, "Convert to", "view-refresh",
                                               [(fmt, label, "view-refresh", f"{bin_dir}/rcm-convert {fmt} %F")])
    for fname, (mime, submenu, icon, actions) in files.items():
        lines = ["[Desktop Entry]", "Type=Service", f"MimeType={mime}",
                 "X-KDE-ServiceTypes=KonqPopupMenu/Plugin",
                 "Actions=" + ";".join(a[0] for a in actions) + ";"]
        if submenu:
            lines += [f"X-KDE-Submenu={submenu}", f"Icon={icon}"]
        for key, name, ic, cmd in actions:
            lines += ["", f"[Desktop Action {key}]", f"Name={name}", f"Icon={ic}", f"Exec={cmd}"]
        path = os.path.join(out_dir, fname)
        with open(path, "w") as fh:
            fh.write("\n".join(lines) + "\n")
        os.chmod(path, 0o755)  # Plasma 6 requires service menus to be executable


def nemo(bin_dir, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    acts = [(f"rcm-sendto-{k}", f"Send to {n}", i, f"{bin_dir}/rcm-send-to {k} %F", "Extensions=any;")
            for k, n, i in SEND]
    acts += [
        ("rcm-images-to-pdf", "Create PDF from images", "application-pdf",
         f"{bin_dir}/rcm-images-to-pdf %F", "Mimetypes=image/*;"),
        ("rcm-hide", "Hide", "view-hidden", f"{bin_dir}/rcm-toggle-hidden --hide %F", "Extensions=any;"),
        ("rcm-unhide", "Unhide", "view-visible", f"{bin_dir}/rcm-toggle-hidden --unhide %F", "Extensions=any;"),
    ]
    acts.append(("rcm-appmanage", "Send to app: Add or remove apps…", "preferences-desktop",
                 f"{bin_dir}/rcm-apps manage", "Extensions=any;"))
    acts += [(f"rcm-convert-{fmt}", f"Convert to {label}", "view-refresh",
              f"{bin_dir}/rcm-convert {fmt} %F", f"Mimetypes={mime}") for fmt, label, mime, _, _ in CONVERT]
    for fid, name, icon, cmd, match in acts:
        with open(os.path.join(out_dir, fid + ".nemo_action"), "w") as fh:
            fh.write("\n".join(["[Nemo Action]", f"Name={name}", f"Comment={name}",
                                f"Exec={cmd}", f"Icon-Name={icon}", "Selection=notnone",
                                match, ""]))


def thunar(bin_dir, uca_path):
    os.makedirs(os.path.dirname(uca_path), exist_ok=True)
    if os.path.exists(uca_path):
        tree = ET.parse(uca_path); root = tree.getroot()
    else:
        root = ET.Element("actions"); tree = ET.ElementTree(root)
    for a in list(root.findall("action")):
        uid = a.findtext("unique-id") or ""
        if uid.startswith("rcm-"):
            root.remove(a)
    all_types = ["directories", "audio-files", "image-files", "other-files", "text-files", "video-files"]
    acts = [(f"rcm-sendto-{k}", n, i, f"{bin_dir}/rcm-send-to {k} %F", "Send to", "*", all_types)
            for k, n, i in SEND]
    img = "*.jpg;*.jpeg;*.png;*.webp;*.bmp;*.gif;*.tif;*.tiff;*.heic;*.avif;*.JPG;*.JPEG;*.PNG"
    acts += [
        ("rcm-images-to-pdf", "Create PDF from images", "application-pdf",
         f"{bin_dir}/rcm-images-to-pdf %F", None, img, ["image-files"]),
        ("rcm-hide", "Hide", "view-hidden", f"{bin_dir}/rcm-toggle-hidden --hide %F", None, "*", all_types),
        ("rcm-unhide", "Unhide", "view-visible", f"{bin_dir}/rcm-toggle-hidden --unhide %F", None, "*", all_types),
    ]
    acts.append(("rcm-appmanage", "＋ Add or remove apps…", "preferences-desktop", f"{bin_dir}/rcm-apps manage",
                 "Send to app", "*", all_types))
    acts += [(f"rcm-convert-{fmt}", label, "view-refresh", f"{bin_dir}/rcm-convert {fmt} %F",
              "Convert to", thunar_patterns(pat), types) for fmt, label, _, pat, types in CONVERT]
    for uid, name, icon, cmd, submenu, patterns, types in acts:
        a = ET.SubElement(root, "action")
        for tag, val in (("icon", icon), ("name", name), ("submenu", submenu or ""),
                         ("unique-id", uid), ("command", cmd), ("description", name),
                         ("range", "*"), ("patterns", patterns)):
            ET.SubElement(a, tag).text = val
        for t in types:
            ET.SubElement(a, t)
    ET.indent(tree) if hasattr(ET, "indent") else None
    tree.write(uca_path, encoding="UTF-8", xml_declaration=True)


def thunar_remove(uca_path):
    if not os.path.exists(uca_path):
        return
    tree = ET.parse(uca_path); root = tree.getroot()
    for a in list(root.findall("action")):
        if (a.findtext("unique-id") or "").startswith("rcm-"):
            root.remove(a)
    tree.write(uca_path, encoding="UTF-8", xml_declaration=True)


def apps(bin_dir, list_path):
    """Rebuild 'Send to app' entries for Nemo, Dolphin and Thunar (where installed)."""
    rows = []
    if os.path.exists(list_path):
        with open(list_path, encoding="utf-8") as fh:
            rows = [l.rstrip("\n").split("\t") for l in fh if "\t" in l]
    home = os.path.expanduser("~")
    data = os.environ.get("XDG_DATA_HOME") or os.path.join(home, ".local/share")
    conf = os.environ.get("XDG_CONFIG_HOME") or os.path.join(home, ".config")
    q = lambda s: '"' + s.replace('"', '\\"') + '"'
    manage = f"{bin_dir}/rcm-apps manage"
    opener = lambda p: f"{bin_dir}/rcm-apps open {q(p)} %F"

    nemo_dir = os.path.join(data, "nemo/actions")
    if any(os.path.exists(os.path.join(d, "rcm-hide.nemo_action")) for d in (nemo_dir, "/usr/share/nemo/actions")):
        os.makedirs(nemo_dir, exist_ok=True)
        for f in os.listdir(nemo_dir):
            if f.startswith("rcm-app-"):
                os.remove(os.path.join(nemo_dir, f))
        items = [(f"rcm-app-{i:02d}", f"Send to {n}", opener(p), "Selection=notnone")
                  for i, (n, p) in enumerate(rows, 1)]
        for fid, name, cmd, sel in items:
            with open(os.path.join(nemo_dir, fid + ".nemo_action"), "w") as fh:
                fh.write(f"[Nemo Action]\nName={name}\nComment={name}\nExec={cmd}\n"
                         f"Icon-Name=application-x-executable\n{sel}\nExtensions=any;\n")

    for d, sysd in ((os.path.join(data, "kio/servicemenus"), "/usr/share/kio/servicemenus"),
                    (os.path.join(data, "kservices5/ServiceMenus"), "/usr/share/kservices5/ServiceMenus")):
        if os.path.exists(os.path.join(d, "rcm-hide.desktop")) or os.path.exists(os.path.join(sysd, "rcm-hide.desktop")):
            os.makedirs(d, exist_ok=True)
            path = os.path.join(d, "rcm-sendto-apps.desktop")
            acts = [(f"app{i}", n, opener(p)) for i, (n, p) in enumerate(rows, 1)]
            if not acts:
                if os.path.exists(path):
                    os.remove(path)
                continue
            lines = ["[Desktop Entry]", "Type=Service", "MimeType=all/all;",
                     "X-KDE-ServiceTypes=KonqPopupMenu/Plugin",
                     "Actions=" + ";".join(a[0] for a in acts) + ";",
                     "X-KDE-Submenu=Send to app", "Icon=document-open"]
            for k, n, c in acts:
                lines += ["", f"[Desktop Action {k}]", f"Name={n}", f"Exec={c}"]
            with open(path, "w") as fh:
                fh.write("\n".join(lines) + "\n")
            os.chmod(path, 0o755)

    uca = os.path.join(conf, "Thunar/uca.xml")
    if os.path.exists(uca):
        tree = ET.parse(uca); root = tree.getroot()
        if any((a.findtext("unique-id") or "") == "rcm-hide" for a in root.findall("action")):
            for a in list(root.findall("action")):
                if (a.findtext("unique-id") or "").startswith("rcm-app-"):
                    root.remove(a)
            items = [(f"rcm-app-{i:02d}", n, opener(p)) for i, (n, p) in enumerate(rows, 1)]
            for uid, name, cmd in items:
                a = ET.SubElement(root, "action")
                for tag, val in (("icon", "document-open"), ("name", name), ("submenu", "Send to app"),
                                 ("unique-id", uid), ("command", cmd), ("description", name),
                                 ("range", "*"), ("patterns", "*")):
                    ET.SubElement(a, tag).text = val
                for t in ("directories", "audio-files", "image-files", "other-files", "text-files", "video-files"):
                    ET.SubElement(a, t)
            ET.indent(tree) if hasattr(ET, "indent") else None
            tree.write(uca, encoding="UTF-8", xml_declaration=True)


if __name__ == "__main__":
    kind = sys.argv[1]
    if kind == "apps":
        apps(sys.argv[2], sys.argv[3])
    elif kind == "thunar-remove":
        thunar_remove(sys.argv[2])
    else:
        {"dolphin": dolphin, "nemo": nemo, "thunar": thunar}[kind](sys.argv[2], sys.argv[3])

# Shared helpers for Right-Click Tools (sourced, not executed)

rcm_notify() {  # title, message, [icon]
    local title="$1" msg="$2" icon="${3:-dialog-information}"
    if command -v notify-send >/dev/null 2>&1; then
        notify-send -a "Right-Click Tools" -i "$icon" "$title" "$msg"
    elif command -v kdialog >/dev/null 2>&1; then
        kdialog --title "$title" --passivepopup "$msg" 5
    elif command -v zenity >/dev/null 2>&1; then
        zenity --notification --text="$title: $msg"
    else
        echo "$title: $msg"
    fi
}

rcm_error() {
    local msg="$1"
    if command -v zenity >/dev/null 2>&1; then
        zenity --error --title="Right-Click Tools" --text="$msg" --width=380
    elif command -v kdialog >/dev/null 2>&1; then
        kdialog --title "Right-Click Tools" --error "$msg"
    else
        rcm_notify "Right-Click Tools" "$msg" dialog-error
    fi
    echo "Error: $msg" >&2
}

rcm_pick_folder() {  # prints chosen folder, empty on cancel
    if command -v zenity >/dev/null 2>&1; then
        zenity --file-selection --directory --title="Send to folder…" --filename="$HOME/" 2>/dev/null
    elif command -v kdialog >/dev/null 2>&1; then
        kdialog --title "Send to folder…" --getexistingdirectory "$HOME" 2>/dev/null
    elif command -v yad >/dev/null 2>&1; then
        yad --file --directory --title="Send to folder…" 2>/dev/null
    else
        rcm_error "Install 'zenity' (GNOME/Xfce/Cinnamon) or 'kdialog' (KDE) to pick a folder."
        return 1
    fi
}

rcm_xdg_dir() {  # NAME fallback
    local d=""
    command -v xdg-user-dir >/dev/null 2>&1 && d="$(xdg-user-dir "$1" 2>/dev/null)"
    if [ -z "$d" ] || [ "$d" = "$HOME" ]; then d="$2"; fi
    printf '%s\n' "$d"
}

rcm_unique() {  # path -> path that does not exist yet: "name (1).ext"
    local p="$1"
    [ -e "$p" ] || { printf '%s\n' "$p"; return; }
    local dir name base ext n=1
    dir="$(dirname -- "$p")"; name="$(basename -- "$p")"
    if [ -d "$p" ] || [[ "$name" != *.* ]] || [[ "$name" == .* && "${name#.}" != *.* ]]; then
        base="$name"; ext=""
    else
        base="${name%.*}"; ext=".${name##*.}"
    fi
    while [ -e "$dir/$base ($n)$ext" ]; do n=$((n + 1)); done
    printf '%s\n' "$dir/$base ($n)$ext"
}

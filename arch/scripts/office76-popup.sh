#!/bin/bash
# office76 popup: a Chrome --app window living on special:office, near-fullscreen.
#   office76-popup.sh            toggle (Super+O); launches the window if it's gone
#   office76-popup.sh --preload  login: wait for the server, open the window hidden
# Window rule for class chrome-127.0.0.1__-Default is in hyprland.lua.
# 127.0.0.1, not localhost: Chrome's app class drops the port, and localhost is graph76's.
# Server is the systemd user unit office76 (~/code/office76/deploy/office76.service).

URL="http://127.0.0.1:7076"
CLASS="chrome-127.0.0.1__-Default"
PROFILE="$HOME/.local/share/office76-chrome"

running() {
    hyprctl clients -j | grep -q "\"class\": \"$CLASS\""
}

launch() {
    setsid google-chrome-stable --user-data-dir="$PROFILE" --no-first-run \
        --no-default-browser-check --app="$URL" >/dev/null 2>&1 < /dev/null &
}

if [ "$1" = "--preload" ]; then
    for _ in $(seq 60); do
        curl -fs -o /dev/null "$URL" && break
        sleep 0.5
    done
    running || launch
    exit 0
fi

running || launch
hyprctl dispatch 'hl.dsp.workspace.toggle_special("office")' >/dev/null

#!/bin/sh
set -eu

# One authenticated, local X server per app container.
display_dir=$(mktemp -d)
export DISPLAY=:97
export XAUTHORITY="$display_dir/Xauthority"
touch "$XAUTHORITY"
xauth add "$DISPLAY" MIT-MAGIC-COOKIE-1 "$(mcookie)"
# A restart reuses the container's /tmp, so the dead server's lock and socket
# survive and make Xvfb refuse the display. Only clear them when no server of
# this container is still alive.
if ! pgrep -x Xvfb >/dev/null 2>&1; then
    rm -f "/tmp/.X${DISPLAY#:}-lock" "/tmp/.X11-unix/X${DISPLAY#:}"
fi
Xvfb "$DISPLAY" -screen 0 1280x900x24 -nolisten tcp -auth "$XAUTHORITY" &
display_pid=$!
trap 'kill "$display_pid" 2>/dev/null || true; rm -rf "$display_dir"' EXIT

for attempt in $(seq 1 20); do
    if timeout 1s xdpyinfo >/dev/null 2>&1; then
        "$@" &
        app_pid=$!
        trap 'kill -TERM "$app_pid" 2>/dev/null || true; wait "$app_pid" || true; exit 143' TERM INT
        wait "$app_pid"
        exit $?
    fi
    if ! kill -0 "$display_pid" 2>/dev/null; then
        break
    fi
    sleep 0.1
done
echo "DRA X display failed to start" >&2
exit 1

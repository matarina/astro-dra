"""Click a rendered human-verification checkbox from a real screenshot.

The widget lives in a cross-origin iframe and its accessibility exposure is not
dependable, so this works on pixels: reference patches of the checkbox at the
sizes it is rendered at are matched over the window, then a system-level click
is delivered at the match. It is only ever used on the headed DOI window that
already failed to yield a body, and only when explicitly switched on.
"""
import os
import shutil
import subprocess
from functools import lru_cache
from io import BytesIO
from pathlib import Path

import numpy as np
from PIL import Image

TEMPLATES = Path(__file__).with_name("templates")
SCALES = (0.9, 1.0, 1.15)
MAX_WIDTH = 700
SEARCH_TOOLS = ("import", "xwininfo", "xdotool")


def enabled():
    return os.environ.get("LDR_HEADED_CHALLENGE_CLICK") == "1"


def available():
    """The clicker needs an X display and the X tools; otherwise stay silent."""
    if not os.environ.get("DISPLAY"):
        return False
    return all(shutil.which(tool) for tool in SEARCH_TOOLS)


def threshold():
    try:
        return float(os.environ.get("LDR_HEADED_CHALLENGE_THRESHOLD", "0.88"))
    except ValueError:
        return 0.88


@lru_cache(maxsize=1)
def templates():
    directory = Path(os.environ.get("LDR_CHALLENGE_TEMPLATE_DIR") or TEMPLATES)
    patches = []
    for path in sorted(directory.glob("*.png")):
        with Image.open(path) as image:
            patches.append(np.asarray(image.convert("L"), dtype=np.float64))
    return tuple(patches)


def _normalised_correlation(image, patch):
    """Bounded NCC map: patch must be zero-mean and unit-norm."""
    height, width = image.shape
    patch_height, patch_width = patch.shape
    shape = (height + patch_height - 1, width + patch_width - 1)
    flipped = patch[::-1, ::-1]
    correlation = np.fft.irfft2(
        np.fft.rfft2(image, s=shape) * np.fft.rfft2(flipped, s=shape), s=shape
    )[patch_height - 1:height, patch_width - 1:width]
    ones = np.fft.rfft2(np.ones_like(patch)[::-1, ::-1], s=shape)
    total = np.fft.irfft2(np.fft.rfft2(image, s=shape) * ones, s=shape)
    total = total[patch_height - 1:height, patch_width - 1:width]
    squares = np.fft.irfft2(
        np.fft.rfft2(image * image, s=shape) * ones, s=shape
    )[patch_height - 1:height, patch_width - 1:width]
    variance = squares - total * total / patch.size
    return correlation / np.sqrt(np.maximum(variance, 1e-6))


def locate(png, *, minimum=None):
    """Return (x, y, width, height, score) of the best checkbox hit, or None.

    ``x``/``y`` are window pixels. ``minimum`` defaults to the configured
    threshold. Scores below it are treated as "not this widget".
    """
    with Image.open(BytesIO(png)) as opened:
        frame = opened.convert("L")
    patches = templates()
    if not patches:
        return None
    factor = min(1.0, MAX_WIDTH / frame.width)
    if factor < 1.0:
        frame = frame.resize((round(frame.width * factor), round(frame.height * factor)))
    grey = np.asarray(frame, dtype=np.float64)
    minimum = threshold() if minimum is None else minimum

    best = None
    for patch in patches:
        for scale in SCALES:
            width = max(8, round(patch.shape[1] * scale * factor))
            height = max(8, round(patch.shape[0] * scale * factor))
            resized = np.asarray(
                Image.fromarray(patch.astype(np.uint8)).resize((width, height)),
                dtype=np.float64,
            )
            resized -= resized.mean()
            norm = np.sqrt((resized ** 2).sum())
            if norm < 1e-6:
                continue
            scores = _normalised_correlation(grey, resized / norm)
            row, column = np.unravel_index(int(scores.argmax()), scores.shape)
            score = float(scores[row, column])
            if best is None or score > best[4]:
                best = (column, row, width, height, score)
    if best is None or best[4] < minimum:
        return None
    column, row, width, height, score = best
    return (
        round(column / factor), round(row / factor),
        round(width / factor), round(height / factor), score,
    )


def _descendants(pid):
    children = {}
    for entry in Path("/proc").iterdir():
        if not entry.name.isdigit():
            continue
        try:
            parent = int((entry / "stat").read_text().rsplit(")", 1)[1].split()[1])
        except (OSError, ValueError, IndexError):
            continue
        children.setdefault(parent, []).append(int(entry.name))
    seen, queue = {pid}, [pid]
    while queue:
        for child in children.get(queue.pop(), []):
            if child not in seen:
                seen.add(child)
                queue.append(child)
    return seen


def _window_pid(window_id):
    try:
        output = subprocess.check_output(
            ["xprop", "-id", window_id, "_NET_WM_PID"], text=True, timeout=10
        )
    except (OSError, subprocess.SubprocessError):
        return None
    return int(output.rsplit("=", 1)[1]) if "=" in output else None


def windows(pid):
    """Live windows owned by ``pid`` or by any of its browser children."""
    import re

    try:
        tree = subprocess.check_output(["xwininfo", "-root", "-tree"], text=True, timeout=15)
    except (OSError, subprocess.SubprocessError):
        return []
    candidates = []
    for window_id in re.findall(r"^\s*(0x[0-9a-f]+) ", tree, re.MULTILINE):
        owner = _window_pid(window_id)
        if owner is not None:
            candidates.append((window_id, owner))
    family = _descendants(pid)
    return [window_id for window_id, owner in candidates if owner in family]


def _origin(window_id):
    import re

    info = subprocess.check_output(["xwininfo", "-id", window_id], text=True, timeout=15)
    left = re.search(r"Absolute upper-left X:\s*(-?\d+)", info)
    top = re.search(r"Absolute upper-left Y:\s*(-?\d+)", info)
    return int(left.group(1)), int(top.group(1))


def screenshot(window_id):
    return subprocess.check_output(
        ["import", "-silent", "-window", window_id, "png:-"],
        timeout=25, stderr=subprocess.DEVNULL,
    )


def click(window_id, x, y):
    """Raise, focus, then deliver one left click at window pixel (x, y)."""
    left, top = _origin(window_id)
    subprocess.run(["xdotool", "windowraise", window_id], check=True, timeout=10)
    subprocess.run(["xdotool", "windowfocus", "--sync", window_id], check=True, timeout=10)
    try:
        from pynput.mouse import Button, Controller
    except ImportError:
        subprocess.run(
            ["xdotool", "mousemove", "--sync", str(left + x), str(top + y), "click", "1"],
            check=True, timeout=10,
        )
        return
    mouse = Controller()
    mouse.position = (left + x, top + y)
    mouse.click(Button.left)


def find(pid):
    """Best (window_id, hit) over the process's windows, or None."""
    best = None
    for window_id in windows(pid):
        try:
            hit = locate(screenshot(window_id))
        except (OSError, subprocess.SubprocessError, ValueError):
            continue
        if hit and (best is None or hit[4] > best[1][4]):
            best = (window_id, hit)
    return best

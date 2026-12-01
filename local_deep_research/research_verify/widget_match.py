"""Locate the verification widget in a rendered screenshot by template match.

The widget is a cross-origin frame in a closed shadow root, so its position is
not reliably readable from script and it moves between challenge variants. A
normalized cross-correlation over the rendered pixels finds it from the picture
alone; several scales cover window and font differences.
"""

import io
import os
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image

TEMPLATE_DIR = "/opt/dra/templates"
SCALES = (0.92, 1.0, 1.08)
THRESHOLD = 0.62
# The checkbox sits at the widget's left edge; the matched label is offset by it.
CHECKBOX_OFFSET = (14, 17)


def _gray(png):
    return np.asarray(Image.open(io.BytesIO(png)).convert("L"), dtype=np.float64)


def _window_sums(image, shape):
    """Summed-area table lookup for every window of `shape`."""
    integral = np.pad(image, ((1, 0), (1, 0))).cumsum(0).cumsum(1)
    height, width = shape
    return (
        integral[height:, width:]
        - integral[:-height, width:]
        - integral[height:, :-width]
        + integral[:-height, :-width]
    )


def _correlate(image, template):
    """Cross-correlation of every window with a zero-mean template."""
    height, width = image.shape
    th, tw = template.shape
    if th > height or tw > width:
        return None
    spectrum = np.fft.rfft2(image) * np.conj(np.fft.rfft2(template, s=image.shape))
    raw = np.fft.irfft2(spectrum, s=image.shape)[: height - th + 1, : width - tw + 1]
    count = float(th * tw)
    window = _window_sums(image, (th, tw))
    window_sq = _window_sums(image * image, (th, tw))
    mean = window / count
    variance = np.maximum(window_sq / count - mean * mean, 1e-9)
    return (raw - mean * template.sum()) / (np.sqrt(variance) * count * template.std())


@lru_cache(maxsize=1)
def _templates():
    templates = []
    # Read at call time so a test or deployment can point elsewhere.
    directory = Path(os.environ.get("DRA_WIDGET_TEMPLATES", TEMPLATE_DIR))
    for path in sorted(directory.glob("tpl_*.png")):
        base = np.asarray(Image.open(path).convert("L"), dtype=np.float64)
        for scale in SCALES:
            size = (max(8, round(base.shape[1] * scale)), max(8, round(base.shape[0] * scale)))
            templates.append(np.asarray(
                Image.fromarray(base.astype(np.uint8)).resize(size, Image.LANCZOS),
                dtype=np.float64,
            ))
    return templates


def locate(screenshot, threshold=None):
    """Best widget position in viewport pixels as ((x, y), score).

    The returned point is the checkbox centre. `((), score)` when nothing
    reaches the threshold, so the caller can fall back to a known position.
    A caller that already has an idea where the widget is can lower the
    threshold: the pointer resting on the widget and the checked/spinner
    state change enough pixels that the idle-state templates only score
    around 0.45 there.
    """
    try:
        image = _gray(screenshot)
    except (OSError, ValueError):
        return (), 0.0
    image -= image.mean()
    best, score_best = (), 0.0
    for template in _templates():
        if template.std() == 0:
            continue
        scores = _correlate(image, template - template.mean())
        if scores is None:
            continue
        row, column = np.unravel_index(int(np.argmax(scores)), scores.shape)
        score = float(scores[row, column])
        if score > score_best:
            score_best = score
            best = (int(column) + CHECKBOX_OFFSET[0], int(row) + CHECKBOX_OFFSET[1])
    if score_best < (THRESHOLD if threshold is None else threshold):
        return (), score_best
    return best, score_best

"""Unified storybook-cartoon finish built on the original paint engine.

This is a new visual direction, not an anime filter: rounded graphic shapes,
warm controlled palettes, visible gouache strokes and subtle cold-press paper.
Apply after scene compositing so characters, props and backgrounds share one
coherent painted surface.
"""
import numpy as np

from . import paint


def finish_frame(frame, style="storybook", seed=0, quality="medium"):
    """Return an RGB uint8 frame with a deterministic hand-painted finish."""
    if style in (None, "clean", "none"):
        return frame
    if style != "storybook":
        raise ValueError("art_style must be 'storybook', 'clean' or 'none'")
    image = np.asarray(frame)
    if image.dtype != np.uint8 or image.ndim != 3 or image.shape[2] != 3:
        raise ValueError("frame must be an RGB uint8 image")
    if quality not in ("draft", "medium", "high"):
        raise ValueError("quality must be draft, medium or high")
    h, w = image.shape[:2]
    scale = min(w / 960.0, h / 540.0)
    # Large-to-small brush passes establish broad painted masses, then detail.
    if quality == "draft":
        sizes, density = (18 * scale, 8 * scale), 0.48
    elif quality == "high":
        sizes, density = (26 * scale, 12 * scale, 5.5 * scale), 0.82
    else:
        sizes, density = (22 * scale, 9 * scale, 4.5 * scale), 0.62
    guide = image.astype(np.float32) / 255.0
    painted = paint.repaint(
        guide, sizes=sizes, seed=int(seed), density=density,
        aspect=3.2, curve=0.28, op=0.76, dry=0.18,
        jit=(0.008, 0.018, 0.022), bristle=0.09,
        thr=(0.0, 0.012, 0.009), shape="flat",
    )
    painted = paint.mottle(painted, amt=0.009, seed=int(seed) + 101,
                           hue=0.003, scales=(90, 32, 12, 4))
    painted *= paint.tooth(h, w, seed=int(seed) + 211, amt=0.006)
    return (np.clip(painted, 0.0, 1.0) * 255.0 + 0.5).astype(np.uint8)

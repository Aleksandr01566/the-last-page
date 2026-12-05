"""Deterministic layered 2D rig compositor.

Artwork is supplied as independent straight-alpha RGBA layers. This module
only handles pivots, affine transforms, draw order and premultiplied-alpha
compositing; it does not invent or synthesize character artwork.
"""
from dataclasses import dataclass
from typing import Mapping, Sequence

import cv2
import numpy as np


@dataclass(frozen=True)
class Layer:
    """One cropped RGBA artwork cel and its local joint pivot."""

    name: str
    image: np.ndarray
    pivot: tuple[float, float]
    z: int = 0

    def __post_init__(self) -> None:
        image = np.asarray(self.image)
        if image.ndim != 3 or image.shape[2] != 4:
            raise ValueError(f"layer {self.name!r} must be an HxWx4 RGBA image")
        if image.dtype not in (np.uint8, np.float32, np.float64):
            raise TypeError("layer images must use uint8 or floating-point RGBA")
        if not np.isfinite(image).all():
            raise ValueError("layer image contains non-finite values")
        if len(self.pivot) != 2 or not np.isfinite(self.pivot).all():
            raise ValueError("pivot must contain two finite coordinates")
        if not (0 <= self.pivot[0] < image.shape[1] and
                0 <= self.pivot[1] < image.shape[0]):
            raise ValueError(f"pivot for layer {self.name!r} lies outside its image")


@dataclass(frozen=True)
class Transform:
    """Frame-local transform around a layer's authored pivot.

    Translation is measured in output pixels; rotation is in radians.
    """

    x: float = 0.0
    y: float = 0.0
    rotation: float = 0.0
    scale_x: float = 1.0
    scale_y: float = 1.0
    opacity: float = 1.0

    def __post_init__(self) -> None:
        values = (self.x, self.y, self.rotation, self.scale_x,
                  self.scale_y, self.opacity)
        if not np.isfinite(values).all():
            raise ValueError("transform values must be finite")
        if self.scale_x <= 0 or self.scale_y <= 0:
            raise ValueError("layer scales must be greater than zero")
        if not 0.0 <= self.opacity <= 1.0:
            raise ValueError("opacity must be between zero and one")


class Rig2D:
    """Render independent RGBA cels into a deterministic full-frame image."""

    def __init__(self, width: int, height: int, layers: Sequence[Layer]):
        if width <= 0 or height <= 0:
            raise ValueError("canvas dimensions must be positive")
        if not layers:
            raise ValueError("at least one artwork layer is required")
        names = [layer.name for layer in layers]
        if len(names) != len(set(names)):
            raise ValueError("layer names must be unique")
        self.width = int(width)
        self.height = int(height)
        self.layers = tuple(sorted(layers, key=lambda layer: (layer.z, layer.name)))
        self.layer_names = frozenset(names)

    @staticmethod
    def _rgba_float(image: np.ndarray) -> np.ndarray:
        rgba = np.asarray(image, dtype=np.float32)
        if image.dtype == np.uint8:
            rgba = rgba / 255.0
        if rgba.size and (rgba.min() < 0.0 or rgba.max() > 1.0):
            raise ValueError("RGBA values must be in the 0..1 range")
        return rgba

    def render(self, transforms: Mapping[str, Transform] | None = None) -> np.ndarray:
        """Return straight-alpha uint8 RGBA; missing transforms mean identity."""
        transforms = transforms or {}
        unknown = set(transforms) - self.layer_names
        if unknown:
            raise KeyError("transforms reference unknown layers: " + ", ".join(sorted(unknown)))

        # Accumulate premultiplied colour to avoid dark/bright fringes at edges.
        canvas = np.zeros((self.height, self.width, 4), dtype=np.float32)
        for layer in self.layers:
            transform = transforms.get(layer.name, Transform())
            src = self._rgba_float(layer.image).copy()
            src[..., :3] *= src[..., 3:4]
            a = transform.rotation
            c, s = np.cos(a), np.sin(a)
            sx, sy = transform.scale_x, transform.scale_y
            m00, m01 = c * sx, -s * sy
            m10, m11 = s * sx, c * sy
            px, py = layer.pivot
            dx, dy = px + transform.x, py + transform.y
            matrix = np.array([
                [m00, m01, dx - m00 * px - m01 * py],
                [m10, m11, dy - m10 * px - m11 * py],
            ], dtype=np.float32)
            warped = cv2.warpAffine(
                src, matrix, (self.width, self.height),
                flags=cv2.INTER_LINEAR,
                borderMode=cv2.BORDER_CONSTANT,
                borderValue=(0, 0, 0, 0),
            )
            warped *= transform.opacity
            alpha = warped[..., 3:4]
            canvas[..., :3] = warped[..., :3] + canvas[..., :3] * (1.0 - alpha)
            canvas[..., 3:4] = alpha + canvas[..., 3:4] * (1.0 - alpha)

        alpha = canvas[..., 3:4]
        rgb = np.zeros_like(canvas[..., :3])
        np.divide(canvas[..., :3], alpha, out=rgb, where=alpha > 1e-8)
        result = np.concatenate((rgb, alpha), axis=2)
        return np.clip(np.rint(result * 255.0), 0, 255).astype(np.uint8)

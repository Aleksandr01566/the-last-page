"""2.5D painted background planes for 2D character animation.

Characters remain ordinary hand-drawn 2D cels. Background paintings are
placed on vertical planes at different world depths and projected by the
existing Camera3D. Moving the camera creates perspective and parallax without
turning the character artwork into 3D geometry.
"""
from dataclasses import dataclass
import numpy as np

from . import W, H
from .cam import Camera3D
from . import comp
from .paint import f32, rgb


@dataclass
class ParallaxLayer:
    image: np.ndarray
    depth: float
    width: float
    height: float
    bottom: float = 0.0
    fog: tuple = None
    name: str = ""


def _premultiplied(image):
    """Convert RGB/RGBA display image to float32 premultiplied RGBA."""
    a = np.asarray(image, dtype=f32)
    if a.ndim != 3 or a.shape[2] not in (3, 4):
        raise ValueError("A layer image must have shape (H, W, 3) or (H, W, 4)")
    if a.max(initial=0) > 1.0:
        a = a / 255.0
    if a.shape[2] == 3:
        alpha = np.ones(a.shape[:2] + (1,), dtype=f32)
        return np.concatenate((a, alpha), axis=2)
    alpha = np.clip(a[..., 3:4], 0, 1)
    return np.concatenate((a[..., :3] * alpha, alpha), axis=2)


class ParallaxStage:
    """Stack painted planes and project them through one perspective camera.

    The camera normally sits at negative Y and looks toward positive Y.
    Larger depth values are farther away; smaller values are foreground.
    """

    def __init__(self, camera=None, width=W, height=H, background="#8fc7df"):
        self.width, self.height = int(width), int(height)
        self.camera = camera or Camera3D(
            eye=(0.0, -8.0, 2.2), target=(0.0, 1.0, 1.8),
            focal=1450.0, w=self.width, h=self.height
        )
        self.background = background
        self.layers = []

    def add_layer(self, image, depth, width, height, bottom=0.0, fog=None, name=""):
        """Add a painted RGB/RGBA plane; width and height are world units."""
        if width <= 0 or height <= 0:
            raise ValueError("Layer width and height must be positive")
        rgba = _premultiplied(image)
        self.layers.append(ParallaxLayer(
            rgba, float(depth), float(width), float(height),
            float(bottom), fog, str(name)
        ))
        return self

    def render(self, camera=None):
        """Project all background planes and return a float32 RGB frame."""
        cam = camera or self.camera
        base = np.empty((self.height, self.width, 3), dtype=f32)
        base[:] = rgb(self.background)
        for layer in sorted(self.layers, key=lambda item: item.depth, reverse=True):
            # Image row 0 is the visual top.  Texture v increases downward,
            # so the plane's second world axis must point down from its top
            # edge.  The old bottom-origin/+Z mapping vertically mirrored
            # every painted plate (sky, hills, buildings and foreground).
            p0 = (-layer.width * 0.5, layer.depth, layer.bottom + layer.height)
            projected = cam.warp_plane(
                layer.image, p0, (1, 0, 0), (0, 0, -1),
                layer.width, layer.height, fog=layer.fog
            )
            base = comp.over(base, projected)
        return base

    def camera_at(self, eye, target, focal=None):
        """Create a compatible camera pose for a moving shot."""
        return Camera3D(
            eye=eye, target=target,
            focal=self.camera.f if focal is None else focal,
            w=self.width, h=self.height
        )

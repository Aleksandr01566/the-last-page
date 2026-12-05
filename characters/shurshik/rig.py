"""Shurshik-to-PhotoMotion rig adapter.

This adapter binds actor controls to named artwork cels. It deliberately
requires independently authored RGBA parts: the concept sheet is a visual
reference, not a pre-separated puppet and not a license to approximate the
approved design with generic shapes.
"""
from __future__ import annotations

from typing import Mapping, Sequence

from photomotion.rig2d import Layer, Rig2D, Transform
from characters.shurshik.actor import ShurshikPose


# These are independently movable artwork cels. Facial sublayers can be
# supplied separately (eye whites, pupils, lids, brows, mouth, teeth, etc.).
REQUIRED_LAYER_NAMES = frozenset({
    "torso", "head", "tail_root", "tail_mid", "tail_tip",
    "ear_left", "ear_right", "arm_near", "arm_far",
    "leg_near", "leg_far",
})


class ShurshikRig:
    """Map normalized ShurshikPose values to reviewed artwork layers."""

    def __init__(self, width: int, height: int, layers: Sequence[Layer]):
        supplied = {layer.name for layer in layers}
        missing = REQUIRED_LAYER_NAMES - supplied
        if missing:
            raise ValueError(
                "Shurshik artwork is missing required independent layers: "
                + ", ".join(sorted(missing))
            )
        self.renderer = Rig2D(width, height, layers)

    @staticmethod
    def transforms(pose: ShurshikPose) -> dict[str, Transform]:
        """Return per-cel controls for one frame; all values are frame-addressable."""
        squash = max(-0.25, min(0.25, pose.squash))
        result = {
            "torso": Transform(
                x=pose.x, y=pose.y, rotation=pose.body_angle,
                scale_x=1.0 + squash * 0.45,
                scale_y=1.0 - squash,
            ),
            "head": Transform(
                x=pose.x, y=pose.y - pose.head_pitch * 12.0,
                rotation=pose.head_roll + pose.head_pitch * 0.22,
            ),
            "tail_root": Transform(rotation=pose.tail_root),
            "tail_mid": Transform(rotation=pose.tail_mid),
            "tail_tip": Transform(rotation=pose.tail_tip),
            "ear_left": Transform(rotation=pose.ear_left),
            "ear_right": Transform(rotation=pose.ear_right),
            "arm_near": Transform(rotation=pose.arm_near),
            "arm_far": Transform(rotation=pose.arm_far),
            "leg_near": Transform(rotation=pose.leg_near),
            "leg_far": Transform(rotation=pose.leg_far),
        }

        # Optional face cels follow gaze, blink, brow and mouth controls.
        for name, sign in (("eye_left", -1.0), ("eye_right", 1.0),
                           ("pupil_left", -1.0), ("pupil_right", 1.0)):
            result[name] = Transform(
                x=pose.look_x * 8.0,
                y=-pose.look_y * 8.0,
            )
        for name in ("eyelids", "lid_left", "lid_right"):
            result[name] = Transform(scale_y=max(0.035, 1.0 - pose.blink))
        for name in ("brows", "brow_left", "brow_right"):
            result[name] = Transform(y=-pose.brow * 5.0)
        for name in ("mouth", "teeth"):
            result[name] = Transform(scale_y=max(0.15, 1.0 + pose.mouth * 0.45))
        return result

    def render(self, pose: ShurshikPose):
        """Render a frame from authored parts; missing optional face cels are ignored."""
        transforms = self.transforms(pose)
        transforms = {
            name: transform for name, transform in transforms.items()
            if name in self.renderer.layer_names
        }
        return self.renderer.render(transforms)

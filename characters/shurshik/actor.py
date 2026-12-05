"""Original Shurshik acting curves for PhotoMotion.

This module contains animation controls only. It does not draw or replace the
approved character artwork; a later renderer/rig maps these controls onto
artist-approved character layers.
"""
from dataclasses import dataclass
import math


@dataclass(frozen=True)
class ShurshikPose:
    x: float = 0.0
    y: float = 0.0
    body_angle: float = 0.0
    head_yaw: float = 0.25
    head_pitch: float = 0.0
    head_roll: float = 0.0
    ear_left: float = 0.0
    ear_right: float = 0.0
    blink: float = 0.0
    look_x: float = 0.0
    look_y: float = 0.0
    brow: float = 0.0
    mouth: float = 0.35
    arm_near: float = 0.0
    arm_far: float = 0.0
    leg_near: float = 0.0
    leg_far: float = 0.0
    tail_root: float = 0.0
    tail_mid: float = 0.0
    tail_tip: float = 0.0
    squash: float = 0.0


def _time(frame, fps):
    if fps <= 0:
        raise ValueError("fps must be greater than zero")
    if frame < 0:
        raise ValueError("frame must be zero or greater")
    return frame / float(fps)


def smoothstep(t):
    """Clamped cubic ease used for deliberate acting transitions."""
    t = max(0.0, min(1.0, float(t)))
    return t * t * (3.0 - 2.0 * t)


def idle(frame, fps=24):
    """Breathing, a periodic blink, alert ears and overlapping tail follow-through."""
    t = _time(frame, fps)
    blink_phase = (frame % (fps * 3)) / float(fps * 3)
    blink = 1.0 if 0.385 <= blink_phase <= 0.405 else 0.0
    breath = math.sin(2 * math.pi * 0.55 * t)
    swish = math.sin(2 * math.pi * 0.72 * t)
    return ShurshikPose(
        body_angle=0.012 * breath,
        head_roll=0.018 * math.sin(2 * math.pi * 0.3 * t),
        ear_left=0.035 * math.sin(2 * math.pi * 0.8 * t + 0.4),
        ear_right=0.045 * math.sin(2 * math.pi * 0.7 * t),
        blink=blink,
        look_x=0.12 * math.sin(2 * math.pi * 0.22 * t),
        brow=0.12 + 0.05 * breath,
        mouth=0.28 + 0.04 * breath,
        tail_root=0.08 * swish,
        tail_mid=0.13 * math.sin(2 * math.pi * 0.72 * t - 0.45),
        tail_tip=0.2 * math.sin(2 * math.pi * 0.72 * t - 0.9),
        squash=0.015 * breath,
    )


def walk(frame, fps=24, stride_frames=24):
    """Looping walk cycle. Values are normalized rig controls, not screen pixels."""
    _time(frame, fps)
    if stride_frames <= 0:
        raise ValueError("stride_frames must be greater than zero")
    phase = 2 * math.pi * (frame % stride_frames) / float(stride_frames)
    s = math.sin(phase)
    return ShurshikPose(
        y=-abs(math.sin(phase)) * 0.035,
        body_angle=0.025 * math.sin(phase),
        head_pitch=0.018 * math.cos(phase * 2),
        arm_near=0.55 * s,
        arm_far=-0.55 * s,
        leg_near=-0.8 * s,
        leg_far=0.8 * s,
        tail_root=0.10 * math.sin(phase - 0.4),
        tail_mid=0.16 * math.sin(phase - 0.8),
        tail_tip=0.23 * math.sin(phase - 1.15),
        squash=0.035 * abs(math.sin(phase)),
    )


def run(frame, fps=24, stride_frames=14):
    """Faster gait with a stronger airborne beat and more energetic tail motion."""
    _time(frame, fps)
    if stride_frames <= 0:
        raise ValueError("stride_frames must be greater than zero")
    phase = 2 * math.pi * (frame % stride_frames) / float(stride_frames)
    s = math.sin(phase)
    lift = max(0.0, math.cos(phase * 2))
    return ShurshikPose(
        y=-0.075 * lift,
        body_angle=0.045 * math.sin(phase),
        head_pitch=-0.025 * lift,
        arm_near=0.82 * s,
        arm_far=-0.82 * s,
        leg_near=-1.05 * s,
        leg_far=1.05 * s,
        tail_root=0.16 * math.sin(phase - 0.35),
        tail_mid=0.24 * math.sin(phase - 0.75),
        tail_tip=0.32 * math.sin(phase - 1.1),
        squash=0.06 * (1.0 - lift),
    )


def jump(frame, fps=24, duration_frames=30):
    """Single anticipation/take-off/apex/landing arc over duration_frames."""
    _time(frame, fps)
    if duration_frames < 4:
        raise ValueError("duration_frames must be at least 4")
    p = min(1.0, frame / float(duration_frames - 1))
    arc = 4.0 * p * (1.0 - p)
    anticipation = 1.0 - smoothstep(min(1.0, p / 0.18))
    landing = smoothstep(max(0.0, (p - 0.78) / 0.22))
    return ShurshikPose(
        y=0.0 if p >= 1.0 else -0.32 * arc + 0.035 * anticipation,
        body_angle=-0.08 * arc,
        head_pitch=0.06 * arc,
        ear_left=-0.18 * arc,
        ear_right=-0.14 * arc,
        arm_near=-0.7 * arc,
        arm_far=-0.62 * arc,
        leg_near=0.55 * arc,
        leg_far=0.48 * arc,
        tail_root=-0.2 * arc,
        tail_mid=-0.32 * arc,
        tail_tip=-0.42 * arc,
        squash=0.08 * anticipation - 0.10 * landing,
    )


def point_and_grin(frame, fps=24):
    """Raise the near arm, aim the gaze, then hold a sly grin."""
    t = _time(frame, fps)
    reach = smoothstep(t / 0.35)
    return ShurshikPose(
        head_yaw=0.18,
        head_pitch=-0.025,
        look_x=0.28,
        look_y=-0.05,
        brow=0.35,
        mouth=0.92,
        arm_near=-0.95 * reach,
        tail_root=0.06 * math.sin(t * 5),
        tail_mid=0.12 * math.sin(t * 5 - 0.5),
        tail_tip=0.18 * math.sin(t * 5 - 1.0),
    )


def startle(frame, fps=24, settle_frames=18):
    """Quick recoil with raised ears, widened attention and a settling tail."""
    _time(frame, fps)
    if settle_frames < 2:
        raise ValueError("settle_frames must be at least 2")
    p = min(1.0, frame / float(settle_frames - 1))
    recoil = math.sin(math.pi * p) * (1.0 - 0.35 * p)
    settle = 1.0 - smoothstep(p)
    return ShurshikPose(
        y=0.055 * recoil,
        body_angle=-0.10 * recoil,
        head_pitch=0.11 * recoil,
        ear_left=0.22 * recoil,
        ear_right=0.19 * recoil,
        look_x=0.18 * settle,
        brow=0.8 * settle,
        mouth=0.78 * settle,
        arm_near=0.48 * recoil,
        arm_far=0.42 * recoil,
        tail_root=0.28 * recoil,
        tail_mid=0.36 * recoil,
        tail_tip=0.44 * recoil,
        squash=-0.035 * recoil,
    )

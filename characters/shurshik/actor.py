"""Original Shurshik actor interface for PhotoMotion.

This is an integration scaffold, not yet the finished drawing model. It defines
stable, frame-addressable acting controls that the renderer/model implementation
will consume. No fox artwork or fox identity is reused.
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

def smoothstep(t):
    t = max(0.0, min(1.0, t))
    return t*t*(3.0-2.0*t)

def idle(frame, fps=24):
    """Subtle breathing, occasional blink, alert ears and secondary tail motion."""
    t = frame / float(fps)
    blink_phase = (frame % (fps * 3)) / float(fps * 3)
    blink = 1.0 if 0.385 <= blink_phase <= 0.405 else 0.0
    breath = math.sin(2*math.pi*0.55*t)
    swish = math.sin(2*math.pi*0.72*t)
    return ShurshikPose(
        body_angle=0.012*breath,
        head_roll=0.018*math.sin(2*math.pi*0.3*t),
        ear_left=0.035*math.sin(2*math.pi*0.8*t+0.4),
        ear_right=0.045*math.sin(2*math.pi*0.7*t),
        blink=blink,
        look_x=0.12*math.sin(2*math.pi*0.22*t),
        brow=0.12+0.05*breath,
        mouth=0.28+0.04*breath,
        tail_root=0.08*swish,
        tail_mid=0.13*math.sin(2*math.pi*0.72*t-0.45),
        tail_tip=0.2*math.sin(2*math.pi*0.72*t-0.9),
        squash=0.015*breath,
    )

def walk(frame, fps=24, stride_frames=24):
    """Cycle parameters for a two-leg gait; renderer maps them to the character rig."""
    phase = 2*math.pi*(frame % stride_frames)/float(stride_frames)
    s = math.sin(phase)
    return ShurshikPose(
        x=0.0,
        y=-abs(math.sin(phase))*0.035,
        body_angle=0.025*math.sin(phase),
        head_pitch=0.018*math.cos(phase*2),
        arm_near=0.55*s,
        arm_far=-0.55*s,
        leg_near=-0.8*s,
        leg_far=0.8*s,
        tail_root=0.10*math.sin(phase-0.4),
        tail_mid=0.16*math.sin(phase-0.8),
        tail_tip=0.23*math.sin(phase-1.15),
        squash=0.035*abs(math.sin(phase)),
    )

def point_and_grin(frame, fps=24):
    """Short acting beat: raise near arm, aim gaze, then hold a sly grin."""
    t=frame/float(fps)
    reach=smoothstep(t/0.35)
    return ShurshikPose(
        head_yaw=0.18,
        head_pitch=-0.025,
        look_x=0.28,
        look_y=-0.05,
        brow=0.35,
        mouth=0.92,
        arm_near=-0.95*reach,
        tail_root=0.06*math.sin(t*5),
        tail_mid=0.12*math.sin(t*5-0.5),
        tail_tip=0.18*math.sin(t*5-1.0),
    )

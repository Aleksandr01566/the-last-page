"""Keyframed 2D character performance tracks.

A track is a list of frame-indexed dictionaries. Numeric channels interpolate
smoothly; expression, mouth and blink channels switch at the nearest key.
"""
from copy import deepcopy
import math


class CharacterTrack:
    def __init__(self, keyframes, fps=24):
        if not keyframes:
            raise ValueError("at least one keyframe is required")
        self.fps = float(fps)
        if not math.isfinite(self.fps) or self.fps <= 0:
            raise ValueError("fps must be a positive finite number")
        if not keyframes:
            raise ValueError("at least one keyframe is required")
        raw_keys = []
        for source in keyframes:
            if not isinstance(source, dict) or "frame" not in source:
                raise ValueError("each keyframe must be an object with a frame")
            raw_frame = source["frame"]
            if (isinstance(raw_frame, bool) or
                    not isinstance(raw_frame, (int, float)) or
                    not math.isfinite(float(raw_frame)) or int(raw_frame) != raw_frame):
                raise ValueError("keyframe indices must be finite integers")
            key = deepcopy(source)
            key["frame"] = int(raw_frame)
            for channel, value in key.items():
                if channel != "frame" and isinstance(value, (int, float)) and not isinstance(value, bool):
                    if not math.isfinite(float(value)):
                        raise ValueError("numeric channel %s must be finite" % channel)
            raw_keys.append(key)
        raw_keys.sort(key=lambda item: item["frame"])
        frames = [k["frame"] for k in raw_keys]
        if frames[0] < 0 or len(set(frames)) != len(frames):
            raise ValueError("keyframe indices must be unique and non-negative")
        # Partial keyframes are common in authored animation. Seed channels
        # from their first authored value, then hold the last value whenever a
        # later key omits that channel. This prevents None from reaching rigs.
        initial = {}
        for key in raw_keys:
            for channel, value in key.items():
                if channel != "frame" and channel not in initial:
                    initial[channel] = deepcopy(value)
        current = deepcopy(initial)
        self.keyframes = []
        for key in raw_keys:
            current.update({name: deepcopy(value) for name, value in key.items()
                            if name != "frame"})
            self.keyframes.append({"frame": key["frame"], **deepcopy(current)})

    def evaluate(self, frame):
        frame = float(frame)
        if not math.isfinite(frame):
            raise ValueError("frame must be finite")
        frame = max(0.0, frame)
        if frame <= self.keyframes[0]["frame"]:
            return self._channels(self.keyframes[0])
        if frame >= self.keyframes[-1]["frame"]:
            return self._channels(self.keyframes[-1])
        for left, right in zip(self.keyframes, self.keyframes[1:]):
            if left["frame"] <= frame <= right["frame"]:
                span = right["frame"] - left["frame"]
                t = (frame - left["frame"]) / span
                # Smoothstep eases motion at both ends of a keyframe interval.
                t = t * t * (3.0 - 2.0 * t)
                a, b = self._channels(left), self._channels(right)
                result = {}
                for channel in set(a) | set(b):
                    av, bv = a.get(channel), b.get(channel)
                    if (isinstance(av, (int, float)) and not isinstance(av, bool)
                            and isinstance(bv, (int, float)) and not isinstance(bv, bool)):
                        result[channel] = av + (bv - av) * t
                    else:
                        result[channel] = av if t < 0.5 else bv
                return result
        return self._channels(self.keyframes[-1])

    @staticmethod
    def _channels(keyframe):
        return {key: deepcopy(value) for key, value in keyframe.items()
                if key != "frame"}



class AutoBlinkTrack:
    """Deterministic periodic blinking, sampled by render frame."""

    def __init__(self, fps=24, interval_seconds=3.4, duration_seconds=0.12,
                 phase_seconds=0.0):
        self.fps = float(fps)
        self.interval = float(interval_seconds)
        self.duration = float(duration_seconds)
        self.phase = float(phase_seconds)
        if not all(math.isfinite(v) for v in (self.fps, self.interval, self.duration, self.phase)):
            raise ValueError("blink timing values must be finite")
        if self.fps <= 0 or self.interval <= 0 or self.duration <= 0:
            raise ValueError("fps, blink interval and duration must be positive")
        if self.duration >= self.interval:
            raise ValueError("blink duration must be shorter than its interval")

    def evaluate(self, frame):
        """Return True while the character's eyes should be closed."""
        frame = float(frame)
        if not math.isfinite(frame):
            raise ValueError("frame must be finite")
        seconds = max(0.0, frame) / self.fps + self.phase
        position = seconds % self.interval
        return position < self.duration


def gaze_towards(origin, target, max_x=8, max_y=6):
    """Convert scene-space points into bounded character gaze offsets.

    Coordinates use the same screen-space orientation as the rendered frame:
    positive x points right and positive y points down.
    """
    max_x, max_y = float(max_x), float(max_y)
    if not math.isfinite(max_x) or not math.isfinite(max_y) or max_x < 0 or max_y < 0:
        raise ValueError("gaze limits must be finite and non-negative")
    ox, oy = float(origin[0]), float(origin[1])
    tx, ty = float(target[0]), float(target[1])
    if not all(math.isfinite(v) for v in (ox, oy, tx, ty)):
        raise ValueError("gaze origin and target must be finite")
    dx, dy = tx - ox, ty - oy
    length = max((dx * dx + dy * dy) ** 0.5, 1.0)
    return {
        "gaze_x": max(-8.0, min(8.0, dx / length * float(max_x))),
        "gaze_y": max(-6.0, min(6.0, dy / length * float(max_y))),
    }

def render_character_at_frame(frame, palette, spec, track, frame_index,
                              center=(0.5, 0.58), scale=0.72, dialogue=None, auto_blink=None):
    """Evaluate a pose track and optional timed dialogue, then draw the frame.

    When dialogue is supplied its active viseme takes precedence over the
    pose track's viseme channel. Dialogue timing is sampled in seconds using
    the DialogueTrack's own fps value.
    """
    from .character2d import render_character
    channels = track.evaluate(frame_index)
    expression = channels.pop("expression", None)
    mouth = channels.pop("mouth", None)
    if dialogue is not None:
        channels["viseme"] = dialogue.viseme_at_frame(frame_index)
    if auto_blink is not None and "blink" not in channels:
        channels["blink"] = auto_blink.evaluate(frame_index)
    return render_character(frame, palette, spec, expression, center, scale,
                            pose=channels, mouth_shape=mouth)

"""Keyframed 2D character performance tracks.

A track is a list of frame-indexed dictionaries. Numeric channels interpolate
smoothly; expression, mouth and blink channels switch at the nearest key.
"""
from copy import deepcopy


class CharacterTrack:
    def __init__(self, keyframes, fps=24):
        if not keyframes:
            raise ValueError("at least one keyframe is required")
        self.fps = float(fps)
        if self.fps <= 0:
            raise ValueError("fps must be positive")
        self.keyframes = sorted(
            [{"frame": int(k["frame"]), **deepcopy(k)} for k in keyframes],
            key=lambda item: item["frame"])
        frames = [k["frame"] for k in self.keyframes]
        if frames[0] < 0 or len(set(frames)) != len(frames):
            raise ValueError("keyframe indices must be unique and non-negative")

    def evaluate(self, frame):
        frame = max(0.0, float(frame))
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


def render_character_at_frame(frame, palette, spec, track, frame_index,
                              center=(0.5, 0.58), scale=0.72, dialogue=None):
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
    return render_character(frame, palette, spec, expression, center, scale,
                            pose=channels, mouth_shape=mouth)

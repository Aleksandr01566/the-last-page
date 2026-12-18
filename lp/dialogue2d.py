"""Time-based dialogue cues for deterministic 2D mouth animation.

Cue times are seconds from the start of a line. This module does not analyse
audio; it maps supplied phoneme/viseme timings to render frames.
"""
import math

VISEME_CODES = frozenset(("rest", "M", "B", "P", "F", "V", "L",
                          "A", "E", "I", "O", "U"))


class DialogueTrack:
    """A non-overlapping sequence of {start, duration, viseme} cues."""

    def __init__(self, cues, fps=24):
        self.fps = float(fps)
        if not math.isfinite(self.fps) or self.fps <= 0:
            raise ValueError("fps must be a positive finite number")
        if not cues:
            raise ValueError("at least one dialogue cue is required")
        self.cues = []
        previous_end = 0.0
        for index, cue in enumerate(cues):
            if not isinstance(cue, dict):
                raise ValueError("each dialogue cue must be an object")
            try:
                start = float(cue["start"])
                duration = float(cue["duration"])
                viseme = cue["viseme"]
            except (KeyError, TypeError, ValueError):
                raise ValueError("each cue needs start, duration and viseme")
            if not math.isfinite(start) or not math.isfinite(duration):
                raise ValueError("cue times must be finite")
            if start < 0 or duration <= 0:
                raise ValueError("cue start must be non-negative and duration positive")
            if start < previous_end:
                raise ValueError("dialogue cues must be sorted and must not overlap")
            if viseme not in VISEME_CODES:
                raise ValueError("unknown viseme %r" % (viseme,))
            end = start + duration
            self.cues.append({"start": start, "end": end, "viseme": viseme})
            previous_end = end

    def viseme_at_time(self, seconds):
        """Return the active viseme, or rest during pauses and after the line."""
        seconds = float(seconds)
        if not math.isfinite(seconds) or seconds < 0:
            return "rest"
        for cue in self.cues:
            if cue["start"] <= seconds < cue["end"]:
                return cue["viseme"]
            if seconds < cue["start"]:
                break
        return "rest"

    def viseme_at_frame(self, frame):
        """Sample the dialogue track at a zero-based render frame."""
        return self.viseme_at_time(max(0.0, float(frame)) / self.fps)

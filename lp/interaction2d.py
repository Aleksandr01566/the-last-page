"""Keyframed 2D prop motion and hand attachment.

PropInteractionTrack describes a prop in scene coordinates. A prop can move
freely, then follow a character hand with a local offset, and later be released.
The caller supplies the current hand positions when evaluating attached keys.
"""
from copy import deepcopy
import math


class PropInteractionTrack:
    """Evaluate prop transforms with optional left/right hand attachment.

    Keyframes require frame, x and y. Optional channels are rotation (degrees),
    attachment (None, "left_hand", "right_hand") and offset ([dx, dy]).
    Numeric channels interpolate with smoothstep; attachment switches at the
    midpoint, like CharacterTrack's discrete channels.
    """

    def __init__(self, keyframes):
        if not keyframes:
            raise ValueError("at least one prop keyframe is required")
        self.keyframes = []
        for source in keyframes:
            key = deepcopy(source)
            if not all(name in key for name in ("frame", "x", "y")):
                raise ValueError("each prop keyframe requires frame, x and y")
            frame = key["frame"]
            if isinstance(frame, bool) or int(frame) != frame or int(frame) < 0:
                raise ValueError("prop frame must be a non-negative integer")
            for name in ("x", "y", "rotation"):
                if name in key and not math.isfinite(float(key[name])):
                    raise ValueError("%s must be finite" % name)
            attachment = key.get("attachment")
            if attachment not in (None, "left_hand", "right_hand"):
                raise ValueError("attachment must be left_hand, right_hand or None")
            offset = key.get("offset", (0.0, 0.0))
            if len(offset) != 2 or not all(math.isfinite(float(v)) for v in offset):
                raise ValueError("offset must contain two finite coordinates")
            key["frame"] = int(frame)
            key["x"], key["y"] = float(key["x"]), float(key["y"])
            key["rotation"] = float(key.get("rotation", 0.0))
            key["offset"] = [float(offset[0]), float(offset[1])]
            self.keyframes.append(key)
        self.keyframes.sort(key=lambda item: item["frame"])
        frames = [key["frame"] for key in self.keyframes]
        if len(set(frames)) != len(frames):
            raise ValueError("prop keyframe indices must be unique")

    @staticmethod
    def _channels(key):
        return {name: deepcopy(key[name]) for name in
                ("x", "y", "rotation", "attachment", "offset")
                if name in key}

    def evaluate(self, frame, hand_positions=None):
        """Return x/y/rotation and attachment for the requested frame.

        hand_positions maps "left_hand"/"right_hand" to scene-space (x, y).
        """
        frame = float(frame)
        if not math.isfinite(frame):
            raise ValueError("frame must be finite")
        frame = max(0.0, frame)
        if frame <= self.keyframes[0]["frame"]:
            channels = self._channels(self.keyframes[0])
        elif frame >= self.keyframes[-1]["frame"]:
            channels = self._channels(self.keyframes[-1])
        else:
            channels = None
            for left, right in zip(self.keyframes, self.keyframes[1:]):
                if left["frame"] <= frame <= right["frame"]:
                    t = (frame-left["frame"]) / (right["frame"]-left["frame"])
                    t = t*t*(3.0-2.0*t)
                    a, b = self._channels(left), self._channels(right)
                    channels = {}
                    for name in set(a) | set(b):
                        av, bv = a.get(name), b.get(name)
                        if name == "offset":
                            av = av if av is not None else (0.0, 0.0)
                            bv = bv if bv is not None else (0.0, 0.0)
                            channels[name] = [av[i] + (bv[i]-av[i])*t for i in range(2)]
                        elif (isinstance(av, (int, float)) and
                              isinstance(bv, (int, float))):
                            channels[name] = av + (bv-av)*t
                        else:
                            channels[name] = deepcopy(av if t < 0.5 else bv)
                    break
            if channels is None:
                channels = self._channels(self.keyframes[-1])

        attachment = channels.get("attachment")
        x, y = float(channels["x"]), float(channels["y"])
        if attachment is not None:
            hands = hand_positions or {}
            if attachment not in hands:
                raise ValueError("hand_positions must include %s" % attachment)
            hand = hands[attachment]
            if len(hand) != 2 or not all(math.isfinite(float(v)) for v in hand):
                raise ValueError("hand position must contain two finite coordinates")
            offset = channels.get("offset", (0.0, 0.0))
            x, y = float(hand[0])+offset[0], float(hand[1])+offset[1]
        return {"x": x, "y": y, "rotation": float(channels.get("rotation", 0.0)),
                "attachment": attachment}

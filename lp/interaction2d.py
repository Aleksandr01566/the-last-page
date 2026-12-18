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
    attachment (None, left/right hand, or giver/receiver left/right hand) and offset ([dx, dy]).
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
            valid_attachments = (None, "left_hand", "right_hand", "giver_left_hand", "giver_right_hand", "receiver_left_hand", "receiver_right_hand")
            if attachment not in valid_attachments:
                raise ValueError("unsupported hand attachment: %r" % attachment)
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

        hand_positions maps attachment names to scene-space (x, y).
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


def evaluate_prop_for_character(prop_track, frame, character_spec,
                                 character_track, center=(0.5, 0.58),
                                 scale=0.72, frame_size=(640, 360)):
    """Evaluate an attached prop using the character track's current hand pose.

    This convenience function keeps prop and character animation in the same
    frame space. The caller still renders the returned prop transform.
    """
    from .character2d import character_hand_positions
    channels = character_track.evaluate(frame)
    hands = character_hand_positions(
        character_spec, pose=channels, center=center, scale=scale,
        frame_size=frame_size)
    return prop_track.evaluate(frame, hand_positions=hands)



def evaluate_prop_between_characters(
        prop_track, frame, giver_spec, giver_track, receiver_spec,
        receiver_track, giver_center=(0.38, 0.58),
        receiver_center=(0.68, 0.58), scale=0.72, receiver_scale=None,
        frame_size=(640, 360)):
    """Evaluate a prop attached to either actor during a handoff.

    The prop keyframes may use giver_left_hand, giver_right_hand,
    receiver_left_hand or receiver_right_hand. Both actor performances
    are sampled at the same frame, so their poses remain synchronized.
    """
    from .character2d import character_hand_positions
    giver_pose = giver_track.evaluate(frame)
    receiver_pose = receiver_track.evaluate(frame)
    giver_hands = character_hand_positions(
        giver_spec, pose=giver_pose, center=giver_center, scale=scale,
        frame_size=frame_size)
    receiver_hands = character_hand_positions(
        receiver_spec, pose=receiver_pose, center=receiver_center,
        scale=scale if receiver_scale is None else receiver_scale,
        frame_size=frame_size)
    hands = {
        "giver_left_hand": giver_hands["left_hand"],
        "giver_right_hand": giver_hands["right_hand"],
        "receiver_left_hand": receiver_hands["left_hand"],
        "receiver_right_hand": receiver_hands["right_hand"],
    }
    return prop_track.evaluate(frame, hand_positions=hands)

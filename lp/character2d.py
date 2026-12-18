"""Reusable procedural 2D character builder.

Characters are assembled from editable design parameters and separated visual
parts. The API is independent of any sample mascot and can be driven by JSON.
Coordinates are authored on a transparent 600x700 cel and composited into a
scene frame.
"""
from copy import deepcopy
import math
import cv2
import numpy as np

DEFAULT_CHARACTER = {
    "name": "character",
    "body_color": "accent1",
    "secondary_color": "highlight",
    "skin_color": "skin",
    "hair_color": "accent3",
    "eye_color": "ink",
    "head_scale": 1.0,
    "head_shape": "round",
    "design_style": "storybook",
    "body_width": 0.78,
    "body_height": 0.88,
    "ear_style": "round",
    "hair_style": "tuft",
    "body_shape": "soft",
    "accessory": "scarf",
    "expression": "happy",
}

EXPRESSIONS = ("happy", "neutral", "sad", "surprised", "angry", "sleepy", "curious")


def character_spec(**overrides):
    """Return a fresh editable character specification."""
    spec = deepcopy(DEFAULT_CHARACTER)
    spec.update(overrides)
    return spec


def _color(value, palette, fallback):
    if isinstance(value, (tuple, list)) and len(value) >= 3:
        return tuple(int(np.clip(v, 0, 255)) for v in value[:3])
    if isinstance(value, str) and value.startswith("#") and len(value) == 7:
        return tuple(int(value[i:i+2], 16) for i in (1, 3, 5))
    if isinstance(value, str) and value.startswith("accent"):
        try:
            found = palette.accents[int(value[6:])-1]
            return tuple(int(found[i:i+2], 16) for i in (1, 3, 5))
        except (ValueError, IndexError):
            return fallback
    if isinstance(value, str) and hasattr(palette, value):
        found = getattr(palette, value)
        if isinstance(found, str) and found.startswith("#"):
            return tuple(int(found[i:i+2], 16) for i in (1, 3, 5))
    return fallback


def _shape(img, points, fill, ink, width=7):
    pts = np.asarray(points, np.int32)
    cv2.fillPoly(img, [pts], (*fill, 255), cv2.LINE_AA)
    cv2.polylines(img, [pts], True, (*ink, 255), width, cv2.LINE_AA)


def _ellipse(img, center, axes, fill, ink, width=7):
    cv2.ellipse(img, center, axes, 0, 0, 360, (*ink, 255), width+2, cv2.LINE_AA)
    cv2.ellipse(img, center, axes, 0, 0, 360, (*fill, 255), -1, cv2.LINE_AA)


def _stroke(img, points, color, width=5):
    cv2.polylines(img, [np.asarray(points, np.int32)], False,
                  (*color, 255), width, cv2.LINE_AA)


def _rotate_points(points, origin, degrees):
    angle = np.deg2rad(float(degrees))
    matrix = np.array([[np.cos(angle), -np.sin(angle)],
                       [np.sin(angle), np.cos(angle)]], dtype=np.float32)
    pts = np.asarray(points, np.float32)
    return np.rint((pts - np.asarray(origin, np.float32)) @ matrix.T +
                   np.asarray(origin, np.float32)).astype(np.int32)


def _articulated_chain(points, root, root_angle, joint_angle):
    """Rotate a two-segment limb around its root and then its elbow/knee."""
    pts = np.asarray(points, np.float32)
    root = np.asarray(root, np.float32)
    first = _rotate_points(pts[:2], root, root_angle).astype(np.float32)
    end = _rotate_points(pts[2:], pts[1], root_angle).astype(np.float32)
    # The elbow itself moves during the root rotation; translate the distal
    # segment with it before applying the independent elbow bend.
    end += first[1] - pts[1]
    end = _rotate_points(end, first[1], joint_angle).astype(np.float32)
    return np.vstack((first, end)).astype(np.int32)


def draw_character_cel(spec, palette, expression=None, pose=None, mouth_shape=None):
    """Build a transparent character cel; spec values override defaults."""
    s = character_spec(**(spec or {}))
    expression = expression or s.get("expression", "happy")
    if expression not in EXPRESSIONS:
        raise ValueError("Unknown expression %r; choose from %s" %
                         (expression, ", ".join(EXPRESSIONS)))
    pose = dict(pose or {})
    bob = int(np.clip(float(pose.get("bob", 0.0)), -35, 35))
    blink = bool(pose.get("blink", False))
    ink = _color("ink", palette, (48, 36, 59))
    body = _color(s.get("body_color"), palette, (238, 111, 104))
    secondary = _color(s.get("secondary_color"), palette, (255, 241, 201))
    skin = _color(s.get("skin_color"), palette, (255, 214, 173))
    hair = _color(s.get("hair_color"), palette, (117, 185, 232))
    eye = _color(s.get("eye_color"), palette, ink)
    cel = np.zeros((700, 600, 4), np.uint8)

    # Back accessories and legs.
    left_leg = _articulated_chain([(245, 535), (235, 580), (220, 625)],
                                   (245, 535), pose.get("left_leg", 0.0),
                                   pose.get("left_knee", 0.0))
    right_leg = _articulated_chain([(355, 535), (365, 580), (380, 625)],
                                    (355, 535), pose.get("right_leg", 0.0),
                                    pose.get("right_knee", 0.0))
    _stroke(cel, left_leg, ink, 22)
    _stroke(cel, right_leg, ink, 22)
    _stroke(cel, left_leg, body, 15)
    _stroke(cel, right_leg, body, 15)
    _ellipse(cel, tuple(left_leg[-1]), (39, 18), secondary, ink, 5)
    _ellipse(cel, tuple(right_leg[-1]), (39, 18), secondary, ink, 5)

    # Optional ears; styles alter silhouette, not the character identity.
    ear_style = s.get("ear_style", "round")
    if ear_style == "point":
        _shape(cel, [(185, 215), (185, 90), (275, 175)], body, ink)
        _shape(cel, [(415, 175), (505, 90), (505, 215)], body, ink)
        _shape(cel, [(207, 177), (205, 125), (246, 171)], skin, ink, 3)
        _shape(cel, [(454, 171), (495, 125), (493, 177)], skin, ink, 3)
    elif ear_style == "round":
        _ellipse(cel, (183, 230), (48, 58), body, ink)
        _ellipse(cel, (417, 230), (48, 58), body, ink)
        _ellipse(cel, (183, 230), (23, 31), skin, ink, 3)
        _ellipse(cel, (417, 230), (23, 31), skin, ink, 3)
    elif ear_style != "none":
        raise ValueError("ear_style must be point, round or none")

    # Body and arms, with proportions controlled independently of the head.
    bw = float(np.clip(s.get("body_width", .78), .45, 1.15))
    bh = float(np.clip(s.get("body_height", .88), .55, 1.2))
    half = int(150 * bw)
    top, bottom = int(380 - 45 * (bh-0.88)), int(565 + 35 * (bh-0.88))
    body_shape = s.get("body_shape", "soft")
    body_center = (300, (top+bottom)//2)
    body_axes = (half, (bottom-top)//2)
    if body_shape == "soft":
        _ellipse(cel, body_center, body_axes, body, ink, 8)
    elif body_shape == "round":
        radius = min(body_axes)
        _ellipse(cel, body_center, (radius, radius), body, ink, 8)
    elif body_shape == "tall":
        _ellipse(cel, body_center, (int(half*.78), int(body_axes[1]*1.08)), body, ink, 8)
    elif body_shape == "square":
        p0, p1 = (300-half, top), (300+half, bottom)
        cv2.rectangle(cel, p0, p1, (*body, 255), -1, cv2.LINE_AA)
        cv2.rectangle(cel, p0, p1, (*ink, 255), 8, cv2.LINE_AA)
    else:
        raise ValueError("body_shape must be soft, round, tall or square")
    left_arm = _articulated_chain([(300-half+8, 415), (220, 455), (132, 505)],
                                   (300-half+8, 415), pose.get("left_arm", 0.0),
                                   pose.get("left_elbow", 0.0))
    right_arm = _articulated_chain([(300+half-8, 415), (380, 455), (468, 505)],
                                    (300+half-8, 415), pose.get("right_arm", 0.0),
                                    pose.get("right_elbow", 0.0))
    _stroke(cel, left_arm, ink, 27)
    _stroke(cel, left_arm, body, 19)
    _stroke(cel, right_arm, ink, 27)
    _stroke(cel, right_arm, body, 19)
    hand_styles = {"open": "open", "fist": "fist", "point": "point"}
    for endpoint, side in ((left_arm[-1], "left"), (right_arm[-1], "right")):
        hand = pose.get(side + "_hand", "open")
        hx, hy = int(endpoint[0]), int(endpoint[1])
        if hand == "open":
            _ellipse(cel, (hx, hy), (21, 17), skin, ink, 4)
        elif hand == "fist":
            _ellipse(cel, (hx, hy), (17, 17), skin, ink, 4)
        elif hand == "point":
            _ellipse(cel, (hx, hy), (16, 15), skin, ink, 4)
            _stroke(cel, [(hx, hy-7), (hx+18, hy-18)], ink, 8)
            _stroke(cel, [(hx, hy-7), (hx+18, hy-18)], skin, 5)
        else:
            raise ValueError("hand pose must be open, fist or point")

    # Neck and head scale.
    _ellipse(cel, (300, 330), (48, 45), skin, ink, 5)
    hs = float(np.clip(s.get("head_scale", 1.0), .72, 1.35))
    head_shape = s.get("head_shape", "round")
    if head_shape == "round":
        _ellipse(cel, (300, 225), (int(150*hs), int(145*hs)), skin, ink, 8)
    elif head_shape == "pear":
        _shape(cel, [(300, 65), (405, 92), (455, 190), (435, 290),
                     (370, 355), (300, 370), (230, 355), (165, 290),
                     (145, 190), (195, 92)], skin, ink, 8)
    elif head_shape == "oval":
        _ellipse(cel, (300, 225), (int(132*hs), int(166*hs)), skin, ink, 8)
    elif head_shape == "square":
        half_head = int(138*hs)
        top_head, bottom_head = int(225-135*hs), int(225+135*hs)
        cv2.rectangle(cel, (300-half_head, top_head), (300+half_head, bottom_head),
                      (*skin, 255), -1, cv2.LINE_AA)
        cv2.rectangle(cel, (300-half_head, top_head), (300+half_head, bottom_head),
                      (*ink, 255), 8, cv2.LINE_AA)
    else:
        raise ValueError("head_shape must be round, oval, square or pear")

    hair_style = s.get("hair_style", "tuft")
    if hair_style == "tuft":
        _shape(cel, [(175, 150), (190, 75), (250, 115), (285, 48),
                     (322, 112), (390, 68), (425, 150), (390, 137),
                     (350, 155), (300, 140), (245, 157), (205, 140)],
               hair, ink, 6)
    elif hair_style == "bob":
        _shape(cel, [(150, 230), (155, 125), (215, 72), (300, 55),
                     (385, 72), (445, 125), (450, 260), (410, 315),
                     (400, 205), (200, 205), (190, 315)], hair, ink, 7)
    elif hair_style != "none":
        raise ValueError("hair_style must be tuft, bob or none")

    headwear = s.get("headwear", "none")
    if headwear == "cap":
        hat_color = _color(s.get("accessory_color", "accent2"), palette, secondary)
        _shape(cel, [(170, 140), (185, 90), (235, 65), (365, 65),
                     (415, 90), (430, 140), (385, 132), (215, 132)],
               hat_color, ink, 6)
        _stroke(cel, [(170, 140), (430, 140)], ink, 8)
    elif headwear == "beanie":
        hat_color = _color(s.get("accessory_color", "accent2"), palette, secondary)
        _ellipse(cel, (300, 112), (132, 72), hat_color, ink, 6)
        cv2.rectangle(cel, (175, 112), (425, 145), (*hat_color, 255), -1)
        _stroke(cel, [(175, 145), (425, 145)], ink, 6)
    elif headwear != "none":
        raise ValueError("headwear must be none, cap or beanie")

    # Storybook faces use small expressive eyes and a readable nose, not anime eye styling.
    design_style = s.get("design_style", "storybook")
    if design_style not in ("storybook", "classic"):
        raise ValueError("design_style must be storybook or classic")
    gaze_x = int(np.clip(float(pose.get("gaze_x", 0.0)), -8, 8))
    gaze_y = int(np.clip(float(pose.get("gaze_y", 0.0)), -6, 6))
    if blink or expression == "sleepy":
        _stroke(cel, [(220, 222), (245, 225), (270, 222)], eye, 7)
        _stroke(cel, [(330, 222), (355, 225), (380, 222)], eye, 7)
    elif design_style == "storybook":
        eye_h = 7 if expression not in ("surprised", "curious") else 9
        _ellipse(cel, (245, 222), (13, 10), (255, 249, 232), ink, 3)
        _ellipse(cel, (355, 222), (13, 10), (255, 249, 232), ink, 3)
        cv2.ellipse(cel, (248+gaze_x, 223+gaze_y), (5, eye_h), 0, 0, 360, (*eye, 255), -1, cv2.LINE_AA)
        cv2.ellipse(cel, (352+gaze_x, 223+gaze_y), (5, eye_h), 0, 0, 360, (*eye, 255), -1, cv2.LINE_AA)
        cv2.circle(cel, (246+gaze_x, 220+gaze_y), 2, (255, 255, 255, 255), -1, cv2.LINE_AA)
        cv2.circle(cel, (350+gaze_x, 220+gaze_y), 2, (255, 255, 255, 255), -1, cv2.LINE_AA)
    else:
        eye_h = 13 if expression in ("surprised", "curious") else 10
        _ellipse(cel, (245, 220), (18, eye_h+8), (255, 250, 238), ink, 3)
        _ellipse(cel, (355, 220), (18, eye_h+8), (255, 250, 238), ink, 3)
        cv2.ellipse(cel, (248+gaze_x, 222+gaze_y), (8, eye_h), 0, 0, 360, (*eye, 255), -1, cv2.LINE_AA)
        cv2.ellipse(cel, (352+gaze_x, 222+gaze_y), (8, eye_h), 0, 0, 360, (*eye, 255), -1, cv2.LINE_AA)
        cv2.circle(cel, (245+gaze_x, 215+gaze_y), 4, (255, 255, 255, 255), -1, cv2.LINE_AA)
        cv2.circle(cel, (349+gaze_x, 215+gaze_y), 4, (255, 255, 255, 255), -1, cv2.LINE_AA)
    if design_style == "storybook":
        nose_color = tuple(int(v * 0.82) for v in skin)
        cv2.ellipse(cel, (300, 252), (9, 6), -8, 0, 360, (*nose_color, 255), -1, cv2.LINE_AA)

    face_accessory = s.get("face_accessory", "none")
    if face_accessory == "glasses":
        cv2.ellipse(cel, (245, 220), (36, 31), 0, 0, 360, (*ink, 255), 5, cv2.LINE_AA)
        cv2.ellipse(cel, (355, 220), (36, 31), 0, 0, 360, (*ink, 255), 5, cv2.LINE_AA)
        _stroke(cel, [(281, 218), (319, 218)], ink, 5)
    elif face_accessory == "monocle":
        cv2.ellipse(cel, (245, 220), (38, 34), 0, 0, 360, (*ink, 255), 6, cv2.LINE_AA)
        _stroke(cel, [(220, 252), (212, 286)], ink, 3)
    elif face_accessory != "none":
        raise ValueError("face_accessory must be none, glasses or monocle")

    if expression == "angry":
        _stroke(cel, [(218, 188), (258, 201)], ink, 7)
        _stroke(cel, [(342, 201), (382, 188)], ink, 7)
    elif expression == "sad":
        _stroke(cel, [(218, 194), (258, 184)], ink, 6)
        _stroke(cel, [(342, 184), (382, 194)], ink, 6)
    elif expression != "sleepy":
        _stroke(cel, [(220, 190), (255, 184)], ink, 5)
        _stroke(cel, [(345, 184), (380, 190)], ink, 5)

    mouth = mouth_shape or pose.get("mouth", "auto")
    viseme = pose.get("viseme")
    viseme_shapes = {"rest": "closed", "M": "closed", "B": "closed", "P": "closed",
                     "F": "wide", "V": "wide", "L": "open", "A": "wide",
                     "E": "smile", "I": "smile", "O": "round", "U": "round"}
    if viseme is not None:
        if viseme not in viseme_shapes:
            raise ValueError("viseme must be one of %s" % ", ".join(viseme_shapes))
        mouth = viseme_shapes[viseme]
    if mouth == "auto":
        mouth = {"surprised": "round", "sad": "frown", "angry": "frown",
                 "sleepy": "closed", "neutral": "closed"}.get(expression, "smile")
    if mouth == "round":
        _ellipse(cel, (300, 282), (17, 23), ink, ink, 2)
    elif mouth == "open":
        _ellipse(cel, (300, 282), (25, 18), ink, ink, 2)
        cv2.ellipse(cel, (300, 292), (13, 5), 0, 0, 180, (220, 105, 115, 255), -1, cv2.LINE_AA)
    elif mouth == "wide":
        _ellipse(cel, (300, 280), (34, 13), ink, ink, 2)
    elif mouth == "frown":
        cv2.ellipse(cel, (300, 296), (27, 16), 0, 205, 335, (*ink, 255), 5, cv2.LINE_AA)
    elif mouth == "closed":
        _stroke(cel, [(278, 282), (322, 282)], ink, 5)
    elif mouth == "smile":
        cv2.ellipse(cel, (300, 270), (29, 22), 0, 15, 165, (*ink, 255), 5, cv2.LINE_AA)
    else:
        raise ValueError("mouth must be auto, closed, open, wide, round, frown or smile")

    head_angle = float(np.clip(pose.get("head_rotation", 0.0), -35, 35))
    if head_angle:
        x0, y0, x1, y1 = 80, 35, 520, 390
        patch = cel[y0:y1, x0:x1].copy()
        matrix = cv2.getRotationMatrix2D((300-x0, 225-y0), head_angle, 1.0)
        cel[y0:y1, x0:x1] = cv2.warpAffine(
            patch, matrix, (x1-x0, y1-y0), flags=cv2.INTER_LINEAR,
            borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))

    # Cheeks and optional simple scarf.
    cv2.ellipse(cel, (205, 270), (20, 9), 0, 0, 360, (238, 139, 139, 150), -1, cv2.LINE_AA)
    cv2.ellipse(cel, (395, 270), (20, 9), 0, 0, 360, (238, 139, 139, 150), -1, cv2.LINE_AA)
    if s.get("accessory", "scarf") == "scarf":
        scarf = _color(s.get("accessory_color", "accent2"), palette, (117, 185, 232))
        _shape(cel, [(225, 365), (300, 385), (375, 365), (360, 405),
                     (300, 425), (240, 405)], scarf, ink, 4)
        _shape(cel, [(300, 410), (325, 425), (302, 465), (280, 425)],
               secondary, ink, 3)
    elif s.get("accessory") == "bowtie":
        bow = _color(s.get("accessory_color", "accent2"), palette, (117, 185, 232))
        _shape(cel, [(270, 382), (300, 400), (270, 418)], bow, ink, 4)
        _shape(cel, [(330, 382), (300, 400), (330, 418)], bow, ink, 4)
        _ellipse(cel, (300, 400), (9, 9), secondary, ink, 3)
    elif s.get("accessory") not in (None, "none"):
        raise ValueError("accessory must be scarf, bowtie or none")
    # Rotate the completed torso assembly, including scarf/bow tie, after
    # drawing its accessories.  The head remains an independently animated
    # layer, while every torso-attached detail follows the lean.
    # Optional torso lean: rotate the torso, arms and accessories as one
    # cut-out layer while leaving the head independently controllable.
    torso_angle = float(np.clip(pose.get("torso_rotation", 0.0), -20, 20))
    if torso_angle:
        x0, y0, x1, y1 = 70, 340, 530, 665
        patch = cel[y0:y1, x0:x1].copy()
        matrix = cv2.getRotationMatrix2D((300-x0, 390-y0), torso_angle, 1.0)
        cel[y0:y1, x0:x1] = cv2.warpAffine(
            patch, matrix, (x1-x0, y1-y0), flags=cv2.INTER_LINEAR,
            borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))

    if bob:
        matrix = np.float32([[1, 0, 0], [0, 1, bob]])
        cel = cv2.warpAffine(cel, matrix, (600, 700), flags=cv2.INTER_LINEAR,
                             borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    return cel


def arm_ik_angles(side, target, spec=None, bend=1.0):
    """Solve a two-segment 2D arm to reach a target in character-cel pixels.

    Returns the corresponding root and elbow angle channels. Targets outside
    the arm's reach are clamped to the nearest reachable point.
    """
    if side not in ("left", "right"):
        raise ValueError("side must be left or right")
    if len(target) != 2 or not all(np.isfinite(float(v)) for v in target):
        raise ValueError("target must contain two finite coordinates")
    bend = float(bend)
    if not np.isfinite(bend) or bend == 0:
        raise ValueError("bend must be a non-zero finite value")
    s = character_spec(**(spec or {}))
    half = int(150 * float(np.clip(s.get("body_width", .78), .45, 1.15)))
    if side == "left":
        points = np.asarray([(300-half+8, 415), (220, 455), (132, 505)], np.float64)
    else:
        points = np.asarray([(300+half-8, 415), (380, 455), (468, 505)], np.float64)
    root, elbow0, hand0 = points
    upper = elbow0-root
    lower = hand0-elbow0
    length1, length2 = float(np.linalg.norm(upper)), float(np.linalg.norm(lower))
    delta = np.asarray(target, np.float64)-root
    distance = float(np.linalg.norm(delta))
    if distance < 1e-6:
        delta = np.array([1e-6, 0.0])
        distance = 1e-6
    min_reach = abs(length1-length2)+1e-4
    max_reach = length1+length2-1e-4
    distance = float(np.clip(distance, min_reach, max_reach))
    direction = delta / max(float(np.linalg.norm(delta)), 1e-8)
    clamped_target = root + direction*distance
    base_upper = math.atan2(float(upper[1]), float(upper[0]))
    base_lower = math.atan2(float(lower[1]), float(lower[0]))
    aim = math.atan2(float(clamped_target[1]-root[1]),
                     float(clamped_target[0]-root[0]))
    cosine = (length1*length1+distance*distance-length2*length2)/(2*length1*distance)
    offset = math.acos(float(np.clip(cosine, -1.0, 1.0)))
    upper_angle = aim + (1.0 if bend > 0 else -1.0)*offset
    elbow = root + length1*np.array([math.cos(upper_angle), math.sin(upper_angle)])
    lower_angle = math.atan2(float(clamped_target[1]-elbow[1]),
                             float(clamped_target[0]-elbow[0]))
    root_angle = math.degrees(upper_angle-base_upper)
    joint_angle = math.degrees(lower_angle-base_lower-math.radians(root_angle))
    root_channel = "left_arm" if side == "left" else "right_arm"
    elbow_channel = "left_elbow" if side == "left" else "right_elbow"
    return {root_channel: root_angle, elbow_channel: joint_angle}


def arm_ik_for_scene_target(side, target, spec=None, pose=None,
                            center=(0.5, 0.58), scale=0.72,
                            frame_size=(640, 360), bend=1.0):
    """Solve arm IK for a target expressed in scene pixel coordinates."""
    if not 0.1 <= float(scale) <= 1.5:
        raise ValueError("scale must be between 0.1 and 1.5")
    if len(frame_size) != 2 or min(int(frame_size[0]), int(frame_size[1])) <= 0:
        raise ValueError("frame_size must be (width, height) with positive values")
    if len(center) != 2 or not all(np.isfinite(float(v)) for v in center):
        raise ValueError("center must contain two finite normalized coordinates")
    if len(target) != 2 or not all(np.isfinite(float(v)) for v in target):
        raise ValueError("target must contain two finite scene coordinates")
    width, height = int(frame_size[0]), int(frame_size[1])
    cel_width = max(1, int(width*float(scale)))
    cel_height = max(1, int(cel_width*700/600))
    x = width*float(center[0])-cel_width/2
    y = height*float(center[1])-cel_height/2
    sx, sy = cel_width/600.0, cel_height/700.0
    local = np.array([(float(target[0])-x)/sx, (float(target[1])-y)/sy],
                     dtype=np.float64)
    pose = dict(pose or {})
    torso = float(np.clip(float(pose.get("torso_rotation", 0.0)), -20, 20))
    if torso:
        inverse = cv2.getRotationMatrix2D((300, 390), -torso, 1.0)
        local = inverse[:, :2] @ local + inverse[:, 2]
    local[1] -= float(np.clip(float(pose.get("bob", 0.0)), -35, 35))
    return arm_ik_angles(side, local, spec=spec, bend=bend)


def character_hand_positions(spec=None, pose=None, center=(0.5, 0.58),
                             scale=0.72, frame_size=(640, 360)):
    """Return left/right hand centers in scene pixel coordinates.

    The calculation follows the same arm articulation, torso rotation, bob,
    normalized placement and resize geometry as render_character. The result
    can be passed directly to PropInteractionTrack.evaluate().
    """
    s = character_spec(**(spec or {}))
    pose = dict(pose or {})
    if not 0.1 <= float(scale) <= 1.5:
        raise ValueError("scale must be between 0.1 and 1.5")
    if len(frame_size) != 2 or min(int(frame_size[0]), int(frame_size[1])) <= 0:
        raise ValueError("frame_size must be (width, height) with positive values")
    if len(center) != 2 or not all(np.isfinite(float(v)) for v in center):
        raise ValueError("center must contain two finite normalized coordinates")
    bw = float(np.clip(s.get("body_width", .78), .45, 1.15))
    half = int(150 * bw)
    left = _articulated_chain([(300-half+8, 415), (220, 455), (132, 505)],
                              (300-half+8, 415), pose.get("left_arm", 0.0),
                              pose.get("left_elbow", 0.0))[-1].astype(np.float32)
    right = _articulated_chain([(300+half-8, 415), (380, 455), (468, 505)],
                               (300+half-8, 415), pose.get("right_arm", 0.0),
                               pose.get("right_elbow", 0.0))[-1].astype(np.float32)
    angle = float(np.clip(pose.get("torso_rotation", 0.0), -20, 20))
    if angle:
        matrix = cv2.getRotationMatrix2D((300, 390), angle, 1.0)
        left = matrix[:, :2] @ left + matrix[:, 2]
        right = matrix[:, :2] @ right + matrix[:, 2]
    bob = float(np.clip(float(pose.get("bob", 0.0)), -35, 35))
    left[1] += bob
    right[1] += bob

    width, height = int(frame_size[0]), int(frame_size[1])
    cel_width = max(1, int(width * float(scale)))
    cel_height = max(1, int(cel_width * 700 / 600))
    x = int(width * float(center[0]) - cel_width / 2)
    y = int(height * float(center[1]) - cel_height / 2)
    sx, sy = cel_width / 600.0, cel_height / 700.0

    def to_scene(point):
        return (x + float(point[0]) * sx, y + float(point[1]) * sy)

    return {"left_hand": to_scene(left), "right_hand": to_scene(right)}


def render_character(frame, palette, spec=None, expression=None,
                     center=(0.5, 0.58), scale=0.72, pose=None,
                     mouth_shape=None):
    """Composite one character cel into a uint8 RGB frame."""
    if frame.ndim != 3 or frame.shape[2] != 3 or frame.dtype != np.uint8:
        raise ValueError("frame must be a uint8 RGB image")
    if not 0.1 <= float(scale) <= 1.5:
        raise ValueError("scale must be between 0.1 and 1.5")
    cel = draw_character_cel(spec or DEFAULT_CHARACTER, palette, expression, pose, mouth_shape)
    h, w = frame.shape[:2]
    cw = max(1, int(w * float(scale)))
    ch = max(1, int(cw * cel.shape[0] / cel.shape[1]))
    cel = cv2.resize(cel, (cw, ch), interpolation=cv2.INTER_AREA)
    x = int(w * center[0] - cw/2)
    y = int(h * center[1] - ch/2)
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(w, x+cw), min(h, y+ch)
    if x0 >= x1 or y0 >= y1:
        return frame
    src = cel[y0-y:y1-y, x0-x:x1-x]
    alpha = src[..., 3:4].astype(np.float32) / 255.0
    frame[y0:y1, x0:x1] = np.clip(
        frame[y0:y1, x0:x1].astype(np.float32)*(1-alpha) +
        src[..., :3].astype(np.float32)*alpha, 0, 255
    ).astype(np.uint8)
    return frame

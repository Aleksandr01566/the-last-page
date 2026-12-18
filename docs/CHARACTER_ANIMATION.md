# 2D character animation tracks

Use `CharacterTrack` to define a performance as frame-indexed keys. Numeric
channels such as `bob` interpolate with smoothstep easing. Discrete channels
(`expression`, `mouth`, `blink`) switch at the midpoint between keys.

```python
from lp.animation2d import CharacterTrack, render_character_at_frame

performance = CharacterTrack([
    {"frame": 0, "expression": "neutral", "mouth": "closed", "blink": False, "bob": 0},
    {"frame": 8, "expression": "surprised", "mouth": "round", "blink": False, "bob": -5},
    {"frame": 16, "expression": "happy", "mouth": "open", "blink": True, "bob": 0},
])
render_character_at_frame(frame, palette, character_spec, performance, frame_index=10)
```

Supported channels: `expression`, `mouth` (`auto`, `closed`, `open`, `wide`,
`round`, `frown`, `smile`), `blink`, `bob`, `left_arm`, `right_arm`,
`left_leg`, `right_leg`, `left_elbow`, `right_elbow`, `left_knee`,
`right_knee`, `head_rotation`, `torso_rotation`, `left_hand`, `right_hand`,
`gaze_x`, `gaze_y` and `viseme`. Limb and joint
channels are angles in degrees. Hand poses are `open`, `fist` or `point`. Gaze offsets are clamped to keep pupils
inside the eyes. `viseme` supports `rest`, `M`, `B`, `P`, `F`, `V`, `L`, `A`,
`E`, `I`, `O` and `U`; these are simple mouth-shape presets, not phoneme
recognition or automatic audio lip-sync.
Head rotation is clamped to a modest range to keep the 2D cut-out readable.
The renderer is still a stylised cut-out prototype: joints are drawn as
connected segments, not a deforming mesh, and occlusion/foreshortening are not
physically solved.
Timed dialogue can be supplied separately from the body performance:

```python
from lp.dialogue2d import DialogueTrack

line = DialogueTrack([
    {"start": 0.00, "duration": 0.08, "viseme": "M"},
    {"start": 0.08, "duration": 0.12, "viseme": "A"},
    {"start": 0.20, "duration": 0.10, "viseme": "O"},
], fps=24)

render_character_at_frame(frame, palette, character_spec, performance,
                           frame_index=8, dialogue=line)
```

Cue times and durations are in seconds. Cues must be sorted and may not
overlap; gaps are rendered as the `rest` viseme. The dialogue track's fps
converts render-frame indices to seconds. When supplied, dialogue cues
override the pose track's `viseme` channel. The system uses manually supplied
viseme timings; it does not yet extract phonemes from audio or generate
timestamps from speech recognition.

This remains a deterministic 2D cut-out prototype, not a full deformable
skeleton. Joint connections, occlusion and foreshortening are simplified.


## Automatic blinking and gaze targets

A deterministic blink cycle can be layered over a normal pose track:

```python
from lp.animation2d import AutoBlinkTrack, gaze_towards

blinks = AutoBlinkTrack(fps=24, interval_seconds=3.4,
                        duration_seconds=0.12)
render_character_at_frame(frame, palette, character_spec, performance,
                           frame_index=42, auto_blink=blinks)

# Convert a scene-space target point into the character's gaze channels.
look = gaze_towards(origin=(320, 260), target=(510, 180))
```

The blink cycle repeats at a fixed interval, so renders are reproducible. Explicit `blink` keys in the character performance take precedence over the automatic cycle, allowing authored blinks to override it.
Use a different `phase_seconds` value to offset different characters'
blink cycles. `gaze_towards` returns bounded `gaze_x` and `gaze_y`
offsets; the caller supplies the character's eye-origin and target positions
in scene coordinates. Non-finite or negative gaze limits are rejected. The new `torso_rotation` channel tilts the torso and
attached cut-out parts within a limited range. These are stylised 2D
approximations, not full-body inverse kinematics or physically based motion.


## Prop movement and hand attachment

`PropInteractionTrack` animates a prop in scene coordinates. Use world
coordinates while the prop is free, switch to a hand attachment while it is
held, then return to world coordinates when it is released. The scene renderer
supplies the character's current hand positions on every frame:

```python
from lp.interaction2d import PropInteractionTrack

prop = PropInteractionTrack([
    {"frame": 0, "x": 420, "y": 260, "rotation": 0},
    {"frame": 12, "x": 300, "y": 340, "attachment": "right_hand",
     "offset": [18, 8]},
    {"frame": 48, "x": 300, "y": 340, "attachment": "right_hand",
     "offset": [18, 8]},
    {"frame": 60, "x": 520, "y": 360, "rotation": 25},
])

# hand_positions are scene-space coordinates calculated by the scene/actor
# layout for this frame; attached props follow that hand plus the local offset.
transform = prop.evaluate(24, {
    "right_hand": (350, 330),
})
```

`attachment` may be `left_hand`, `right_hand` or `None`.
Position and rotation interpolate with smoothstep; attachment switches at the
midpoint of a key interval. An attached prop requires the matching hand
position. This is a transform/attachment primitive, not a complete grasp
solver: it does not detect collisions, calculate finger contact, or infer hand
positions from a character rig. The caller must pass consistent scene-space
hand coordinates and render the prop at the returned transform.


The character builder can calculate scene-space hand centers from the same
pose channels used to draw the character. This lets attached props follow arm,
elbow, torso and bob animation without manually keyframing each hand position:

```python
from lp.animation2d import CharacterTrack
from lp.character2d import character_spec
from lp.interaction2d import PropInteractionTrack, evaluate_prop_for_character

actor = CharacterTrack([
    {"frame": 0, "right_arm": 0, "right_elbow": 0},
    {"frame": 12, "right_arm": -35, "right_elbow": 20},
])
cup = PropInteractionTrack([
    {"frame": 0, "x": 0, "y": 0, "attachment": "right_hand",
     "offset": [12, -6]},
    {"frame": 24, "x": 0, "y": 0, "attachment": "right_hand",
     "offset": [12, -6]},
])

cup_pose = evaluate_prop_for_character(
    cup, frame=8, character_spec=character_spec(),
    character_track=actor, center=(0.5, 0.58), scale=0.72,
    frame_size=(640, 360))
```

`evaluate_prop_for_character` evaluates the actor pose, calculates both
hand centers using the same normalized placement and scale geometry as
`render_character`, then evaluates the prop attachment. `frame_size`
is a two-item tuple: image width followed by image height, in pixels. The
helper returns the prop transform; the scene code remains responsible for
drawing the prop. Hand centers are approximate attachment points on the
cut-out hands, not finger contact or a physics-based grasp.


## Two-character prop handoff

For a hand-to-hand transfer, give each actor its own CharacterTrack and place
both actors in the same scene frame. The prop track can attach first to the
giver and then to the receiver:

```python
from lp.interaction2d import PropInteractionTrack, evaluate_prop_between_characters

handoff = PropInteractionTrack([
    {"frame": 0, "x": 0, "y": 0,
     "attachment": "giver_right_hand", "offset": [8, -4]},
    {"frame": 18, "x": 0, "y": 0,
     "attachment": "receiver_left_hand", "offset": [8, -4]},
])

prop_pose = evaluate_prop_between_characters(
    handoff, frame=12,
    giver_spec=giver_spec, giver_track=giver_track,
    receiver_spec=receiver_spec, receiver_track=receiver_track,
    giver_center=(0.36, 0.58), receiver_center=(0.66, 0.58),
    frame_size=(640, 360))
```

Supported attachments are `giver_left_hand`, `giver_right_hand`,
`receiver_left_hand` and `receiver_right_hand`. Ownership switches at the
midpoint between prop keys. Both character performances are sampled at the
same frame. This is a deterministic attachment switch, not a physical handover
solver: collision avoidance, finger closure, contact detection and inverse
kinematics are not automatic. Author arm/hand poses so the hands meet around
the handoff frame; the caller renders the prop at the returned transform.


## Two-bone arm inverse kinematics

The character builder exposes `arm_ik_for_scene_target` for reaching a
scene-space point with a two-segment arm. In a project JSON actor keyframe,
provide both `left_hand_target_x` and `left_hand_target_y` (or the right-hand
equivalents). The renderer solves shoulder/elbow angles before drawing that
frame. Optional `left_arm_bend`/`right_arm_bend` selects the elbow bend side.
Targets outside the arm's reach are clamped to the nearest reachable point.
This is planar 2D IK; it does not solve body collision, depth, or 3D elbow
occlusion.

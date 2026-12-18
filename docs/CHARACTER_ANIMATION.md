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
`right_knee`, `head_rotation`, `left_hand`, `right_hand`, `gaze_x`,
`gaze_y` and `viseme`. Limb and joint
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

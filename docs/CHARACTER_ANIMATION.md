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
`left_leg` and `right_leg`. Limb channels are angles in degrees, applied around
the shoulder/hip pivot. The renderer is still a stylised cut-out prototype;
elbow/knee sub-joints, hand poses and head rotation are not implemented yet.
This is a deterministic pose track, not yet a full articulated skeleton:
independent elbow/knee joints, hand poses, head rotation and dialogue-driven
lip-sync remain subsequent work.

# Reusable 2D character builder

The sample character is now a generic editable character rig/art recipe, not a fox mascot.

## Quick start

```python
import numpy as np
from lp.character2d import character_spec, render_character
from lp.style2d import get_palette

frame = np.full((540, 960, 3), 235, np.uint8)
spec = character_spec(ear_style="point", hair_style="bob",
                      body_color="#e87558", head_scale=1.08)
render_character(frame, get_palette("playful"), spec, expression="happy")
```

## Editable parameters

- `body_color`, `secondary_color`, `skin_color`, `hair_color`, `eye_color`: palette names or hex RGB colours.
- `head_scale`: 0.72–1.35.
- `body_width`, `body_height`: character body proportions.
- `ear_style`: `point`, `round`, `none`.
- `hair_style`: `tuft`, `bob`, `none`.
- `accessory`: `scarf`, `none`.
- `expression`: `happy`, `neutral`, `sad`, `surprised`, `angry`, `sleepy`.

Use `render_character(frame, palette, spec, expression, center, scale)` to
place a character in a scene. The cel is separate from the background and can
be rendered again for each animation frame. This first version provides a
parameterised character-art base and expression poses; it is not yet a full
bone-based 2D animation rig, automatic lip-sync, or a finished character
editor. The next engineering stage is reusable articulated limbs, mouth shapes,
and per-frame pose tracks.


## Additional design controls

Character specifications support `head_shape` (`round`, `oval`, `square`)
and `body_shape` (`soft`, `round`, `tall`, `square`). Optional
`headwear` values are `none`, `cap` and `beanie`; `face_accessory`
supports `none`, `glasses` and `monocle`. The neck accessory can be
`scarf`, `bowtie` or `none`. Use `accessory_color` to recolor the
scarf, bow tie or headwear. These parameters combine with the existing palette,
hair and ear styles to create visibly distinct original designs.

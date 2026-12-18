# 2D + 2.5D cartoon style — experimental backend

This style is separate from the original Anime shots and from the Cartoon 3D renderer.

## Visual construction

- Characters and moving props stay hand-drawn 2D cels. Use the existing `lp.ink.Cel`, spline and ink helpers.
- Backgrounds are painted as separate RGB/RGBA plates: distant sky and skyline, middle-ground buildings/trees, and foreground objects.
- `lp.parallax.ParallaxStage` places those plates on vertical planes at different depths and projects them with the existing `lp.cam.Camera3D`. A camera move therefore creates perspective and parallax while the characters remain 2D.
- The existing gouache engine in `lp.paint` can paint the plates; the 2D cel renderer remains independent.

## Colour palettes

Import `get_palette` from `lp.style2d`. Available palette names:

- `bright` — saturated, cheerful family-cartoon colours.
- `pastel` — soft, light colours.
- `warm` — warm reds, oranges and golden light.
- `cool` — blue, violet and mint range.
- `playful` — high-colour accents with balanced shadows.

Example:

```python
from lp.style2d import get_palette
palette = get_palette("playful")
ink_colour = palette.ink
background_colours = palette.background
character_accents = palette.accents
```

## Background parallax API

```python
from lp.parallax import ParallaxStage
from lp.cam import Camera3D

stage = ParallaxStage(width=2048, height=1152)
stage.add_layer(sky_rgb, depth=8.0, width=18, height=10, name="sky")
stage.add_layer(city_rgba, depth=4.0, width=14, height=7, bottom=0.5, name="city")
stage.add_layer(foreground_rgba, depth=-1.0, width=10, height=5, name="foreground")
background = stage.render()

# A second camera pose changes the parallax between planes.
moving_camera = stage.camera_at(eye=(0.35, -8.0, 2.2), target=(0.0, 1.0, 1.8))
background = stage.render(camera=moving_camera)
```

Images may be float RGB/RGBA in 0..1 or uint8 RGB/RGBA in 0..255. RGBA layers are converted to premultiplied alpha before compositing. Larger depth values are farther away when the camera is placed at negative Y and looks toward positive Y.

## Current milestone and limitations

The palette registry and reusable 2.5D plane compositor are in place. This is the rendering foundation, not yet a complete production preset: there is no finished sample episode, no character rig/acting package for this style, no automatic script-to-shot conversion, and no visual quality approval yet. The next step is a small sample shot with a painted multi-plane background, a 2D character cel, and a slow camera move, followed by a real preview on the target Windows PC.

# Render a complete 2D + 2.5D cartoon short

The repository now includes a JSON-driven offline render pipeline for short
cartoon scenes. It combines the reusable 2D character builder, keyframed acting,
automatic blinks, optional manually timed dialogue visemes, multi-plane
backgrounds and props attached to animated hands.

## First render

Install the runtime dependencies and FFmpeg:

```powershell
python -m pip install numpy opencv-python-headless numba
```

Install FFmpeg separately and ensure `ffmpeg.exe` is on PATH. From the
repository root:

```powershell
python tools/render_cartoon2d.py --project examples/cartoon_short.json --out dist/cartoon-short.mp4 --quality draft
```

For a single still:

```powershell
python tools/render_cartoon2d.py --project examples/cartoon_short.json --still 48 --out dist/preview.png
```

The sample project is a 6-second, 960x540, 24 fps scene with two original
procedural characters and a hand-to-hand parcel transfer. It is a technical
pipeline demonstration, not finished broadcast-quality character art.

## Painted cartoon art direction

The renderer defaults to `art_style: "storybook"`. This is a distinct, non-anime
storybook-cartoon finish: the original gouache brush rasterizer lays broad and
fine bristle strokes over the fully composited frame, followed by pigment
mottle and subtle cold-press paper tooth. Because it is applied after actors,
props and parallax plates are composited, the entire image shares one painted
surface. Set `paint_quality` to `draft`, `medium` or `high` to trade render time
for brush detail. Set `art_style` to `clean` to disable the finish. The `storybook` character design profile adds compact expressive eyes, a readable
nose and silhouette options such as a pear-shaped head. The older `classic` face
remains selectable. Proportions, rigs, poses and palettes remain independently
art-directable.

## Project format

- `width`, `height`, `fps`, `frames`, `palette`: render settings.\n- `art_style`: `storybook` (default), or `clean`. `paint_quality`: `draft`, `medium` (default), or `high`.
- `camera_keyframes`: optional frame-indexed 3D `eye`/`target` and focal length. Position and focal length interpolate smoothly, producing 2.5D parallax camera moves.
- `background_layers`: optional local PNG/JPEG RGB or RGBA plates with `image`, `depth`, and optional world dimensions, `bottom`, `fog` and `name`. Paths are relative to the project JSON file. The top image row remains the top of the projected plate. If omitted, the built-in painted village plates are used.
- `actors`: unique `id`, character design JSON, keyframed performance,
  optional blink timing and dialogue viseme cues. For camera-integrated
  placement, set `world_position: [x, y, z]` and `world_height` (world units).
  The actor is projected through the active camera and follows camera moves;
  keyframes may animate its `world_x`, `world_y` and `world_z` channels.
  Without `world_position`, the legacy normalized `center` and `scale`
  keep the actor in screen space.
- Actor keyframes support the documented body/face channels. Screen-space
  actors also accept `center_x`, `center_y` and `scale`, plus
  `left_hand_target_x/y` and `right_hand_target_x/y` scene-pixel targets for
  two-bone arm IK. The sample parcel handoff uses these targets so both hands
  meet at the transfer point.
- `props`: `rect` or `ellipse`, dimensions, fill/outline, keyframes, and
  optional `giver`/`receiver` actor IDs for hand-to-hand attachment.
- Prop attachment keys can use `giver_left_hand`, `giver_right_hand`,
  `receiver_left_hand` or `receiver_right_hand`. Ownership switches at the
  midpoint of the key interval. Author the two arm performances so the hands
  meet at the transfer point.

An optional `audio` field can point to a soundtrack file (`wav`, `mp3`, etc.) using a path relative to the project JSON. It supports `volume` (0–4) and `start_seconds`; FFmpeg muxes the soundtrack, pads/trims it to the final film duration and encodes AAC. For a shot playlist, put the single soundtrack on the playlist JSON.

Dialogue cues use seconds and viseme labels; they are authored manually.
There is no automatic speech recognition, audio-to-viseme extraction, per-character dialogue mixing, full inverse kinematics, collision solver or 3D facial rig yet.

## Quality settings

- `draft`: fast H.264 preview, lower quality.
- `medium`: balanced default.
- `high`: slower H.264 encoding, higher quality.

Actors and props are composited by their `z` values (lower values render farther back). Frames are streamed to FFmpeg, so the complete film is not kept in RAM.
Start with draft quality and a short duration before increasing resolution
or frame count. The renderer is CPU-based and does not currently use the
Radeon RX 580 for acceleration.


## Multiple shots in one film

A playlist JSON concatenates independent scene projects with hard cuts. Each
shot can have its own cast, background plates, camera move and prop animation.
All shots in a playlist must share the same width, height and frame rate.

```json
{
  "shots": [
    {"project": "cartoon_short.json"},
    {"project": "cartoon_short_closeup.json"}
  ]
}
```

Render the complete sequence with the same command:

```powershell
python tools/render_cartoon2d.py --project examples/cartoon_episode.json --out dist/cartoon-episode.mp4 --quality draft
```

The included episode example contains a wide shot followed by a closer shot.
Shot transitions are hard cuts; dissolves and audio mixing are not implemented
yet.

## Original storybook garden demo

A separate three-character scene demonstrates the new non-anime design profile:
pear-shaped head silhouettes, compact eyes, a readable nose, warm character
palettes, a hand-to-hand prop exchange, a third observer character and a slow
2.5D camera move. A second file provides a closer shot, and the episode playlist
joins both shots:

```powershell
python tools/render_cartoon2d.py --project examples/storybook_garden_episode.json --out dist/storybook-garden.mp4 --quality draft
python tools/render_cartoon2d.py --project examples/storybook_garden.json --still 72 --out dist/storybook-garden-preview.png
```


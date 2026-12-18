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

## Project format

- `width`, `height`, `fps`, `frames`, `palette`: render settings.
- `camera_keyframes`: optional frame-indexed 3D `eye`/`target` and focal length. Position and focal length interpolate smoothly, producing 2.5D parallax camera moves.
- `actors`: unique `id`, character design JSON, normalized `center`, `scale`,
  keyframed performance, optional blink timing and dialogue viseme cues.
- Actor keyframes support the documented body/face channels. They also accept
  `center_x`, `center_y` and `scale` for animated screen-space placement.
- `props`: `rect` or `ellipse`, dimensions, fill/outline, keyframes, and
  optional `giver`/`receiver` actor IDs for hand-to-hand attachment.
- Prop attachment keys can use `giver_left_hand`, `giver_right_hand`,
  `receiver_left_hand` or `receiver_right_hand`. Ownership switches at the
  midpoint of the key interval. Author the two arm performances so the hands
  meet at the transfer point.

Dialogue cues use seconds and viseme labels; they are authored manually.
There is no automatic speech recognition, audio-to-viseme extraction, sound
mixing, full inverse kinematics, collision solver or 3D facial rig yet.

## Quality settings

- `draft`: fast H.264 preview, lower quality.
- `medium`: balanced default.
- `high`: slower H.264 encoding, higher quality.

Actors and props are composited by their `z` values (lower values render farther back). Frames are streamed to FFmpeg, so the complete film is not kept in RAM.
Start with draft quality and a short duration before increasing resolution
or frame count. The renderer is CPU-based and does not currently use the
Radeon RX 580 for acceleration.

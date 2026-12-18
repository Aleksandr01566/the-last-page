# Cartoon 3D backend — experimental milestone

The original hand-painted Anime renderer and all original shots remain untouched. This is a separate 3D geometry pipeline, not a 2D filter.

## Included

- Procedural triangle meshes: sphere, box, cylinder and cone.
- Perspective camera and object transforms with deterministic keyframe interpolation, including camera moves.
- CPU triangle rasterizer with depth buffer and directional/ambient lighting.
- Skeletal deformation using linear-blend skinning.
- Facial morph targets with animated weights.
- Multi-shot frame timeline helpers.
- Separate Cartoon 3D and Cinematic 3D render profiles.
- Generic procedural humanoid cartoon character scene used by the default preview; the original legacy fox test file remains available separately.
- MP4 output through FFmpeg and automated unit tests.

## Honest current limitations

This is a functional renderer foundation, not a finished theatrical animation package. The test character is built from simple primitives. There is not yet a production-ready character model, authored facial rig, automatic lip-sync, robust shadow mapping, physically based material system, scene editor, prompt-to-shot planner, or adapter that converts the original Anime shot classes into 3D scenes. The current renderer is CPU-based and does not yet use the RX 580. These pieces require separate implementation and visual QA; the current tests cannot certify final image quality.

## Windows quick start

Requirements: Python 3.10+ with NumPy and OpenCV installed; FFmpeg installed and available as ffmpeg.exe on PATH.

Run from the repository root. Without `--scene`, the preview uses the generic original humanoid character rather than the legacy fox test scene:

    python -m pip install numpy opencv-python
    python -m unittest discover -s tests -v
    python tools/render3d.py --style "Cartoon 3D" --out dist/cartoon-test.mp4

For the more cinematic lighting profile:

    python tools/render3d.py --style "Cinematic 3D" --width 960 --height 540 --frames 96 --out dist/cinematic-test.mp4

Begin at 640x360. Measure render time before increasing resolution. The supersampled Cinematic profile is more expensive.

## Character animation API

Meshes can be deformed with SkeletalRig and per-vertex weights. Facial expressions are represented by MorphTarget deltas and animated weight dictionaries on an Object3D. The current rig is deliberately small and intended for the first prototype; validate deformations before using production character meshes.

# Cartoon 3D backend — experimental milestone

The original hand-painted Anime renderer and all original shots remain untouched. This is a separate 3D geometry pipeline, not a 2D filter.

## Included now

- Procedural triangle meshes: sphere, box, cylinder and cone.
- Perspective camera and object transforms.
- Deterministic linear keyframe interpolation.
- CPU triangle rasterizer with depth buffer and directional/ambient lighting.
- An original procedural fox-like character test scene.
- MP4 output through FFmpeg.
- Unit tests for mesh validity and image output.

## Not complete yet

This is a working foundation, not a production-ready animated-film pipeline. It does not yet include skeletal skinning, facial rigging, shadows, physically based materials, anti-aliasing controls, a visual scene editor, or an adapter for existing Anime shot scripts. Those are subsequent milestones and must be validated on the target PC.

## Windows quick start

Requirements: Python with NumPy and OpenCV installed; FFmpeg installed and available as ffmpeg.exe on PATH.

Run from the repository root:

    python -m unittest discover -s tests -v
    python tools/render3d.py --out dist/cartoon-test.mp4

Optional outlined preview:

    python tools/render3d.py --outline --width 960 --height 540 --frames 96 --out dist/cartoon-test-outline.mp4

Begin at 640x360. Measure render time before increasing resolution. The current backend is CPU-based; it does not yet use the RX 580.

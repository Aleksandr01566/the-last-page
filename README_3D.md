# Optional Cartoon 3D renderer

The original Anime project is preserved. The new experimental backend is isolated in lp3d/.

## Quick preview on Windows

Install Python 3.10+, NumPy, OpenCV and FFmpeg (ffmpeg.exe must be on PATH). From the repository root:

    python -m pip install numpy opencv-python
    python -m unittest discover -s tests -v
    python tools/render3d.py --style "Cartoon 3D" --out dist/cartoon-test.mp4

Or render an editable JSON scene:

    python tools/render3d.py --scene examples/cartoon_test.json --style "Cartoon 3D" --out dist/cartoon-json.mp4

## Documentation

See docs/CARTOON_3D.md for architecture, animation APIs, current limitations and next milestones.

## Additional 2D + 2.5D cartoon style

A separate hand-drawn 2D character style with painted background planes, camera parallax and five colour palettes is being developed alongside the 3D backend. See [docs/2D_25D_STYLE.md](docs/2D_25D_STYLE.md). The original Anime shots are preserved.

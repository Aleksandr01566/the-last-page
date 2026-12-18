# Optional Cartoon 3D renderer

The original Anime project is preserved. The experimental 3D backend is isolated in `lp3d/`; its default preview is a generic humanoid cartoon character, not the legacy fox test.

## Quick preview on Windows

Install Python 3.10+, NumPy, OpenCV and FFmpeg (ffmpeg.exe must be on PATH). From the repository root:

    python -m pip install numpy opencv-python
    python -m unittest discover -s tests -v
    python tools/render3d.py --style "Cartoon 3D" --out dist/cartoon-test.mp4

Or render the editable generic character scene:

    python tools/render3d.py --scene examples/generic_character_3d.json --style "Cartoon 3D" --out dist/cartoon-json.mp4

## Documentation

See docs/CARTOON_3D.md for architecture, animation APIs, current limitations and next milestones.

## Additional 2D + 2.5D cartoon style

A separate hand-drawn 2D character style with painted background planes, camera parallax and five colour palettes is being developed alongside the 3D backend. See [docs/2D_25D_STYLE.md](docs/2D_25D_STYLE.md). The original Anime shots are preserved.


## Render a complete 2D cartoon short

A JSON-driven multi-character short-film renderer is available in
`tools/render_cartoon2d.py`. It supports actor designs, frame-keyed body and
face performances, animated screen placement, blink timing, authored dialogue
visemes, 2.5D painted background planes and props passed between characters.

See [the pipeline guide](docs/CARTOON_2D_PIPELINE.md) and the runnable
[two-character sample project](examples/cartoon_short.json).

Start with a still preview:

```powershell
python tools/render_cartoon2d.py --project examples/cartoon_short.json --still 48 --out dist/preview.png
```

To render a multi-shot episode with independent scene files and hard cuts:

```powershell
python tools/render_cartoon2d.py --project examples/cartoon_episode.json --out dist/cartoon-episode.mp4 --quality draft
```

For one continuous scene, use `examples/cartoon_short.json` instead. Custom PNG/JPEG background plates can be assigned per scene through `background_layers` in the JSON file.

The pipeline is experimental and CPU-based. The sample is a technical
demonstration, not a finished production film or a guarantee of studio-quality
artwork.

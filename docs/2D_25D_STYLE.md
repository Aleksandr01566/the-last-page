# 2D + 2.5D style: first sample frame

Run from the repository root:

```powershell
python -m pip install numpy opencv-python-headless numba
python examples/render_2d25d_sample.py
```

The sample writes `dist/2d25d-sample.png` (960×540). Choose another palette:

```powershell
python examples/render_2d25d_sample.py --palette pastel
python examples/render_2d25d_sample.py --palette warm
```

The frame combines an opaque painted sky, transparent hill/village/tree plates at different world depths, and a reusable procedural 2D character cel drawn as a screen-space actor. The 2.5D planes use the perspective camera; the character remains 2D. This is a technical style prototype, not a finished production character or approved final art direction.

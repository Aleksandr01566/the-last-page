# Shurshik character module

The approved visual reference is stored at `../../assets/shurshik_reference.png`.
It is a multi-pose concept sheet, not a separated artwork rig or a full
front/profile/rear turnaround. Preserve it unchanged as the design authority.

- `actor.py` provides deterministic acting curves and normalized controls.
- `rig.py` maps those controls to independent artwork cels.
- `tests/` covers acting curves, layer compositing and rig-control mapping.

The PhotoMotion rig runtime is in `../../photomotion/rig2d.py`. The Shurshik
adapter requires independently authored RGBA layers for torso, head, tail
segments, ears, arms and legs. It intentionally fails fast when these assets
are missing; the flattened concept sheet is not automatically cut into puppet
parts. The adapter is a technical foundation, not a finished character model
or visually approved animation.

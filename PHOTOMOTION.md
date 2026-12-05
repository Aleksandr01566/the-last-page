# PhotoMotion integration notes

## Repository strategy

This repository is a fork of [ChetasLua/the-last-page](https://github.com/ChetasLua/the-last-page).
Its Python painting, character, shot, and audio modules are useful as a study reference.
The upstream repository currently has no declared license. Until the author grants
permission or a license is added, do not copy or redistribute upstream source code,
assets, or substantial adaptations in a commercial production.

PhotoMotion-owned code lives in clearly separated paths such as `photomotion/`
and `characters/shurshik/`. New modules are written independently. Keep upstream
files intact while prototyping; do not silently replace the fox or its shot pipeline.

## Shurshik visual source

The approved concept sheet is present at `assets/shurshik_reference.png`
(2,316,886 bytes; PNG blob SHA
`e90b5f5e96340091a80062c8117913fcff1367f8`). It contains multiple expressive
poses and is the visual reference for the character. It is not a layered rig,
turnaround sheet, or set of isolated body-part assets.

The concept image must remain immutable. Before the model can be considered
production-ready, its design needs artist-reviewed separated artwork for the
front/three-quarter/profile/rear views and clean alpha layers for the head,
torso, tail segments, ears, arms, legs, eyes, eyelids, brows, mouth and teeth.
A single flattened image cannot be truthfully treated as independent anatomy.

## Current implementation

- `characters/shurshik/actor.py`: deterministic frame-addressable acting
  curves for idle, walk, run, jump, fall, turn, look-around, point, laugh,
  angry, surprised, talking and grin. These are acting controls, not rendered
  animation or a drawing model.
- `photomotion/rig2d.py`: independently authored RGBA layer compositor with
  pivots, per-layer affine transforms, stable z-order and premultiplied-alpha
  compositing.
- `characters/shurshik/rig.py`: Shurshik-specific adapter from actor controls
  to independently movable artwork layers.
- `characters/shurshik/tests/`: standard-library unittest coverage.

The adapter intentionally refuses to initialize without separate artwork
layers for torso, head, tail segments, ears, arms and legs. It does not draw
generic circles or claim that the concept sheet has been rigged. Head yaw
requires alternate reviewed drawings; a 2D affine rotation is not a substitute
for a genuine view change.

Run tests from the repository root:

```bash
python -m unittest discover -s characters/shurshik/tests -v
```

## Build order

1. Establish a clean, independently authored PhotoMotion package and test harness.
2. Keep the approved concept sheet and record its provenance.
3. Create and review alpha masks and separate artwork layers; include a view
   selection system for genuine head/body turns.
4. Bind those layers to the Shurshik rig and actor controls; validate overlap,
   silhouette and deformation at 1:1.
5. Extend the shared acting library (idle, walk, run, jump, fall, turn,
   look-around, point, laugh, angry, surprised, talking and grin).
6. Build original forest environment assets and a five-second, 24 fps shot.
7. Inspect representative frames before claiming visual or animation quality.
8. Add sound, dialogue timing, shot sequencing and MP4 export after the silent
   shot passes visual review.

## Quality gates

A stage is complete only after a reproducible render exists and has been
inspected. Unit tests verify geometry/compositing contracts, not artistic quality.
Compilation alone is not a visual check. Never label a placeholder or whole-sprite
bob as finished character animation.

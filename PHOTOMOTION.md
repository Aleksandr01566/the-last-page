# PhotoMotion integration notes

## Repository strategy

This repository is a fork of [ChetasLua/the-last-page](https://github.com/ChetasLua/the-last-page).
Its Python painting, character, shot, and audio modules are useful as a study reference.
The upstream repository currently has no declared license. Until the author grants
permission or a license is added, do not copy or redistribute upstream source code,
assets, or substantial adaptations in a commercial production.

PhotoMotion-owned code lives in clearly separated paths such as
`photomotion/` and `characters/shurshik/`. New modules are written independently.
Keep upstream files intact while prototyping; do not silently replace the fox or its
shot pipeline.

## Non-negotiable character rule

Shurshik's approved character sheet is the visual source of truth. The animation
actor module contains timing and normalized controls only. It is not a drawing
model, not a rig, and not permission to redraw the character as circles or generic
vector primitives. A renderer must consume approved artwork layers or a separately
built, reviewed character model.

## Current foundation

- `characters/shurshik/actor.py`: deterministic frame-addressable acting curves:
  idle, walk, run, jump, point-and-grin, and startle.
- `characters/shurshik/tests/test_actor.py`: standard-library regression tests.
- Inputs are validated so zero FPS and invalid cycle lengths fail clearly.

Run tests from the repository root:

```bash
python -m unittest discover -s characters/shurshik/tests -v
```

## Build order

1. Establish a clean, independently authored PhotoMotion package and test harness.
2. Bring in the approved Shurshik model sheet as a project asset and document its
   provenance. The sheet is not currently present in this repository.
3. Create a reviewed alpha mask and separate artwork layers (tail, torso, head,
   ears, arms, legs, facial features). Avoid pretending a single flat cutout is a
   fully articulated character.
4. Build a rig adapter that maps actor controls to those layers, with deformation
   and overlap tests.
5. Implement a small forest set using original procedural environment code.
6. Render a five-second, 24 fps shot (120 frames), inspect representative frames,
   and only then profile CPU/GPU requirements.
7. Add sound, dialogue timing, shot sequencing, and export after the silent shot
   passes visual review.

## Quality gates

A stage is complete only after a reproducible render exists and has been inspected.
Compilation alone is not a visual quality check. Never label a placeholder or
whole-sprite bob as finished character animation.

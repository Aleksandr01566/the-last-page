# Shurshik character module

The approved model sheet is stored at `../../assets/shurshik_reference.png`.
Treat that artwork as the immutable visual reference.

- `actor.py` provides deterministic acting curves and normalized controls.
- `tests/test_actor.py` checks timing, cycle repeatability, and invalid inputs.

The actor module is not yet connected to an articulated drawing rig. Do not
represent this stage as finished character animation. The next visual stage is
to derive and review separate masks/layers from the approved sheet, then build
a rig adapter that maps these controls to the reviewed layers.

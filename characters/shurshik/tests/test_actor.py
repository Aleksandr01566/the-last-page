"""Regression tests for Shurshik's frame-addressable acting curves."""
import unittest

from characters.shurshik.actor import (
    ShurshikPose, idle, jump, point_and_grin, run, startle, walk
)


class ActorTests(unittest.TestCase):
    def test_all_clips_return_pose(self):
        for clip in (idle, walk, run, jump, point_and_grin, startle):
            with self.subTest(clip=clip.__name__):
                self.assertIsInstance(clip(0), ShurshikPose)

    def test_walk_cycle_repeats(self):
        self.assertEqual(walk(0), walk(24))

    def test_run_cycle_repeats(self):
        self.assertEqual(run(0), run(14))

    def test_jump_finishes_at_ground(self):
        pose = jump(29, duration_frames=30)
        self.assertAlmostEqual(pose.y, 0.0)

    def test_point_reaches_grin(self):
        pose = point_and_grin(24)
        self.assertAlmostEqual(pose.arm_near, -0.95)
        self.assertAlmostEqual(pose.mouth, 0.92)

    def test_invalid_timing_is_rejected(self):
        for clip in (idle, walk, run, jump, point_and_grin, startle):
            with self.subTest(clip=clip.__name__):
                with self.assertRaises(ValueError):
                    clip(0, fps=0)

    def test_invalid_cycle_lengths_are_rejected(self):
        with self.assertRaises(ValueError):
            walk(0, stride_frames=0)
        with self.assertRaises(ValueError):
            run(0, stride_frames=0)
        with self.assertRaises(ValueError):
            jump(0, duration_frames=3)
        with self.assertRaises(ValueError):
            startle(0, settle_frames=1)


if __name__ == "__main__":
    unittest.main()

"""Tests for the reusable layered compositor and Shurshik rig adapter."""
import unittest

import numpy as np

from characters.shurshik.actor import ShurshikPose
from characters.shurshik.rig import REQUIRED_LAYER_NAMES, ShurshikRig
from photomotion.rig2d import Layer, Rig2D, Transform


def cel(name, z=0):
    image = np.zeros((9, 9, 4), dtype=np.uint8)
    image[2:7, 2:7] = (230, 80, 30, 255)
    return Layer(name, image, (4.0, 4.0), z)


class Rig2DTests(unittest.TestCase):
    def test_identity_render_preserves_layer_pixels(self):
        rig = Rig2D(9, 9, [cel("body")])
        frame = rig.render()
        self.assertEqual(tuple(frame[4, 4]), (230, 80, 30, 255))
        self.assertEqual(tuple(frame[0, 0]), (0, 0, 0, 0))

    def test_translation_moves_only_the_selected_layer(self):
        rig = Rig2D(15, 9, [cel("body")])
        frame = rig.render({"body": Transform(x=3.0)})
        self.assertEqual(tuple(frame[4, 7]), (230, 80, 30, 255))
        self.assertEqual(tuple(frame[4, 4]), (0, 0, 0, 0))

    def test_layer_order_is_deterministic(self):
        back = np.zeros((5, 5, 4), dtype=np.uint8)
        front = np.zeros((5, 5, 4), dtype=np.uint8)
        back[:] = (255, 0, 0, 255)
        front[:] = (0, 0, 255, 128)
        rig = Rig2D(5, 5, [
            Layer("front", front, (2, 2), 2),
            Layer("back", back, (2, 2), 1),
        ])
        self.assertEqual(tuple(rig.render()[2, 2]), (127, 0, 128, 255))
        self.assertTrue(np.array_equal(rig.render(), rig.render()))

    def test_invalid_transform_is_rejected(self):
        with self.assertRaises(ValueError):
            Transform(scale_x=0)
        with self.assertRaises(ValueError):
            Transform(opacity=1.1)

    def test_unknown_layer_transform_is_rejected(self):
        rig = Rig2D(9, 9, [cel("body")])
        with self.assertRaises(KeyError):
            rig.render({"missing": Transform()})


class ShurshikRigTests(unittest.TestCase):
    def test_requires_separate_anatomical_artwork(self):
        with self.assertRaisesRegex(ValueError, "missing required independent layers"):
            ShurshikRig(16, 16, [cel("torso")])

    def test_maps_actor_controls_to_independent_parts(self):
        layers = [cel(name, i) for i, name in enumerate(sorted(REQUIRED_LAYER_NAMES))]
        rig = ShurshikRig(9, 9, layers)
        pose = ShurshikPose(arm_near=0.4, tail_tip=-0.3, blink=1.0)
        controls = rig.transforms(pose)
        self.assertAlmostEqual(controls["arm_near"].rotation, 0.4)
        self.assertAlmostEqual(controls["tail_tip"].rotation, -0.3)
        self.assertAlmostEqual(controls["head"].rotation, pose.head_roll)
        frame = rig.render(pose)
        self.assertEqual(frame.shape, (9, 9, 4))
        self.assertEqual(frame.dtype, np.uint8)


if __name__ == "__main__":
    unittest.main()

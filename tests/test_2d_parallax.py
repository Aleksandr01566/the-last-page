import unittest
import numpy as np

from lp.style2d import get_palette, palette_names
from lp.parallax import ParallaxStage, _premultiplied
from lp.cam import Camera3D


class Test2DParallax(unittest.TestCase):
    def test_palette_variants_are_available(self):
        self.assertTrue({"bright", "pastel", "warm", "cool", "playful"} <= set(palette_names()))
        self.assertNotEqual(get_palette("bright").ink, get_palette("pastel").ink)

    def test_unknown_palette_is_rejected(self):
        with self.assertRaises(ValueError):
            get_palette("not-a-palette")

    def test_rgb_layer_becomes_opaque_rgba(self):
        rgba = _premultiplied(np.full((8, 12, 3), 0.5, np.float32))
        self.assertEqual(rgba.shape, (8, 12, 4))
        self.assertTrue(np.allclose(rgba[..., 3], 1.0))

    def test_transparent_layer_is_premultiplied(self):
        image = np.zeros((4, 5, 4), np.float32)
        image[..., :3] = 0.8
        image[..., 3] = 0.5
        rgba = _premultiplied(image)
        self.assertTrue(np.allclose(rgba[..., :3], 0.4))
        self.assertTrue(np.allclose(rgba[..., 3], 0.5))

    def test_stage_accepts_multiple_depth_layers(self):
        camera = Camera3D(eye=(0, -8, 3), target=(0, 8, 3), focal=40, w=64, h=36)
        stage = ParallaxStage(camera=camera, width=64, height=36)
        plate = np.ones((16, 32, 3), np.float32) * 0.5
        stage.add_layer(plate, depth=8, width=12, height=7, name="far")
        stage.add_layer(plate, depth=3, width=8, height=4, name="near")
        self.assertEqual(len(stage.layers), 2)
        self.assertGreater(stage.layers[0].depth, stage.layers[1].depth)
        rendered = stage.render()
        self.assertEqual(rendered.shape, (36, 64, 3))
        self.assertTrue(np.isfinite(rendered).all())


if __name__ == "__main__":
    unittest.main()

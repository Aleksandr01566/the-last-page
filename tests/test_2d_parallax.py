import unittest
import tempfile
from pathlib import Path
import numpy as np

from lp.style2d import get_palette, palette_names
from lp.parallax import ParallaxStage, _premultiplied
from lp.cam import Camera3D
from examples.render_2d25d_sample import render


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

    def test_sample_frame_renders_to_png(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "sample.png"
            render(output, width=320, height=180, palette_name="pastel")
            self.assertTrue(output.exists())
            self.assertGreater(output.stat().st_size, 1000)

    def test_painted_plate_keeps_top_and_bottom_orientation(self):
        # The top half of the source is red and the bottom half is blue.
        # With a front-facing camera, those colours must remain in that order.
        camera = Camera3D(eye=(0, -8, 0), target=(0, 8, 0),
                          focal=100, w=100, h=100)
        stage = ParallaxStage(camera=camera, width=100, height=100,
                              background="#000000")
        plate = np.zeros((40, 40, 4), np.uint8)
        plate[:20, :, :] = (255, 0, 0, 255)
        plate[20:, :, :] = (0, 0, 255, 255)
        stage.add_layer(plate, depth=2, width=16, height=16,
                        bottom=-8, name="orientation-test")
        rendered = stage.render()
        top = rendered[30, 50]
        bottom = rendered[70, 50]
        self.assertGreater(float(top[0]), float(top[2]))
        self.assertGreater(float(bottom[2]), float(bottom[0]))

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

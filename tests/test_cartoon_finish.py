import numpy as np
import unittest

from lp.cartoon_finish import finish_frame


class CartoonFinishTests(unittest.TestCase):
    def test_storybook_finish_is_rgb_uint8_and_deterministic(self):
        y, x = np.mgrid[0:180, 0:320]
        frame = np.stack((x % 256, y % 256, (x + y) % 256), axis=-1).astype(np.uint8)
        a = finish_frame(frame, "storybook", seed=41, quality="draft")
        b = finish_frame(frame, "storybook", seed=41, quality="draft")
        self.assertEqual(a.shape, frame.shape)
        self.assertEqual(a.dtype, np.uint8)
        self.assertTrue(np.array_equal(a, b))
        self.assertFalse(np.array_equal(a, frame))


    def test_clean_style_is_passthrough(self):
        frame = np.full((180, 320, 3), 127, np.uint8)
        self.assertIs(finish_frame(frame, "clean"), frame)


    def test_unknown_style_is_rejected(self):
        frame = np.zeros((180, 320, 3), np.uint8)
        with self.assertRaises(ValueError):
            finish_frame(frame, "anime")


if __name__ == "__main__":
    unittest.main()

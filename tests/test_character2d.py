import unittest
import numpy as np
from lp.character2d import (character_spec, draw_character_cel,
                            render_character, EXPRESSIONS)
from lp.style2d import get_palette


class TestCharacter2D(unittest.TestCase):
    def test_default_cel_has_transparency_and_ink(self):
        cel = draw_character_cel(character_spec(), get_palette("bright"))
        self.assertEqual(cel.shape, (700, 600, 4))
        self.assertGreater(np.count_nonzero(cel[..., 3]), 10000)
        self.assertGreater(np.count_nonzero(cel[..., 3] == 0), 10000)

    def test_character_parameters_change_design(self):
        palette = get_palette("playful")
        base = draw_character_cel(character_spec(), palette)
        changed = draw_character_cel(character_spec(
            ear_style="point", hair_style="bob", head_scale=1.2,
            body_color="#55aa77", accessory="none"), palette)
        self.assertFalse(np.array_equal(base, changed))

    def test_all_expressions_render(self):
        palette = get_palette("pastel")
        for expression in EXPRESSIONS:
            cel = draw_character_cel(character_spec(), palette, expression)
            self.assertEqual(cel.shape, (700, 600, 4))

    def test_invalid_expression_is_rejected(self):
        with self.assertRaises(ValueError):
            draw_character_cel(character_spec(), get_palette("bright"), "confused")

    def test_render_character_composites_to_frame(self):
        frame = np.zeros((360, 640, 3), np.uint8)
        render_character(frame, get_palette("warm"), character_spec(), "happy")
        self.assertGreater(np.count_nonzero(frame), 1000)

    def test_invalid_frame_is_rejected(self):
        with self.assertRaises(ValueError):
            render_character(np.zeros((10, 10), np.uint8), get_palette("bright"))


if __name__ == "__main__":
    unittest.main()

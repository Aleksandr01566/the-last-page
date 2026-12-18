import unittest
import numpy as np
from lp.animation2d import CharacterTrack, render_character_at_frame
from lp.character2d import character_spec
from lp.style2d import get_palette


class TestCharacterAnimation2D(unittest.TestCase):
    def test_numeric_channels_interpolate_smoothly(self):
        track = CharacterTrack([
            {"frame": 0, "bob": 0.0},
            {"frame": 10, "bob": 20.0},
        ])
        value = track.evaluate(5)["bob"]
        self.assertAlmostEqual(value, 10.0, places=5)

    def test_discrete_channels_switch_at_midpoint(self):
        track = CharacterTrack([
            {"frame": 0, "expression": "neutral", "blink": False},
            {"frame": 10, "expression": "happy", "blink": True},
        ])
        self.assertEqual(track.evaluate(4)["expression"], "neutral")
        self.assertEqual(track.evaluate(8)["expression"], "happy")
        self.assertTrue(track.evaluate(8)["blink"])

    def test_track_rejects_duplicate_or_negative_frames(self):
        with self.assertRaises(ValueError):
            CharacterTrack([{"frame": 0}, {"frame": 0}])
        with self.assertRaises(ValueError):
            CharacterTrack([{"frame": -1}])

    def test_articulated_limb_channels_change_pose(self):
        palette = get_palette("bright")
        neutral = np.zeros((360, 640, 3), np.uint8)
        posed = np.zeros((360, 640, 3), np.uint8)
        track_a = CharacterTrack([{"frame": 0, "left_arm": 0, "right_leg": 0}])
        track_b = CharacterTrack([{"frame": 0, "left_arm": -55, "right_leg": 35}])
        render_character_at_frame(neutral, palette, character_spec(), track_a, 0)
        render_character_at_frame(posed, palette, character_spec(), track_b, 0)
        self.assertFalse(np.array_equal(neutral, posed))

    def test_track_renders_character_frame(self):
        frame = np.zeros((360, 640, 3), np.uint8)
        track = CharacterTrack([
            {"frame": 0, "expression": "neutral", "mouth": "closed", "bob": 0},
            {"frame": 12, "expression": "happy", "mouth": "open", "bob": -8},
        ])
        render_character_at_frame(frame, get_palette("bright"),
                                  character_spec(), track, 6)
        self.assertGreater(np.count_nonzero(frame), 1000)


if __name__ == "__main__":
    unittest.main()

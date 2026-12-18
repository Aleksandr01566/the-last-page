import unittest
import numpy as np
from lp.animation2d import (CharacterTrack, render_character_at_frame,
                            AutoBlinkTrack, gaze_towards)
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


    def test_partial_keyframes_hold_previous_channel_values(self):
        track = CharacterTrack([
            {"frame": 0, "left_arm": -10, "expression": "neutral"},
            {"frame": 10, "right_arm": 25, "expression": "surprised"},
            {"frame": 20, "expression": "happy"},
        ])
        middle = track.evaluate(10)
        last = track.evaluate(20)
        self.assertEqual(middle["left_arm"], -10)
        self.assertEqual(last["left_arm"], -10)
        self.assertEqual(last["right_arm"], 25)
        self.assertEqual(last["expression"], "happy")


    def test_track_rejects_non_finite_fps_frames_and_channels(self):
        with self.assertRaises(ValueError):
            CharacterTrack([{"frame": 0}], fps=float("nan"))
        with self.assertRaises(ValueError):
            CharacterTrack([{"frame": 1.5}])
        with self.assertRaises(ValueError):
            CharacterTrack([{"frame": 0, "bob": float("inf")}])
        with self.assertRaises(ValueError):
            CharacterTrack([{"frame": 0}]).evaluate(float("nan"))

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

    def test_elbow_knee_head_and_hand_channels_change_pose(self):
        palette = get_palette("bright")
        a = np.zeros((360, 640, 3), np.uint8)
        b = np.zeros((360, 640, 3), np.uint8)
        track_a = CharacterTrack([{"frame": 0}])
        track_b = CharacterTrack([{"frame": 0, "left_elbow": 65,
                                   "right_knee": -30, "head_rotation": 18,
                                   "left_hand": "fist", "right_hand": "point"}])
        render_character_at_frame(a, palette, character_spec(), track_a, 0)
        render_character_at_frame(b, palette, character_spec(), track_b, 0)
        self.assertFalse(np.array_equal(a, b))

    def test_invalid_hand_pose_is_rejected(self):
        from lp.character2d import draw_character_cel
        with self.assertRaises(ValueError):
            draw_character_cel(character_spec(), get_palette("bright"),
                               pose={"left_hand": "claw"})

    def test_gaze_and_visemes_change_rendered_face(self):
        palette = get_palette("bright")
        neutral = np.zeros((360, 640, 3), np.uint8)
        acted = np.zeros((360, 640, 3), np.uint8)
        render_character_at_frame(neutral, palette, character_spec(),
                                  CharacterTrack([{"frame": 0}]), 0)
        render_character_at_frame(acted, palette, character_spec(),
                                  CharacterTrack([{"frame": 0, "gaze_x": 7,
                                                   "gaze_y": -4, "viseme": "O"}]), 0)
        self.assertFalse(np.array_equal(neutral, acted))

    def test_unknown_viseme_is_rejected(self):
        from lp.character2d import draw_character_cel
        with self.assertRaises(ValueError):
            draw_character_cel(character_spec(), get_palette("bright"),
                               pose={"viseme": "UNKNOWN"})

    def test_auto_blink_is_periodic_and_deterministic(self):
        blink = AutoBlinkTrack(fps=10, interval_seconds=1.0,
                               duration_seconds=0.2)
        self.assertTrue(blink.evaluate(0))
        self.assertTrue(blink.evaluate(1))
        self.assertFalse(blink.evaluate(3))
        self.assertTrue(blink.evaluate(10))

    def test_gaze_towards_returns_bounded_offsets(self):
        gaze = gaze_towards((100, 100), (200, 50))
        self.assertGreater(gaze["gaze_x"], 0)
        self.assertLess(gaze["gaze_y"], 0)
        self.assertLessEqual(abs(gaze["gaze_x"]), 8)
        self.assertLessEqual(abs(gaze["gaze_y"]), 6)

    def test_torso_rotation_changes_character_pose(self):
        palette = get_palette("bright")
        a = np.zeros((360, 640, 3), np.uint8)
        b = np.zeros((360, 640, 3), np.uint8)
        track = CharacterTrack([{"frame": 0}])
        tilted = CharacterTrack([{"frame": 0, "torso_rotation": 14}])
        render_character_at_frame(a, palette, character_spec(), track, 0)
        render_character_at_frame(b, palette, character_spec(), tilted, 0)
        self.assertFalse(np.array_equal(a, b))

    def test_auto_blink_changes_rendered_character(self):
        palette = get_palette("bright")
        open_frame = np.zeros((360, 640, 3), np.uint8)
        blink_frame = np.zeros((360, 640, 3), np.uint8)
        track = CharacterTrack([{"frame": 0}])
        blink = AutoBlinkTrack(fps=10, interval_seconds=1,
                               duration_seconds=.2)
        render_character_at_frame(open_frame, palette, character_spec(),
                                  track, 3, auto_blink=blink)
        render_character_at_frame(blink_frame, palette, character_spec(),
                                  track, 0, auto_blink=blink)
        self.assertFalse(np.array_equal(open_frame, blink_frame))

    def test_authored_blink_key_overrides_automatic_cycle(self):
        palette = get_palette("bright")
        authored_open = np.zeros((360, 640, 3), np.uint8)
        authored_closed = np.zeros((360, 640, 3), np.uint8)
        blink = AutoBlinkTrack(fps=10, interval_seconds=1,
                               duration_seconds=.2)
        open_track = CharacterTrack([{"frame": 0, "blink": False}])
        closed_track = CharacterTrack([{"frame": 0, "blink": True}])
        render_character_at_frame(authored_open, palette, character_spec(),
                                  open_track, 0, auto_blink=blink)
        render_character_at_frame(authored_closed, palette, character_spec(),
                                  closed_track, 0, auto_blink=blink)
        self.assertFalse(np.array_equal(authored_open, authored_closed))

    def test_blink_and_gaze_reject_non_finite_parameters(self):
        with self.assertRaises(ValueError):
            AutoBlinkTrack(interval_seconds=float("nan"))
        with self.assertRaises(ValueError):
            gaze_towards((0, 0), (1, 1), max_x=float("inf"))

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

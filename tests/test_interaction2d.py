import unittest

from lp.interaction2d import (PropInteractionTrack, evaluate_prop_for_character,
                              evaluate_prop_between_characters)
from lp.animation2d import CharacterTrack
from lp.character2d import character_spec


class TestPropInteractionTrack(unittest.TestCase):
    def test_free_prop_interpolates_position_and_rotation(self):
        track = PropInteractionTrack([
            {"frame": 0, "x": 10, "y": 20, "rotation": 0},
            {"frame": 10, "x": 30, "y": 40, "rotation": 90},
        ])
        pose = track.evaluate(5)
        self.assertAlmostEqual(pose["x"], 20)
        self.assertAlmostEqual(pose["y"], 30)
        self.assertAlmostEqual(pose["rotation"], 45)
        self.assertIsNone(pose["attachment"])

    def test_prop_follows_hand_with_offset(self):
        track = PropInteractionTrack([
            {"frame": 0, "x": 100, "y": 80, "attachment": "left_hand",
             "offset": [12, -5]},
        ])
        pose = track.evaluate(0, {"left_hand": [200, 150]})
        self.assertEqual((pose["x"], pose["y"]), (212, 145))
        self.assertEqual(pose["attachment"], "left_hand")

    def test_missing_attached_hand_is_rejected(self):
        track = PropInteractionTrack([
            {"frame": 0, "x": 0, "y": 0, "attachment": "right_hand"},
        ])
        with self.assertRaises(ValueError):
            track.evaluate(0)

    def test_attachment_switches_at_keyframe_midpoint(self):
        track = PropInteractionTrack([
            {"frame": 0, "x": 0, "y": 0},
            {"frame": 10, "x": 10, "y": 10, "attachment": "right_hand",
             "offset": [0, 0]},
        ])
        self.assertIsNone(track.evaluate(4)["attachment"])
        pose = track.evaluate(8, {"right_hand": [50, 60]})
        self.assertEqual((pose["x"], pose["y"]), (50, 60))

    def test_prop_attachment_uses_animated_character_hand(self):
        prop = PropInteractionTrack([
            {"frame": 0, "x": 0, "y": 0,
             "attachment": "right_hand", "offset": [10, -5]},
            {"frame": 10, "x": 0, "y": 0,
             "attachment": "right_hand", "offset": [10, -5]},
        ])
        character = CharacterTrack([
            {"frame": 0, "right_arm": 0, "right_elbow": 0},
            {"frame": 10, "right_arm": -30, "right_elbow": 15},
        ])
        first = evaluate_prop_for_character(
            prop, 0, character_spec(), character, frame_size=(640, 360))
        later = evaluate_prop_for_character(
            prop, 10, character_spec(), character, frame_size=(640, 360))
        self.assertNotEqual((first["x"], first["y"]),
                            (later["x"], later["y"]))
        self.assertEqual(first["attachment"], "right_hand")
        self.assertEqual(later["attachment"], "right_hand")


    def test_prop_handoff_between_two_animated_characters(self):
        giver = CharacterTrack([
            {"frame": 0, "right_arm": -5, "right_elbow": 5},
            {"frame": 20, "right_arm": -35, "right_elbow": 20},
        ])
        receiver = CharacterTrack([
            {"frame": 0, "left_arm": 35, "left_elbow": -10},
            {"frame": 20, "left_arm": 5, "left_elbow": -25},
        ])
        prop = PropInteractionTrack([
            {"frame": 0, "x": 0, "y": 0,
             "attachment": "giver_right_hand", "offset": [4, -2]},
            {"frame": 20, "x": 0, "y": 0,
             "attachment": "receiver_left_hand", "offset": [4, -2]},
        ])
        first = evaluate_prop_between_characters(
            prop, 0, character_spec(), giver, character_spec(), receiver,
            frame_size=(640, 360))
        last = evaluate_prop_between_characters(
            prop, 20, character_spec(), giver, character_spec(), receiver,
            frame_size=(640, 360))
        self.assertEqual(first["attachment"], "giver_right_hand")
        self.assertEqual(last["attachment"], "receiver_left_hand")
        self.assertNotEqual((first["x"], first["y"]), (last["x"], last["y"]))

    def test_handoff_attachment_changes_at_midpoint(self):
        giver = CharacterTrack([{"frame": 0}, {"frame": 20}])
        receiver = CharacterTrack([{"frame": 0}, {"frame": 20}])
        prop = PropInteractionTrack([
            {"frame": 0, "x": 0, "y": 0,
             "attachment": "giver_right_hand"},
            {"frame": 20, "x": 0, "y": 0,
             "attachment": "receiver_left_hand"},
        ])
        before = evaluate_prop_between_characters(
            prop, 9, character_spec(), giver, character_spec(), receiver)
        after = evaluate_prop_between_characters(
            prop, 11, character_spec(), giver, character_spec(), receiver)
        self.assertEqual(before["attachment"], "giver_right_hand")
        self.assertEqual(after["attachment"], "receiver_left_hand")

    def test_unknown_actor_hand_attachment_is_rejected(self):
        with self.assertRaises(ValueError):
            PropInteractionTrack([
                {"frame": 0, "x": 0, "y": 0,
                 "attachment": "third_actor_right_hand"},
            ])

    def test_invalid_keyframes_are_rejected(self):
        with self.assertRaises(ValueError):
            PropInteractionTrack([{"frame": -1, "x": 0, "y": 0}])
        with self.assertRaises(ValueError):
            PropInteractionTrack([{"frame": 0, "x": float("nan"), "y": 0}])
        with self.assertRaises(ValueError):
            PropInteractionTrack([
                {"frame": 0, "x": 0, "y": 0},
                {"frame": 0, "x": 1, "y": 1},
            ])


if __name__ == "__main__":
    unittest.main()

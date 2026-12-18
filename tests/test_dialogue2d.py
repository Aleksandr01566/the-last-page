import unittest
import numpy as np

from lp.dialogue2d import DialogueTrack
from lp.animation2d import CharacterTrack, render_character_at_frame
from lp.character2d import character_spec
from lp.style2d import get_palette


class TestDialogueTrack(unittest.TestCase):
    def test_samples_visemes_and_silence_by_time(self):
        dialogue = DialogueTrack([
            {"start": 0.0, "duration": 0.10, "viseme": "M"},
            {"start": 0.15, "duration": 0.20, "viseme": "A"},
        ], fps=20)
        self.assertEqual(dialogue.viseme_at_frame(0), "M")
        self.assertEqual(dialogue.viseme_at_frame(2), "M")
        self.assertEqual(dialogue.viseme_at_frame(3), "rest")
        self.assertEqual(dialogue.viseme_at_frame(4), "A")
        self.assertEqual(dialogue.viseme_at_frame(7), "A")
        self.assertEqual(dialogue.viseme_at_frame(8), "rest")

    def test_rejects_invalid_or_overlapping_cues(self):
        with self.assertRaises(ValueError):
            DialogueTrack([{"start": 0, "duration": 0, "viseme": "A"}])
        with self.assertRaises(ValueError):
            DialogueTrack([{"start": 0, "duration": 1, "viseme": "A"},
                           {"start": .5, "duration": .2, "viseme": "O"}])
        with self.assertRaises(ValueError):
            DialogueTrack([{"start": 0, "duration": 1, "viseme": "XYZ"}])

    def test_dialogue_overrides_pose_viseme_in_render(self):
        palette = get_palette("bright")
        a = np.zeros((360, 640, 3), np.uint8)
        b = np.zeros((360, 640, 3), np.uint8)
        pose = CharacterTrack([{"frame": 0, "viseme": "M"}])
        dialogue = DialogueTrack([{"start": 0, "duration": 1, "viseme": "O"}])
        render_character_at_frame(a, palette, character_spec(), pose, 0)
        render_character_at_frame(b, palette, character_spec(), pose, 0,
                                  dialogue=dialogue)
        self.assertFalse(np.array_equal(a, b))


if __name__ == "__main__":
    unittest.main()

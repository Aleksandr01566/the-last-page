import unittest
import numpy as np
from lp.character2d import (character_spec, character_hand_positions, arm_ik_for_scene_target, draw_character_cel,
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


    def test_head_body_shapes_and_accessories_change_design(self):
        palette = get_palette("playful")
        base = draw_character_cel(character_spec(), palette)
        variants = [
            character_spec(head_shape="oval"),
            character_spec(head_shape="square", body_shape="square",
                           headwear="cap", face_accessory="glasses"),
            character_spec(body_shape="round", accessory="bowtie",
                           face_accessory="monocle", headwear="beanie"),
        ]
        for spec in variants:
            image = draw_character_cel(spec, palette)
            self.assertFalse(np.array_equal(base, image))

    def test_storybook_design_profile_and_pear_head_render(self):
        palette = get_palette("warm")
        storybook = draw_character_cel(character_spec(
            design_style="storybook", head_shape="pear"), palette)
        classic = draw_character_cel(character_spec(
            design_style="classic", head_shape="round"), palette)
        self.assertEqual(storybook.shape, classic.shape)
        self.assertFalse(np.array_equal(storybook, classic))

    def test_unknown_design_style_is_rejected(self):
        with self.assertRaises(ValueError):
            draw_character_cel(character_spec(design_style="anime"),
                                get_palette("warm"))

    def test_invalid_character_shape_and_accessory_are_rejected(self):
        palette = get_palette("playful")
        for spec in (character_spec(head_shape="triangle"),
                     character_spec(body_shape="triangle"),
                     character_spec(headwear="helmet"),
                     character_spec(face_accessory="visor")):
            with self.assertRaises(ValueError):
                draw_character_cel(spec, palette)

    def test_invalid_expression_is_rejected(self):
        with self.assertRaises(ValueError):
            draw_character_cel(character_spec(), get_palette("bright"), "confused")

    def test_render_character_composites_to_frame(self):
        frame = np.zeros((360, 640, 3), np.uint8)
        render_character(frame, get_palette("warm"), character_spec(), "happy")
        self.assertGreater(np.count_nonzero(frame), 1000)


    def test_two_bone_arm_ik_reaches_scene_target(self):
        spec = character_spec()
        center, scale, size = (0.5, 0.60), 0.58, (960, 540)
        width, height = size
        cel_width = int(width*scale)
        cel_height = int(cel_width*700/600)
        left, top = width*center[0]-cel_width/2, height*center[1]-cel_height/2
        target = (left+350*cel_width/600, top+500*cel_height/700)
        channels = arm_ik_for_scene_target(
            "right", target, spec=spec, center=center, scale=scale,
            frame_size=size)
        hands = character_hand_positions(
            spec, pose=channels, center=center, scale=scale, frame_size=size)
        self.assertAlmostEqual(hands["right_hand"][0], target[0], places=3)
        self.assertAlmostEqual(hands["right_hand"][1], target[1], places=3)

    def test_arm_ik_rejects_invalid_side_and_bend(self):
        with self.assertRaises(ValueError):
            arm_ik_for_scene_target("middle", (100, 100))
        with self.assertRaises(ValueError):
            arm_ik_for_scene_target("left", (100, 100), bend=0)

    def test_hand_positions_follow_arm_pose(self):
        base = character_hand_positions(character_spec(), frame_size=(640, 360))
        moved = character_hand_positions(
            character_spec(),
            pose={"right_arm": -35, "right_elbow": 20},
            frame_size=(640, 360))
        self.assertNotEqual(base["right_hand"], moved["right_hand"])
        self.assertEqual(base["left_hand"], moved["left_hand"])

    def test_hand_positions_follow_torso_and_bob(self):
        base = character_hand_positions(character_spec(), frame_size=(640, 360))
        leaned = character_hand_positions(
            character_spec(), pose={"torso_rotation": 12, "bob": 10},
            frame_size=(640, 360))
        self.assertNotEqual(base["left_hand"], leaned["left_hand"])
        self.assertGreater(leaned["left_hand"][1], base["left_hand"][1])

    def test_hand_positions_match_character_placement(self):
        centered = character_hand_positions(
            character_spec(), center=(0.5, 0.5), scale=0.5,
            frame_size=(800, 600))
        shifted = character_hand_positions(
            character_spec(), center=(0.6, 0.4), scale=0.5,
            frame_size=(800, 600))
        self.assertAlmostEqual(shifted["right_hand"][0] -
                               centered["right_hand"][0], 80)
        self.assertAlmostEqual(shifted["right_hand"][1] -
                               centered["right_hand"][1], -60)

    def test_reported_hand_centers_match_visible_rendered_hands(self):
        palette = get_palette("playful")
        spec = character_spec(skin_color="#ffccaa")
        pose = {"left_arm": -18, "left_elbow": 24,
                "right_arm": 22, "right_elbow": -16,
                "torso_rotation": 11, "bob": 7}
        frame = np.zeros((700, 600, 3), dtype=np.uint8)
        render_character(frame, palette, spec, center=(0.5, 0.5),
                         scale=1.0, pose=pose)
        hands = character_hand_positions(
            spec, pose=pose, center=(0.5, 0.5), scale=1.0,
            frame_size=(600, 700))
        for point in hands.values():
            x, y = int(round(point[0])), int(round(point[1]))
            self.assertTrue(np.all(frame[y, x] == (255, 204, 170)),
                            msg="reported hand center must coincide with the visible hand")

    def test_invalid_frame_is_rejected(self):
        with self.assertRaises(ValueError):
            render_character(np.zeros((10, 10), np.uint8), get_palette("bright"))


if __name__ == "__main__":
    unittest.main()

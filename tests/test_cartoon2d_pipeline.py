import unittest

from tools.render_cartoon2d import load_project, render_frame, _camera_at_frame


class Cartoon2DPipelineTests(unittest.TestCase):
    def test_sample_project_renders_rgb_frames(self):
        project = load_project("examples/cartoon_short.json")
        frame = render_frame(project, 36)
        self.assertEqual(frame.shape, (540, 960, 3))
        self.assertEqual(frame.dtype.name, "uint8")
        self.assertGreater(int(frame.max()), 0)
        self.assertEqual(len(project["actors"]), 2)
        self.assertEqual(len(project["props"]), 1)


    def test_camera_keyframes_interpolate_scene_camera(self):
        project = load_project("examples/cartoon_short.json")
        start = _camera_at_frame(project, 0)
        middle = _camera_at_frame(project, 72)
        end = _camera_at_frame(project, 143)
        self.assertNotEqual(float(start.eye[0]), float(end.eye[0]))
        self.assertGreater(float(middle.f), float(start.f))
        self.assertLess(float(middle.f), float(end.f))


    def test_multi_shot_playlist_concatenates_scene_projects(self):
        import json
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            first = {"width": 320, "height": 180, "fps": 24, "frames": 2,
                     "background": "#ff0000"}
            second = {"width": 320, "height": 180, "fps": 24, "frames": 3,
                      "background": "#0000ff"}
            (root / "one.json").write_text(json.dumps(first), encoding="utf-8")
            (root / "two.json").write_text(json.dumps(second), encoding="utf-8")
            playlist = {"shots": [{"project": "one.json"}, {"project": "two.json"}]}
            (root / "playlist.json").write_text(json.dumps(playlist), encoding="utf-8")
            project = load_project(root / "playlist.json")
            self.assertEqual(project["frames"], 5)
            self.assertEqual(len(project["shots"]), 2)
            self.assertEqual(render_frame(project, 4).shape, (180, 320, 3))
            with self.assertRaises(ValueError):
                render_frame(project, 5)

    def test_custom_background_plate_is_loaded_from_project_folder(self):
        import json
        import tempfile
        from pathlib import Path
        import cv2
        import numpy as np
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            plate = np.zeros((180, 320, 3), dtype=np.uint8)
            plate[:] = (20, 120, 220)
            cv2.imwrite(str(root / "plate.png"), plate)
            data = {"width": 320, "height": 180, "fps": 24, "frames": 1,
                    "background_layers": [{"image": "plate.png", "depth": 16}]}
            (root / "scene.json").write_text(json.dumps(data), encoding="utf-8")
            project = load_project(root / "scene.json")
            self.assertEqual(len(project["stage"].layers), 1)
            self.assertEqual(render_frame(project, 0).shape, (180, 320, 3))


    def test_optional_audio_track_is_resolved_and_validated(self):
        import json
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "music.wav").write_bytes(b"placeholder")
            data = {"width": 320, "height": 180, "fps": 24, "frames": 24,
                    "audio": {"file": "music.wav", "volume": 0.65,
                              "start_seconds": 1.25}}
            (root / "scene.json").write_text(json.dumps(data), encoding="utf-8")
            project = load_project(root / "scene.json")
            self.assertEqual(project["audio"]["volume"], 0.65)
            self.assertEqual(project["audio"]["start_seconds"], 1.25)
            self.assertEqual(project["audio"]["file"], str((root / "music.wav").resolve()))


    def test_scene_space_hand_targets_drive_character_ik(self):
        import json
        import tempfile
        from pathlib import Path
        data = {
            "width": 320, "height": 180, "fps": 24, "frames": 2,
            "actors": [{
                "id": "actor", "center": [0.5, 0.6], "scale": 0.58,
                "keyframes": [
                    {"frame": 0, "right_hand_target_x": 175,
                     "right_hand_target_y": 125},
                    {"frame": 1, "right_hand_target_x": 185,
                     "right_hand_target_y": 120}
                ]
            }]
        }
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "ik.json"
            path.write_text(json.dumps(data), encoding="utf-8")
            project = load_project(path)
            frame = render_frame(project, 1)
            self.assertEqual(frame.shape, (180, 320, 3))

    def test_world_anchored_actor_moves_with_camera_projection(self):
        import json
        import tempfile
        from pathlib import Path
        import numpy as np
        data = {
            "width": 320, "height": 180, "fps": 24, "frames": 2,
            "camera_keyframes": [
                {"frame": 0, "eye": [0, -8, 3], "target": [0, 8, 3], "focal": 180},
                {"frame": 1, "eye": [2, -8, 3], "target": [2, 8, 3], "focal": 180}
            ],
            "actors": [{
                "id": "world_actor", "world_position": [0, 4, 0],
                "world_height": 4.5, "keyframes": [{"frame": 0}, {"frame": 1}]
            }]
        }
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "world.json"
            path.write_text(json.dumps(data), encoding="utf-8")
            project = load_project(path)
            first = render_frame(project, 0)
            second = render_frame(project, 1)
            self.assertGreater(int(np.abs(first.astype(int)-second.astype(int)).sum()), 1000)

    def test_invalid_frame_dimensions_are_rejected(self):
        import json
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "bad.json"
            path.write_text(json.dumps({"width": 100, "height": 100}), encoding="utf-8")
            with self.assertRaises(ValueError):
                load_project(path)

    def test_missing_handoff_actor_is_reported(self):
        import json
        import tempfile
        from pathlib import Path
        data = {
            "width": 320, "height": 180, "fps": 24, "frames": 1,
            "actors": [{"id": "a", "keyframes": [{"frame": 0}]}],
            "props": [{"id": "p", "giver": "missing", "receiver": "a",
                       "keyframes": [{"frame": 0, "x": 0, "y": 0,
                                      "attachment": "giver_right_hand"}]}]
        }
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "bad.json"
            path.write_text(json.dumps(data), encoding="utf-8")
            project = load_project(path)
            with self.assertRaises(KeyError):
                render_frame(project, 0)


if __name__ == "__main__":
    unittest.main()

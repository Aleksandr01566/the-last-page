import unittest
from lp3d.scene_io import scene_from_dict, load_scene
from lp3d.raster import render
class SceneIOTests(unittest.TestCase):
    def test_loads_editable_scene_dict(self):
        scene=scene_from_dict({"width":320,"height":180,"fps":25,"frames":12,
            "objects":[{"name":"hero","primitive":"sphere","position":[1,2,3],"keyframes":{"0":{"position":[1,2,3]},"10":{"position":[2,2,3]}}}]})
        self.assertEqual((scene.width,scene.height,scene.fps,scene.frames),(320,180,25,12))
        self.assertEqual(scene.objects[0].name,"hero")
        self.assertAlmostEqual(float(scene.objects[0].transform_at(5)[0][0]),1.5)
    def test_camera_keyframes_are_interpolated(self):
        scene=scene_from_dict({"camera":{"position":[0,-5,2],"target":[0,0,0],"keyframes":{"0":{"position":[0,-5,2]},"10":{"position":[2,-5,2]}}}})
        position,_,_=scene.camera.transform_at(5)
        self.assertAlmostEqual(float(position[0]),1.0,places=5)

    def test_generic_character_scene_is_default_quality_fixture(self):
        scene = load_scene("examples/generic_character_3d.json")
        names = {obj.name for obj in scene.objects}
        self.assertIn("character_head", names)
        self.assertIn("character_body", names)
        self.assertNotIn("fox head", names)
        frame = render(scene, 24)
        self.assertEqual(frame.shape, (scene.height, scene.width, 3))
        self.assertGreater(int(frame.max()), 0)

    def test_unknown_primitive_is_rejected(self):
        with self.assertRaises(ValueError): scene_from_dict({"objects":[{"primitive":"unknown"}]})
if __name__=="__main__": unittest.main()

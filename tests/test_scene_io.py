import unittest
from lp3d.scene_io import scene_from_dict
class SceneIOTests(unittest.TestCase):
    def test_loads_editable_scene_dict(self):
        scene=scene_from_dict({"width":320,"height":180,"fps":25,"frames":12,
            "objects":[{"name":"hero","primitive":"sphere","position":[1,2,3],"keyframes":{"0":{"position":[1,2,3]},"10":{"position":[2,2,3]}}}]})
        self.assertEqual((scene.width,scene.height,scene.fps,scene.frames),(320,180,25,12))
        self.assertEqual(scene.objects[0].name,"hero")
        self.assertAlmostEqual(float(scene.objects[0].transform_at(5)[0][0]),1.5)
    def test_unknown_primitive_is_rejected(self):
        with self.assertRaises(ValueError): scene_from_dict({"objects":[{"primitive":"unknown"}]})
if __name__=="__main__": unittest.main()

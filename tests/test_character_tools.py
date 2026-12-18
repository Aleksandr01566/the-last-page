import unittest
import numpy as np
from lp3d import Bone,SkeletalRig,MorphTarget,apply_morphs,Timeline,STYLES,get_style,Scene,Object3D,uv_sphere
class CharacterToolsTests(unittest.TestCase):
    def test_skeletal_translation(self):
        vertices=np.array([[0,0,0],[1,0,0]],np.float32)
        bone=Bone("root",poses={0:{"translation":(0,0,0)},10:{"translation":(0,0,1)}})
        rig=SkeletalRig([bone],np.ones((2,1),np.float32))
        moved=rig.deform(vertices,10)
        np.testing.assert_allclose(moved[:,2],[1,1],atol=1e-5)
    def test_child_bone_follows_parent_rotation(self):
        vertices=np.array([[1,0,0]],np.float32)
        bones=[Bone("root",bind_translation=(0,0,0),poses={0:{"rotation":(0,0,0)},10:{"rotation":(0,0,np.pi/2)}}),Bone("tip",parent="root",bind_translation=(1,0,0))]
        rig=SkeletalRig(bones,np.array([[0,1]],np.float32))
        moved=rig.deform(vertices,10)
        np.testing.assert_allclose(moved[0,:2],[0,1],atol=1e-4)
    def test_morph_target(self):
        v=np.zeros((2,3),np.float32); d=np.ones((2,3),np.float32)
        out=apply_morphs(v,[MorphTarget("smile",d)],{"smile":0.5})
        np.testing.assert_allclose(out,0.5)
    def test_object_morph_keyframes(self):
        mesh=uv_sphere()
        delta=np.zeros_like(mesh.vertices); delta[:,2]=0.1
        obj=Object3D(mesh,morph_targets=[MorphTarget("blink",delta)],morph_keyframes={0:{"blink":0},10:{"blink":1}})
        np.testing.assert_allclose(obj.vertices_at(0),mesh.vertices)
        self.assertAlmostEqual(float(obj.vertices_at(10)[0,2]-mesh.vertices[0,2]),0.1,places=5)
    def test_timeline(self):
        timeline=Timeline(24).add("intro",24,lambda:None).add("main",48,lambda:None)
        self.assertEqual(timeline.frames,72); self.assertEqual(timeline.locate(30)[0].name,"main")
    def test_style_profiles_keep_anime_separate(self):
        self.assertIsNone(STYLES["Anime"])
        self.assertEqual(get_style("Cartoon 3D").name,"Cartoon 3D")
if __name__=="__main__": unittest.main()

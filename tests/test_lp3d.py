import unittest
import numpy as np
from lp3d import Scene,Camera,Object3D,box,uv_sphere
from lp3d.raster import render
class RendererTests(unittest.TestCase):
    def test_mesh_indices(self):
        for mesh in (box(),uv_sphere()):
            self.assertGreater(len(mesh.vertices),0); self.assertGreater(len(mesh.faces),0)
            self.assertGreaterEqual(int(mesh.faces.min()),0); self.assertLess(int(mesh.faces.max()),len(mesh.vertices))
    def test_render_shape_and_pixels(self):
        scene=Scene(width=160,height=90,camera=Camera(position=(3,-5,2),target=(0,0,0)))
        scene.add(Object3D(box(),name="cube")); image=render(scene)
        self.assertEqual(image.shape,(90,160,3)); self.assertEqual(image.dtype,np.uint8)
        self.assertGreater(int(image.std()),0)
if __name__=="__main__": unittest.main()

"""Original procedural fox-like character test scene."""
from lp3d import Scene,Camera,Light,Object3D,uv_sphere,box
def build_scene(width=640,height=360,fps=24,frames=96):
    s=Scene(width=width,height=height,fps=fps,frames=frames,background=(0.48,0.68,0.82),
        camera=Camera(position=(4,-8,3.2),target=(0,0,1.05),fov=38),
        light=Light(direction=(-0.5,-0.7,-1),intensity=0.95,ambient=0.48))
    s.add(Object3D(box((8,8,0.25),(0.28,0.55,0.30),"ground"),position=(0,0,-0.18),name="ground"))
    s.add(Object3D(uv_sphere(1,18,28,(0.88,0.42,0.16),"body"),position=(0,0,1.0),scale=(0.78,0.48,0.58),name="body"))
    s.add(Object3D(uv_sphere(1,20,32,(0.95,0.57,0.25),"head"),position=(0,-0.35,1.68),scale=(0.58,0.52,0.55),name="head",
        keyframes={0:{"rotation":(0,0,-0.12)},frames//2:{"rotation":(0,0,0.12)},frames-1:{"rotation":(0,0,-0.12)}}))
    for x in (-0.34,0.34):
        s.add(Object3D(uv_sphere(1,12,16,(0.76,0.25,0.12),"ear"),position=(x,-0.25,2.13),scale=(0.18,0.16,0.42),name="ear"))
    s.add(Object3D(uv_sphere(1,12,20,(0.96,0.82,0.62),"muzzle"),position=(0,-0.79,1.52),scale=(0.34,0.22,0.22),name="muzzle"))
    for x in (-0.22,0.22):
        s.add(Object3D(uv_sphere(1,10,14,(0.07,0.06,0.08),"eye"),position=(x,-0.82,1.79),scale=(0.055,0.04,0.075),name="eye"))
    s.add(Object3D(uv_sphere(1,16,24,(0.93,0.78,0.62),"tail"),position=(0.63,0.35,1.05),scale=(0.62,0.24,0.25),name="tail",
        keyframes={0:{"rotation":(0,0.2,0)},frames-1:{"rotation":(0,-0.35,0)}}))
    for i,x in enumerate((-2.2,2.2)):
        s.add(Object3D(uv_sphere(1,12,18,(0.16,0.38,0.27),"tree"),position=(x,1.5,1.2),scale=(0.8,0.8,1.4),name="tree"+str(i)))
    return s

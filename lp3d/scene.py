"""Scene graph, transforms and optional character deformation."""
from dataclasses import dataclass,field
import numpy as np
from .rig import apply_morphs

def _v3(v): return np.asarray(v,dtype=np.float32)
@dataclass
class Camera:
    position: tuple=(0,-8,3)
    target: tuple=(0,0,1)
    fov: float=42.0
    near: float=0.1
    far: float=100.0
    keyframes: dict=field(default_factory=dict)
    def transform_at(self,frame):
        if not self.keyframes: return np.asarray(self.position,np.float32),np.asarray(self.target,np.float32),float(self.fov)
        keys=sorted(self.keyframes)
        if frame<=keys[0]: lo=hi=keys[0]; t=0.0
        elif frame>=keys[-1]: lo=hi=keys[-1]; t=0.0
        else:
            lo=max(k for k in keys if k<=frame); hi=min(k for k in keys if k>=frame); t=(frame-lo)/(hi-lo)
        a=self.keyframes[lo]; b=self.keyframes[hi]
        def mix(key,base):
            x=np.asarray(a.get(key,base),np.float32); y=np.asarray(b.get(key,base),np.float32)
            return x*(1-t)+y*t
        return mix("position",self.position),mix("target",self.target),float(mix("fov",(self.fov,))[0])
@dataclass
class Light:
    direction: tuple=(-0.4,-0.6,-1.0)
    color: tuple=(1.0,0.94,0.82)
    intensity: float=1.0
    ambient: float=0.38
@dataclass
class Object3D:
    mesh: object
    position: tuple=(0,0,0)
    rotation: tuple=(0,0,0)
    scale: tuple=(1,1,1)
    name: str="object"
    keyframes: dict=field(default_factory=dict)
    rig: object=None
    morph_targets: list=field(default_factory=list)
    morph_keyframes: dict=field(default_factory=dict)
    def transform_at(self,frame):
        p=_v3(self.position); r=_v3(self.rotation); s=_v3(self.scale)
        if not self.keyframes: return p,r,s
        keys=sorted(self.keyframes)
        if frame<=keys[0]: k0=k1=keys[0]; t=0
        elif frame>=keys[-1]: k0=k1=keys[-1]; t=0
        else:
            k0=max(k for k in keys if k<=frame); k1=min(k for k in keys if k>=frame); t=(frame-k0)/(k1-k0)
        a=self.keyframes[k0]; b=self.keyframes[k1]
        def mix(key,base):
            x=_v3(a.get(key,base)); y=_v3(b.get(key,base)); return x*(1-t)+y*t
        return mix("position",p),mix("rotation",r),mix("scale",s)
    def vertices_at(self,frame):
        vertices=self.mesh.vertices
        if self.rig is not None: vertices=self.rig.deform(vertices,frame)
        if self.morph_targets:
            weights={}
            keys=sorted(self.morph_keyframes)
            if keys:
                if frame<=keys[0]: weights=self.morph_keyframes[keys[0]]
                elif frame>=keys[-1]: weights=self.morph_keyframes[keys[-1]]
                else:
                    lo=max(k for k in keys if k<=frame); hi=min(k for k in keys if k>=frame)
                    t=(frame-lo)/(hi-lo)
                    names=set(self.morph_keyframes[lo])|set(self.morph_keyframes[hi])
                    weights={n:float(self.morph_keyframes[lo].get(n,0))*(1-t)+float(self.morph_keyframes[hi].get(n,0))*t for n in names}
            vertices=apply_morphs(vertices,self.morph_targets,weights)
        return vertices
@dataclass
class Scene:
    objects: list=field(default_factory=list)
    camera: Camera=field(default_factory=Camera)
    light: Light=field(default_factory=Light)
    background: tuple=(0.12,0.16,0.24)
    width: int=640
    height: int=360
    fps: int=24
    frames: int=120
    def add(self,obj):
        self.objects.append(obj); return obj

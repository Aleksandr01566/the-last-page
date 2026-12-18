"""Lightweight skeletal deformation and facial morph targets for stylized characters."""
from dataclasses import dataclass, field
import numpy as np

def _transform(translation, rotation):
    x,y,z=rotation; cx,sx=np.cos(x),np.sin(x); cy,sy=np.cos(y),np.sin(y); cz,sz=np.cos(z)
    rx=np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]],np.float32)
    ry=np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]],np.float32)
    rz=np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]],np.float32)
    m=np.eye(4,dtype=np.float32); m[:3,:3]=rz@ry@rx; m[:3,3]=translation
    return m

@dataclass
class Bone:
    name: str
    parent: str|None=None
    bind_translation: tuple=(0,0,0)
    bind_rotation: tuple=(0,0,0)
    poses: dict=field(default_factory=dict)

class SkeletalRig:
    """Linear-blend skinning. Weights are [vertex,bone] and must sum to one."""
    def __init__(self,bones,weights):
        self.bones=list(bones); self.names=[b.name for b in self.bones]
        if len(set(self.names))!=len(self.names): raise ValueError("Bone names must be unique")
        self.index={n:i for i,n in enumerate(self.names)}
        self.weights=np.asarray(weights,dtype=np.float32)
        if self.weights.ndim!=2 or self.weights.shape[1]!=len(self.bones): raise ValueError("Weights shape must be [vertices,bones]")
        if np.any(self.weights<0): raise ValueError("Skin weights cannot be negative")
        sums=self.weights.sum(axis=1)
        if np.any(sums<=1e-8): raise ValueError("Every vertex needs at least one influence")
        self.weights/=sums[:,None]
        for b in self.bones:
            if b.parent is not None and b.parent not in self.index: raise ValueError("Unknown parent bone: "+b.parent)
    def deform(self,vertices,frame):
        v=np.asarray(vertices,dtype=np.float32)
        if len(v)!=len(self.weights): raise ValueError("Rig weights do not match mesh vertex count")
        worlds={}
        def world(i,stack=()):
            bone=self.bones[i]
            if i in stack: raise ValueError("Bone hierarchy contains a cycle")
            keys=sorted(bone.poses)
            pose={}
            if keys:
                if frame<=keys[0]: pose=bone.poses[keys[0]]
                elif frame>=keys[-1]: pose=bone.poses[keys[-1]]
                else:
                    lo=max(k for k in keys if k<=frame); hi=min(k for k in keys if k>=frame); t=(frame-lo)/(hi-lo)
                    pose={k:(np.asarray(bone.poses[lo].get(k,(0,0,0)),np.float32)*(1-t)+np.asarray(bone.poses[hi].get(k,(0,0,0)),np.float32)*t) for k in ("translation","rotation")}
            tr=pose.get("translation",bone.bind_translation); rot=pose.get("rotation",bone.bind_rotation)
            local=_transform(tr,rot)
            result=world(self.index[bone.parent],stack+(i,))@local if bone.parent else local
            worlds[i]=result
            return result
        result=np.zeros_like(v)
        homogeneous=np.concatenate((v,np.ones((len(v),1),np.float32)),axis=1)
        for i,b in enumerate(self.bones):
            mat=world(i) @ np.linalg.inv(_transform(b.bind_translation,b.bind_rotation))
            moved=(homogeneous@mat.T)[:,:3]
            result+=moved*self.weights[:,i,None]
        return result

@dataclass
class MorphTarget:
    name: str
    delta: np.ndarray
    def __post_init__(self): self.delta=np.asarray(self.delta,dtype=np.float32)
def apply_morphs(vertices,targets,weights):
    out=np.asarray(vertices,dtype=np.float32).copy()
    for target in targets:
        amount=float(weights.get(target.name,0.0))
        if amount: 
            if target.delta.shape!=out.shape: raise ValueError("Morph target shape mismatch: "+target.name)
            out+=target.delta*amount
    return out

"""Lightweight hierarchical skeletal deformation and facial morph targets."""
from dataclasses import dataclass,field
import numpy as np
def _transform(translation,rotation):
    x,y,z=rotation; cx,sx=np.cos(x),np.sin(x); cy,sy=np.cos(y),np.sin(y); cz,sz=np.cos(z),np.sin(z)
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
    """Linear-blend skinning; weights are [vertex,bone] and are normalized."""
    def __init__(self,bones,weights):
        self.bones=list(bones); self.names=[b.name for b in self.bones]
        if not self.bones: raise ValueError("A rig needs at least one bone")
        if len(set(self.names))!=len(self.names): raise ValueError("Bone names must be unique")
        self.index={n:i for i,n in enumerate(self.names)}
        self.weights=np.asarray(weights,dtype=np.float32).copy()
        if self.weights.ndim!=2 or self.weights.shape[1]!=len(self.bones): raise ValueError("Weights shape must be [vertices,bones]")
        if not np.all(np.isfinite(self.weights)) or np.any(self.weights<0): raise ValueError("Skin weights must be finite and non-negative")
        sums=self.weights.sum(axis=1)
        if np.any(sums<=1e-8): raise ValueError("Every vertex needs at least one influence")
        self.weights/=sums[:,None]
        for b in self.bones:
            if b.parent is not None and b.parent not in self.index: raise ValueError("Unknown parent bone: "+b.parent)
        self._validate_hierarchy()
    def _validate_hierarchy(self):
        done=set(); active=set()
        def visit(i):
            if i in active: raise ValueError("Bone hierarchy contains a cycle")
            if i in done: return
            active.add(i); parent=self.bones[i].parent
            if parent is not None: visit(self.index[parent])
            active.remove(i); done.add(i)
        for i in range(len(self.bones)): visit(i)
    def _matrices(self,frame=None):
        cache={}
        def matrix(i):
            if i in cache: return cache[i]
            b=self.bones[i]
            if frame is None: tr,rot=b.bind_translation,b.bind_rotation
            else:
                keys=sorted(b.poses); pose={}
                if keys:
                    if frame<=keys[0]: pose=b.poses[keys[0]]
                    elif frame>=keys[-1]: pose=b.poses[keys[-1]]
                    else:
                        lo=max(k for k in keys if k<=frame); hi=min(k for k in keys if k>=frame); t=(frame-lo)/(hi-lo)
                        pose={key:np.asarray(b.poses[lo].get(key,base),np.float32)*(1-t)+np.asarray(b.poses[hi].get(key,base),np.float32)*t for key,base in (("translation",b.bind_translation),("rotation",b.bind_rotation))}
                tr=pose.get("translation",b.bind_translation); rot=pose.get("rotation",b.bind_rotation)
            local=_transform(tr,rot)
            cache[i]=matrix(self.index[b.parent])@local if b.parent else local
            return cache[i]
        return [matrix(i) for i in range(len(self.bones))]
    def deform(self,vertices,frame):
        v=np.asarray(vertices,dtype=np.float32)
        if len(v)!=len(self.weights): raise ValueError("Rig weights do not match mesh vertex count")
        bind=self._matrices(); posed=self._matrices(frame)
        result=np.zeros_like(v); homogeneous=np.concatenate((v,np.ones((len(v),1),np.float32)),axis=1)
        for i in range(len(self.bones)):
            skin=posed[i]@np.linalg.inv(bind[i])
            moved=(homogeneous@skin.T)[:,:3]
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

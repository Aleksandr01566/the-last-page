"""Procedural triangle meshes."""
from dataclasses import dataclass
import numpy as np
@dataclass
class Mesh:
    vertices: np.ndarray
    faces: np.ndarray
    color: tuple=(0.8,0.35,0.18)
    name: str="mesh"
    def __post_init__(self):
        self.vertices=np.asarray(self.vertices,dtype=np.float32).reshape((-1,3))
        self.faces=np.asarray(self.faces,dtype=np.int32).reshape((-1,3))
        if len(self.faces) and (self.faces.min()<0 or self.faces.max()>=len(self.vertices)): raise ValueError("Invalid face index")
def uv_sphere(radius=1.0,rings=16,segments=24,color=(0.8,0.35,0.18),name="sphere"):
    v=[]
    for j in range(rings+1):
        p=np.pi*j/rings
        for i in range(segments):
            t=2*np.pi*i/segments; v.append((radius*np.sin(p)*np.cos(t),radius*np.cos(p),radius*np.sin(p)*np.sin(t)))
    f=[]
    for j in range(rings):
        for i in range(segments):
            a=j*segments+i; b=j*segments+(i+1)%segments; c=(j+1)*segments+(i+1)%segments; d=(j+1)*segments+i
            if j: f.append((a,d,b))
            if j<rings-1: f.append((b,d,c))
    return Mesh(v,f,color,name)
def box(size=(1,1,1),color=(0.7,0.7,0.7),name="box"):
    x,y,z=np.asarray(size,dtype=float)/2
    v=[(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)]
    f=[(0,2,1),(0,3,2),(4,5,6),(4,6,7),(0,1,5),(0,5,4),(1,2,6),(1,6,5),(2,3,7),(2,7,6),(3,0,4),(3,4,7)]
    return Mesh(v,f,color,name)
def cylinder(radius=0.5,height=1.0,segments=24,color=(0.6,0.6,0.65),name="cylinder"):
    v=[]
    for z in (-height/2,height/2):
        for i in range(segments):
            a=2*np.pi*i/segments; v.append((radius*np.cos(a),radius*np.sin(a),z))
    v.extend(((0,0,-height/2),(0,0,height/2))); f=[]
    for i in range(segments):
        n=(i+1)%segments; f.extend(((i,n,segments+n),(i,segments+n,segments+i),(2*segments,i,n),(2*segments+1,segments+n,segments+i)))
    return Mesh(v,f,color,name)
def cone(radius=0.5,height=1.0,segments=24,color=(0.6,0.6,0.65),name="cone"):
    v=[(0,0,-height/2)]
    for i in range(segments):
        a=2*np.pi*i/segments; v.append((radius*np.cos(a),radius*np.sin(a),-height/2))
    tip=len(v); v.append((0,0,height/2)); f=[]
    for i in range(segments):
        n=1+(i+1)%segments; f.extend(((0,n,1+i),(1+i,n,tip)))
    return Mesh(v,f,color,name)

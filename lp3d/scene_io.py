"""Load simple, editable scene descriptions from JSON."""
import json
from pathlib import Path
from .scene import Scene,Camera,Light,Object3D
from .mesh import box,uv_sphere,cylinder,cone
PRIMITIVES={"box":box,"sphere":uv_sphere,"cylinder":cylinder,"cone":cone}
def scene_from_dict(data,width=None,height=None,fps=None,frames=None):
    camera_data=dict(data.get("camera",{})); camera_data["keyframes"]={int(k):v for k,v in camera_data.get("keyframes",{}).items()}; camera=Camera(**camera_data); light=Light(**data.get("light",{}))
    scene=Scene(camera=camera,light=light,background=tuple(data.get("background",(0.12,0.16,0.24))),
        width=int(width or data.get("width",640)),height=int(height or data.get("height",360)),
        fps=int(fps or data.get("fps",24)),frames=int(frames or data.get("frames",96)))
    for spec in data.get("objects",[]):
        kind=spec.get("primitive","sphere")
        if kind not in PRIMITIVES: raise ValueError("Unknown primitive: "+str(kind))
        params=dict(spec.get("geometry",{}))
        params.setdefault("color",tuple(spec.get("color",(0.8,0.35,0.18))))
        params.setdefault("name",spec.get("name",kind))
        mesh=PRIMITIVES[kind](**params)
        keys={int(k):v for k,v in spec.get("keyframes",{}).items()}
        scene.add(Object3D(mesh=mesh,position=tuple(spec.get("position",(0,0,0))),
            rotation=tuple(spec.get("rotation",(0,0,0))),scale=tuple(spec.get("scale",(1,1,1))),
            name=spec.get("name",kind),keyframes=keys))
    return scene
def load_scene(path,**overrides):
    data=json.loads(Path(path).read_text(encoding="utf-8"))
    return scene_from_dict(data,**overrides)

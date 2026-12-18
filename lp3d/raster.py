"""CPU triangle rasterizer with perspective projection, z-buffer and cartoon lighting."""
import math
import numpy as np
import cv2
def _rotation(e):
    x,y,z=e; cx,sx=np.cos(x),np.sin(x); cy,sy=np.cos(y),np.sin(y); cz,sz=np.cos(z),np.sin(z)
    rx=np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]],np.float32)
    ry=np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]],np.float32)
    rz=np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]],np.float32)
    return rz@ry@rx
def _look_at(pos,target):
    f=np.asarray(target,np.float32)-np.asarray(pos,np.float32); f/=np.linalg.norm(f)+1e-8
    up=np.array([0,0,1],np.float32); right=np.cross(f,up); right/=np.linalg.norm(right)+1e-8
    return np.stack((right,np.cross(right,f),-f),axis=0)
def render(scene,frame=0,outline=False,supersample=1):
    w,h=int(scene.width*supersample),int(scene.height*supersample)
    bg=np.clip(np.asarray(scene.background,np.float32),0,1)
    image=np.empty((h,w,3),np.uint8); image[:]=(bg[::-1]*255).astype(np.uint8)
    depth=np.full((h,w),np.inf,np.float32)
    cam=scene.camera; cam_pos,cam_target,cam_fov=cam.transform_at(frame)
    view=_look_at(cam_pos,cam_target); pos=np.asarray(cam_pos,np.float32)
    focal=(h/2)/math.tan(math.radians(cam_fov)/2)
    ld=np.asarray(scene.light.direction,np.float32); ld/=np.linalg.norm(ld)+1e-8
    for obj in scene.objects:
        p,r,s=obj.transform_at(frame); rot=_rotation(r)
        verts=(obj.vertices_at(frame)*s)@rot.T+p
        vc=(verts-pos)@view.T; z=-vc[:,2]; valid=(z>cam.near)&(z<cam.far)
        if not np.any(valid): continue
        sx=(w/2+vc[:,0]*focal/np.maximum(z,1e-6)).astype(np.int32)
        sy=(h/2-vc[:,1]*focal/np.maximum(z,1e-6)).astype(np.int32)
        screen=np.stack((sx,sy),axis=1); base=np.asarray(obj.mesh.color,np.float32)
        for tri in obj.mesh.faces:
            if not np.all(valid[tri]): continue
            pts=screen[tri]
            if np.any(pts[:,0]<-w) or np.any(pts[:,0]>2*w) or np.any(pts[:,1]<-h) or np.any(pts[:,1]>2*h): continue
            a,b,c=verts[tri]; n=np.cross(b-a,c-a); nl=np.linalg.norm(n)
            if nl<1e-8: continue
            n/=nl; lam=max(0.0,float(np.dot(n,-ld)))
            shade=scene.light.ambient+scene.light.intensity*lam*(1-scene.light.ambient)
            color=np.clip(base*shade*np.asarray(scene.light.color,np.float32),0,1)
            x0=max(0,int(pts[:,0].min())); x1=min(w-1,int(pts[:,0].max()))
            y0=max(0,int(pts[:,1].min())); y1=min(h-1,int(pts[:,1].max()))
            if x1<x0 or y1<y0: continue
            xx,yy=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1))
            xA,yA=pts[0]; xB,yB=pts[1]; xC,yC=pts[2]
            den=(yB-yC)*(xA-xC)+(xC-xB)*(yA-yC)
            if abs(den)<1e-8: continue
            u=((yB-yC)*(xx-xC)+(xC-xB)*(yy-yC))/den
            v=((yC-yA)*(xx-xC)+(xA-xC)*(yy-yC))/den; q=1-u-v
            inside=(u>=0)&(v>=0)&(q>=0)
            zz=1/(u/z[tri[0]]+v/z[tri[1]]+q/z[tri[2]]+1e-9)
            region=depth[y0:y1+1,x0:x1+1]; mask=inside&(zz<region)
            if not np.any(mask): continue
            region[mask]=zz[mask]; image[y0:y1+1,x0:x1+1][mask]=(color[::-1]*255).astype(np.uint8)
    if supersample>1: image=cv2.resize(image,(scene.width,scene.height),interpolation=cv2.INTER_AREA)
    if outline:
        edges=cv2.Canny(cv2.cvtColor(image,cv2.COLOR_BGR2GRAY),35,100)
        image[edges>0]=(25,28,48)
    return image

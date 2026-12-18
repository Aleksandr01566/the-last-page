"""Render a JSON-authored 3D scene to MP4."""
import argparse,os,sys,subprocess,shutil
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..")); sys.path.insert(0,ROOT)
from lp3d.raster import render
from lp3d.styles import get_style
from lp3d.scene_io import load_scene
from lp3d.scene_io import load_scene
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--out",default="dist/cartoon-test.mp4"); ap.add_argument("--scene",default=None)
    ap.add_argument("--width",type=int,default=None); ap.add_argument("--height",type=int,default=None)
    ap.add_argument("--fps",type=int,default=None); ap.add_argument("--frames",type=int,default=None)
    ap.add_argument("--style",choices=["Cartoon 3D","Cinematic 3D"],default="Cartoon 3D")
    ap.add_argument("--outline",action="store_true",help="Force ink outlines")
    a=ap.parse_args(); os.makedirs(os.path.dirname(a.out) or ".",exist_ok=True)
    ff=shutil.which("ffmpeg")
    if not ff: raise SystemExit("FFmpeg not found. Install ffmpeg.exe and add it to PATH.")
    if a.scene:
        scene=load_scene(a.scene,width=a.width,height=a.height,fps=a.fps,frames=a.frames)
    else:
        scene=load_scene(os.path.join(ROOT,"examples","generic_character_3d.json"),width=a.width,height=a.height,fps=a.fps,frames=a.frames)
    profile=get_style(a.style); scene.light.ambient=profile.ambient; scene.light.intensity=profile.light_intensity
    scale=max(1,int(profile.supersample))
    cmd=[ff,"-y","-v","error","-f","rawvideo","-pix_fmt","bgr24","-s",f"{scene.width}x{scene.height}","-r",str(scene.fps),"-i","-","-an","-c:v","libx264","-pix_fmt","yuv420p","-movflags","+faststart",a.out]
    proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    try:
        for f in range(scene.frames):
            frame=render(scene,f,outline=(a.outline or profile.outline),supersample=scale)
            proc.stdin.write(frame.tobytes())
            if f%scene.fps==0: print(f"Rendered {f}/{scene.frames}",flush=True)
    finally:
        proc.stdin.close()
    code=proc.wait()
    if code: raise SystemExit(code)
    print("Wrote",a.out)
if __name__=="__main__": main()

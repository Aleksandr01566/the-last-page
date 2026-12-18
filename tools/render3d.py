"""Render the standalone 3D test scene to MP4."""
import argparse,os,sys,subprocess,shutil
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..")); sys.path.insert(0,ROOT)
import cv2
from lp3d.raster import render
from examples.cartoon_test import build_scene
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--out",default="dist/cartoon-test.mp4")
    ap.add_argument("--width",type=int,default=640); ap.add_argument("--height",type=int,default=360)
    ap.add_argument("--fps",type=int,default=24); ap.add_argument("--frames",type=int,default=96)
    ap.add_argument("--outline",action="store_true")
    a=ap.parse_args(); os.makedirs(os.path.dirname(a.out) or ".",exist_ok=True)
    ff=shutil.which("ffmpeg")
    if not ff: raise SystemExit("FFmpeg not found. Install ffmpeg.exe and add it to PATH.")
    scene=build_scene(a.width,a.height,a.fps,a.frames)
    cmd=[ff,"-y","-v","error","-f","rawvideo","-pix_fmt","bgr24","-s",f"{a.width}x{a.height}","-r",str(a.fps),"-i","-","-an","-c:v","libx264","-pix_fmt","yuv420p","-movflags","+faststart",a.out]
    proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    try:
        for f in range(a.frames):
            proc.stdin.write(render(scene,f,outline=a.outline).tobytes())
            if f%24==0: print(f"Rendered {f}/{a.frames}",flush=True)
    finally:
        proc.stdin.close()
    code=proc.wait()
    if code: raise SystemExit(code)
    print("Wrote",a.out)
if __name__=="__main__": main()

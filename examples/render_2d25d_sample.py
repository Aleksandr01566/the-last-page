"""Render a single 2D character over a painted 2.5D parallax environment.

Run from the repository root:
    python examples/render_2d25d_sample.py
The preview is written to dist/2d25d-sample.png.
"""
import argparse
import json
from pathlib import Path
import sys

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from lp.cam import Camera3D
from lp.parallax import ParallaxStage
from lp.style2d import get_palette
from lp.character2d import character_spec, render_character
from lp.animation2d import CharacterTrack, render_character_at_frame
from lp.paint import Canvas
from lp import plants


def rgba_canvas(h, w):
    return np.zeros((h, w, 4), np.uint8)


def polygon(img, points, color):
    cv2.fillPoly(img, [np.asarray(points, np.int32)], color, cv2.LINE_AA)


def make_plates(w, h, palette, painterly=False):
    # Distant sky is an opaque painted plate.
    sky = np.zeros((h, w, 3), np.uint8)
    top = np.array([126, 202, 235], np.float32)
    bottom = np.array([238, 224, 172], np.float32)
    for y in range(h):
        t = y / max(1, h - 1)
        sky[y, :, :] = (top * (1 - t) + bottom * t).astype(np.uint8)
    # Soft stylised clouds.
    for x, y, rx, ry in [(140, 115, 75, 23), (210, 105, 55, 18),
                         (710, 90, 90, 25), (790, 105, 60, 19)]:
        cv2.ellipse(sky, (x, y), (rx, ry), 0, 0, 360, (255, 246, 218), -1, cv2.LINE_AA)

    hills = rgba_canvas(h, w)
    polygon(hills, [(0, 330), (0, 270), (130, 205), (250, 260),
                    (390, 185), (550, 265), (720, 205), (w, 260),
                    (w, h), (0, h)], (119, 181, 139, 255))
    polygon(hills, [(0, 390), (150, 305), (300, 355), (460, 285),
                    (650, 355), (810, 300), (w, 355), (w, h), (0, h)],
            (92, 157, 125, 255))

    town = rgba_canvas(h, w)
    houses = [
        (75, 305, 190, 450, (231, 142, 103, 255)),
        (220, 280, 350, 450, (241, 196, 116, 255)),
        (590, 295, 720, 450, (132, 177, 203, 255)),
        (735, 315, 865, 450, (225, 154, 126, 255)),
    ]
    for x1, y1, x2, y2, col in houses:
        polygon(town, [(x1, y1 + 35), ((x1+x2)//2, y1), (x2, y1+35),
                       (x2, y2), (x1, y2)], col)
        cv2.rectangle(town, (x1+18, y1+65), (x1+43, y1+100),
                      (255, 238, 183, 255), -1)
        cv2.rectangle(town, (x2-43, y1+65), (x2-18, y1+100),
                      (255, 238, 183, 255), -1)
        cv2.rectangle(town, ((x1+x2)//2-14, y2-55),
                      ((x1+x2)//2+14, y2), (111, 92, 92, 255), -1)

    trees = rgba_canvas(h, w)
    for x, y, r in [(30, 365, 53), (425, 355, 42), (510, 365, 52),
                    (900, 365, 62), (965, 390, 46)]:
        cv2.rectangle(trees, (x-8, y), (x+8, h), (112, 82, 59, 255), -1)
        for dx, dy, rr in [(-23, -15, r), (20, -25, int(r*.85)), (0, -55, int(r*.9))]:
            cv2.circle(trees, (x+dx, y+dy), rr, (71, 139, 92, 255), -1, cv2.LINE_AA)
            cv2.circle(trees, (x+dx-rr//3, y+dy-rr//3), max(4, rr//4),
                       (126, 177, 112, 255), -1, cv2.LINE_AA)

    if painterly:
        # Reuse the original hand-painted foliage system as a true scene layer:
        # bristle-built pine masses, bark strokes and individually painted grass.
        painted = Canvas(h, w, img=trees[..., :3].astype(np.float32) / 255.0, layer=True)
        painted.a[:] = trees[..., 3].astype(np.float32) / 255.0
        foliage = ("#315b43", "#477b50", "#66975b", "#91ad68", "#c1c17d")
        bark = ("#60483b", "#806047", "#a47b55", "#c39a68")
        for idx, (x, y, height) in enumerate(((34, 385, 1.0), (515, 385, .82),
                                               (910, 395, 1.12))):
            plants.pine(
                painted,
                trunk=[(x, y, 19*height), (x-4, y-62*height, 13*height),
                       (x+2, y-132*height, 7*height),
                       (x+5, y-190*height, 2*height)],
                pads=[(x-18, y-82*height, 72*height, 34*height, .30),
                      (x+22, y-124*height, 65*height, 32*height, .48),
                      (x-8, y-166*height, 52*height, 29*height, .70),
                      (x+4, y-200*height, 35*height, 23*height, .88)],
                pal=foliage, bark=bark, seed=730+idx*19, needle=7.0*height,
                flag=.16, rim=.8, roots=False)
        grass = ("#477347", "#65934f", "#87a85b", "#b3b96c")
        rng = np.random.default_rng(77)
        for i in range(52):
            x = int(rng.integers(0, w))
            y = int(rng.integers(int(h*.84), h))
            plants.tuft(painted, x, y, int(rng.integers(5, 10)),
                        float(rng.uniform(12, 27)), seed=900+i,
                        spread=16, pal=grass, v=.55, lean=.18)
        trees = np.clip(painted.layer() * 255.0, 0, 255).astype(np.uint8)

    return sky, hills, town, trees


def render(output, width=960, height=540, palette_name="playful", character_path=None, expression="happy", animation_path=None, frame_index=0):
    palette = get_palette(palette_name)
    sky, hills, town, trees = make_plates(width, height, palette)
    focal = 550.0 * width / 960.0
    camera = Camera3D(eye=(0.0, -8.0, 3.0), target=(0.0, 8.0, 3.0),
                      focal=focal, w=width, h=height)
    stage = ParallaxStage(camera=camera, width=width, height=height,
                          background="#bfe3e8")
    # World width/height make each plate fill the camera at its own depth.
    for image, plane_y, name in [
        (sky, 16.0, "sky"),
        (hills, 10.0, "distant-hills"),
        (town, 6.0, "village"),
        (trees, 3.0, "foreground-trees"),
    ]:
        distance = plane_y + 8.0
        world_w = width * distance / focal
        world_h = height * distance / focal
        stage.add_layer(image, depth=plane_y, width=world_w,
                        height=world_h, bottom=3.0-world_h/2, name=name)
    frame = stage.render()
    # Draw the 2D character in display-space uint8, above the perspective set.
    frame = (np.clip(frame, 0, 1) * 255).astype(np.uint8)
    spec_path = Path(character_path) if character_path else ROOT / "examples" / "character_template.json"
    with spec_path.open("r", encoding="utf-8") as handle:
        spec = character_spec(**json.load(handle))
    if animation_path:
        with Path(animation_path).open("r", encoding="utf-8") as handle:
            track_data = json.load(handle)
        track = CharacterTrack(track_data["keyframes"], fps=track_data.get("fps", 24))
        render_character_at_frame(frame, palette, spec, track, frame_index,
                                  center=(0.5, 0.60), scale=0.58)
    else:
        render_character(frame, palette, spec, expression=expression,
                         center=(0.5, 0.60), scale=0.58)
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(output), frame[..., ::-1])
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", default="dist/2d25d-sample.png")
    parser.add_argument("--width", type=int, default=960)
    parser.add_argument("--height", type=int, default=540)
    parser.add_argument("--palette", choices=("bright", "pastel", "warm", "cool", "playful"),
                        default="playful")
    parser.add_argument("--character", default=None,
                        help="Path to a JSON character specification")
    parser.add_argument("--expression",
                        choices=("happy", "neutral", "sad", "surprised", "angry", "sleepy"),
                        default="happy")
    parser.add_argument("--animation", default=None,
                        help="JSON file containing fps and keyframes")
    parser.add_argument("--frame", type=int, default=0,
                        help="Frame index to evaluate from the animation track")
    args = parser.parse_args()
    path = render(args.output, args.width, args.height, args.palette, args.character, args.expression, args.animation, args.frame)
    print("Saved 2D + 2.5D sample frame:", path)


if __name__ == "__main__":
    main()

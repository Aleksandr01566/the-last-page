"""Render a single 2D character over a painted 2.5D parallax environment.

Run from the repository root:
    python examples/render_2d25d_sample.py
The preview is written to dist/2d25d-sample.png.
"""
import argparse
from pathlib import Path
import sys

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from lp.cam import Camera3D
from lp.parallax import ParallaxStage
from lp.style2d import get_palette


def rgba_canvas(h, w):
    return np.zeros((h, w, 4), np.uint8)


def polygon(img, points, color):
    cv2.fillPoly(img, [np.asarray(points, np.int32)], color, cv2.LINE_AA)


def make_plates(w, h, palette):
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

    return sky, hills, town, trees


def draw_2d_fox(frame, palette):
    """Draw a clean, flat 2D cel on top of the perspective background."""
    def rgb8(value):
        value = value.lstrip("#")
        return tuple(int(value[i:i+2], 16) for i in (0, 2, 4))
    ink = rgb8(palette.ink)
    cream = rgb8(palette.highlight)
    orange = rgb8(palette.accents[1])
    white = rgb8(palette.highlight)
    # Tail behind body.
    cv2.ellipse(frame, (570, 405), (78, 35), -28, 0, 360, ink, -1, cv2.LINE_AA)
    cv2.ellipse(frame, (570, 400), (69, 26), -28, 0, 360, orange, -1, cv2.LINE_AA)
    cv2.ellipse(frame, (625, 373), (24, 16), -28, 0, 360, white, -1, cv2.LINE_AA)
    # Feet and body.
    cv2.ellipse(frame, (452, 476), (34, 15), 0, 0, 360, ink, -1, cv2.LINE_AA)
    cv2.ellipse(frame, (530, 476), (34, 15), 0, 0, 360, ink, -1, cv2.LINE_AA)
    cv2.ellipse(frame, (490, 414), (67, 83), 0, 0, 360, ink, -1, cv2.LINE_AA)
    cv2.ellipse(frame, (490, 414), (61, 77), 0, 0, 360, orange, -1, cv2.LINE_AA)
    cv2.ellipse(frame, (490, 440), (39, 46), 0, 0, 360, cream, -1, cv2.LINE_AA)
    # Ears.
    polygon(frame, [(435, 330), (438, 246), (485, 314)], ink)
    polygon(frame, [(443, 309), (445, 263), (472, 310)], orange)
    polygon(frame, [(495, 314), (546, 244), (550, 335)], ink)
    polygon(frame, [(509, 310), (542, 265), (538, 320)], orange)
    # Head and muzzle.
    cv2.ellipse(frame, (490, 338), (77, 68), 0, 0, 360, ink, -1, cv2.LINE_AA)
    cv2.ellipse(frame, (490, 338), (71, 62), 0, 0, 360, orange, -1, cv2.LINE_AA)
    cv2.ellipse(frame, (490, 363), (46, 28), 0, 0, 360, cream, -1, cv2.LINE_AA)
    # Eyes, nose, smile and brows.
    cv2.ellipse(frame, (465, 337), (7, 12), 0, 0, 360, ink, -1, cv2.LINE_AA)
    cv2.ellipse(frame, (514, 337), (7, 12), 0, 0, 360, ink, -1, cv2.LINE_AA)
    cv2.circle(frame, (489, 357), 7, ink, -1, cv2.LINE_AA)
    cv2.ellipse(frame, (490, 375), (17, 7), 0, 5, 175, ink, 2, cv2.LINE_AA)
    cv2.ellipse(frame, (463, 318), (15, 5), -8, 180, 350, ink, 3, cv2.LINE_AA)
    cv2.ellipse(frame, (515, 318), (15, 5), 8, 190, 360, ink, 3, cv2.LINE_AA)
    # Small cheek accents.
    cv2.ellipse(frame, (445, 360), (11, 6), 0, 0, 360, (245, 158, 133), -1, cv2.LINE_AA)
    cv2.ellipse(frame, (535, 360), (11, 6), 0, 0, 360, (245, 158, 133), -1, cv2.LINE_AA)


def render(output, width=960, height=540, palette_name="playful"):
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
    draw_2d_fox(frame, palette)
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
    args = parser.parse_args()
    path = render(args.output, args.width, args.height, args.palette)
    print("Saved 2D + 2.5D sample frame:", path)


if __name__ == "__main__":
    main()

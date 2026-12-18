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
    """Draw a polished, layered 2D fox cel with clean shapes and expressive face.

    The character is authored on a 960x540 transparent design sheet, then
    scaled to the requested render size. This keeps the silhouette and line
    weights consistent in both preview and CI-sized renders.
    """
    design = np.zeros((540, 960, 4), np.uint8)

    def rgb8(value):
        value = value.lstrip("#")
        return tuple(int(value[i:i+2], 16) for i in (0, 2, 4))

    ink = rgb8(palette.ink)
    orange = rgb8(palette.accents[1])
    orange_light = rgb8(palette.accents[0])
    cream = rgb8(palette.highlight)
    muzzle = rgb8(palette.skin)
    blush = (238, 139, 139)
    dark = tuple(int(c * .72) for c in orange)

    def ellipse(center, axes, fill, outline=ink, thickness=6, angle=0):
        cv2.ellipse(design, center, axes, angle, 0, 360,
                    (*outline, 255), thickness + 2, cv2.LINE_AA)
        cv2.ellipse(design, center, axes, angle, 0, 360,
                    (*fill, 255), -1, cv2.LINE_AA)

    def poly(points, fill, outline=ink, thickness=6):
        pts = np.asarray(points, np.int32)
        cv2.fillPoly(design, [pts], (*fill, 255), cv2.LINE_AA)
        cv2.polylines(design, [pts], True, (*outline, 255),
                      thickness, cv2.LINE_AA)

    def line(points, color=ink, thickness=4):
        cv2.polylines(design, [np.asarray(points, np.int32)], False,
                      (*color, 255), thickness, cv2.LINE_AA)

    # Tail silhouette, deliberately behind the body.
    tail = [(525, 427), (570, 386), (617, 354), (665, 357),
            (695, 386), (666, 420), (625, 432), (590, 450)]
    poly(tail, orange, thickness=7)
    poly([(635, 370), (665, 365), (689, 385), (664, 405),
          (637, 410), (651, 390)], cream, thickness=3)
    line([(551, 421), (590, 399), (621, 389)], dark, 3)

    # Feet and short legs.
    line([(449, 450), (445, 474)], ink, 13)
    line([(524, 450), (532, 474)], ink, 13)
    ellipse((442, 478), (31, 13), dark, thickness=4)
    ellipse((536, 478), (31, 13), dark, thickness=4)
    cv2.ellipse(design, (440, 475), (15, 5), 0, 0, 180,
                (*cream, 255), 3, cv2.LINE_AA)
    cv2.ellipse(design, (534, 475), (15, 5), 0, 0, 180,
                (*cream, 255), 3, cv2.LINE_AA)

    # Body and cream chest patch.
    ellipse((490, 414), (68, 79), orange, thickness=7)
    poly([(451, 389), (463, 405), (478, 396), (491, 414),
          (505, 395), (520, 408), (530, 390), (535, 448),
          (510, 472), (474, 472), (450, 449)], cream, thickness=3)
    # Shoulder/arm shapes make the pose read clearly.
    line([(438, 397), (419, 425), (427, 447)], ink, 17)
    line([(438, 397), (419, 425), (427, 447)], orange, 10)
    line([(540, 398), (560, 420), (553, 444)], ink, 17)
    line([(540, 398), (560, 420), (553, 444)], orange, 10)
    ellipse((427, 449), (13, 11), cream, thickness=3)
    ellipse((553, 446), (13, 11), cream, thickness=3)

    # Ears with inset inner-ear shapes.
    poly([(420, 294), (421, 226), (474, 287), (464, 321)], orange, thickness=7)
    poly([(434, 276), (433, 246), (458, 285)], blush, outline=dark, thickness=2)
    poly([(495, 286), (551, 220), (557, 310), (533, 326)], orange, thickness=7)
    poly([(519, 282), (541, 246), (542, 293)], blush, outline=dark, thickness=2)

    # Head, cheeks and muzzle.
    ellipse((489, 335), (79, 70), orange, thickness=7)
    # Soft forehead marking and cheek tufts.
    poly([(451, 294), (469, 282), (485, 293), (500, 281),
          (522, 294), (508, 306), (489, 300), (470, 307)],
         orange_light, outline=dark, thickness=2)
    poly([(420, 352), (439, 348), (451, 365), (439, 378),
          (423, 371)], orange, thickness=3)
    poly([(558, 352), (540, 348), (528, 365), (540, 378),
          (557, 371)], orange, thickness=3)
    ellipse((489, 365), (49, 29), cream, thickness=4)
    ellipse((489, 374), (24, 16), muzzle, outline=dark, thickness=2)

    # Eyes: white sclera, dark pupils, catchlights and expressive brows.
    ellipse((463, 333), (12, 17), cream, thickness=2)
    ellipse((514, 333), (12, 17), cream, thickness=2)
    ellipse((466, 335), (6, 11), ink, outline=ink, thickness=1)
    ellipse((511, 335), (6, 11), ink, outline=ink, thickness=1)
    cv2.circle(design, (464, 330), 3, (255, 255, 255, 255), -1, cv2.LINE_AA)
    cv2.circle(design, (509, 330), 3, (255, 255, 255, 255), -1, cv2.LINE_AA)
    line([(447, 311), (461, 305), (476, 309)], ink, 5)
    line([(502, 309), (518, 304), (533, 311)], ink, 5)

    # Nose, smile, freckles and blush.
    poly([(480, 357), (490, 352), (500, 357), (490, 365)], ink, thickness=2)
    line([(490, 364), (490, 372), (480, 378)], ink, 3)
    line([(490, 372), (501, 378)], ink, 3)
    ellipse((446, 363), (13, 7), blush, outline=blush, thickness=1)
    ellipse((533, 363), (13, 7), blush, outline=blush, thickness=1)
    for x, y in [(451, 370), (458, 373), (526, 373), (533, 370)]:
        cv2.circle(design, (x, y), 2, (*dark, 255), -1, cv2.LINE_AA)

    # A small neckerchief adds a memorable silhouette and colour accent.
    scarf = rgb8(palette.accents[2])
    poly([(448, 394), (490, 405), (531, 394), (520, 417),
          (490, 426), (459, 417)], scarf, thickness=4)
    poly([(490, 418), (506, 428), (491, 448), (481, 428)],
         rgb8(palette.accents[3]), thickness=3)
    cv2.circle(design, (490, 410), 5, cream + (255,), -1, cv2.LINE_AA)

    # Composite the transparent cel over the projected background.
    h, w = frame.shape[:2]
    cel = cv2.resize(design, (w, h), interpolation=cv2.INTER_AREA)
    alpha = cel[..., 3:4].astype(np.float32) / 255.0
    frame[:] = np.clip(frame.astype(np.float32) * (1.0 - alpha) +
                       cel[..., :3].astype(np.float32) * alpha, 0, 255).astype(np.uint8)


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

"""Render a complete 2D + 2.5D cartoon short from a JSON project.

This is a deterministic offline pipeline: JSON actors/performances, parallax
background plates, optional dialogue visemes, animated props and MP4 output.
"""
import argparse
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from lp.animation2d import CharacterTrack, AutoBlinkTrack
from lp.character2d import (character_spec, render_character, character_hand_positions,
                            arm_ik_for_scene_target)
from lp.dialogue2d import DialogueTrack
from lp.interaction2d import PropInteractionTrack
from lp.parallax import ParallaxStage
from lp.cam import Camera3D
from lp.style2d import get_palette
from lp.cartoon_finish import finish_frame
from examples.render_2d25d_sample import make_plates


def _rgb(value, fallback):
    if isinstance(value, str) and len(value) == 7 and value.startswith("#"):
        try:
            return tuple(int(value[i:i+2], 16) for i in (1, 3, 5))
        except ValueError:
            pass
    if isinstance(value, (list, tuple)) and len(value) == 3:
        return tuple(max(0, min(255, int(v))) for v in value)
    return fallback


def _load_audio_config(value, base_dir):
    if value is None:
        return None
    if isinstance(value, str):
        value = {"file": value}
    if not isinstance(value, dict) or not value.get("file"):
        raise ValueError("audio must be a file path or an object with a file field")
    audio_path = Path(value["file"])
    if not audio_path.is_absolute():
        audio_path = base_dir / audio_path
    if not audio_path.is_file():
        raise ValueError("audio file does not exist: %s" % audio_path)
    volume = float(value.get("volume", 1.0))
    start = float(value.get("start_seconds", 0.0))
    if not math.isfinite(volume) or volume < 0 or volume > 4:
        raise ValueError("audio volume must be finite and between 0 and 4")
    if not math.isfinite(start) or start < 0:
        raise ValueError("audio start_seconds must be finite and non-negative")
    return {"file": str(audio_path.resolve()), "volume": volume,
            "start_seconds": start}


def load_project(path):
    """Load and validate a JSON cartoon project; cache its static background."""
    path = Path(path)
    with path.open("r", encoding="utf-8") as handle:
        data = json.load(handle)
    if "shots" in data:
        if not isinstance(data["shots"], list) or not data["shots"]:
            raise ValueError("shots must be a non-empty list")
        shots = []
        cursor = 0
        reference = None
        for shot in data["shots"]:
            project_path = shot.get("project")
            if not project_path:
                raise ValueError("each shot requires a project JSON path")
            subproject = load_project(path.parent / project_path)
            if "shots" in subproject:
                raise ValueError("nested shot playlists are not supported")
            signature = (subproject["width"], subproject["height"], subproject["fps"])
            if reference is None:
                reference = signature
            elif signature != reference:
                raise ValueError("all shots must use the same width, height and fps")
            shots.append({"start": cursor, "end": cursor + subproject["frames"],
                          "project": subproject})
            cursor += subproject["frames"]
        return {"width": reference[0], "height": reference[1], "fps": reference[2],
                "frames": cursor, "shots": shots,
                "audio": _load_audio_config(data.get("audio"), path.parent),
                "art_style": data.get("art_style", "storybook"),
                "paint_quality": data.get("paint_quality", "medium")}
    width = int(data.get("width", 960))
    height = int(data.get("height", 540))
    fps = int(data.get("fps", 24))
    frames = int(data.get("frames", fps * 5))
    if width < 320 or height < 180 or fps <= 0 or frames <= 0:
        raise ValueError("width/height must be at least 320x180; fps and frames must be positive")
    palette = get_palette(data.get("palette", "playful"))
    focal = 550.0 * width / 960.0
    camera = Camera3D(eye=(0.0, -8.0, 3.0), target=(0.0, 8.0, 3.0),
                      focal=focal, w=width, h=height)
    stage = ParallaxStage(camera=camera, width=width, height=height,
                          background=data.get("background", "#bfe3e8"))
    background_layers = data.get("background_layers", [])
    if background_layers:
        for layer in background_layers:
            image_path = Path(layer["image"])
            if not image_path.is_absolute():
                image_path = path.parent / image_path
            image = cv2.imread(str(image_path), cv2.IMREAD_UNCHANGED)
            if image is None:
                raise ValueError("could not load background image: %s" % image_path)
            if image.ndim == 3 and image.shape[2] == 4:
                image = cv2.cvtColor(image, cv2.COLOR_BGRA2RGBA)
            elif image.ndim == 3 and image.shape[2] == 3:
                image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            else:
                raise ValueError("background layers must be RGB or RGBA images")
            depth = float(layer["depth"])
            distance = depth + 8.0
            world_width = float(layer.get("world_width", width*distance/focal))
            world_height = float(layer.get("world_height", height*distance/focal))
            stage.add_layer(image, depth=depth, width=world_width,
                            height=world_height,
                            bottom=float(layer.get("bottom", 3.0-world_height/2)),
                            fog=layer.get("fog"), name=layer.get("name", image_path.stem))
    else:
        sky, hills, town, trees = make_plates(
            width, height, palette,
            painterly=data.get("art_style", "storybook") == "storybook")
        for image, depth, name in ((sky, 16.0, "sky"), (hills, 10.0, "hills"),
                                   (town, 6.0, "village"), (trees, 3.0, "foreground")):
            distance = depth + 8.0
            stage.add_layer(image, depth=depth, width=width*distance/focal,
                            height=height*distance/focal,
                            bottom=3.0-(height*distance/focal)/2, name=name)
    actors = []
    ids = set()
    for item in data.get("actors", []):
        actor_id = str(item.get("id", ""))
        if not actor_id or actor_id in ids:
            raise ValueError("each actor needs a unique non-empty id")
        ids.add(actor_id)
        world_position = item.get("world_position")
        world_height = float(item.get("world_height", 4.0))
        if not math.isfinite(world_height) or world_height <= 0:
            raise ValueError("actor world_height must be finite and positive")
        if world_position is not None:
            if len(world_position) != 3 or not all(
                    math.isfinite(float(value)) for value in world_position):
                raise ValueError("actor world_position must contain three finite values")
            world_position = tuple(float(value) for value in world_position)
        spec = character_spec(**item.get("character", {}))
        track = CharacterTrack(item.get("keyframes", [{"frame": 0}]),
                               fps=item.get("fps", fps))
        blink_data = item.get("auto_blink", {})
        blink = AutoBlinkTrack(
            fps=fps,
            interval_seconds=blink_data.get("interval_seconds", 3.4),
            duration_seconds=blink_data.get("duration_seconds", 0.12),
            phase_seconds=blink_data.get("phase_seconds", 0.0))
        dialogue = None
        if item.get("dialogue"):
            dialogue = DialogueTrack(item["dialogue"], fps=fps)
        actors.append({
            "id": actor_id, "spec": spec, "track": track,
            "center": tuple(item.get("center", [0.5, 0.60])),
            "scale": float(item.get("scale", 0.58)),
            "world_position": world_position,
            "world_height": world_height,
            "blink": blink, "dialogue": dialogue,
            "z": float(item.get("z", 0.0)),
        })
    props = []
    for item in data.get("props", []):
        props.append({
            "id": item.get("id", "prop"),
            "shape": item.get("shape", "rect"),
            "size": tuple(item.get("size", [48, 30])),
            "fill": _rgb(item.get("fill"), (240, 180, 90)),
            "outline": _rgb(item.get("outline"), (52, 43, 69)),
            "track": PropInteractionTrack(item["keyframes"]),
            "giver": item.get("giver"),
            "receiver": item.get("receiver"),
            "z": float(item.get("z", 1.0)),
        })
        if props[-1]["shape"] not in ("rect", "ellipse"):
            raise ValueError("prop shape must be rect or ellipse")
        if len(props[-1]["size"]) != 2 or min(props[-1]["size"]) <= 0:
            raise ValueError("prop size must contain two positive values")
    camera_keys = data.get("camera_keyframes", [])
    camera_frames = [int(key["frame"]) for key in camera_keys]
    if any(frame < 0 for frame in camera_frames) or len(set(camera_frames)) != len(camera_frames):
        raise ValueError("camera keyframe indices must be unique and non-negative")
    camera_keys = sorted(camera_keys, key=lambda key: int(key["frame"]))
    for key in camera_keys:
        if len(key.get("eye", [])) != 3 or len(key.get("target", [])) != 3:
            raise ValueError("camera keyframes require 3D eye and target vectors")
        values = list(key["eye"]) + list(key["target"]) + [key.get("focal", focal)]
        if not all(math.isfinite(float(value)) for value in values) or float(key.get("focal", focal)) <= 0:
            raise ValueError("camera keyframe values must be finite and focal must be positive")
    return {"width": width, "height": height, "fps": fps, "frames": frames,
            "palette": palette, "stage": stage, "actors": actors, "props": props,
            "camera_keyframes": camera_keys,
            "audio": _load_audio_config(data.get("audio"), path.parent),
            "art_style": data.get("art_style", "storybook"),
            "paint_quality": data.get("paint_quality", "medium")}


def _draw_prop(frame, prop, transform):
    x, y = int(round(transform["x"])), int(round(transform["y"]))
    w, h = int(prop["size"][0]), int(prop["size"][1])
    angle = float(transform.get("rotation", 0.0))
    if prop["shape"] == "ellipse":
        cv2.ellipse(frame, (x, y), (max(1, w//2), max(1, h//2)),
                    angle, 0, 360, prop["outline"], 3, cv2.LINE_AA)
        cv2.ellipse(frame, (x, y), (max(1, w//2-2), max(1, h//2-2)),
                    angle, 0, 360, prop["fill"], -1, cv2.LINE_AA)
    else:
        points = np.array([[-w/2, -h/2], [w/2, -h/2],
                           [w/2, h/2], [-w/2, h/2]], np.float32)
        radians = math.radians(angle)
        rotation = np.array([[math.cos(radians), -math.sin(radians)],
                             [math.sin(radians), math.cos(radians)]])
        points = np.rint(points @ rotation.T + [x, y]).astype(np.int32)
        cv2.fillPoly(frame, [points], prop["fill"], cv2.LINE_AA)
        cv2.polylines(frame, [points], True, prop["outline"], 3, cv2.LINE_AA)


def _camera_at_frame(project, frame_index):
    keys = project["camera_keyframes"]
    if not keys:
        return None
    if frame_index <= int(keys[0]["frame"]):
        key = keys[0]
        return project["stage"].camera_at(key["eye"], key["target"], key.get("focal"))
    if frame_index >= int(keys[-1]["frame"]):
        key = keys[-1]
        return project["stage"].camera_at(key["eye"], key["target"], key.get("focal"))
    for left, right in zip(keys, keys[1:]):
        if int(left["frame"]) <= frame_index <= int(right["frame"]):
            t = (frame_index-int(left["frame"])) / (int(right["frame"])-int(left["frame"]))
            t = t*t*(3.0-2.0*t)
            eye = [float(a)+(float(b)-float(a))*t for a,b in zip(left["eye"],right["eye"])]
            target = [float(a)+(float(b)-float(a))*t for a,b in zip(left["target"],right["target"])]
            focal_a = float(left.get("focal", project["stage"].camera.f))
            focal_b = float(right.get("focal", project["stage"].camera.f))
            focal = focal_a + (focal_b-focal_a)*t
            return project["stage"].camera_at(eye, target, focal)
    return None


def render_frame(project, frame_index):
    """Render one RGB frame, evaluating all actor and prop tracks at once."""
    if "shots" in project:
        if frame_index < 0 or frame_index >= project["frames"]:
            raise ValueError("frame index is outside the shot playlist")
        for shot in project["shots"]:
            if shot["start"] <= frame_index < shot["end"]:
                return render_frame(shot["project"], frame_index-shot["start"])
        raise ValueError("frame index is not covered by a shot")
    camera = _camera_at_frame(project, frame_index)
    frame = (np.clip(project["stage"].render(camera=camera), 0, 1) * 255).astype(np.uint8)
    actor_states = {}
    drawables = []
    for actor in project["actors"]:
        channels = actor["track"].evaluate(frame_index)
        if actor.get("world_position") is not None:
            base_position = actor["world_position"]
            world_position = (
                float(channels.pop("world_x", base_position[0])),
                float(channels.pop("world_y", base_position[1])),
                float(channels.pop("world_z", base_position[2])),
            )
            active_camera = camera or project["stage"].camera
            screen_point, camera_depth = active_camera.project(world_position)
            if float(camera_depth) <= 0.05:
                raise ValueError("actor %s is behind the camera" % actor["id"])
            pixel_height = float(actor["world_height"]) * float(
                active_camera.scale(world_position))
            pixel_width = pixel_height * 600.0 / 700.0
            scale = pixel_width / float(project["width"])
            center = (
                float(screen_point[0]) / project["width"],
                (float(screen_point[1]) - pixel_height * 0.419) / project["height"],
            )
            # World-anchored actors are positioned by the camera projection,
            # not by screen-space center channels.
            channels.pop("center_x", None)
            channels.pop("center_y", None)
        else:
            center = (float(channels.pop("center_x", actor["center"][0])),
                      float(channels.pop("center_y", actor["center"][1])))
            scale = float(channels.pop("scale", actor["scale"]))
        expression = channels.pop("expression", None)
        mouth = channels.pop("mouth", None)
        for side in ("left", "right"):
            target_x = channels.pop(side + "_hand_target_x", None)
            target_y = channels.pop(side + "_hand_target_y", None)
            bend = channels.pop(side + "_arm_bend", 1.0)
            if target_x is not None or target_y is not None:
                if target_x is None or target_y is None:
                    raise ValueError("%s hand IK requires both target_x and target_y" % side)
                channels.update(arm_ik_for_scene_target(
                    side, (target_x, target_y), spec=actor["spec"], pose=channels,
                    center=center, scale=scale,
                    frame_size=(project["width"], project["height"]), bend=bend))
        if actor["dialogue"] is not None:
            channels["viseme"] = actor["dialogue"].viseme_at_frame(frame_index)
        if "blink" not in channels:
            channels["blink"] = actor["blink"].evaluate(frame_index)
        hands = character_hand_positions(
            actor["spec"], pose=channels, center=center, scale=scale,
            frame_size=(project["width"], project["height"]))
        actor_states[actor["id"]] = {
            "spec": actor["spec"], "track": actor["track"],
            "center": center, "scale": scale, "hands": hands,
        }
        drawables.append((actor["z"], "actor", {
            "spec": actor["spec"], "center": center, "scale": scale,
            "expression": expression, "mouth": mouth, "pose": channels,
        }))

    for prop in project["props"]:
        if prop["giver"] and prop["receiver"]:
            giver = actor_states[prop["giver"]]
            receiver = actor_states[prop["receiver"]]
            hand_positions = {
                "giver_left_hand": giver["hands"]["left_hand"],
                "giver_right_hand": giver["hands"]["right_hand"],
                "receiver_left_hand": receiver["hands"]["left_hand"],
                "receiver_right_hand": receiver["hands"]["right_hand"],
            }
            transform = prop["track"].evaluate(frame_index, hand_positions)
        elif prop["giver"]:
            owner = actor_states[prop["giver"]]
            transform = prop["track"].evaluate(frame_index, owner["hands"])
        else:
            transform = prop["track"].evaluate(frame_index)
        drawables.append((prop["z"], "prop", (prop, transform)))

    for _, kind, payload in sorted(drawables, key=lambda item: item[0]):
        if kind == "actor":
            render_character(frame, project["palette"], payload["spec"],
                             expression=payload["expression"],
                             center=payload["center"], scale=payload["scale"],
                             pose=payload["pose"], mouth_shape=payload["mouth"])
        else:
            _draw_prop(frame, payload[0], payload[1])
    return finish_frame(frame, style=project.get("art_style", "storybook"),
                        seed=1701, quality=project.get("paint_quality", "medium"))


def render_video(project, output, quality="medium"):
    """Stream frames to FFmpeg without retaining the whole film in memory."""
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("FFmpeg was not found on PATH")
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    preset, crf = {"draft": ("ultrafast", "25"),
                   "medium": ("medium", "19"),
                   "high": ("slow", "16")}[quality]
    command = [ffmpeg, "-y", "-v", "error", "-f", "rawvideo",
               "-pix_fmt", "rgb24", "-s", f"{project['width']}x{project['height']}",
               "-r", str(project["fps"]), "-i", "-"]
    audio = project.get("audio")
    duration = project["frames"] / project["fps"]
    if audio:
        if audio["start_seconds"] > 0:
            command.extend(["-ss", str(audio["start_seconds"])])
        command.extend(["-i", audio["file"], "-map", "0:v:0", "-map", "1:a:0",
                        "-af", f"volume={audio['volume']},apad,atrim=duration={duration:.6f}",
                        "-c:a", "aac", "-b:a", "192k"])
    else:
        command.append("-an")
    command.extend(["-c:v", "libx264", "-preset", preset, "-crf", crf,
                    "-pix_fmt", "yuv420p", "-t", f"{duration:.6f}",
                    "-movflags", "+faststart", str(output)])
    process = subprocess.Popen(command, stdin=subprocess.PIPE)
    try:
        for index in range(project["frames"]):
            process.stdin.write(render_frame(project, index).tobytes())
            if index % project["fps"] == 0:
                print(f"Rendered {index}/{project['frames']} frames", flush=True)
    except BrokenPipeError:
        raise RuntimeError("FFmpeg stopped while receiving frames")
    finally:
        if process.stdin and not process.stdin.closed:
            process.stdin.close()
    code = process.wait()
    if code:
        raise RuntimeError(f"FFmpeg exited with code {code}")
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", default="examples/cartoon_short.json")
    parser.add_argument("--out", default="dist/cartoon-short.mp4")
    parser.add_argument("--quality", choices=("draft", "medium", "high"), default="medium")
    parser.add_argument("--still", type=int, default=None,
                        help="Render one frame as PNG instead of encoding a video")
    args = parser.parse_args()
    project = load_project(args.project)
    if args.still is not None:
        if not 0 <= args.still < project["frames"]:
            parser.error("--still must be inside the project's frame range")
        output = Path(args.out)
        if output.suffix.lower() != ".png":
            output = output.with_suffix(".png")
        output.parent.mkdir(parents=True, exist_ok=True)
        cv2.imwrite(str(output), render_frame(project, args.still)[..., ::-1])
        print("Wrote", output)
    else:
        print("Wrote", render_video(project, args.out, args.quality))


if __name__ == "__main__":
    main()

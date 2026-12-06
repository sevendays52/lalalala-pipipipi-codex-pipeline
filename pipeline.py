# /// script
# requires-python = ">=3.10"
# dependencies = ["pillow>=11,<14", "filelock>=3.16,<4"]
# ///
"""Prepare per-motion assets and render the Lalalala Pipipipi timeline."""
from __future__ import annotations

import argparse
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

from filelock import FileLock
from PIL import Image, ImageOps

from motion_tracks import move_pose_anchor, read_tracks, warp_pose

ROOT = Path(__file__).resolve().parent
DEFAULT_PRESET = ROOT / "presets" / "lalalala-pipipipi.json"
REFERENCE_DIR = ROOT / "assets" / "reference"
DEFAULT_REFERENCE = REFERENCE_DIR / "source" / "reference.mov"
DEFAULT_AUDIO = ROOT / "assets" / "audio" / "reference-audio.wav"
PLAN_LANGUAGES = ("ko", "en", "ja", "zh-CN")


def ffmpeg(*args: str, **kwargs):
    return subprocess.run(
        ["ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin", *args],
        check=True,
        **kwargs,
    )


def safe_name(value: str) -> str:
    if not re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,63}", value):
        raise argparse.ArgumentTypeError("Use 1–64 lowercase letters, digits, hyphens or underscores.")
    return value


def alternate_scene(scene: dict) -> dict | None:
    if "alternate" in scene:
        return {"start": scene["start"], "end": scene["end"], **scene["alternate"]}
    return None


def validate_cues(motions: dict, scene: dict) -> None:
    motion, start, end = scene["motion"], scene["start"], scene["end"]
    if motion not in motions:
        raise ValueError(f"Unknown scene motion: {motion}.")
    cues = scene["cues"]
    if not cues or cues[0][0] != 0:
        raise ValueError(f"{motion} at {start} needs an initial cue at frame 0.")
    previous = -1
    pose_ids = {pose["id"] for pose in motions[motion]["poses"]}
    for offset, pose in cues:
        if type(offset) is not int or not previous < offset < end - start or pose not in pose_ids:
            raise ValueError(f"Invalid cue at source frame {start}, motion {motion}: {offset}, {pose}.")
        previous = offset


def validate_preset(preset: dict) -> None:
    for key in ("fps", "width", "height", "reference_frames"):
        if type(preset[key]) is not int or preset[key] <= 0:
            raise ValueError(f"{key} must be a positive integer.")
    if preset["width"] % 2 or preset["height"] % 2:
        raise ValueError("Output dimensions must be even for MP4.")
    motions = preset["motions"]
    if {"all", "black"} & motions.keys():
        raise ValueError("all and black are reserved motion names.")
    for name, motion in motions.items():
        safe_name(name)
        pose_ids = [pose["id"] for pose in motion["poses"]]
        if not 1 <= len(pose_ids) <= 4 or len(pose_ids) != len(set(pose_ids)):
            raise ValueError(f"{name} must have 1–4 distinct poses in sheet order.")
        for overlay, spec in motion.get("overlays", {}).items():
            safe_name(overlay)
            if overlay == "sheet" or type(spec["required"]) is not bool:
                raise ValueError(f"Invalid overlay definition: {name}/{overlay}.")
        for pose_id, layers in motion.get("layers", {}).items():
            if pose_id not in pose_ids:
                raise ValueError(f"Unknown layer pose: {name}/{pose_id}.")
            for layer in layers:
                if layer["asset"] not in motion.get("overlays", {}):
                    raise ValueError(f"Unknown overlay: {name}/{layer['asset']}.")
                if not all(0 <= layer[key] <= 1 for key in ("x", "y")) or not 0 < layer["size"] <= 1:
                    raise ValueError(f"Invalid normalized layer coordinates or size: {name}/{pose_id}.")
                pivot = layer.get("pivot", [0.5, 0.5])
                if len(pivot) != 2 or not all(0 <= value <= 1 for value in pivot) or type(layer.get("attach", False)) is not bool:
                    raise ValueError(f"Invalid layer pivot or attachment: {name}/{pose_id}.")
    cursor = 0
    for scene in preset["scenes"]:
        start, end, motion = scene["start"], scene["end"], scene["motion"]
        if type(start) is not int or type(end) is not int or start != cursor or end <= start:
            raise ValueError("Scene boundaries must cover the timeline in order without gaps.")
        cursor = end
        if motion != "black":
            validate_cues(motions, scene)
        alternate = alternate_scene(scene)
        if alternate is not None:
            if (alternate["start"], alternate["end"]) != (start, end) or alternate["motion"] == motion:
                raise ValueError(f"The alternate at frame {start} must use a different motion and the same boundaries.")
            validate_cues(motions, alternate)
    if cursor != preset["reference_frames"]:
        raise ValueError("The scene timeline must end at reference_frames.")


def assets_for(job: str, name: str, motion: dict) -> tuple[Path, dict[str, Path]]:
    directory = ROOT / "workspace" / "jobs" / job / name
    return directory / "sheet.png", {
        key: directory / f"{key}.png" for key in motion.get("overlays", {})
    }


def motion_names(preset: dict, name: str, variant: str | None = None) -> list[str]:
    if name == "all":
        scheduled = dict.fromkeys(scene["motion"] for scene in variant_timeline(preset, variant))
        return [motion for motion in scheduled if motion != "black"]
    if variant is not None:
        raise ValueError("--variant is available for the full timeline. Use --motion for a single clip.")
    if name not in preset["motions"]:
        raise ValueError(f"Unknown motion {name}. Choices: {', '.join(preset['motions'])}.")
    return [name]


def reference_path(frame: int) -> Path:
    return REFERENCE_DIR / "frames" / f"frame-{frame:03d}.png"


def reference_source(source: Path | None = None) -> Path:
    legacy = ROOT / "input" / "reference.mov"
    if source is not None:
        return source
    return legacy if not DEFAULT_REFERENCE.is_file() and legacy.is_file() else DEFAULT_REFERENCE


def design_path(job: str) -> Path:
    return ROOT / "workspace" / "jobs" / job / "design-reference.png"


def saved_design(job: str) -> Path:
    path = design_path(job)
    legacy = path.with_name("style-reference.png")
    return legacy if not path.is_file() and legacy.is_file() else path


def plan_translations(language: str) -> dict[str, str]:
    if language == "ko":
        return {}
    original = json.loads(DEFAULT_PRESET.read_text(encoding="utf-8"))
    catalog = json.loads((ROOT / "locales" / f"{language}.json").read_text(encoding="utf-8"))
    messages = {original[field]: catalog[field] for field in ("style", "character_design")}
    for name, motion in original["motions"].items():
        translation = catalog["motions"][name]
        messages[motion["direction"]] = translation["direction"]
        for pose in motion["poses"]:
            messages[pose["description"]] = translation["poses"][pose["id"]]
        for asset, overlay in motion.get("overlays", {}).items():
            messages[overlay["direction"]] = translation["overlays"][asset]
    return messages


def plan(preset: dict, args: argparse.Namespace) -> dict:
    names = motion_names(preset, args.motion, getattr(args, "variant", None))
    design = saved_design(args.job)
    messages = plan_translations(args.lang)

    def translate(text: str) -> str:
        return messages.get(text, text)

    result = {
        "job": args.job,
        "style": translate(preset["style"]),
        "character_design": translate(preset["character_design"]),
        "design_reference": str(design) if design.is_file() else None,
        "local_audio": str(DEFAULT_AUDIO),
        "local_audio_exists": DEFAULT_AUDIO.is_file(),
        "motions": [],
    }
    result.update({field: preset[field] for field in ("reference_url", "audio_url") if field in preset})
    for name in names:
        motion = preset["motions"][name]
        sheet, overlays = assets_for(args.job, name, motion)
        poses = []
        for index, pose in enumerate(motion["poses"]):
            entry = {**pose, "cell": ("top-left", "top-right", "bottom-left", "bottom-right")[index]}
            if "description" in entry:
                entry["description"] = translate(entry["description"])
            if "reference_frame" in pose:
                reference = reference_path(pose["reference_frame"])
                entry.update(reference=str(reference), reference_exists=reference.is_file())
            poses.append(entry)
        overlay_plans = []
        for key, path in overlays.items():
            overlay = {"id": key, **motion["overlays"][key], "path": str(path), "missing": not path.is_file()}
            if "direction" in overlay:
                overlay["direction"] = translate(overlay["direction"])
            overlay_plans.append(overlay)
        motion_plan = {
            "id": name, "direction": translate(motion["direction"]), "poses": poses,
            "sheet": str(sheet), "needs_sheet": not sheet.is_file(),
            "overlays": overlay_plans,
        }
        if "reference_url" in motion:
            motion_plan["reference_url"] = motion["reference_url"]
        if any("reference_frame" in pose for pose in poses):
            source_sheet = REFERENCE_DIR / "sheets" / f"{name}.png"
            motion_plan.update(reference_sheet=str(source_sheet), reference_sheet_exists=source_sheet.is_file())
        result["motions"].append(motion_plan)
    return result


def extract_reference_frames(source: Path, frames: list[int], directory: Path) -> dict[int, Path]:
    directory.mkdir(parents=True, exist_ok=True)
    frames = sorted(set(frames))
    paths = {frame: directory / reference_path(frame).name for frame in frames}
    selection = "+".join(f"eq(n,{frame})" for frame in frames)
    with tempfile.TemporaryDirectory(dir=directory) as staging:
        ffmpeg(
            "-i", str(source), "-map", "0:v:0", "-vf", f"select='{selection}'",
            "-fps_mode", "vfr", "-start_number", "0", str(Path(staging) / "%03d.png"),
        )
        extracted = sorted(Path(staging).glob("*.png"))
        if len(extracted) != len(frames):
            raise ValueError("The source does not contain all requested reference frames.")
        for frame, path in zip(frames, extracted):
            path.replace(paths[frame])
    return paths


def references(preset: dict, args: argparse.Namespace) -> dict:
    by_motion = {
        name: [pose.get("reference_frame") for pose in preset["motions"][name]["poses"]]
        for name in motion_names(preset, args.motion)
    }
    frames = [frame for poses in by_motion.values() for frame in poses if frame is not None]
    if not frames:
        raise ValueError(f"{args.motion} uses a separate reference. Run plan for its source.")
    source = reference_source(args.source)
    if not source.is_file():
        raise ValueError("Place the MOV at assets/reference/source/reference.mov or pass its path with --source.")
    frame_dir = REFERENCE_DIR / "frames"
    sheet_dir = REFERENCE_DIR / "sheets"
    sheet_dir.mkdir(parents=True, exist_ok=True)
    sheets = []
    with FileLock(REFERENCE_DIR / ".prepare.lock"):
        with tempfile.TemporaryDirectory(dir=sheet_dir) as staging:
            stage = Path(staging)
            paths = extract_reference_frames(source, frames, stage / "frames")
            for name, poses in by_motion.items():
                if any(frame is not None for frame in poses):
                    sheet = make_reference_sheet([paths.get(frame) for frame in poses], preset)
                    sheet_path = stage / f"{name}.png"
                    sheet.save(sheet_path)
                    sheets.append(sheet_path)
            audio = stage / DEFAULT_AUDIO.name
            if args.extract_audio:
                ffmpeg("-i", str(source), "-map", "0:a:0", "-af", "aresample=async=1:first_pts=0", "-c:a", "pcm_s16le", str(audio))
                DEFAULT_AUDIO.parent.mkdir(parents=True, exist_ok=True)
            frame_dir.mkdir(exist_ok=True)
            for path in paths.values():
                path.replace(frame_dir / path.name)
            for path in sheets:
                path.replace(sheet_dir / path.name)
            if args.extract_audio:
                audio.replace(DEFAULT_AUDIO)
    return {
        "frames": len(paths), "directory": str(frame_dir),
        "sheets": [str(sheet_dir / path.name) for path in sheets],
        "audio": str(DEFAULT_AUDIO) if args.extract_audio else None,
    }


def open_rgba(path: Path) -> Image.Image:
    with Image.open(path) as image:
        return ImageOps.exif_transpose(image).convert("RGBA")


def sheet_cells(sheet: Image.Image, count: int) -> list[Image.Image]:
    if sheet.width != sheet.height or sheet.width < 256 or sheet.width % 2:
        raise ValueError("The 2×2 sheet must be an even-sized square, at least 256 pixels wide.")
    size = sheet.width // 2
    cells = []
    for index in range(count):
        x, y = (index % 2) * size, (index // 2) * size
        cell = sheet.crop((x, y, x + size, y + size))
        visible = Image.new("RGBA", cell.size, "black")
        visible.alpha_composite(cell)
        if max(channel[1] for channel in visible.convert("RGB").getextrema()) < 24:
            raise ValueError(f"Required sheet cell {index + 1} is empty.")
        cells.append(cell)
    return cells


def store_image(image: Image.Image, path: Path, replace: bool) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=path.parent) as staging:
        staged = Path(staging) / path.name
        image.save(staged)
        if replace:
            staged.replace(path)
        else:
            try:
                os.link(staged, path)
            except FileExistsError as error:
                raise ValueError(f"{path} already exists. Use --replace to update this asset.") from error


def register_design(_preset: dict, args: argparse.Namespace) -> dict:
    image = open_rgba(args.image)
    path = design_path(args.job)
    path.parent.mkdir(parents=True, exist_ok=True)
    with FileLock(path.with_suffix(".lock")):
        existing = saved_design(args.job)
        if existing.is_file():
            previous = open_rgba(existing)
            if image.size != previous.size or image.tobytes() != previous.tobytes():
                raise ValueError("This job already has a different character design reference. Use a new --job.")
        if not path.is_file():
            store_image(image, path, replace=False)
    result = {"job": args.job, "design_reference": str(path)}
    if args.command == "register-style":
        result["style_reference"] = str(path)
    return result


def import_image(preset: dict, args: argparse.Namespace) -> dict:
    motion_names(preset, args.motion)
    if args.motion == "all":
        raise ValueError("Choose one motion to import.")
    motion = preset["motions"][args.motion]
    sheet, overlays = assets_for(args.job, args.motion, motion)
    image = open_rgba(args.image)
    if args.command == "import-sheet":
        sheet_cells(image, len(motion["poses"]))
        destination = sheet
    else:
        if args.overlay not in overlays:
            raise ValueError(f"Unknown overlay for {args.motion}: {args.overlay}.")
        alpha = image.getchannel("A")
        bounds = alpha.point([0] * 16 + [255] * 240).getbbox()
        if alpha.getextrema()[0] == 255 or bounds is None:
            raise ValueError("An overlay needs visible content and a transparent background.")
        left, top, right, bottom = bounds
        image = image.crop((max(0, left - 2), max(0, top - 2), min(image.width, right + 2), min(image.height, bottom + 2)))
        destination = overlays[args.overlay]
    store_image(image, destination, args.replace)
    return {"asset": str(destination)}


def variant_timeline(preset: dict, variant: str | None) -> list[dict]:
    if variant is None:
        return preset["scenes"]
    scenes = []
    matched = False
    for scene in preset["scenes"]:
        alternate = alternate_scene(scene)
        if alternate is not None:
            if alternate["motion"] == variant:
                scene = alternate
            matched = matched or scene["motion"] == variant
        scenes.append(scene)
    if not matched:
        raise ValueError(f"Unknown timeline variant: {variant}.")
    return scenes


def selected_scenes(preset: dict, name: str, occurrence: int | None, variant: str | None = None) -> list[dict]:
    if name == "all":
        if occurrence is not None:
            raise ValueError("--occurrence is available for a single motion.")
        return variant_timeline(preset, variant)
    if variant is not None:
        raise ValueError("--variant is available for the full timeline. Use --motion for a single clip.")
    motion_names(preset, name)
    scenes = []
    for scene in preset["scenes"]:
        alternate = alternate_scene(scene)
        if scene["motion"] == name:
            scenes.append(scene)
        elif alternate is not None and alternate["motion"] == name:
            scenes.append(alternate)
    index = 1 if occurrence is None else occurrence
    if not 1 <= index <= len(scenes):
        raise ValueError(f"{name} has {len(scenes)} occurrence(s).")
    return [scenes[index - 1]]


def pose_canvas(cell: Image.Image, size: tuple[int, int]) -> Image.Image:
    canvas = Image.new("RGBA", size, "black")
    resized = ImageOps.contain(cell, size, Image.Resampling.LANCZOS)
    canvas.alpha_composite(resized, ((size[0] - resized.width) // 2, (size[1] - resized.height) // 2))
    return canvas


def make_reference_sheet(images: list[Path | None], preset: dict) -> Image.Image:
    edge = max(preset["width"], preset["height"], 128)
    sheet = Image.new("RGBA", (edge * 2, edge * 2), "black")
    for index, path in enumerate(images):
        if path is not None:
            cell = pose_canvas(open_rgba(path), (edge, edge))
            sheet.paste(cell, ((index % 2) * edge, (index // 2) * edge))
    return sheet


def draw_layers(canvas: Image.Image, overlays: dict, layers: list, track=None, index: int = 0) -> bytes:
    size = canvas.size
    follow = track.get("layer_follow", {}) if track else {}
    layer_motion = track.get("layer_motion", {}) if track else {}
    motion_x, motion_y = track["frames"][index][:2] if track else (0, 0)
    for layer in layers:
        asset = layer["asset"]
        image = overlays.get(asset)
        if image is None:
            continue
        offset_x, offset_y, angle, opacity = layer_motion[asset][index] if asset in layer_motion else (0, 0, 0, 1)
        if opacity == 0:
            continue
        edge = max(1, round(min(size) * layer["size"]))
        image = ImageOps.contain(image, (edge, edge), Image.Resampling.LANCZOS)
        rotation = layer.get("rotation", 0) + angle
        pivot_x, pivot_y = layer.get("pivot", (0.5, 0.5))
        rotation_x, rotation_y = (pivot_x - 0.5) * image.width, (pivot_y - 0.5) * image.height
        sine, cosine = math.sin(math.radians(rotation)), math.cos(math.radians(rotation))
        anchor_x, anchor_y = size[0] * layer["x"], size[1] * layer["y"]
        image = image.rotate(rotation, expand=True, resample=Image.Resampling.BICUBIC)
        if opacity < 1:
            image.putalpha(image.getchannel("A").point([round(n * opacity) for n in range(256)]))
        if track and layer.get("attach"):
            anchor_x, anchor_y = move_pose_anchor((anchor_x, anchor_y), size, track, track["frames"][index])
        else:
            amount = follow.get(asset, 0)
            anchor_x += size[0] * motion_x * amount
            anchor_y += size[1] * motion_y * amount
        left = round(anchor_x + size[0] * offset_x - image.width / 2 - (cosine * rotation_x + sine * rotation_y))
        top = round(anchor_y + size[1] * offset_y - image.height / 2 - (-sine * rotation_x + cosine * rotation_y))
        canvas.alpha_composite(image, (left, top))
    return canvas.convert("RGB").tobytes()


def load_motion_frames(preset: dict, job: str, scenes: list[dict]) -> tuple[dict, dict]:
    size = preset["width"], preset["height"]
    names = {scene["motion"] for scene in scenes} - {"black"}
    files = {name: assets_for(job, name, preset["motions"][name]) for name in sorted(names)}
    missing = []
    for name, (sheet, overlays) in files.items():
        required = [sheet, *(
            path for key, path in overlays.items() if preset["motions"][name]["overlays"][key]["required"]
        )]
        missing.extend(str(path) for path in required if not path.is_file())
    if missing:
        raise ValueError("Missing assets. Run plan and import the listed PNGs:\n" + "\n".join(missing))
    frames = {"black": {None: bytes(size[0] * size[1] * 3)}}
    artwork = {}
    for name, (sheet, overlay_paths) in files.items():
        motion = preset["motions"][name]
        poses = motion["poses"]
        cells = sheet_cells(open_rgba(sheet), len(poses))
        overlays = {key: open_rgba(path) for key, path in overlay_paths.items() if path.is_file()}
        frames[name] = {}
        artwork[name] = {}
        for pose, cell in zip(poses, cells):
            pose_id = pose["id"]
            canvas = pose_canvas(cell, size)
            layers = motion.get("layers", {}).get(pose_id, [])
            artwork[name][pose_id] = (canvas, overlays, layers)
            frames[name][pose_id] = draw_layers(canvas.copy(), overlays, layers)
    return frames, artwork


def write_intermediate(path: Path, preset: dict, scenes: list[dict], frames: dict, artwork: dict, tracks: dict) -> None:
    command = [
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-f", "rawvideo", "-pixel_format", "rgb24",
        "-video_size", f"{preset['width']}x{preset['height']}", "-framerate", str(preset["fps"]),
        "-i", "pipe:0", "-c:v", "ffv1", str(path),
    ]
    process = subprocess.Popen(command, stdin=subprocess.PIPE)
    try:
        with process.stdin as pipe:
            for scene in scenes:
                duration = scene["end"] - scene["start"]
                track = tracks.get(scene["start"])
                cues = scene.get("cues", [[0, None]])
                stops = [cue[0] for cue in cues[1:]] + [duration]
                for (start, pose), stop in zip(cues, stops):
                    static_frame = frames[scene["motion"]][pose]
                    for index in range(start, stop):
                        frame = static_frame
                        if track is not None:
                            sample = track["frames"][index]
                            base, overlays, layers = artwork[scene["motion"]][pose]
                            warped = warp_pose(base, track, sample)
                            frame = draw_layers(warped.copy() if warped is base else warped, overlays, layers, track, index)
                        pipe.write(frame)
    except BaseException:
        process.wait()
        raise
    if process.wait() != 0:
        raise ValueError("FFmpeg could not encode the intermediate video.")


def render(preset: dict, args: argparse.Namespace) -> dict:
    scenes = selected_scenes(preset, args.motion, args.occurrence, args.variant)
    fps = preset["fps"]
    start = scenes[0]["start"]
    total = scenes[-1]["end"] - start
    mp4 = args.format in ("both", "mp4")
    gif = args.format in ("both", "gif")
    if args.gif_width is not None and (not gif or not 2 <= args.gif_width <= preset["width"]):
        raise ValueError("--gif-width requires GIF output and a width within the render canvas.")
    audio = None
    if mp4 and not args.silent:
        audio = args.audio
        if audio is None and DEFAULT_AUDIO.is_file():
            audio = DEFAULT_AUDIO
    if audio is not None and not audio.is_file():
        raise ValueError(f"Audio file not found: {audio}")
    timeline = variant_timeline(preset, args.variant)
    if args.motion != "all" and scenes[0] not in timeline:
        timeline = variant_timeline(preset, args.motion)
    tracks = {}
    for scene in scenes:
        if "motion_track" in scene:
            path = args.preset.parent / scene["motion_track"]
            tracks.update(read_tracks(path, [scene]))
    if args.motion_track:
        tracks.update(read_tracks(args.motion_track, timeline))
    frames, artwork = load_motion_frames(preset, args.job, scenes)
    selection = "full" if args.motion == "all" else f"{args.motion}-{args.occurrence or 1}"
    if args.variant:
        selection += f"-{args.variant}"
    if args.motion_track:
        selection += f"-{safe_name(args.motion_track.stem)}"
    destination = ROOT / "output" / args.job / selection
    destination.mkdir(parents=True, exist_ok=True)
    outputs = []
    with tempfile.TemporaryDirectory(dir=destination) as staging:
        stage = Path(staging)
        intermediate = stage / "timeline.mkv"
        write_intermediate(intermediate, preset, scenes, frames, artwork, tracks)
        if mp4:
            sound = ["-an"]
            if audio is not None:
                sound = [
                    "-i", str(audio), "-filter_complex",
                    f"[1:a:0]atrim=start={start / fps:.9f}:duration={total / fps:.9f},"
                    f"asetpts=PTS-STARTPTS,apad=whole_dur={total / fps:.9f}[sound]",
                    "-map", "0:v:0", "-map", "[sound]", "-c:a", "aac", "-b:a", "192k",
                    "-t", f"{total / fps:.9f}",
                ]
            ffmpeg(
                "-i", str(intermediate), *sound, "-c:v", "libx264", "-crf", "18",
                "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(stage / "final.mp4"),
            )
            outputs.append("final.mp4")
        if gif:
            gif_filter = "[0:v]split[video][palette_input];[palette_input]palettegen[palette];[video][palette]paletteuse=dither=bayer"
            if args.gif_width is not None:
                gif_filter = (
                    f"[0:v]scale={args.gif_width}:-1:flags=lanczos,split[video][palette_input];"
                    "[palette_input]palettegen=max_colors=128[palette];"
                    "[video][palette]paletteuse=dither=none:diff_mode=rectangle"
                )
            ffmpeg(
                "-i", str(intermediate), "-filter_complex", gif_filter,
                "-loop", "0", str(stage / "final.gif"),
            )
            outputs.append("final.gif")
        with FileLock(destination / ".publish.lock"):
            for name in outputs:
                (stage / name).replace(destination / name)
    return {
        "frames": total, "fps": fps, "source_start_frame": start,
        "audio": str(audio) if audio is not None else None,
        "outputs": [str(destination / name) for name in outputs],
    }


def original_example(preset: dict, args: argparse.Namespace) -> dict:
    name, job = "button", "original-button-demo"
    selected_scenes(preset, name, args.occurrence)
    motion = preset["motions"][name]
    frames = [pose["reference_frame"] for pose in motion["poses"]]
    source = reference_source(args.source).resolve()
    if not source.is_file():
        raise ValueError("Place the MOV at assets/reference/source/reference.mov or pass its path with --source.")
    directory = REFERENCE_DIR / "examples" / f"button-{args.occurrence}"
    directory.mkdir(parents=True, exist_ok=True)
    sheet_path = directory / "button-sheet.png"
    with FileLock(directory.parent / ".prepare.lock"):
        with tempfile.TemporaryDirectory(dir=directory) as staging:
            staging = Path(staging)
            images = extract_reference_frames(source, frames, staging)
            sheet = make_reference_sheet([images[frame] for frame in frames], preset)
            sheet_cells(sheet, len(frames))
            store_image(sheet, assets_for(job, name, motion)[0], replace=True)
            store_image(sheet, sheet_path, replace=True)
            for path in images.values():
                path.replace(directory / path.name)
        result = render(preset, argparse.Namespace(
            motion=name, job=job, occurrence=args.occurrence, format="both", audio=source,
            silent=False, motion_track=None, gif_width=min(preset["width"], 320),
            variant=None, preset=args.preset,
        ))
    return {**result, "sheet": str(sheet_path), "reference_images": [str(directory / images[n].name) for n in frames]}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preset", type=Path, default=DEFAULT_PRESET)
    commands = parser.add_subparsers(dest="command", required=True)

    def command(name: str, function, *, needs_job: bool = True, motion: str | None = None):
        sub = commands.add_parser(name)
        sub.set_defaults(function=function)
        if needs_job:
            sub.add_argument("--job", type=safe_name, required=True)
        if motion is not None:
            sub.add_argument("--motion", type=safe_name, required=motion == "one", default="all")
        return sub

    for name in ("register-design", "register-style"):
        design = command(name, register_design)
        design.add_argument("--image", type=Path, required=True)
    planning = command("plan", plan, motion="all")
    planning.add_argument("--lang", choices=PLAN_LANGUAGES, default="ko", help="Language of the pose and artwork instructions (default: ko).")
    planning.add_argument("--variant", type=safe_name, help="Plan the assets for a full-timeline variant.")
    reference = command("references", references, needs_job=False, motion="all")
    reference.add_argument("--source", type=Path)
    reference.add_argument("--extract-audio", action="store_true", help="Save the source audio as a timeline-aligned WAV.")
    example = command("original-example", original_example, needs_job=False)
    example.add_argument("--source", type=Path)
    example.add_argument("--occurrence", type=int, default=1)
    for name in ("import-sheet", "import-overlay"):
        ingest = command(name, import_image, motion="one")
        ingest.add_argument("--image", type=Path, required=True)
        ingest.add_argument("--replace", action="store_true")
        if name == "import-overlay":
            ingest.add_argument("--overlay", type=safe_name, required=True)
    export = command("render", render, motion="all")
    export.add_argument("--occurrence", type=int)
    export.add_argument("--variant", type=safe_name, help="Substitute an alternate motion in the full timeline.")
    export.add_argument("--format", choices=("both", "mp4", "gif"), default="both")
    export.add_argument("--motion-track", type=Path, help="Apply frame-by-frame motion and save a separate render.")
    export.add_argument("--gif-width", type=int, help="Export a smaller GIF while retaining the original frame rate.")
    sound = export.add_mutually_exclusive_group()
    sound.add_argument("--audio", type=Path, help="Override assets/audio/reference-audio.wav for MP4 output.")
    sound.add_argument("--silent", action="store_true", help="Export an MP4 without audio, even if a local WAV is available.")

    args = parser.parse_args()
    try:
        preset = json.loads(args.preset.read_text(encoding="utf-8"))
        validate_preset(preset)
        result = args.function(preset, args)
    except (ValueError, OSError, KeyError, TypeError, argparse.ArgumentTypeError, subprocess.CalledProcessError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    print(json.dumps(result, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

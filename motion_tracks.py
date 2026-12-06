"""Frame-by-frame transforms for the existing pose artwork."""
from __future__ import annotations

import json
import math
from pathlib import Path

from PIL import Image


def read_tracks(path: Path, scenes: list[dict]) -> dict[int, dict]:
    tracks = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(tracks, dict):
        raise ValueError("The motion track must be an object keyed by scene start frame.")
    result = {}
    remaining = set(tracks)
    for scene in scenes:
        start = scene["start"]
        key = str(start)
        if key not in tracks:
            continue
        remaining.remove(key)
        track = tracks[key]
        samples = track["frames"]
        if scene["motion"] == "black" or track["motion"] != scene["motion"] or len(samples) != scene["end"] - start:
            raise ValueError(f"Motion track does not match the preset scene at frame {start}.")
        for sample in samples:
            if len(sample) != 5 or not all(type(value) in (float, int) and math.isfinite(value) for value in sample):
                raise ValueError(f"Expected five finite transform values in scene {start}.")
            dx, dy, sx, sy, angle = sample
            if not (abs(dx) <= 1 and abs(dy) <= 1 and 0.25 <= sx <= 4 and 0.25 <= sy <= 4 and abs(angle) <= 180):
                raise ValueError(f"Motion out of range in scene {start}.")
        for field in ("local", "pinned"):
            if field in track:
                x, y, rx, ry = track[field]
                if not (0 <= x <= 1 and 0 <= y <= 1 and 0 < rx <= 1 and 0 < ry <= 1):
                    raise ValueError(f"Invalid normalized {field} ellipse in scene {start}.")
        if not all(0 <= value <= 1 for value in track.get("layer_follow", {}).values()):
            raise ValueError(f"Invalid overlay follow amount in scene {start}.")
        for asset, overlay_samples in track.get("layer_motion", {}).items():
            if len(overlay_samples) != len(samples):
                raise ValueError(f"Overlay track {asset} must match the scene at frame {start}.")
            for x, y, rotation, opacity in overlay_samples:
                if not (
                    abs(x) <= 1 and abs(y) <= 1 and abs(rotation) <= 180 and 0 <= opacity <= 1
                ):
                    raise ValueError(f"Invalid overlay motion for {asset} in scene {start}.")
        result[start] = track
    if remaining:
        raise ValueError(f"Unknown motion track scene start(s): {', '.join(sorted(remaining))}.")
    return result


def ease(value: float) -> float:
    value = min(1, max(0, value))
    return value * value * (3 - 2 * value)


def pose_source(size: tuple[int, int], track: dict, sample: list[float]):
    dx, dy, sx, sy, angle = sample
    width, height = size
    local = track.get("local")
    pinned = track.get("pinned")
    px, py = local[:2] if local else (0.5, 0.52)
    radians = math.radians(angle)
    cosine, sine = math.cos(radians), math.sin(radians)

    def distance(x, y, ellipse):
        cx, cy, rx, ry = ellipse
        return math.hypot((x - cx) / rx, (y - cy) / ry)

    def source(x, y):
        u, v = x / width, y / height
        if local:
            weight = ease((1 - distance(u, v, local)) / 0.55)
        else:
            weight = 1 - ease((v - 0.65) / 0.32)
        if pinned:
            weight *= ease((distance(u, v, pinned) - 0.8) / 0.55)
        if not weight:
            return x, y
        ex, ey = (u - px - dx) * width, (v - py - dy) * height
        mapped_x = px * width + (cosine * ex + sine * ey) / sx
        mapped_y = py * height + (-sine * ex + cosine * ey) / sy
        return x + (mapped_x - x) * weight, y + (mapped_y - y) * weight

    return source


def move_pose_anchor(point: tuple[float, float], size: tuple[int, int], track: dict, sample: list[float]) -> tuple[float, float]:
    source = pose_source(size, track, sample)
    x, y = point
    for _ in range(20):
        mapped_x, mapped_y = source(x, y)
        dx, dy = point[0] - mapped_x, point[1] - mapped_y
        x, y = x + dx, y + dy
        if abs(dx) + abs(dy) < 0.05:
            break
    return x, y


def warp_pose(image: Image.Image, track: dict, sample: list[float]) -> Image.Image:
    if sample == [0, 0, 1, 1, 0]:
        return image
    width, height = image.size
    source = pose_source(image.size, track, sample)
    tile = max(8, round(min(width, height) / 32))
    xs = [*range(0, width, tile), width]
    ys = [*range(0, height, tile), height]
    grid = [[source(x, y) for x in xs] for y in ys]
    mesh = []
    for j, (top, bottom) in enumerate(zip(ys, ys[1:])):
        for i, (left, right) in enumerate(zip(xs, xs[1:])):
            quad = (*grid[j][i], *grid[j + 1][i], *grid[j + 1][i + 1], *grid[j][i + 1])
            mesh.append(((left, top, right, bottom), quad))
    return image.transform(image.size, Image.Transform.MESH, mesh, Image.Resampling.BICUBIC, fillcolor="black")

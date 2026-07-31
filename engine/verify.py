"""Verification for manim-engine: duration probing and NumPy-vectorized frame analysis."""
import math
import subprocess
import numpy as np

from engine import tools


def probe_duration(path: str) -> float:
    """Return video duration in seconds."""
    return tools.probe_duration(path)


def _extract_rgb_frame(path: str, at_s: float) -> tuple[int, int, bytes]:
    """Return (w, h, raw_bytes) of one RGB24 frame at time at_s."""
    ffmpeg = tools.ffmpeg_exe()
    if ffmpeg is None:
        raise RuntimeError("no ffmpeg found — run doctor or pip install imageio-ffmpeg")
    p = subprocess.run(
        [ffmpeg, "-v", "error", "-ss", str(at_s), "-i", path,
         "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
        capture_output=True)
    if p.returncode != 0:
        raise RuntimeError(p.stderr.decode().strip()[:300] or "ffmpeg frame extraction failed")
    w, h = tools.probe_dims(path)
    data = p.stdout
    expected_bytes = w * h * 3
    if len(data) < expected_bytes:
        raise RuntimeError(f"frame extraction returned {len(data)} bytes, expected {expected_bytes}")
    return w, h, data[:expected_bytes]


def _frame_stats(w: int, h: int, data: bytes) -> dict:
    """Sample every 2nd pixel using NumPy; return dark fraction and per-color pixel positions."""
    arr = np.frombuffer(data, dtype=np.uint8).reshape((h, w, 3))
    sub = arr[::2, ::2, :]  # Sample 1/4 pixels
    r = sub[:, :, 0].astype(np.int16)
    g = sub[:, :, 1].astype(np.int16)
    b = sub[:, :, 2].astype(np.int16)

    lum = 0.299 * r + 0.587 * g + 0.114 * b
    dark_mask = lum < 140
    dark_fraction = float(np.mean(dark_mask))

    masks = {
        "yellow": (r > 190) & (g > 190) & (b < 120),
        "blue": (b > 140) & (r < 110),
        "red": (r > 180) & (g < 110) & (b < 110),
        "orange": (r > 200) & (g > 90) & (g < 180) & (b < 80),
        "green": (g > 170) & (g > r + 40) & (g > b + 40),
        "white": (r > 235) & (g > 235) & (b > 235),
        "dark": lum < 90,
        "any-ink": lum < 140,
    }

    counts = {}
    px = {}
    for name, mask in masks.items():
        indices = np.argwhere(mask)  # shape (N, 2), elements [y_idx, x_idx]
        counts[name] = len(indices)
        if len(indices) > 0:
            # Map sampled indices back to frame coordinates
            y_coords = indices[:, 0] * 2
            x_coords = indices[:, 1] * 2
            px[name] = list(zip(x_coords.tolist(), y_coords.tolist()))
        else:
            px[name] = []

    return {"dark_fraction": dark_fraction, "counts": counts, "px": px}


def run_check(chk: dict, video: str, resolution: list[int]) -> dict:
    """Run one plan check: {at, type: density|centroid|count, ...}. Returns result dict."""
    at_time = chk.get("at", 0.0)
    ctype = chk.get("type", "unknown")
    res = {"at": at_time, "type": ctype}

    try:
        w, h, data = _extract_rgb_frame(video, at_time)
    except Exception as e:
        return {**res, "ok": False, "error": str(e)}

    stats = _frame_stats(w, h, data)

    if ctype == "density":
        frac = stats["dark_fraction"]
        got = round(frac, 5)
        expect = chk.get("min_fraction", 0.001)
        return {**res, "ok": frac >= expect, "measured": got, "expected_min": expect}

    if ctype == "centroid":
        color = chk.get("color", "blue")
        pts = stats["px"].get(color, [])
        if not pts:
            return {**res, "ok": False, "error": f"no {color} pixels found", "measured": None}
        cx = sum(p[0] for p in pts) / len(pts)
        cy = sum(p[1] for p in pts) / len(pts)
        exp = chk.get("expected")  # [x, y] at plan resolution
        scale = w / resolution[0]
        ex, ey = exp[0] * scale, exp[1] * scale
        tol = chk.get("tol", 10) * scale
        dist = math.hypot(cx - ex, cy - ey)
        return {
            **res,
            "ok": dist <= tol,
            "measured": [round(cx, 1), round(cy, 1)],
            "expected": [round(ex, 1), round(ey, 1)],
            "distance_px": round(dist, 1),
            "tol": round(tol, 1),
        }

    if ctype == "count":
        color = chk.get("color", "yellow")
        got = stats["counts"].get(color, 0)
        area_ratio = (w / resolution[0]) * (h / resolution[1])
        got_full = got * 4.0  # _frame_stats samples 1 in 4 pixels (every 2nd on x and y)
        expect = chk.get("min_count", 1) * area_ratio
        return {**res, "ok": got_full >= expect, "measured": round(got_full), "expected_min": round(expect, 1)}

    return {**res, "ok": False, "error": f"unknown check type {ctype!r}"}

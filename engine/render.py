"""Render orchestration for manim-engine: code generation, Manim execution, stream concatenation."""
import glob
import json
import os
import shutil
import subprocess
import sys

import engine.plan as plan_mod
from engine import tools

ENGINE_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def generate_segment(seg: dict, gen_dir: str, plan_dir: str) -> tuple[str, str]:
    """Write the per-segment scene file, return (seg_py_path, class_name)."""
    class_name = "".join(c for c in seg["id"].title() if c.isalnum()) + "Scene"
    file_name = f"{seg['id']}.py"
    seg_path = os.path.join(gen_dir, file_name)
    seg_json = json.dumps(seg, ensure_ascii=False)
    engine_root_norm = ENGINE_ROOT.replace("\\", "/")

    if seg["kind"] == "custom":
        module_path = plan_mod.abs_path({"_plan_dir": plan_dir}, seg["module"]).replace("\\", "/")
        cls_name = seg["class"]
        src = (
            "import sys, os\n"
            f"if {engine_root_norm!r} not in sys.path:\n"
            f"    sys.path.insert(0, {engine_root_norm!r})\n"
            "from engine.scenes import load_custom as _load_custom\n"
            f"_base = _load_custom({module_path!r}, {cls_name!r})\n"
            f"class {class_name}(_base):\n"
            "    pass\n"
        )
    else:
        src = (
            "import sys, os\n"
            f"if {engine_root_norm!r} not in sys.path:\n"
            f"    sys.path.insert(0, {engine_root_norm!r})\n"
            "from engine.scenes import builder_for as _builder_for\n"
            f"class {class_name}(_builder_for({seg_json})):\n"
            f"    SEGMENT = {seg_json}\n"
        )

    with open(seg_path, "w", encoding="utf-8") as f:
        f.write(src)
    return seg_path, class_name


def _get_manim_cmd() -> list[str]:
    """Resolve the manim execution command (prefer python -m manim, fallback to manim executable)."""
    manim_bin = shutil.which("manim")
    if manim_bin:
        return [manim_bin]
    return [sys.executable, "-m", "manim"]


def render_segment(seg_py: str, class_name: str, media_dir: str, width: int, height: int, fps: int) -> dict:
    """Render a single segment Python scene file using Manim."""
    os.makedirs(media_dir, exist_ok=True)
    manim_cmd = _get_manim_cmd()
    cmd = [
        *manim_cmd, "--disable_caching", "--media_dir", media_dir,
        "--resolution", f"{width},{height}", "--fps", str(fps),
        seg_py, class_name,
    ]

    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        output = (proc.stderr or proc.stdout or "").strip()
        lines = [line for line in output.splitlines() if line.strip()]
        error_msg = "\n".join(lines[-8:]) if lines else "Manim render failed with unknown error"
        return {"ok": False, "error": error_msg}

    # Deterministic MP4 lookup: newest <class_name>.mp4 under media_dir,
    # excluding partial_movie_files (manim's intermediate chunks).
    target_pattern = os.path.join(media_dir, "**", f"{class_name}.mp4")
    matching_mp4s = [p for p in glob.glob(target_pattern, recursive=True)
                     if "partial_movie_files" not in p]

    if matching_mp4s:
        target_mp4 = max(matching_mp4s, key=os.path.getmtime)
    else:
        # Fallback to any MP4 in media_dir sorted by modification time
        all_mp4s = sorted(glob.glob(os.path.join(media_dir, "**", "*.mp4"), recursive=True),
                          key=os.path.getmtime)
        if not all_mp4s:
            return {"ok": False, "error": f"Manim completed but no output MP4 found for '{class_name}'"}
        target_mp4 = all_mp4s[-1]

    from engine.verify import probe_duration
    try:
        dur = probe_duration(target_mp4)
    except Exception as e:
        return {"ok": False, "error": f"failed to probe duration for {target_mp4}: {e}"}

    return {"ok": True, "file": target_mp4, "duration": round(dur, 2)}


def concat(seg_results: list[dict], out_path: str) -> tuple[bool, str | list[str] | None]:
    """Concatenate rendered video segments using FFmpeg concat demuxer."""
    out_dir = os.path.dirname(os.path.abspath(out_path))
    os.makedirs(out_dir, exist_ok=True)
    list_file = os.path.join(out_dir, ".concat.txt")

    try:
        with open(list_file, "w", encoding="utf-8") as f:
            for r in seg_results:
                clean_path = r["file"].replace("\\", "/")
                f.write(f"file '{clean_path}'\n")

        ffmpeg = tools.ffmpeg_exe()
        if ffmpeg is None:
            return False, "no ffmpeg found — run doctor or pip install imageio-ffmpeg"

        proc = subprocess.run(
            [ffmpeg, "-y", "-f", "concat", "-safe", "0", "-i", list_file, "-c", "copy", out_path],
            capture_output=True, text=True)

        if proc.returncode != 0:
            err_lines = (proc.stderr or "").strip().splitlines()
            return False, err_lines[-5:] if err_lines else ["FFmpeg concat failed"]

        return True, None
    finally:
        if os.path.exists(list_file):
            try:
                os.remove(list_file)
            except OSError:
                pass

"""Render orchestration for manim-engine: code generation, Manim execution, stream concatenation."""
from concurrent.futures import ThreadPoolExecutor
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
            "import sys, os, json as _json\n"
            f"if {engine_root_norm!r} not in sys.path:\n"
            f"    sys.path.insert(0, {engine_root_norm!r})\n"
            "from engine.scenes import builder_for as _builder_for\n"
            f"_seg = _json.loads({seg_json!r})\n"
            f"class {class_name}(_builder_for(_seg)):\n"
            "    SEGMENT = _seg\n"
        )

    with open(seg_path, "w", encoding="utf-8") as f:
        f.write(src)
    return seg_path, class_name


def _get_manim_cmd() -> list[str]:
    """Resolve the manim execution command."""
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

    proc = subprocess.run(cmd, capture_output=True, encoding="utf-8", errors="replace")
    if proc.returncode != 0:
        output = (proc.stderr or proc.stdout or "").strip()
        lines = [line for line in output.splitlines() if line.strip()]
        error_msg = "\n".join(lines[-8:]) if lines else "Manim render failed with unknown error"
        return {"ok": False, "error": error_msg}

    target_pattern = os.path.join(media_dir, "**", f"{class_name}.mp4")
    matching_mp4s = [p for p in glob.glob(target_pattern, recursive=True)
                     if "partial_movie_files" not in p]

    if matching_mp4s:
        target_mp4 = max(matching_mp4s, key=os.path.getmtime)
    else:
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


def _render_worker(args: tuple) -> tuple[int, dict]:
    seg, gen_dir, plan_dir, media_root, width, height, fps, index = args
    try:
        seg_py, class_name = generate_segment(seg, gen_dir, plan_dir)
        res = render_segment(seg_py, class_name, os.path.join(media_root, seg["id"]), width, height, fps)
    except Exception as e:
        res = {"ok": False, "error": str(e)}
    return index, {"id": seg["id"], "kind": seg["kind"], **res}


def render_segments_parallel(segments: list[dict], gen_dir: str, plan_dir: str,
                             media_root: str, width: int, height: int, fps: int,
                             jobs: int | None = None) -> list[dict]:
    """Render all plan segments in parallel across CPU cores, maintaining strict segment order."""
    if jobs is None or jobs <= 0:
        jobs = min(os.cpu_count() or 4, len(segments))

    if jobs == 1 or len(segments) <= 1:
        results = []
        for i, seg in enumerate(segments):
            _, res = _render_worker((seg, gen_dir, plan_dir, media_root, width, height, fps, i))
            results.append(res)
        return results

    tasks = [(seg, gen_dir, plan_dir, media_root, width, height, fps, i)
             for i, seg in enumerate(segments)]

    with ThreadPoolExecutor(max_workers=jobs) as executor:
        indexed_results = list(executor.map(_render_worker, tasks))

    indexed_results.sort(key=lambda x: x[0])
    return [res for _, res in indexed_results]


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
            capture_output=True, encoding="utf-8", errors="replace")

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

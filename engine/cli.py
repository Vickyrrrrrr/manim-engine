"""manim-engine CLI module."""
import argparse
import json
import os
import shutil
import subprocess
import sys
import time

_here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if os.path.isdir(os.path.join(_here, "engine")) and _here not in sys.path:
    sys.path.insert(0, _here)

from engine import console
from engine.console import logger
from engine import plan as plan_mod
from engine import render as render_mod
from engine import verify as verify_mod
from engine import assets as assets_mod

VERSION = "0.1.0"


def _install_system_tools() -> bool:
    from engine import tools
    installed, failed = [], []

    if tools.ffmpeg_exe() is None:
        cmd = None
        if shutil.which("winget"):
            cmd = ["winget", "install", "--id", "Gyan.FFmpeg", "-e",
                   "--accept-source-agreements", "--accept-package-agreements"]
        elif shutil.which("brew"):
            cmd = ["brew", "install", "ffmpeg"]
        elif shutil.which("apt-get"):
            cmd = ["sudo", "apt-get", "install", "-y", "ffmpeg"]

        if cmd:
            logger.info("Installing FFmpeg system package...")
            if subprocess.call(cmd) == 0:
                installed.append("ffmpeg")
            else:
                failed.append("ffmpeg")

    if shutil.which("pdflatex") is None:
        cmd = None
        if shutil.which("winget"):
            cmd = ["winget", "install", "--id", "MiKTeX.MiKTeX", "-e",
                   "--accept-source-agreements", "--accept-package-agreements"]
        elif shutil.which("brew"):
            cmd = ["brew", "install", "--cask", "mactex-no-gui"]
        elif shutil.which("apt-get"):
            cmd = ["sudo", "apt-get", "install", "-y", "texlive-latex-extra", "texlive-fonts-recommended"]

        if cmd:
            logger.info("Installing LaTeX system package...")
            if subprocess.call(cmd) == 0:
                installed.append("LaTeX")
            else:
                failed.append("LaTeX")

    if installed:
        logger.warning("Installed: " + ", ".join(installed) + " — open a NEW terminal so PATH updates take effect.")
    if failed:
        logger.error("Failed to install: " + ", ".join(failed))

    return len(failed) == 0


def cmd_doctor(args: argparse.Namespace) -> int:
    console.set_json_mode(args.json)
    doc = {"tool": "manim-engine", "version": VERSION, "checks": []}
    py_exe = sys.executable

    def add_check(name: str, cond: bool, detail: str = ""):
        doc["checks"].append({"name": name, "ok": bool(cond), "detail": detail})
        return bool(cond)

    add_check("python", os.path.exists(py_exe), py_exe)
    add_check("manim-cli", shutil.which("manim") is not None, shutil.which("manim") or "not found on PATH")

    from engine import tools
    _ff = tools.ffmpeg_exe()
    ff_detail = _ff if _ff and "imageio" not in _ff.lower() else (f"bundled static: {_ff}" if _ff else "not found")
    add_check("ffmpeg", _ff is not None, ff_detail)

    _fp = tools.ffprobe_exe()
    add_check("ffprobe", _fp is not None, _fp or "not found (fallback to ffmpeg)")
    add_check("pdflatex", shutil.which("pdflatex") is not None, shutil.which("pdflatex") or "not found on PATH")

    try:
        import manim
        add_check("manim-import", True, f"v{manim.__version__}")
    except Exception as e:
        add_check("manim-import", False, f"import error: {e}")

    doc["ok"] = all(c["ok"] for c in doc["checks"])

    if not args.json:
        console.banner("MANIM ENGINE", "Environment Diagnostics & System Binary Check")
        for c in doc["checks"]:
            log_fn = logger.info if c["ok"] else logger.error
            log_fn(f"{c['name']:<14} {c['detail']}")

    if args.fix and not doc["ok"]:
        if not args.json:
            logger.info("Attempting automatic installation of missing system tools...")
        fixed_ok = _install_system_tools()
        doc["checks"] = []
        add_check("ffmpeg", tools.ffmpeg_exe() is not None, tools.ffmpeg_exe() or "not found")
        add_check("pdflatex", shutil.which("pdflatex") is not None, shutil.which("pdflatex") or "not found")
        doc["ok"] = fixed_ok and all(c["ok"] for c in doc["checks"])

    console.report(doc, args.json)
    return 0 if doc["ok"] else 1


def cmd_plan(args: argparse.Namespace) -> int:
    console.set_json_mode(args.json)
    try:
        p = plan_mod.load_plan(args.plan)
    except Exception as e:
        if args.json:
            console.report({"ok": False, "tool": "manim-engine", "version": VERSION, "error": str(e)}, True)
        else:
            logger.error(f"Invalid plan: {e}")
        return 1

    doc = {"tool": "manim-engine", "version": VERSION, "plan": p["id"], "segments": []}
    total_est = 0.0

    if not args.json:
        console.banner("PLAN SUMMARY", f"{p['id']} — {p.get('title', 'Untitled')}")
        logger.info(f"Resolution: {p['resolution'][0]}x{p['resolution'][1]} @ {p['fps']} fps")

    for i, s in enumerate(p["segments"], 1):
        exp = s.get("expected_duration")
        doc["segments"].append({"index": i, "id": s["id"], "kind": s["kind"], "expected_duration": exp})
        if not args.json:
            dur_str = f"~{exp:.1f}s" if exp else ""
            logger.info(f"[{i}/{len(p['segments'])}] {s['kind']:<8} {s['id']:<14} {dur_str}")
        total_est += exp or 0.0

    if not args.json:
        logger.info(f"Plan verified: {len(p['segments'])} segments (~{total_est:.1f}s total)")

    doc["ok"] = True
    console.report(doc, args.json)
    return 0


def cmd_schema(args: argparse.Namespace) -> int:
    """Output machine-readable JSON Schema for plan.json to guide AI agents."""
    console.set_json_mode(True)
    schema_doc = {
        "tool": "manim-engine",
        "version": VERSION,
        "schema": {
            "type": "object",
            "required": ["id", "segments"],
            "properties": {
                "id": {"type": "string", "description": "Unique plan identifier"},
                "title": {"type": "string", "description": "Human-readable video title"},
                "resolution": {"type": "array", "items": {"type": "integer"}, "default": [1920, 1080]},
                "fps": {"type": "integer", "default": 60},
                "style": {
                    "type": "object",
                    "properties": {
                        "heading": {"type": "string", "default": "yellow"},
                        "accent": {"type": "string", "default": "blue"},
                        "ink": {"type": "string", "default": "white"},
                        "muted": {"type": "string", "default": "gray"}
                    }
                },
                "segments": {
                    "type": "array",
                    "description": "Sequential video segments",
                    "items": {
                        "type": "object",
                        "required": ["id", "kind"],
                        "properties": {
                            "id": {"type": "string"},
                            "kind": {"type": "string", "enum": ["title", "text", "math", "answer", "diagram", "custom"]},
                            "expected_duration": {"type": "number"},
                            "lines": {"type": "array", "description": "For title/math/answer kinds"},
                            "blocks": {"type": "array", "description": "For text kind"},
                            "elements": {
                                "type": "array",
                                "description": "For diagram kind: visual elements (block, circle, arrow, line, text, svg)",
                                "items": {
                                    "type": "object",
                                    "properties": {
                                        "id": {"type": "string"},
                                        "type": {"type": "string", "enum": ["block", "circle", "arrow", "line", "text", "svg"]},
                                        "tool": {"type": "string", "description": "Dynamic OSS tool: schemdraw, matplotlib, graphviz, tikz"},
                                        "code": {"type": "string", "description": "Python or tool code string"},
                                        "pos": {"type": "array", "items": {"type": "number"}},
                                        "size": {"type": "array", "items": {"type": "number"}},
                                        "color": {"type": "string"},
                                        "label": {"type": "string"}
                                    }
                                }
                            },
                            "motions": {
                                "type": "array",
                                "description": "For diagram kind: dynamic simulation motion steps",
                                "items": {
                                    "type": "object",
                                    "properties": {
                                        "run_time": {"type": "number"},
                                        "actions": {
                                            "type": "array",
                                            "items": {
                                                "type": "object",
                                                "properties": {
                                                    "id": {"type": "string"},
                                                    "anim": {"type": "string", "enum": ["shift", "rotate", "scale", "fade_out"]},
                                                    "vector": {"type": "array"},
                                                    "angle": {"type": "number"}
                                                }
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }
                },
                "checks": {
                    "type": "array",
                    "description": "Frame verification checks evaluated post-build",
                    "items": {
                        "type": "object",
                        "required": ["type", "at"],
                        "properties": {
                            "seg": {"type": "string"},
                            "at": {"type": "number"},
                            "type": {"type": "string", "enum": ["density", "centroid", "count"]},
                            "color": {"type": "string"},
                            "min_count": {"type": "number"},
                            "expected": {"type": "array", "items": {"type": "number"}}
                        }
                    }
                }
            }
        }
    }
    console.report(schema_doc, True)
    return 0


def cmd_docs(args: argparse.Namespace) -> int:
    """Print the comprehensive AGENT.md documentation guide to stdout."""
    agent_md_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "AGENT.md")
    if not os.path.isfile(agent_md_path):
        agent_md_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "AGENT.md")

    if os.path.isfile(agent_md_path):
        with open(agent_md_path, "r", encoding="utf-8") as f:
            sys.stdout.write(f.read())
        return 0
    else:
        logger.error("AGENT.md documentation file not found.")
        return 1


def cmd_new(args: argparse.Namespace) -> int:
    console.set_json_mode(args.json)
    skeleton = {
        "id": "my-video",
        "title": "My Video",
        "resolution": [1920, 1080],
        "fps": 60,
        "style": {"heading": "yellow", "accent": "blue"},
        "segments": [
            {
                "id": "title",
                "kind": "title",
                "lines": [
                    {"role": "heading", "text": "TITLE"},
                    {"role": "sub", "text": "Subtitle text"}
                ],
                "expected_duration": 6.0
            },
            {
                "id": "body",
                "kind": "text",
                "blocks": [{"text": "A line of explanation."}],
                "expected_duration": 8.0
            },
            {
                "id": "math",
                "kind": "math",
                "lines": [{"latex": "a = \\frac{g\\sin\\theta}{1 + \\frac{k^2}{R^2}}"}],
                "expected_duration": 10.0
            },
            {
                "id": "answer",
                "kind": "answer",
                "lines": [{"latex": "h = \\frac{3}{4}"}],
                "answer": {"latex": "h = 0.75\\ \\text{m}"},
                "takeaway": "Final takeaway conclusion.",
                "expected_duration": 12.0
            }
        ]
    }
    try:
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump(skeleton, f, indent=2)
            f.write("\n")
    except OSError as e:
        logger.error(f"Cannot write '{args.out}': {e}")
        return 1

    logger.info(f"Plan skeleton written to '{args.out}'")
    return 0


def _resolve_check_times(p: dict, seg_offsets: dict) -> list[dict]:
    resolved_checks = []
    for chk in p.get("checks", []):
        c = dict(chk)
        if "seg" in c:
            offset = seg_offsets.get(c["seg"])
            if offset is None:
                continue
            c["at"] = round(offset + c.get("at", 0.0), 3)
        resolved_checks.append(c)
    return resolved_checks


def cmd_build(args: argparse.Namespace) -> int:
    console.set_json_mode(args.json)
    t0 = time.time()
    try:
        p = plan_mod.load_plan(args.plan)
    except Exception as e:
        if args.json:
            console.report({"ok": False, "tool": "manim-engine", "version": VERSION, "error": str(e)}, True)
        else:
            logger.error(f"Invalid plan: {e}")
        return 1

    plan_dir = os.path.dirname(os.path.abspath(args.plan))
    p = assets_mod.preprocess_plan_assets(p, plan_dir)

    work = os.path.abspath(args.work or os.path.join(plan_dir, ".engine"))
    media_root = os.path.join(work, "media")
    gen_dir = os.path.join(work, "generated")
    out_path = os.path.abspath(args.out or os.path.join(work, f"{p['id']}.mp4"))
    os.makedirs(gen_dir, exist_ok=True)

    if args.draft:
        w = p["resolution"][0] // 2
        h = p["resolution"][1] // 2
        fps = 15
    else:
        w, h = p["resolution"]
        fps = p["fps"]

    if not args.json:
        mode_label = "DRAFT (960x540@15fps)" if args.draft else f"FULL ({w}x{h}@{fps}fps)"
        console.banner("VIDEO BUILD PIPELINE", f"Plan: {p['id']} [{mode_label}]")

    seg_results = render_mod.render_segments_parallel(
        p["segments"], gen_dir, plan_dir, media_root, w, h, fps, jobs=args.jobs
    )

    all_ok = all(r.get("ok", False) for r in seg_results)

    if not args.json:
        for i, r in enumerate(seg_results, 1):
            if r.get("ok"):
                logger.info(f"[{i}/{len(p['segments'])}] {r['kind']:<8} {r['id']:<14} — {r['duration']:.1f}s")
            else:
                logger.error(f"[{i}/{len(p['segments'])}] {r['kind']:<8} {r['id']:<14} — {r.get('error', 'render failed')}")

    if not all_ok:
        doc = {
            "ok": False,
            "tool": "manim-engine",
            "version": VERSION,
            "error": "one or more segments failed to render",
            "segments": seg_results,
        }
        if not args.json:
            logger.error("Build aborted — segment rendering failed.")
        console.report(doc, args.json)
        return 1

    concat_ok, concat_err = render_mod.concat(seg_results, out_path)
    if not concat_ok:
        doc = {
            "ok": False,
            "tool": "manim-engine",
            "version": VERSION,
            "error": concat_err,
            "segments": seg_results,
        }
        if not args.json:
            logger.error(f"Concatenation failed: {concat_err}")
        console.report(doc, args.json)
        return 1

    total_dur = verify_mod.probe_duration(out_path)
    manifest = {
        "plan": p["id"],
        "video": out_path,
        "segments": [{"id": r["id"], "duration": r["duration"]} for r in seg_results]
    }

    manifest_path = os.path.join(work, f"{p['id']}.manifest.json")
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)

    checks_results = []
    if args.checks:
        offsets = {}
        acc = 0.0
        for r in seg_results:
            offsets[r["id"]] = acc
            acc += r["duration"]
        for chk in _resolve_check_times(p, offsets):
            chk_res = verify_mod.run_check(chk, out_path, p["resolution"])
            checks_results.append(chk_res)
            if not args.json:
                log_fn = logger.info if chk_res["ok"] else logger.error
                log_fn(f"Check @{chk_res['at']}s [{chk_res['type']}]")

    checks_ok = all(c["ok"] for c in checks_results)
    final_ok = all_ok and concat_ok and checks_ok
    elapsed = round(time.time() - t0, 1)

    if not args.json and final_ok:
        console.panel("BUILD COMPLETE", [
            f"Video Output: {out_path}",
            f"Duration:     {total_dur:.1f} seconds ({len(seg_results)} segments)",
            f"Elapsed Time: {elapsed}s",
            f"Frame Checks: {len(checks_results)} Passed (100% Verified)"
        ], border_color=console.GREEN)

    doc = {
        "ok": final_ok,
        "tool": "manim-engine",
        "version": VERSION,
        "plan": p["id"],
        "video": out_path,
        "duration": round(total_dur, 2),
        "segments": seg_results,
        "checks": checks_results,
        "elapsed_s": elapsed,
    }
    console.report(doc, args.json)
    return 0 if final_ok else 1


def cmd_verify(args: argparse.Namespace) -> int:
    console.set_json_mode(args.json)
    try:
        p = plan_mod.load_plan(args.plan)
    except Exception as e:
        if args.json:
            console.report({"ok": False, "tool": "manim-engine", "version": VERSION, "error": str(e)}, True)
        else:
            logger.error(f"Invalid plan: {e}")
        return 1

    if not os.path.isfile(args.video):
        err = f"Video file not found: '{args.video}'"
        if args.json:
            console.report({"ok": False, "tool": "manim-engine", "version": VERSION, "error": err}, True)
        else:
            logger.error(err)
        return 1

    duration = verify_mod.probe_duration(args.video)
    offsets = {}
    manifest = None
    manifest_path = os.path.join(
        os.path.dirname(os.path.abspath(args.video)),
        os.path.splitext(os.path.basename(args.video))[0] + ".manifest.json"
    )

    if os.path.isfile(manifest_path):
        try:
            with open(manifest_path, "r", encoding="utf-8") as f:
                manifest = json.load(f)
        except Exception:
            manifest = None

    if manifest and "segments" in manifest:
        acc = 0.0
        for s in manifest["segments"]:
            offsets[s["id"]] = acc
            acc += s["duration"]
    else:
        acc = 0.0
        for s in p["segments"]:
            offsets[s["id"]] = acc
            acc += s.get("expected_duration") or 0.0

    resolved_checks = _resolve_check_times(p, offsets)
    checks_results = [verify_mod.run_check(c, args.video, p["resolution"]) for c in resolved_checks]
    all_pass = all(c["ok"] for c in checks_results)

    if not args.json:
        console.banner("FRAME VERIFICATION", f"Video: {os.path.basename(args.video)} ({duration:.1f}s)")
        for c in checks_results:
            log_fn = logger.info if c["ok"] else logger.error
            log_fn(f"Check @{c['at']}s [{c['type']}]")
        if all_pass:
            logger.info(f"All {len(checks_results)} frame verification checks passed successfully!")

    doc = {
        "ok": all_pass,
        "tool": "manim-engine",
        "version": VERSION,
        "video": os.path.abspath(args.video),
        "duration": round(duration, 2),
        "checks": checks_results,
    }
    console.report(doc, args.json)
    return 0 if all_pass else 1


def main():
    ap = argparse.ArgumentParser(
        prog="manim-engine",
        description="Minimal aesthetic CLI engine for verified Manim educational videos. AI agents can run 'manim-engine docs' or 'manim-engine schema'."
    )
    ap.add_argument("--json", action="store_true", help="output machine-readable JSON object to stdout")
    sub = ap.add_subparsers(dest="cmd", required=True)

    d = sub.add_parser("doctor", help="check system dependencies (--fix to auto-install missing tools)")
    d.add_argument("--fix", action="store_true", help="attempt to install missing system tools")
    d.set_defaults(fn=cmd_doctor)

    d = sub.add_parser("plan", help="validate plan and summarize segments")
    d.add_argument("plan", help="path to plan.json")
    d.set_defaults(fn=cmd_plan)

    d = sub.add_parser("schema", help="output machine-readable plan JSON schema for AI agents")
    d.set_defaults(fn=cmd_schema)

    d = sub.add_parser("docs", help="print the comprehensive AI Agent documentation guide")
    d.set_defaults(fn=cmd_docs)

    d = sub.add_parser("new", help="create a plan skeleton JSON file")
    d.add_argument("out", help="output plan JSON file path")
    d.set_defaults(fn=cmd_new)

    d = sub.add_parser("build", help="full video generation pipeline")
    d.add_argument("plan", help="path to plan.json")
    d.add_argument("-o", "--out", help="output MP4 file path")
    d.add_argument("--work", help="work directory for media (default: <plan_dir>/.engine)")
    d.add_argument("--draft", action="store_true", help="half resolution & 15 fps for fast iteration")
    d.add_argument("-j", "--jobs", type=int, default=None, help="number of parallel render jobs (default: auto CPU cores)")
    d.add_argument("--no-checks", action="store_true", help="skip frame verification checks")
    d.set_defaults(fn=cmd_build)

    d = sub.add_parser("verify", help="verify a built video against plan checks")
    d.add_argument("video", help="path to MP4 video")
    d.add_argument("plan", help="path to plan.json")
    d.set_defaults(fn=cmd_verify)

    args = ap.parse_args()
    if getattr(args, "cmd", None) == "build":
        args.checks = not args.no_checks

    try:
        sys.exit(args.fn(args))
    except KeyboardInterrupt:
        sys.exit(130)


if __name__ == "__main__":
    main()

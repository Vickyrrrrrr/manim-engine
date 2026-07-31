"""Plan loading and schema validation for manim-engine."""
import json
import os

KINDS = {"title", "text", "math", "answer", "diagram", "custom"}
CHECK_TYPES = {"density", "centroid", "count"}

DEFAULTS = {
    "resolution": [1920, 1080],
    "fps": 60,
    "style": {},
    "checks": [],
    "ledger": [],
}


def abs_path(p, rel):
    """Resolve a plan-relative path against the plan directory (preserves absolute paths)."""
    if not rel:
        return rel
    if os.path.isabs(rel):
        return rel
    plan_dir = p.get("_plan_dir") or os.getcwd()
    return os.path.normpath(os.path.join(plan_dir, rel))


def _validate_segment(s: dict, index: int, plan: dict) -> None:
    """Validate segment structure according to its kind."""
    if not isinstance(s, dict):
        raise ValueError(f"segment [{index}] must be a JSON object")

    seg_id = s.get("id")
    if not isinstance(seg_id, str) or not seg_id.strip():
        raise ValueError(f"segment [{index}] missing non-empty 'id'")

    kind = s.get("kind")
    if kind not in KINDS:
        raise ValueError(f"segment '{seg_id}': unknown kind {kind!r} (expected one of {sorted(KINDS)})")

    exp = s.get("expected_duration")
    if exp is not None and not isinstance(exp, (int, float)):
        raise ValueError(f"segment '{seg_id}': 'expected_duration' must be a numeric value")

    if kind == "custom":
        module_rel = s.get("module")
        cls_name = s.get("class")
        if not module_rel or not isinstance(module_rel, str):
            raise ValueError(f"segment '{seg_id}': custom segment requires string 'module' path")
        if not cls_name or not isinstance(cls_name, str):
            raise ValueError(f"segment '{seg_id}': custom segment requires string 'class' name")
        mod_abs = abs_path(plan, module_rel)
        if not os.path.isfile(mod_abs):
            raise ValueError(f"segment '{seg_id}': custom module file not found at '{mod_abs}'")

    elif kind == "title":
        lines = s.get("lines")
        if lines is not None and not isinstance(lines, list):
            raise ValueError(f"segment '{seg_id}': 'lines' must be an array")

    elif kind == "text":
        blocks = s.get("blocks")
        if not isinstance(blocks, list) or len(blocks) == 0:
            raise ValueError(f"segment '{seg_id}': text segment requires non-empty 'blocks' array")
        for bi, b in enumerate(blocks):
            if not isinstance(b, dict):
                raise ValueError(f"segment '{seg_id}': block [{bi}] must be an object")
            if "text" not in b and "with" not in b:
                raise ValueError(f"segment '{seg_id}': block [{bi}] requires 'text' string or 'with' items")

    elif kind == "math":
        lines = s.get("lines")
        if not isinstance(lines, list) or len(lines) == 0:
            raise ValueError(f"segment '{seg_id}': math segment requires non-empty 'lines' array")
        for li, l in enumerate(lines):
            if not isinstance(l, dict) or "latex" not in l:
                raise ValueError(f"segment '{seg_id}': math line [{li}] requires 'latex' string")

    elif kind == "answer":
        lines = s.get("lines")
        if lines is not None and not isinstance(lines, list):
            raise ValueError(f"segment '{seg_id}': 'lines' must be an array if provided")
        ans = s.get("answer")
        if not isinstance(ans, dict) or "latex" not in ans:
            raise ValueError(f"segment '{seg_id}': answer segment requires 'answer' object with 'latex' string")

    elif kind == "diagram":
        elements = s.get("elements")
        if elements is not None and not isinstance(elements, list):
            raise ValueError(f"segment '{seg_id}': 'elements' must be an array if provided")


def _validate_checks(checks: list, plan: dict) -> None:
    """Validate frame verification check definitions."""
    if not isinstance(checks, list):
        raise ValueError("'checks' must be an array")
    for ci, c in enumerate(checks):
        if not isinstance(c, dict):
            raise ValueError(f"check [{ci}] must be an object")
        ctype = c.get("type")
        if ctype not in CHECK_TYPES:
            raise ValueError(f"check [{ci}]: unknown type {ctype!r} (expected one of {sorted(CHECK_TYPES)})")
        if "at" not in c or not isinstance(c["at"], (int, float)):
            raise ValueError(f"check [{ci}]: missing or non-numeric 'at' time")
        if ctype == "centroid" and ("expected" not in c or not isinstance(c["expected"], list) or len(c["expected"]) != 2):
            raise ValueError(f"check [{ci}]: centroid check requires 'expected' [x, y] coordinates")


def load_plan(path: str) -> dict:
    """Load and strictly validate a plan JSON file."""
    abs_plan_path = os.path.abspath(path)
    if not os.path.isfile(abs_plan_path):
        raise FileNotFoundError(f"plan file not found: '{abs_plan_path}'")

    with open(abs_plan_path, "r", encoding="utf-8") as f:
        try:
            raw = json.load(f)
        except json.JSONDecodeError as e:
            raise ValueError(f"invalid JSON in plan file '{path}': {e}")

    if not isinstance(raw, dict):
        raise ValueError("plan file content must be a JSON object")

    plan = dict(DEFAULTS)
    plan.update(raw)
    plan["_plan_dir"] = os.path.dirname(abs_plan_path)

    pid = plan.get("id")
    if not isinstance(pid, str) or not pid.strip():
        raise ValueError("plan requires a non-empty string 'id'")

    res = plan.get("resolution")
    if not (isinstance(res, list) and len(res) == 2 and all(isinstance(v, int) and v > 0 for v in res)):
        raise ValueError("'resolution' must be an array of two positive integers [width, height]")

    fps = plan.get("fps")
    if not (isinstance(fps, int) and fps > 0):
        raise ValueError("'fps' must be a positive integer")

    segments = plan.get("segments")
    if not isinstance(segments, list) or len(segments) == 0:
        raise ValueError("plan requires a non-empty 'segments' array")

    for i, seg in enumerate(segments):
        _validate_segment(seg, i, plan)

    if "checks" in raw:
        _validate_checks(plan["checks"], plan)

    return plan

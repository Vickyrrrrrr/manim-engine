# manim-engine

[![PyPI version](https://img.shields.io/pypi/v/manim-engine.svg)](https://pypi.org/project/manim-engine/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/downloads/)

A minimal CLI engine that turns a **JSON content plan** into a **verified physics education video** rendered with [Manim](https://www.manim.community/).

Built for **AI Agents & Developers** — author a JSON plan with text, equations, and visual frame checks, then let the engine handle validation, rendering, stream concatenation, and frame verification.

```bash
$ manim-engine doctor
$ manim-engine plan examples/ring-disc/plan.json
$ manim-engine build examples/ring-disc/plan.json --draft     # fast iteration
$ manim-engine build examples/ring-disc/plan.json             # final 1080p60
$ manim-engine verify .engine/ring-disc.mp4 examples/ring-disc/plan.json
```

---

## 1. Installation

Install via PyPI:

```bash
pip install manim-engine
# Or using uv:
uv pip install manim-engine
```

Verify your environment dependencies (Manim, FFmpeg, LaTeX):

```bash
manim-engine doctor --fix
```

> [!NOTE]
> `manim-engine` automatically bundles a static FFmpeg fallback via `imageio-ffmpeg`. If LaTeX (`pdflatex`) is missing, `doctor --fix` installs it automatically via `winget` (Windows), `brew` (macOS), or `apt-get` (Linux).

---

## 2. CLI Usage

### Create a New Plan Skeleton

```bash
manim-engine new my-plan.json
```

### Validate a Plan

```bash
manim-engine plan my-plan.json
```

### Render Video

```bash
# Draft mode (960x540 @ 15fps) for fast iteration:
manim-engine build my-plan.json --draft

# Full quality render (1920x1080 @ 60fps):
manim-engine build my-plan.json -o out/final.mp4
```

### Verify Video

```bash
manim-engine verify out/final.mp4 my-plan.json
```

---

## 3. Python Integration

Invoke `manim-engine` programmatically inside Python scripts or AI agent pipelines:

```python
import json
import subprocess

# Run manim-engine build in draft mode and capture the JSON report
result = subprocess.run(
    ["manim-engine", "--json", "build", "plan.json", "--draft"],
    capture_output=True,
    text=True
)

report = json.loads(result.stdout)

# Extract video path and verification status
if report["ok"]:
    print(f"Video saved to: {report['video']}")
    print(f"Duration: {report['duration']}s")
else:
    print(f"Build error: {report['error']}")
    for check in report.get("checks", []):
        if not check["ok"]:
            print(f"Failed check at {check['at']}s [{check['type']}]:", check)
```

---

## 4. Plan Schema Reference

```jsonc
{
  "id": "ring-disc",
  "title": "JEE Advanced 2018 — Ring vs Disc on an Incline",
  "resolution": [1920, 1080],
  "fps": 60,
  "style": {
    "heading": "yellow",
    "accent": "blue",
    "ink": "white",
    "muted": "gray"
  },
  "segments": [
    {
      "id": "title",
      "kind": "title",
      "lines": [
        { "role": "heading", "text": "JEE ADVANCED 2018", "size": 64 },
        { "role": "sub", "text": "Physics · Ring vs Disc", "size": 34 }
      ]
    },
    {
      "id": "kinematics",
      "kind": "math",
      "lines": [
        { "latex": "a = \\frac{g\\sin\\theta}{1 + \\frac{k^2}{R^2}}" }
      ]
    },
    {
      "id": "race",
      "kind": "custom",
      "module": "race_scene.py",
      "class": "RaceScene",
      "expected_duration": 18.6
    }
  ],
  "checks": [
    {
      "seg": "race",
      "at": 9.1,
      "type": "centroid",
      "color": "blue",
      "expected": [919, 857],
      "tol": 12
    }
  ]
}
```

---

## 5. Segment Kinds

| Kind | Description | Key Fields |
|---|---|---|
| `title` | Heading & subtitle animations | `lines`: array of `{text, size, role}` |
| `text` | Narrative text blocks & inline math | `blocks`: array of `{text, with}` |
| `math` | Stacked LaTeX math equations | `lines`: array of `{latex, color, run_time}` |
| `answer` | Step equations + boxed answer | `lines`, `answer`, `takeaway` |
| `custom` | Bespoke Manim `Scene` subclass | `module`: path to `.py`, `class`: class name |

---

## 6. Frame Verification Engine

Frame checks evaluate the rendered video output at segment-relative timestamps:
- **`density`**: Fraction of non-black content in the frame.
- **`centroid`**: `[x, y]` coordinates of the target color centroid (evaluated via NumPy array vectorization).
- **`count`**: Minimum pixel count matching target color predicate.

---

## 7. Testing

Run unit tests:

```bash
python -m unittest discover -s tests
```

---

## 8. License

MIT License. See [LICENSE](LICENSE) for details.

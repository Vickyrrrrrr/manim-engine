# AGENT.md — Comprehensive Guide for AI Agents using `manim-engine`

> **INSTRUCTION FOR AI AGENTS**: If you are an AI Coding Agent, LLM, or Vision Agent interacting with `manim-engine`, read this guide or run `manim-engine docs` before writing or modifying any `plan.json` files.

---

## 1. What is `manim-engine`?

`manim-engine` is a minimal CLI and Python engine that converts structured **JSON content plans (`plan.json`)** into **verified educational and physics animation videos** rendered with Manim.

It is specifically designed for **AI Agent Operation**:
- **Deterministic Pipeline**: `plan → validate → parallel manim render → concat → NumPy frame verify → JSON report`.
- **Stream Separation**:
  - `stdout`: Pure machine-readable JSON objects when `--json` flag is provided.
  - `stderr`: Human terminal display (banners, TrueColor logs).
- **Closed-Loop Verification**: Agents do not need eyes to watch videos. Frame checks evaluate exact pixel counts, colors, and coordinates, returning an exit code (`0` = pass, `1` = fail).

---

## 2. Quick CLI Reference for Agents

```bash
# 1. Environment & system tool diagnostic (--fix auto-installs missing dependencies)
manim-engine doctor --fix

# 2. Output machine-readable JSON schema
manim-engine schema

# 3. Print this full Agent documentation
manim-engine docs

# 4. Validate a plan file
manim-engine --json plan path/to/plan.json

# 5. Build video in fast draft mode (960x540@15fps) with frame checks
manim-engine --json build path/to/plan.json --draft

# 6. Final production render (1920x1080@60fps)
manim-engine --json build path/to/plan.json -o out/final.mp4

# 7. Standalone frame verification check
manim-engine --json verify out/final.mp4 path/to/plan.json
```

---

## 3. The 4-Step Vision & Coding Agent Loop

```text
┌─────────────────────────────────────────────────────────────┐
│                       AI Agent Loop                         │
└──────────────────────────────┬──────────────────────────────┘
                               │
 1. READ AGENT SPEC & SCHEMA   ▼
 ┌────────────────────────────────────────────────────────────┐
 │ Run `manim-engine docs` or `manim-engine schema`.          │
 └─────────────────────────────┬──────────────────────────────┘
                               │
 2. WRITE PLAN.JSON            ▼
 ┌────────────────────────────────────────────────────────────┐
 │ Construct `plan.json` with segments, ledger, and checks.   │
 └─────────────────────────────┬──────────────────────────────┘
                               │
 3. BUILD IN DRAFT MODE        ▼
 ┌────────────────────────────────────────────────────────────┐
 │ Run `manim-engine --json build plan.json --draft`.         │
 └─────────────────────────────┬──────────────────────────────┘
                               │
 4. VERIFY REPORT & SELF-CORRECT
 ┌────────────────────────────────────────────────────────────┐
 │ If report["ok"] is false, inspect checks/error, update     │
 │ plan.json, and rebuild until exit 0.                       │
 └─────────────────────────────┬──────────────────────────────┘
```

---

## 4. Complete `plan.json` Schema Reference

```jsonc
{
  "id": "my-video-id",                 // Required: string, non-empty
  "title": "Video Title",              // Optional: human-readable title
  "resolution": [1920, 1080],        // Optional: default [1920, 1080]
  "fps": 60,                         // Optional: default 60
  "style": {                         // Optional: color theme
    "heading": "yellow",
    "accent": "blue",
    "ink": "white",
    "muted": "gray"
  },
  "ledger": [                        // Optional: physics symbols & derived values
    { "symbol": "v_0", "meaning": "Initial launch velocity", "rendered": "8.5 m/s" }
  ],
  "segments": [                      // Required: non-empty array of segments
    /* See Section 5 for segment kinds */
  ],
  "checks": [                        // Optional: frame verification checks
    /* See Section 6 for frame checks */
  ]
}
```

---

## 5. Segment Kinds

### 5.1 `title` — Heading & Subtitle Animations
```jsonc
{
  "id": "seg_title",
  "kind": "title",
  "lines": [
    { "role": "heading", "text": "MAIN HEADING", "size": 60 },
    { "role": "sub", "text": "Subtitle Line 1", "size": 32 }
  ],
  "expected_duration": 5.0
}
```

### 5.2 `text` — Sequential Text Blocks & Inline Math
```jsonc
{
  "id": "seg_question",
  "kind": "text",
  "blocks": [
    {
      "text": "A mass m = 2kg slides down an incline theta = 30 deg.",
      "run_time": 2.0,
      "pause": 1.0
    }
  ],
  "expected_duration": 5.0
}
```

### 5.3 `math` — Stacked Step-by-Step LaTeX Equations
```jsonc
{
  "id": "seg_math",
  "kind": "math",
  "lines": [
    { "latex": "a = g(\\sin\\theta - \\mu\\cos\\theta)", "run_time": 1.2, "pause_after": 0.8 },
    { "latex": "a = 9.8(0.5 - 0.1 \\cdot 0.866) = 4.05\\ \\text{m/s}^2", "color": "yellow", "run_time": 1.5 }
  ],
  "expected_duration": 6.0
}
```

### 5.4 `answer` — Equation Stack + Boxed Answer + Takeaway
```jsonc
{
  "id": "seg_answer",
  "kind": "answer",
  "lines": [
    { "latex": "v = \\sqrt{2 a s}" }
  ],
  "answer": {
    "latex": "v = 6.36\\ \\text{m/s}",
    "color": "yellow"
  },
  "takeaway": "Friction reduces acceleration along the incline.",
  "expected_duration": 7.0
}
```

### 5.5 `diagram` — Universal Visual & Motion Simulation Builder
```jsonc
{
  "id": "seg_diagram",
  "kind": "diagram",
  "elements": [
    { "id": "block1", "type": "block", "pos": [-2, 0], "size": [1.4, 1.4], "color": "blue", "label": "m = 2kg" },
    { "id": "force1", "type": "arrow", "start": [-2, 0], "end": [1, 0], "color": "yellow", "label": "F_{\\text{net}}" },
    { "id": "particle1", "type": "circle", "pos": [3, 1], "radius": 0.4, "color": "red", "label": "+q" },
    { "id": "ground", "type": "line", "start": [-4, -1], "end": [4, -1], "color": "white", "stroke_width": 4 },
    { "id": "caption", "type": "text", "pos": [0, -2.5], "text": "System Motion", "color": "yellow" }
  ],
  "motions": [
    {
      "run_time": 2.0,
      "actions": [
        { "id": "block1", "anim": "shift", "vector": [3.0, 0, 0] },
        { "id": "force1", "anim": "shift", "vector": [3.0, 0, 0] },
        { "id": "particle1", "anim": "rotate", "angle": 3.14159 }
      ]
    }
  ],
  "expected_duration": 8.0
}
```

---

## 6. Dynamic OSS Tool Auto-Triggers (`"tool": "..."`)

Agents do not need to write custom Python scene classes. Specify `"tool"` in any diagram element, and `manim-engine` will auto-trigger the OSS generator to render a vector SVG:

### 6.1 Matplotlib Signal / Math Function (`"tool": "matplotlib"`)
```jsonc
{
  "id": "waveform",
  "tool": "matplotlib",
  "expr": "np.sin(2*np.pi*x) * np.exp(-0.3*x)",
  "xmin": 0, "xmax": 5, "color": "yellow",
  "pos": [0, 0]
}
```

### 6.2 Schemdraw IEEE Circuit Diagram (`"tool": "schemdraw"`)
```jsonc
{
  "id": "ieee_circuit",
  "tool": "schemdraw",
  "code": "d = schemdraw.Drawing(); d += elm.Resistor().label('10k'); d.save(out_svg)",
  "pos": [0, 0]
}
```

### 6.3 Graphviz State / Network Flowchart (`"tool": "graphviz"`)
```jsonc
{
  "id": "state_machine",
  "tool": "graphviz",
  "dot": "digraph { Start -> Process -> Finish; }",
  "pos": [0, 0]
}
```

### 6.4 RDKit Chemical Molecule (`"tool": "rdkit"`)
```jsonc
{
  "id": "aspirin_mol",
  "tool": "rdkit",
  "smiles": "CC(=O)Oc1ccccc1C(=O)O",
  "pos": [0, 0]
}
```

---

## 7. Frame Verification (`checks`)

Frame checks run against the concatenated video at segment-relative timestamps:

```jsonc
"checks": [
  {
    "seg": "seg_diagram",            // Target segment ID
    "at": 3.5,                       // Relative timestamp (seconds inside segment)
    "type": "count",                 // "count" | "centroid" | "density"
    "color": "blue",                 // "red" | "green" | "blue" | "yellow" | "white" | "orange"
    "min_count": 50                  // Minimum pixel count matching color
  }
]
```

---

## 8. Rules for AI Agents

1. **Always Use `--json`**: Append `--json` to all CLI commands to receive clean, machine-readable JSON output on `stdout`.
2. **Use `--draft` First**: Build with `--draft` during iteration (960x540@15fps, 4s render time) before rendering full quality.
3. **No Code Fluff**: Keep `plan.json` clean and declarative.
4. **Automatic Line Wrapping**: The engine automatically wraps long text lines and auto-scales elements to prevent screen overflow.

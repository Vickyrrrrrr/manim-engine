# AI Agent Specification & Vision Workflow Guide

This guide describes how an AI Vision Agent (e.g. Claude 3.5 Sonnet, GPT-4o, Google Antigravity) receives a physics problem image or diagram screenshot, derives the JSON plan specification, and renders a verified video using `manim-engine`.

---

## The Vision Agent 4-Step Loop

```text
┌─────────────────────────────────────────────────────────────┐
│                       AI Vision Agent                       │
└──────────────────────────────┬──────────────────────────────┘
                               │
 1. READ DIAGRAM / IMAGE       ▼
 ┌────────────────────────────────────────────────────────────┐
 │ Agent inspects input image (textbook circuit, inclined     │
 │ plane, thermodynamic curve, logic gate chip, or vector).   │
 └─────────────────────────────┬──────────────────────────────┘
                               │
 2. QUERY JSON SCHEMA          ▼
 ┌────────────────────────────────────────────────────────────┐
 │ Agent runs `manim-engine schema` to get the machine-       │
 │ readable specification for `plan.json`.                    │
 └─────────────────────────────┬──────────────────────────────┘
                               │
 3. GENERATE PLAN SPEC         ▼
 ┌────────────────────────────────────────────────────────────┐
 │ Agent translates image elements into `plan.json`:          │
 │ - Title & Question Text segments                            │
 │ - `"kind": "diagram"` (blocks, circles, vectors, lines)    │
 │ - `"motions"` (shift, rotate, scale, fade_out)             │
 │ - Step Math & Answer Box segments                          │
 │ - `"checks"` (at timestamp T, count/centroid verification) │
 └─────────────────────────────┬──────────────────────────────┘
                               │
 4. EXECUTE & VERIFY           ▼
 ┌────────────────────────────────────────────────────────────┐
 │ Agent runs `manim-engine --json build plan.json --draft`   │
 │ Engine renders video in parallel and returns JSON report.   │
 └────────────────────────────────────────────────────────────┘
```

---

## Command Interface for Agents

```bash
# 1. Query JSON Schema definition
manim-engine schema

# 2. Validate written plan.json
manim-engine --json plan path/to/plan.json

# 3. Build & Verify in draft mode
manim-engine --json build path/to/plan.json --draft

# 4. Final production 1080p60 render
manim-engine --json build path/to/plan.json -o out/final.mp4
```

---

## Machine-Readable Agent Output

All commands return structured JSON on `stdout` when `--json` is supplied:

```json
{
  "ok": true,
  "tool": "manim-engine",
  "version": "0.1.0",
  "plan": "chip-circuit",
  "video": "/path/to/video.mp4",
  "duration": 38.9,
  "elapsed_s": 4.1,
  "segments": [
    { "id": "title", "kind": "title", "duration": 6.1 },
    { "id": "chip_diagram", "kind": "diagram", "duration": 12.7 }
  ],
  "checks": [
    { "at": 14.1, "type": "count", "ok": true, "measured": 244, "expected_min": 2.5 }
  ]
}
```

If `ok: false`, the agent inspects `checks` or `error` and updates `plan.json` in a closed self-correcting loop!

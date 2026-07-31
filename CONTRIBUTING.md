# Contributing to `manim-engine`

Thank you for your interest in contributing to `manim-engine`! This document outlines how the project is structured, how to set up your local development environment, and the guidelines for submitting contributions.

---

## 1. Project Philosophy & Core Design

`manim-engine` is designed as a high-reliability CLI and Python engine for deterministic video generation and verification:

1. **Dual Stream Architecture**:
   - **`stdout`**: Reserved strictly for machine-readable JSON output (`--json` mode). AI agents read this stream without log pollution.
   - **`stderr`**: Reserved for human diagnostic output, visual banners, and TrueColor progress indicators.
2. **Early Schema Validation**:
   - Validate plan structures, segment configuration types, and custom Python scene module file paths **before** triggering expensive Manim renders.
3. **Vectorized Verification**:
   - Frame checks (luminance density, centroid tracking, pixel counts) use NumPy array vectorization for fast evaluation (~1–2 ms per frame).
4. **No Fluff Codebase**:
   - Clean, typed Python with direct implementations. Avoid verbose AI boilerplate comments or redundant wrappers.

---

## 2. Development Setup

### Prerequisites
- Python 3.10 or higher
- Git
- FFmpeg (bundled fallback provided via `imageio-ffmpeg`)
- LaTeX / `pdflatex` (optional, required for `MathTex` rendering)

### Local Environment Setup

1. **Fork and Clone**:
   ```bash
   git clone https://github.com/<your-username>/manim-engine.git
   cd manim-engine
   ```

2. **Create Virtual Environment & Install Editable Package**:
   ```bash
   python -m venv .venv

   # Linux / macOS
   source .venv/bin/activate

   # Windows PowerShell
   .\.venv\Scripts\Activate.ps1

   # Install editable package
   pip install -e .
   # Or using uv:
   uv pip install -e .
   ```

3. **Verify Setup**:
   ```bash
   manim-engine doctor
   ```

---

## 3. Architecture Map

```text
manim-engine/
├── engine/
│   ├── cli.py         # Subcommand argument parsing & route handlers
│   ├── console.py     # Stream-separated logging & TrueColor visual UI
│   ├── plan.py        # Strict JSON plan schema validation & path resolution
│   ├── render.py      # Manim subprocess execution & FFmpeg concat demuxer
│   ├── scenes.py      # Built-in scene builders (Title, Text, Math, Answer)
│   ├── style.py       # Color resolution & theme palette defaults
│   ├── tools.py       # External binary probing (FFmpeg, FFprobe, LaTeX)
│   └── verify.py     # NumPy-vectorized frame verification engine
├── examples/          # Reference physics plans & custom scene scripts
└── tests/             # Automated test suite
```

---

## 4. Development Guidelines

### Code Style
- Follow **PEP 8** standards.
- Add type annotations (`typing`) to all new function signatures.
- Keep comments concise and focused on non-obvious logic.

### Running Tests
All new features or bug fixes must include unit test coverage under `tests/`.

Run the test suite:
```bash
python -m unittest discover -s tests
```

### Adding a New Segment Kind

1. Define the builder subclass in `engine/scenes.py`.
2. Map the segment `kind` key in `builder_for(seg)`.
3. Add schema validation rules in `_validate_segment()` in `engine/plan.py`.
4. Add a unit test in `tests/test_render.py` or `tests/test_plan.py`.

---

## 5. Pull Request Checklist

Before opening a Pull Request:

- [ ] Unit tests pass cleanly (`python -m unittest discover -s tests`).
- [ ] `manim-engine doctor` passes in your local environment.
- [ ] Tested CLI commands (`manim-engine plan ...`, `manim-engine build ... --draft`).
- [ ] Tested `--json` mode (`manim-engine --json build ...`).
- [ ] Clear PR description describing the change and rationale.

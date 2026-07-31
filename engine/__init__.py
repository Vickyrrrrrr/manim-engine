"""manim-engine: Minimal aesthetic CLI & python engine for verified Manim educational videos."""

from engine.cli import main
from engine.plan import load_plan
from engine.render import concat, generate_segment, render_segment
from engine.verify import probe_duration, run_check

__version__ = "0.1.0"
__all__ = [
    "main",
    "load_plan",
    "generate_segment",
    "render_segment",
    "concat",
    "probe_duration",
    "run_check",
]

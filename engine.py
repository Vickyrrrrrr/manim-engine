"""manim-engine CLI — thin shim; the real implementation lives in engine.cli.

Kept at the repo root so `python engine.py ...` works without installation.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from engine.cli import main

if __name__ == "__main__":
    main()

"""Enable `python -m engine` when the repo root is on sys.path."""
import sys

from engine.cli import main

if __name__ == "__main__":
    main()

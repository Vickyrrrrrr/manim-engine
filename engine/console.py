"""Console UI and logging setup for manim-engine."""
import json
import logging
import sys

CYAN = "\033[38;2;64;224;208m"
BLUE = "\033[38;2;79;172;254m"
GREEN = "\033[38;2;46;204;113m"
RED = "\033[38;2;231;76;60m"
YELLOW = "\033[38;2;241;196;15m"
MUTED = "\033[38;2;149;165;166m"
BOLD = "\033[1m"
RESET = "\033[0m"


def _init_utf8():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass


_init_utf8()


class _LogFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        lvl = record.levelno
        msg = record.getMessage()
        if lvl >= logging.ERROR:
            tag = f"  {RED}✖ FAIL{RESET}"
        elif lvl >= logging.WARNING:
            tag = f"  {YELLOW}▲ WARN{RESET}"
        elif lvl == logging.INFO:
            tag = f"  {GREEN}✓ OK  {RESET}"
        else:
            tag = f"  {BLUE}ℹ INFO{RESET}"
        return f"{tag} {msg}"


logger = logging.getLogger("manim-engine")
logger.setLevel(logging.INFO)
_h = logging.StreamHandler(sys.stderr)
_h.setFormatter(_LogFormatter())
logger.addHandler(_h)


def set_json_mode(quiet: bool) -> None:
    logger.setLevel(logging.CRITICAL + 1 if quiet else logging.INFO)


def banner(title: str, subtitle: str) -> None:
    if logger.level > logging.INFO:
        return
    width = 62
    top = "┌" + "─" * width + "┐"
    bot = "└" + "─" * width + "┘"
    l1 = f"│  {BOLD}{CYAN}{title}{RESET} {MUTED}v0.1.0{RESET}" + " " * (width - len(title) - 11) + "│"
    l2 = f"│  {MUTED}{subtitle}{RESET}" + " " * (width - len(subtitle) - 3) + "│"
    print(f"\n{CYAN}{top}{RESET}\n{l1}\n{l2}\n{CYAN}{bot}{RESET}\n", file=sys.stderr, flush=True)


def panel(title: str, lines: list[str], border_color: str = CYAN) -> None:
    if logger.level > logging.INFO:
        return
    w = min(max([len(title) + 4] + [len(l) for l in lines]) + 4, 76)
    print(f"\n{border_color}┌─ {BOLD}{title}{RESET} {border_color}" + "─" * (w - len(title) - 4) + f"┐{RESET}", file=sys.stderr)
    for l in lines:
        pad = " " * (w - len(l) - 2)
        print(f"{border_color}│{RESET} {l}{pad}{border_color}│{RESET}", file=sys.stderr)
    print(f"{border_color}└" + "─" * w + f"┘{RESET}\n", file=sys.stderr, flush=True)


def report(doc: dict, json_output: bool = True) -> None:
    if json_output:
        print(json.dumps(doc, indent=None, default=str), file=sys.stdout, flush=True)

"""Color/style resolution for manim-engine scenes."""
from manim import BLUE, GRAY, GREEN, ORANGE, RED, WHITE, YELLOW

DEFAULT_STYLE = {
    "heading": YELLOW,
    "accent": BLUE,
    "ink": WHITE,
    "muted": GRAY,
    "green": GREEN,
    "orange": ORANGE,
    "red": RED,
}

_NAMED = {
    "yellow": YELLOW, "blue": BLUE, "white": WHITE, "gray": GRAY, "grey": GRAY,
    "green": GREEN, "orange": ORANGE, "red": RED,
}


def resolve_style(style_dict):
    s = dict(DEFAULT_STYLE)
    for k, v in (style_dict or {}).items():
        s[k] = resolve_color(v)
    return s


def resolve_color(v):
    if v is None:
        return WHITE
    if isinstance(v, str):
        low = v.lower()
        if low in _NAMED:
            return _NAMED[low]
        if v.startswith("#"):
            return v
        return v
    return v

"""Standard scene builders for manim-engine.

Each builder is a Scene subclass that reads its parameters from `self.SEGMENT`.
Supported segment kinds:
  title   — heading + subtitle lines
  text    — sequential text/math blocks (e.g. a question statement)
  math    — stacked MathTex lines, left-aligned, staggered writes
  answer  — equation stack + boxed answer + takeaway line
  custom  — user-provided Scene class
"""
import importlib.util
import os

from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, MathTex, Scene,
    SurroundingRectangle, Text, VGroup, Write,
)

from engine.style import resolve_color, resolve_style

_DEFAULT_FONT = "Inter, sans-serif"


def _get_color(seg: dict, key: str, style: dict, default_key: str = "ink"):
    val = seg.get(key)
    if val is None:
        val = style.get(default_key)
    return resolve_color(val)


def _build_mobject(item: dict, style: dict):
    """Build a Text or MathTex mobject from an item dictionary."""
    kind = item.get("kind", "math" if "latex" in item else "text")
    color = resolve_color(item.get("color") or style.get("ink"))
    size = item.get("size")

    if kind == "math":
        latex_str = item.get("latex", "")
        m = MathTex(latex_str, color=color)
    else:
        text_str = item.get("text", "")
        m = Text(text_str, font=_DEFAULT_FONT, color=color)

    if size:
        m.font_size = size
    return m


class TitleBuilder(Scene):
    SEGMENT = None

    def construct(self):
        seg = self.SEGMENT or {}
        style = resolve_style(seg.get("style"))
        lines = seg.get("lines", [])

        if not lines:
            lines = [{"role": "heading", "text": "Title"}]

        head_item = lines[0]
        heading_text = head_item.get("text", "")
        heading_color = _get_color(seg, "heading_color", style, "heading")
        heading_size = head_item.get("size", 64)

        heading = Text(heading_text, font=_DEFAULT_FONT, color=heading_color, font_size=heading_size)
        self.play(Write(heading, run_time=3.0))

        sub_mobs = []
        for item in lines[1:]:
            sub_color = _get_color(seg, "sub_color", style, "muted")
            sub_size = item.get("size", 34)
            sub_text = item.get("text", "")
            sub_mobs.append(Text(sub_text, font=_DEFAULT_FONT, color=sub_color, font_size=sub_size))

        if sub_mobs:
            sub_mobs[0].next_to(heading, DOWN, buff=0.6)
            for a, b in zip(sub_mobs, sub_mobs[1:]):
                b.next_to(a, DOWN, buff=0.35)
            for s in sub_mobs:
                self.play(FadeIn(s, shift=UP, run_time=1.0))

        fw = seg.get("final_wait", 2.0)
        if fw > 0:
            self.wait(fw)


class TextBuilder(Scene):
    SEGMENT = None

    def construct(self):
        seg = self.SEGMENT or {}
        style = resolve_style(seg.get("style"))
        blocks = seg.get("blocks", [])
        if not blocks:
            return

        mobs = []
        for b in blocks:
            main_mob = _build_mobject(b, style)
            with_items = b.get("with", [])
            if with_items:
                with_mobs = [_build_mobject(x, style) for x in with_items]
                group = VGroup(main_mob, *with_mobs).arrange(RIGHT, buff=0.3)
            else:
                group = VGroup(main_mob)
            mobs.append(group)

        top_buff = seg.get("top_buff", 0.7)
        block_buff = seg.get("block_buff", 0.9)

        mobs[0].to_edge(UP, buff=top_buff)
        for a, b in zip(mobs, mobs[1:]):
            b.next_to(a, DOWN, buff=block_buff)

        for i, m in enumerate(mobs):
            rt = blocks[i].get("run_time", 1.6)
            pause = blocks[i].get("pause", 0.8)
            self.play(Write(m, run_time=rt))
            if pause > 0:
                self.wait(pause)

        fw = seg.get("final_wait", 1.5)
        if fw > 0:
            self.wait(fw)


class MathBuilder(Scene):
    SEGMENT = None

    def construct(self):
        seg = self.SEGMENT or {}
        style = resolve_style(seg.get("style"))
        note_item = seg.get("note")
        first_anchor = None

        top_buff = seg.get("top_buff", 1.0)
        line_buff = seg.get("line_buff", 0.6)

        if note_item:
            note_color = _get_color(seg, "note_color", style, "muted")
            note_size = note_item.get("size", 28)
            note_mob = Text(note_item.get("text", ""), font=_DEFAULT_FONT, color=note_color, font_size=note_size)
            note_mob.to_edge(UP, buff=top_buff)
            first_anchor = note_mob

        lines = seg.get("lines", [])
        stack = []
        for item in lines:
            main_mob = _build_mobject(item, style)
            with_items = item.get("with", [])
            if with_items:
                with_mobs = [_build_mobject(x, style) for x in with_items]
                group = VGroup(main_mob, *with_mobs).arrange(RIGHT, buff=0.4)
            else:
                group = VGroup(main_mob)
            stack.append(group)

        if stack:
            if first_anchor is not None:
                stack[0].next_to(first_anchor, DOWN, buff=line_buff)
            else:
                stack[0].to_edge(UP, buff=top_buff)

            for a, b in zip(stack, stack[1:]):
                b.next_to(a, DOWN, buff=line_buff).align_to(a, LEFT)

        for i, m in enumerate(stack):
            rt = lines[i].get("run_time", 1.0)
            pause = lines[i].get("pause_after", 0.0)
            self.play(Write(m, run_time=rt))
            if pause > 0:
                self.wait(pause)

        fw = seg.get("final_wait", 2.0)
        if fw > 0:
            self.wait(fw)


class AnswerBuilder(Scene):
    SEGMENT = None

    def construct(self):
        seg = self.SEGMENT or {}
        style = resolve_style(seg.get("style"))
        lines = seg.get("lines", [])
        top_buff = seg.get("top_buff", 1.4)

        stack = [_build_mobject(item, style) for item in lines]

        if stack:
            stack[0].to_edge(UP, buff=top_buff)
            for a, b in zip(stack, stack[1:]):
                b.next_to(a, DOWN, buff=0.8)
            for m in stack:
                self.play(Write(m, run_time=1.0))
                self.wait(1.2)

        ans_spec = seg.get("answer", {})
        ans_color = resolve_color(ans_spec.get("color") or style.get("heading"))
        ans_mob = _build_mobject({
            "latex": ans_spec.get("latex", ""),
            "color": ans_color,
            "size": ans_spec.get("size")
        }, style)

        if stack:
            ans_mob.next_to(stack[-1], DOWN, buff=0.9)
        else:
            ans_mob.to_edge(UP, buff=top_buff)

        self.play(Write(ans_mob, run_time=1.0))
        box = SurroundingRectangle(ans_mob, buff=0.25, color=style.get("heading"))
        self.play(Create(box), run_time=1.0)
        self.wait(1.5)

        tk = seg.get("takeaway")
        if tk:
            t = Text(tk, font=_DEFAULT_FONT, color=style.get("muted"), font_size=28)
            t.to_edge(DOWN, buff=0.8)
            self.play(FadeIn(t, shift=UP, run_time=1.0))

        fw = seg.get("final_wait", 2.5)
        if fw > 0:
            self.wait(fw)


def load_custom(path: str, class_name: str):
    """Load a custom Scene subclass from a Python file path."""
    if not os.path.isfile(path):
        raise FileNotFoundError(f"custom module file not found: {path}")

    spec = importlib.util.spec_from_file_location(f"_engine_custom_{class_name}", path)
    if spec is None or spec.loader is None:
        raise ImportError(f"could not load module spec from {path}")

    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    cls = getattr(mod, class_name, None)
    if cls is None:
        raise AttributeError(f"class '{class_name}' not found in module '{path}'")

    if not isinstance(cls, type) or not issubclass(cls, Scene):
        raise TypeError(f"'{class_name}' in '{path}' must be a subclass of manim.Scene")

    return cls


def builder_for(seg: dict):
    """Map segment kind to builder class."""
    return {
        "title": TitleBuilder,
        "text": TextBuilder,
        "math": MathBuilder,
        "answer": AnswerBuilder,
        "custom": Scene,
    }[seg["kind"]]

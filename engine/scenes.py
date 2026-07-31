"""Built-in Manim scene builders for standard segment kinds."""
import importlib.util
import os
import textwrap
import numpy as np

from manim import (
    Scene, Text, MathTex, VGroup, Rectangle, Circle, Dot, Arrow, Line,
    Write, FadeIn, FadeOut, Create, Rotate, SurroundingRectangle, SVGMobject, ImageMobject,
    UP, DOWN, LEFT, RIGHT, WHITE, YELLOW, BLUE, RED, GREEN, GRAY, ORANGE
)

_COLOR_MAP = {
    "yellow": YELLOW,
    "blue": BLUE,
    "white": WHITE,
    "gray": GRAY,
    "grey": GRAY,
    "red": RED,
    "green": GREEN,
    "orange": ORANGE,
}

_DEFAULT_FONT = "Sans"
MAX_WIDTH_UNITS = 12.5


def resolve_color(name):
    if not name:
        return WHITE
    if isinstance(name, str):
        return _COLOR_MAP.get(name.lower(), WHITE)
    return name


def resolve_style(style_dict: dict | None) -> dict:
    base = {
        "heading": YELLOW,
        "accent": BLUE,
        "ink": WHITE,
        "muted": GRAY,
    }
    if not style_dict:
        return base
    for k in ("heading", "accent", "ink", "muted"):
        if k in style_dict:
            base[k] = resolve_color(style_dict[k])
    return base


def _build_mobject(item: dict, style: dict):
    col = resolve_color(item.get("color") or style.get("ink"))
    sz = item.get("size")

    if "latex" in item:
        font_sz = sz if sz else 40
        mob = MathTex(item["latex"], color=col, font_size=font_sz)
        if mob.width > MAX_WIDTH_UNITS:
            mob.scale(MAX_WIDTH_UNITS / mob.width)
        return mob

    txt = item.get("text", "")
    font_sz = sz if sz else 36

    if "\n" not in txt and len(txt) > 45:
        txt = textwrap.fill(txt, width=42)

    mob = Text(txt, font=_DEFAULT_FONT, color=col, font_size=font_sz)
    if mob.width > MAX_WIDTH_UNITS:
        mob.scale(MAX_WIDTH_UNITS / mob.width)
    return mob


def _build_resistor(start, end, color):
    start = np.array(start, dtype=float)
    end = np.array(end, dtype=float)
    if len(start) == 2: start = np.append(start, 0.0)
    if len(end) == 2: end = np.append(end, 0.0)
    dir_v = end - start
    length = np.linalg.norm(dir_v)
    if length == 0:
        return Line(start, end, color=color)
    unit_v = dir_v / length
    perp_v = np.array([-unit_v[1], unit_v[0], 0.0])

    lead_len = length * 0.25
    p1 = start + unit_v * lead_len
    p2 = end - unit_v * lead_len

    teeth = 6
    tooth_vec = (p2 - p1) / teeth
    points = [start, p1]
    for i in range(1, teeth):
        sign = 1 if i % 2 == 1 else -1
        pt = p1 + tooth_vec * i + perp_v * (0.25 * sign)
        points.append(pt)
    points.extend([p2, end])

    lines = [Line(points[i], points[i+1], color=color, stroke_width=3) for i in range(len(points)-1)]
    return VGroup(*lines)


def _build_capacitor(start, end, color):
    start = np.array(start, dtype=float)
    end = np.array(end, dtype=float)
    if len(start) == 2: start = np.append(start, 0.0)
    if len(end) == 2: end = np.append(end, 0.0)
    dir_v = end - start
    length = np.linalg.norm(dir_v)
    if length == 0:
        return Line(start, end, color=color)
    unit_v = dir_v / length
    perp_v = np.array([-unit_v[1], unit_v[0], 0.0])

    mid = (start + end) / 2.0
    gap = 0.15
    plate1_mid = mid - unit_v * gap
    plate2_mid = mid + unit_v * gap

    l1 = Line(start, plate1_mid, color=color, stroke_width=3)
    l2 = Line(plate2_mid, end, color=color, stroke_width=3)

    plate1 = Line(plate1_mid + perp_v * 0.4, plate1_mid - perp_v * 0.4, color=color, stroke_width=4)
    plate2 = Line(plate2_mid + perp_v * 0.4, plate2_mid - perp_v * 0.4, color=color, stroke_width=4)
    return VGroup(l1, l2, plate1, plate2)


def _build_ground(pos, color):
    pos = np.array(pos, dtype=float)
    if len(pos) == 2: pos = np.append(pos, 0.0)
    stem = Line(pos + UP * 0.4, pos, color=color, stroke_width=3)
    bar1 = Line(pos + LEFT * 0.4, pos + RIGHT * 0.4, color=color, stroke_width=4)
    bar2 = Line(pos + DOWN * 0.15 + LEFT * 0.25, pos + DOWN * 0.15 + RIGHT * 0.25, color=color, stroke_width=3)
    bar3 = Line(pos + DOWN * 0.3 + LEFT * 0.1, pos + DOWN * 0.3 + RIGHT * 0.1, color=color, stroke_width=2)
    return VGroup(stem, bar1, bar2, bar3)


class TitleBuilder(Scene):
    SEGMENT = None

    def construct(self):
        seg = self.SEGMENT or {}
        style = resolve_style(seg.get("style"))
        lines = seg.get("lines", [])

        h_item = next((x for x in lines if x.get("role") == "heading"), None)
        sub_items = [x for x in lines if x.get("role") == "sub"]

        group_mobs = []
        if h_item:
            col = resolve_color(h_item.get("color") or style["heading"])
            sz = h_item.get("size", 56)
            txt = h_item.get("text", "")
            if "\n" not in txt and len(txt) > 40:
                txt = textwrap.fill(txt, width=36)
            hmob = Text(txt, font=_DEFAULT_FONT, color=col, font_size=sz)
            if hmob.width > MAX_WIDTH_UNITS:
                hmob.scale(MAX_WIDTH_UNITS / hmob.width)
            group_mobs.append(hmob)

            underline = Line(LEFT, RIGHT, color=col, stroke_width=4)
            underline.width = min(hmob.width * 1.1, MAX_WIDTH_UNITS)
            underline.next_to(hmob, DOWN, buff=0.25)
            group_mobs.append(underline)

        for sitem in sub_items:
            col = resolve_color(sitem.get("color") or style["muted"])
            sz = sitem.get("size", 28)
            txt = sitem.get("text", "")
            if "\n" not in txt and len(txt) > 50:
                txt = textwrap.fill(txt, width=45)
            smob = Text(txt, font=_DEFAULT_FONT, color=col, font_size=sz)
            if smob.width > MAX_WIDTH_UNITS:
                smob.scale(MAX_WIDTH_UNITS / smob.width)
            group_mobs.append(smob)

        if group_mobs:
            scene_group = VGroup(*group_mobs).arrange(DOWN, buff=0.45).move_to([0, 0, 0])
            self.play(FadeIn(scene_group, shift=UP * 0.4, run_time=1.2))

        fw = seg.get("final_wait", 2.0)
        if fw > 0:
            self.wait(fw)


class TextBuilder(Scene):
    SEGMENT = None

    def construct(self):
        seg = self.SEGMENT or {}
        style = resolve_style(seg.get("style"))
        blocks = seg.get("blocks", [])

        for item in blocks:
            mob = _build_mobject(item, style).move_to([0, 0, 0])
            rt = item.get("run_time", 1.2)
            pause = item.get("pause", 1.0)
            self.play(FadeIn(mob, shift=UP * 0.3, run_time=rt))
            self.wait(pause)
            if item != blocks[-1]:
                self.play(FadeOut(mob, shift=UP * 0.3, run_time=0.6))

        fw = seg.get("final_wait", 1.5)
        if fw > 0:
            self.wait(fw)


class MathBuilder(Scene):
    SEGMENT = None

    def construct(self):
        seg = self.SEGMENT or {}
        style = resolve_style(seg.get("style"))
        top_buff = seg.get("top_buff", 1.2)
        line_buff = seg.get("line_buff", 0.6)

        note = seg.get("note")
        first_anchor = None
        if note:
            note_mob = _build_mobject({"text": note, "color": style.get("muted"), "size": 24}, style)
            note_mob.to_edge(UP, buff=0.8)
            self.play(FadeIn(note_mob, run_time=0.8))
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

            if group.width > MAX_WIDTH_UNITS:
                group.scale(MAX_WIDTH_UNITS / group.width)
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
        box = SurroundingRectangle(ans_mob, buff=0.25, color=ans_color, corner_radius=0.1)
        self.play(Create(box), run_time=1.0)
        self.wait(1.5)

        tk = seg.get("takeaway")
        if tk:
            if "\n" not in tk and len(tk) > 50:
                tk = textwrap.fill(tk, width=48)
            t = Text(tk, font=_DEFAULT_FONT, color=style.get("muted"), font_size=28)
            if t.width > MAX_WIDTH_UNITS:
                t.scale(MAX_WIDTH_UNITS / t.width)
            t.to_edge(DOWN, buff=0.8)
            self.play(FadeIn(t, shift=UP * 0.3, run_time=1.0))

        fw = seg.get("final_wait", 2.5)
        if fw > 0:
            self.wait(fw)


class DiagramBuilder(Scene):
    """Universal visual diagram & dynamic physics simulation builder directly from JSON."""
    SEGMENT = None

    def construct(self):
        seg = self.SEGMENT or {}
        style = resolve_style(seg.get("style"))
        elements = seg.get("elements", [])
        mobs_by_id = {}

        # 1. Instantiate & render elements
        for el in elements:
            etype = el.get("type", "block")
            col = resolve_color(el.get("color") or style.get("heading"))
            pos = np.array(el.get("pos", [0, 0, 0]), dtype=float)
            if len(pos) == 2:
                pos = np.append(pos, 0.0)

            if etype in ("block", "square", "rectangle"):
                size = el.get("size", [1.2, 1.2])
                mob = Rectangle(width=size[0], height=size[1], color=col, fill_color=col, fill_opacity=0.3).move_to(pos)
                if "label" in el:
                    lbl = Text(el["label"], font=_DEFAULT_FONT, font_size=22, color=WHITE).move_to(mob.get_center())
                    mob = VGroup(mob, lbl)

            elif etype in ("circle", "dot", "particle"):
                rad = el.get("radius", 0.5)
                mob = Circle(radius=rad, color=col, fill_color=col, fill_opacity=0.5).move_to(pos)
                if "label" in el:
                    lbl = MathTex(el["label"], font_size=24, color=WHITE).move_to(mob.get_center())
                    mob = VGroup(mob, lbl)

            elif etype in ("arrow", "vector", "force"):
                start = np.array(el.get("start", [0, 0, 0]), dtype=float)
                end = np.array(el.get("end", [1, 1, 0]), dtype=float)
                if len(start) == 2: start = np.append(start, 0.0)
                if len(end) == 2: end = np.append(end, 0.0)
                mob = Arrow(start=start, end=end, color=col, buff=0)
                if "label" in el:
                    dir_v = (end - start)
                    norm = np.linalg.norm(dir_v)
                    unit_v = dir_v / norm if norm > 0 else UP
                    lbl = MathTex(el["label"], color=col, font_size=26).next_to(end, unit_v * 0.3)
                    mob = VGroup(mob, lbl)

            elif etype in ("line", "ramp", "wire"):
                start = np.array(el.get("start", [-3, -2, 0]), dtype=float)
                end = np.array(el.get("end", [3, -2, 0]), dtype=float)
                if len(start) == 2: start = np.append(start, 0.0)
                if len(end) == 2: end = np.append(end, 0.0)
                mob = Line(start=start, end=end, color=col, stroke_width=el.get("stroke_width", 4))

            elif etype == "resistor":
                start = np.array(el.get("start", [-1, 0, 0]), dtype=float)
                end = np.array(el.get("end", [1, 0, 0]), dtype=float)
                if len(start) == 2: start = np.append(start, 0.0)
                if len(end) == 2: end = np.append(end, 0.0)
                mob = _build_resistor(start, end, col)
                if "label" in el:
                    mid = (start + end) / 2.0
                    lbl = MathTex(el["label"], color=col, font_size=22).next_to(mid, UP, buff=0.2)
                    mob = VGroup(mob, lbl)

            elif etype == "capacitor":
                start = np.array(el.get("start", [-1, 0, 0]), dtype=float)
                end = np.array(el.get("end", [1, 0, 0]), dtype=float)
                if len(start) == 2: start = np.append(start, 0.0)
                if len(end) == 2: end = np.append(end, 0.0)
                mob = _build_capacitor(start, end, col)
                if "label" in el:
                    mid = (start + end) / 2.0
                    lbl = MathTex(el["label"], color=col, font_size=22).next_to(mid, UP, buff=0.2)
                    mob = VGroup(mob, lbl)

            elif etype == "ground":
                mob = _build_ground(pos, col)

            elif etype in ("image", "png"):
                img_file = el.get("file")
                if img_file and os.path.isfile(img_file):
                    mob = ImageMobject(img_file).move_to(pos)
                    if "scale" in el:
                        mob.scale(el["scale"])
                else:
                    mob = Dot(point=pos, color=col)

            elif etype in ("svg", "asset"):
                svg_file = el.get("file")
                if svg_file and os.path.isfile(svg_file):
                    try:
                        mob = SVGMobject(svg_file).move_to(pos)
                    except Exception:
                        png_file = os.path.splitext(svg_file)[0] + ".png"
                        if not os.path.isfile(png_file):
                            try:
                                import cairosvg
                                cairosvg.svg2png(url=svg_file, write_to=png_file)
                            except Exception:
                                pass
                        if os.path.isfile(png_file):
                            mob = ImageMobject(png_file).move_to(pos)
                        else:
                            mob = Dot(point=pos, color=col)
                    if "scale" in el:
                        mob.scale(el["scale"])
                else:
                    mob = Dot(point=pos, color=col)

            elif etype in ("text", "latex"):
                txt = el.get("text") or el.get("latex") or ""
                mob = _build_mobject({"text": txt, "color": col, "size": el.get("size", 28)}, style).move_to(pos)

            else:
                mob = Dot(point=pos, color=col)

            if "id" in el:
                mobs_by_id[el["id"]] = mob

            self.play(FadeIn(mob) if isinstance(mob, ImageMobject) or not hasattr(mob, "get_arc_length") else Create(mob), run_time=0.8)

        # 2. Dynamic Motion & Simulation Phase
        motions = seg.get("motions", seg.get("animations", []))
        for step in motions:
            anims = []
            run_time = step.get("run_time", 2.0)

            actions = step.get("actions", [step] if "id" in step else [])
            for act in actions:
                target_id = act.get("id")
                mob = mobs_by_id.get(target_id)
                if mob is None:
                    continue

                atype = act.get("anim", "shift")
                if atype == "rotate":
                    angle = act.get("angle", np.pi)
                    anims.append(Rotate(mob, angle=angle, run_time=run_time))
                elif atype in ("shift", "move"):
                    vec = np.array(act.get("vector", [1, 0, 0]), dtype=float)
                    if len(vec) == 2:
                        vec = np.append(vec, 0.0)
                    anims.append(mob.animate(run_time=run_time).shift(vec))
                elif atype == "scale":
                    factor = act.get("factor", 1.5)
                    anims.append(mob.animate(run_time=run_time).scale(factor))
                elif atype == "fade_out":
                    anims.append(FadeOut(mob, run_time=run_time))

            if anims:
                self.play(*anims)
                self.wait(step.get("pause", 0.5))

        fw = seg.get("final_wait", 2.0)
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
        "diagram": DiagramBuilder,
        "custom": Scene,
    }[seg["kind"]]

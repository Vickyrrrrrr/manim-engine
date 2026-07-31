"""Mechanics physics mobjects for manim-engine (Free Body Diagrams, Incline Planes)."""
import numpy as np
from manim import (
    BLUE, DOWN, GRAY, GREY, LEFT, RED, RIGHT, UP, WHITE, YELLOW,
    Arrow, Circle, Dot, Line, MathTex, Square, Text, VGroup,
)


class FreeBodyDiagram(VGroup):
    """Free Body Diagram mobject with auto-calculated force vectors."""

    def __init__(self, mass: float = 1.0, forces: list[dict] | None = None, **kwargs):
        super().__init__(**kwargs)
        self.mass = mass
        self.block = Square(side_length=1.4, color=WHITE, fill_color=BLUE, fill_opacity=0.3)
        self.label = Text(f"{mass} kg", font_size=24, color=WHITE).move_to(self.block.get_center())
        self.add(self.block, self.label)

        if forces is None:
            forces = [
                {"name": "F_g", "vector": [0, -1.8, 0], "color": RED},
                {"name": "N", "vector": [0, 1.8, 0], "color": YELLOW},
            ]

        for f in forces:
            vec = np.array(f.get("vector", [0, 1, 0]), dtype=float)
            col = f.get("color", YELLOW)
            name = f.get("name", "F")
            arr = Arrow(start=self.block.get_center(), end=self.block.get_center() + vec, color=col, buff=0)
            lbl = MathTex(name, color=col, font_size=28).next_to(arr.get_end(), vec / np.linalg.norm(vec) if np.linalg.norm(vec) > 0 else UP)
            self.add(arr, lbl)


class InclinePlane(VGroup):
    """Inclined plane geometry mobject with block and angle theta indicator."""

    def __init__(self, angle_deg: float = 30.0, length: float = 6.0, **kwargs):
        super().__init__(**kwargs)
        rad = np.radians(angle_deg)
        base = length
        height = length * np.tan(rad)

        p1 = np.array([-base / 2, -height / 2, 0])
        p2 = np.array([base / 2, -height / 2, 0])
        p3 = np.array([base / 2, height / 2, 0])

        self.ramp = Line(p1, p3, color=WHITE, stroke_width=4)
        self.base_line = Line(p1, p2, color=GREY, stroke_width=3)
        self.wall = Line(p2, p3, color=GREY, stroke_width=3)

        angle_lbl = MathTex(f"\\theta = {int(angle_deg)}^\\circ", font_size=24, color=YELLOW)
        angle_lbl.move_to(p1 + np.array([0.9, 0.3, 0]))

        block_pos = (p1 + p3) / 2 + np.array([-np.sin(rad), np.cos(rad), 0]) * 0.4
        self.block = Square(side_length=0.8, color=BLUE, fill_opacity=0.4).move_to(block_pos)
        self.block.rotate(rad)

        self.add(self.ramp, self.base_line, self.wall, angle_lbl, self.block)

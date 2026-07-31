"""Thermodynamics physics mobjects for manim-engine (P-V Diagrams, Gas Pistons)."""
import numpy as np
from manim import (
    BLUE, GRAY, GREY, RED, WHITE, YELLOW, Arrow, Circle, Dot,
    Line, MathTex, ParametricFunction, Rectangle, Text, VGroup,
)


class PVDiagram(VGroup):
    """P-V thermodynamic state diagram coordinate axes and process curves."""

    def __init__(self, width: float = 5.0, height: float = 3.5, **kwargs):
        super().__init__(**kwargs)
        self.y_axis = Arrow(start=[0, 0, 0], end=[0, height, 0], color=WHITE, buff=0)
        self.x_axis = Arrow(start=[0, 0, 0], end=[width, 0, 0], color=WHITE, buff=0)

        self.p_lbl = MathTex("P", color=WHITE, font_size=28).next_to(self.y_axis, [0, 1, 0])
        self.v_lbl = MathTex("V", color=WHITE, font_size=28).next_to(self.x_axis, [1, 0, 0])

        self.add(self.y_axis, self.x_axis, self.p_lbl, self.v_lbl)

    def add_isotherm(self, k: float = 2.0, v_range: tuple[float, float] = (0.8, 4.0), color=YELLOW):
        curve = ParametricFunction(
            lambda t: np.array([t, k / t, 0]),
            t_range=v_range,
            color=color,
            stroke_width=3
        )
        self.add(curve)
        return curve


class PistonGas(VGroup):
    """Cylinder-piston container with gas particles."""

    def __init__(self, width: float = 3.0, height: float = 4.0, num_particles: int = 15, **kwargs):
        super().__init__(**kwargs)
        self.cylinder = Rectangle(width=width, height=height, color=WHITE, stroke_width=3)
        self.piston = Rectangle(width=width - 0.1, height=0.3, color=GRAY, fill_color=GRAY, fill_opacity=0.8)
        self.piston.move_to(self.cylinder.get_top() + [0, -0.2, 0])

        self.particles = VGroup()
        np.random.seed(42)
        for _ in range(num_particles):
            rx = np.random.uniform(-width / 2 + 0.3, width / 2 - 0.3)
            ry = np.random.uniform(-height / 2 + 0.3, height / 2 - 1.0)
            d = Dot(point=self.cylinder.get_center() + [rx, ry, 0], color=RED, radius=0.08)
            self.particles.add(d)

        self.add(self.cylinder, self.piston, self.particles)

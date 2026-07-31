"""Electromagnetism physics mobjects for manim-engine."""
import numpy as np
from manim import (
    BLUE, RED, WHITE, YELLOW, Arrow, Circle, Dot, MathTex, Text, VGroup,
)


class ChargeParticle(VGroup):
    """Point charge particle with field vector indicators."""

    def __init__(self, charge: float = 1.0, radius: float = 0.4, **kwargs):
        super().__init__(**kwargs)
        col = RED if charge > 0 else BLUE
        symbol = "+" if charge > 0 else "-"

        self.core = Circle(radius=radius, color=col, fill_color=col, fill_opacity=0.6)
        self.label = MathTex(symbol, color=WHITE, font_size=32).move_to(self.core.get_center())
        self.add(self.core, self.label)

        # Field vector radial arrows
        angles = np.linspace(0, 2 * np.pi, 8, endpoint=False)
        for a in angles:
            direction = np.array([np.cos(a), np.sin(a), 0])
            start = self.core.get_center() + direction * (radius + 0.1)
            end = start + direction * 0.6 if charge > 0 else start - direction * 0.6
            arr = Arrow(start=start if charge > 0 else end, end=end if charge > 0 else start, color=col, buff=0, max_tip_length_to_length_ratio=0.3)
            self.add(arr)

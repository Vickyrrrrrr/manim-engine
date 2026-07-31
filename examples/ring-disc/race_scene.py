"""Ring-vs-disc race + geometry annotations (custom scene for manim-engine).

Ported from the verified reference video (PLAN.md):
- 60 deg incline, g = 10, R = 0.35, L = 7.0
- disc starts 0.9 units up-plane from the top endpoint and travels L + 0.9
  so it lands exactly on the bottom endpoint (+ R * normal)
- ring travels 0.75 * (L + 0.9), preserving a_ring/a_disc = 3/4 (SymPy-verified)
- 15 stepwise shift+rotate plays (rotation re-anchored each step)
"""
import numpy as np

from manim import (
    Arc, Circle, Create, DashedLine, Dot, DoubleArrow, FadeIn,
    FadeOut, Line, MathTex, Scene, Text, VGroup,
    Write, DOWN, RIGHT, UP, PI, rate_functions,
)

HEADING = "#F5D547"
ACCENT = "#5AC8FA"
INK = "#F2F2F2"
MUTED = "#9BA1A6"
GREEN = "#4CD964"
ORANGE = "#FFA94D"
RED = "#FF6B6B"


class RaceScene(Scene):
    def construct(self):
        plane_angle = PI / 3
        R = 0.35
        L = 7.0
        ground_y = -2.5
        bottom = np.array([0.0, ground_y, 0.0])
        top = bottom + L * np.array([np.cos(plane_angle), np.sin(plane_angle), 0.0])
        plane_dir = np.array([np.cos(plane_angle), np.sin(plane_angle), 0.0])
        normal = np.array([-np.sin(plane_angle), np.cos(plane_angle), 0.0])

        ground = Line([-6.5, ground_y, 0], [6.5, ground_y, 0], color=MUTED)
        incline = Line(bottom, top, color=INK, stroke_width=4)
        finish = Line(bottom - 0.5 * normal, bottom + 0.5 * normal, color=GREEN, stroke_width=2)
        self.play(Create(ground), Create(incline), Create(finish),
                  run_time=0.8, rate_func=rate_functions.ease_out_cubic)

        ring_center = top + R * normal
        disc_center = ring_center + 0.9 * plane_dir

        ring = Circle(radius=R, color=HEADING, stroke_width=4)
        disc = Circle(radius=R, color=ACCENT, fill_opacity=1, fill_color=ACCENT)
        ring.move_to(ring_center)
        disc.move_to(disc_center)

        ring_mark = Dot(ring.get_center() + DOWN * R, radius=0.06, color=RED)
        disc_mark = Dot(disc.get_center() + DOWN * R, radius=0.06, color=HEADING)
        ring_group = VGroup(ring, ring_mark)
        disc_group = VGroup(disc, disc_mark)

        lab_ring = Text("ring", font_size=26).next_to(ring, UP, buff=0.15)
        lab_disc = Text("disc", font_size=26).next_to(disc, UP, buff=0.15)

        self.play(FadeIn(ring_group), FadeIn(disc_group), run_time=0.8,
                  rate_func=rate_functions.ease_out_cubic)
        self.play(FadeIn(lab_ring), FadeIn(lab_disc), run_time=0.9,
                  rate_func=rate_functions.ease_out_cubic)
        self.wait(1.2)

        heading = Text("Who reaches the ground first?", font_size=34, color=HEADING)
        heading.to_edge(UP, buff=0.6)
        self.play(FadeIn(heading, shift=DOWN * 0.3), run_time=0.9,
                  rate_func=rate_functions.ease_out_cubic)
        self.wait(1.2)

        disc_travel = L + 0.9
        ring_travel = 0.75 * disc_travel
        steps = 15
        step_move = -(disc_travel / steps) * plane_dir
        step_ring_move = -(ring_travel / steps) * plane_dir
        step_angle = (disc_travel / R) / steps
        step_ring_angle = (ring_travel / R) / steps
        for _ in range(steps):
            self.play(
                disc_group.animate.shift(step_move).rotate(step_angle),
                ring_group.animate.shift(step_ring_move).rotate(step_ring_angle),
                run_time=0.2,
            )
        self.play(FadeOut(heading), FadeOut(lab_ring), FadeOut(lab_disc),
                  run_time=1.0, rate_func=rate_functions.ease_in_out_cubic)
        result = Text("Disc arrives first ✓", font_size=34, color=GREEN)
        result.to_edge(UP, buff=0.6)
        self.play(FadeIn(result, shift=DOWN * 0.3), run_time=0.9,
                  rate_func=rate_functions.ease_out_cubic)
        self.wait(1.8)
        self.play(FadeOut(result), FadeOut(ring_group), FadeOut(disc_group),
                  run_time=1.0, rate_func=rate_functions.ease_in_out_cubic)
        self.wait(0.3)

        ground_top = np.array([top[0], ground_y, 0.0])
        h_line = DashedLine(top, ground_top, color=GREEN)
        h_lab = MathTex("h", color=GREEN).next_to(h_line, RIGHT, buff=0.15)
        h_dot_top = Dot(top, radius=0.05, color=GREEN)
        h_dot_bot = Dot(ground_top, radius=0.05, color=GREEN)
        s_arrow = DoubleArrow(bottom + 0.5 * normal, top + 0.5 * normal, color=INK, stroke_width=2)
        s_lab = MathTex("s").move_to((top + bottom) / 2 + 0.95 * normal)
        theta_arc = Arc(radius=0.85, start_angle=0, angle=plane_angle, color=ORANGE)
        theta_arc.move_to(bottom)
        theta_lab = MathTex("60^\\circ", color=ORANGE).move_to(
            bottom + 1.2 * np.array([np.cos(plane_angle / 2), np.sin(plane_angle / 2), 0.0])
        )
        self.play(Create(h_line), Write(h_lab), FadeIn(h_dot_top), FadeIn(h_dot_bot))
        self.play(Create(s_arrow), Write(s_lab))
        self.play(Create(theta_arc), Write(theta_lab))
        self.wait(2)

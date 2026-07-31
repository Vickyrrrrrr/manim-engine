"""Projectile motion simulation — custom scene for manim-engine.

Agent-authored example: a ball kicked at 20 m/s, 60 deg above horizontal (g = 10).
Scene scale: 0.2 units per metre -> v0 = 4 u/s, g = 2 u/s^2, flight time 3.464 s.
Verified: R = 34.64 m (6.928 u), H = 15 m (3.0 u), apex at (3.464, 0.5) scene units.
"""
import numpy as np

from manim import (
    Arrow, BLUE, Create, DashedLine, Dot, DoubleArrow, DOWN, FadeIn, GREEN, GRAY,
    Line, MathTex, MoveAlongPath, ORANGE, ParametricFunction, PI, RIGHT, Scene,
    UP, WHITE, Write, YELLOW,
)

V0 = 4.0        # 20 m/s * 0.2 units/m
G = 2.0         # 10 m/s^2 * 0.2 units/m
ANG = PI / 3


class ProjectileScene(Scene):
    def construct(self):
        launch = np.array([0.0, -2.5, 0.0])
        T = 2 * V0 * np.sin(ANG) / G
        vx = V0 * np.cos(ANG)
        vy = V0 * np.sin(ANG)

        def fx(t):
            return vx * t

        def fy(t):
            return vy * t - 0.5 * G * t * t

        def pos(t):
            return launch + np.array([fx(t), fy(t), 0.0])

        apex = pos(T / 2)
        landing = pos(T)

        ground = Line([-4.5, -2.5, 0.0], [7.3, -2.5, 0.0], color=GRAY)
        ball = Dot(launch, radius=0.12, color=BLUE)
        path = ParametricFunction(
            pos,
            t_range=[0, T], color=ORANGE, stroke_width=4,
        )

        self.play(FadeIn(ground), FadeIn(ball), run_time=0.8)
        arrow = Arrow(launch, launch + np.array([np.cos(ANG), np.sin(ANG), 0.0]) * 1.6, color=WHITE)
        v0_lab = MathTex("v_0 = 20\\ \\text{m/s}").next_to(arrow, UP, buff=0.15)
        theta_lab = MathTex("60^\\circ", color=YELLOW).move_to(launch + np.array([1.35, 0.35, 0.0]))
        self.play(FadeIn(arrow), Write(v0_lab), Write(theta_lab), run_time=1.2)
        self.play(Create(path), MoveAlongPath(ball, path), run_time=T)

        apex_dot = Dot(apex, radius=0.06, color=GREEN)
        h_line = DashedLine(apex, np.array([apex[0], -2.5, 0.0]), color=GREEN)
        h_lab = MathTex("H = 15\\ \\text{m}", color=GREEN).next_to(h_line, RIGHT, buff=0.15)
        self.play(FadeIn(apex_dot), Create(h_line), Write(h_lab), run_time=1.0)
        range_arrow = DoubleArrow(launch, landing + np.array([0.0, -0.5, 0.0]), color=WHITE, stroke_width=3)
        r_lab = MathTex("R = 34.64\\ \\text{m}").next_to(range_arrow, DOWN, buff=0.15)
        self.play(Create(range_arrow), Write(r_lab), run_time=1.0)
        self.wait(2)

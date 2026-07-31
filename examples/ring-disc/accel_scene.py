"""Acceleration physics + free-body diagram (custom scene for manim-engine).

Ported from the verified reference video (PLAN.md): formula,
free-body diagram (mg, mg sin theta, friction, torque), and the
ring/disc k^2 and a values.
"""
import numpy as np

from manim import (
    BLUE, Arc, Arrow, Circle, Dot, FadeIn, GRAY, MathTex, ORANGE, RED,
    Scene, Text, VGroup, WHITE, Write, YELLOW, DOWN, LEFT, UP, PI,
)


class AccelScene(Scene):
    def construct(self):
        formula = MathTex("a = \\frac{g\\sin\\theta}{1 + \\frac{k^2}{R^2}}")
        note = Text("Larger rotational inertia  →  slower translation", font_size=28, color=GRAY)
        sin60 = MathTex("\\sin 60^\\circ = \\frac{\\sqrt{3}}{2}")
        ring_k = MathTex("\\text{Ring: } k^2 = R^2", color=YELLOW)
        ring_a = MathTex(
            "a_{\\text{ring}} = \\frac{g\\sin\\theta}{2} = \\frac{5\\sqrt{3}}{2} \\approx 4.33\\ \\text{m/s}^2",
            color=YELLOW,
        )
        disc_k = MathTex("\\text{Disc: } k^2 = \\frac{R^2}{2}", color=BLUE)
        disc_a = MathTex(
            "a_{\\text{disc}} = \\frac{2}{3}g\\sin\\theta = \\frac{10\\sqrt{3}}{3} \\approx 5.77\\ \\text{m/s}^2",
            color=BLUE,
        )

        formula.to_edge(UP, buff=1.0)
        note.next_to(formula, DOWN, buff=0.5)
        sin60.next_to(note, DOWN, buff=0.6)
        ring_k.next_to(sin60, DOWN, buff=0.9).align_to(sin60, LEFT)
        ring_a.next_to(ring_k, DOWN, buff=0.5).align_to(sin60, LEFT)
        disc_k.next_to(ring_a, DOWN, buff=0.9).align_to(sin60, LEFT)
        disc_a.next_to(disc_k, DOWN, buff=0.5).align_to(sin60, LEFT)

        fbd_angle = PI / 3
        fbd_len = 3.1
        fbd_bottom = np.array([-6.0, -2.0, 0.0])
        fbd_dir = np.array([np.cos(fbd_angle), np.sin(fbd_angle), 0.0])
        fbd_n = np.array([-np.sin(fbd_angle), np.cos(fbd_angle), 0.0])
        fbd_top = fbd_bottom + fbd_len * fbd_dir
        body_c = (fbd_top + fbd_bottom) / 2 + 0.35 * fbd_n
        contact = body_c - 0.35 * fbd_n
        body = Circle(radius=0.35, color=BLUE, fill_opacity=1, fill_color=BLUE).move_to(body_c)
        body_mark = Dot(body_c + DOWN * 0.35, radius=0.05, color=YELLOW)
        mg = Arrow(body_c, body_c + DOWN * 0.8, color=WHITE, buff=0)
        mg_lab = MathTex("mg", font_size=28).next_to(mg.get_end(), DOWN, buff=0.08)
        ms = Arrow(body_c, body_c + 0.95 * (-fbd_dir), color=WHITE, buff=0)
        ms_lab = MathTex("mg\\sin\\theta", font_size=28).next_to(ms.get_end(), DOWN, buff=0.25)
        fr = Arrow(contact, contact + 0.55 * fbd_dir, color=RED, buff=0)
        fr_lab = MathTex("f", font_size=28).next_to(fr.get_end(), UP, buff=0.08)
        tau = Arc(radius=0.55, start_angle=PI / 2, angle=5 * PI / 4, color=YELLOW).move_to(body_c)
        tau.add_tip()
        th_arc = Arc(radius=0.45, start_angle=0, angle=fbd_angle, color=ORANGE).move_to(fbd_bottom)
        th_lab = MathTex("\\theta", font_size=30, color=ORANGE).move_to(
            fbd_bottom + 0.65 * np.array([np.cos(fbd_angle / 2), np.sin(fbd_angle / 2), 0.0])
        )
        fbd_caption = Text("Rolling body on the incline (free-body view)", font_size=22, color=GRAY)
        fbd_caption.next_to(fbd_bottom, DOWN, buff=0.35)
        fbd = VGroup(
            body, body_mark, mg, mg_lab, ms, ms_lab, fr, fr_lab,
            tau, th_arc, th_lab, fbd_caption,
        )
        fbd.move_to([-5.1, -0.9, 0])

        self.play(Write(formula))
        self.play(FadeIn(note, shift=UP))
        self.wait(0.8)
        self.play(Write(sin60))
        self.wait(0.8)
        self.play(FadeIn(fbd))
        self.wait(1.2)
        self.play(Write(ring_k))
        self.play(Write(ring_a), run_time=1.8)
        self.wait(1.2)
        self.play(Write(disc_k))
        self.play(Write(disc_a), run_time=1.8)
        self.wait(2)

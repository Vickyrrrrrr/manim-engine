from manim import *


class ProjectileScene(Scene):
    """Animated comparison of projectile trajectories for 30 deg, 45 deg, and 60 deg launch angles."""

    def construct(self):
        # Ground line
        ground = Line(start=LEFT * 6 + DOWN * 2.5, end=RIGHT * 6 + DOWN * 2.5, color=GREY, stroke_width=4)
        origin = LEFT * 5 + DOWN * 2.5
        launch_dot = Dot(point=origin, color=WHITE, radius=0.08)
        label_origin = Text("(0, 0)", font_size=20, color=GRAY).next_to(launch_dot, DOWN * 0.5)

        self.play(Create(ground), FadeIn(launch_dot), Write(label_origin))
        self.wait(0.5)

        v0 = 8.5
        g = 9.8

        angles_deg = [30, 45, 60]
        colors = [BLUE, YELLOW, RED]
        trajectories = []
        labels = []

        for deg, col in zip(angles_deg, colors):
            rad = np.radians(deg)
            v0x = v0 * np.cos(rad)
            v0y = v0 * np.sin(rad)
            t_flight = 2 * v0y / g

            # Parametric curve for trajectory
            curve = ParametricFunction(
                lambda t: np.array([
                    origin[0] + v0x * t * 0.6,
                    origin[1] + (v0y * t - 0.5 * g * t ** 2) * 0.6,
                    0
                ]),
                t_range=[0, t_flight],
                color=col,
                stroke_width=3
            )
            trajectories.append(curve)

            end_pt = origin + np.array([v0x * t_flight * 0.6, 0, 0])
            lbl = Text(f"{deg}°", font_size=22, color=col).move_to(end_pt + UP * 0.3)
            labels.append(lbl)

        # Animate trajectories concurrently
        self.play(*[Create(t, run_time=3.5) for t in trajectories])
        self.play(*[FadeIn(lbl) for lbl in labels])
        self.wait(1.5)

        # Highlight 45 degree maximum range
        max_box = SurroundingRectangle(labels[1], color=YELLOW, buff=0.1)
        max_text = Text("Max Range (45°)", font_size=26, color=YELLOW).next_to(max_box, UP * 0.8)

        self.play(Create(max_box), Write(max_text))
        self.wait(2.0)

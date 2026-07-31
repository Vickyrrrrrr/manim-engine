"""Unit tests for engine/verify.py NumPy frame statistics and checks."""
import unittest
import numpy as np

from engine import verify


class TestVerifyEngine(unittest.TestCase):

    def test_frame_stats_vectorized(self):
        w, h = 10, 10
        # Create a synthetic black frame with a yellow 2x2 square at top-left
        img = np.zeros((h, w, 3), dtype=np.uint8)
        img[0:2, 0:2] = [255, 255, 0]  # pure yellow
        data = img.tobytes()

        stats = verify._frame_stats(w, h, data)
        self.assertIn("yellow", stats["counts"])
        self.assertGreater(stats["counts"]["yellow"], 0)
        self.assertIn("dark_fraction", stats)
        self.assertGreater(stats["dark_fraction"], 0.8)

    def test_density_check_pass(self):
        w, h = 10, 10
        img = np.zeros((h, w, 3), dtype=np.uint8)  # all dark
        stats = verify._frame_stats(w, h, img.tobytes())
        self.assertGreater(stats["dark_fraction"], 0.9)


if __name__ == "__main__":
    unittest.main()

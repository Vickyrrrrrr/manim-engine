"""Unit tests for engine/render.py code generation and parallel rendering."""
import os
import tempfile
import unittest
from unittest.mock import patch

from engine import render


class TestRenderGeneration(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_generate_segment_standard(self):
        seg = {"id": "my-title-seg", "kind": "title", "lines": []}
        seg_py, class_name = render.generate_segment(seg, self.temp_dir.name, self.temp_dir.name)

        self.assertEqual(class_name, "MyTitleSegScene")
        self.assertTrue(os.path.isfile(seg_py))

        with open(seg_py, "r", encoding="utf-8") as f:
            content = f.read()
        self.assertIn("class MyTitleSegScene", content)
        self.assertIn("SEGMENT =", content)

    def test_generate_segment_diagram(self):
        seg = {
            "id": "my-diagram-seg",
            "kind": "diagram",
            "elements": [
                {"type": "block", "pos": [0, 0], "label": "Mass M"},
                {"type": "arrow", "start": [0, 0], "end": [2, 0], "label": "F_net"}
            ]
        }
        seg_py, class_name = render.generate_segment(seg, self.temp_dir.name, self.temp_dir.name)
        self.assertEqual(class_name, "MyDiagramSegScene")
        self.assertTrue(os.path.isfile(seg_py))

    @patch("engine.render.render_segment")
    def test_render_segments_parallel_preserves_order(self, mock_render):
        mock_render.side_effect = lambda seg_py, class_name, media_dir, w, h, fps: {
            "ok": True, "file": f"{class_name}.mp4", "duration": 5.0
        }

        segments = [
            {"id": "seg1", "kind": "title"},
            {"id": "seg2", "kind": "text"},
            {"id": "seg3", "kind": "diagram"},
        ]

        results = render.render_segments_parallel(
            segments, self.temp_dir.name, self.temp_dir.name, self.temp_dir.name, 1920, 1080, 60, jobs=2
        )

        self.assertEqual(len(results), 3)
        self.assertEqual(results[0]["id"], "seg1")
        self.assertEqual(results[1]["id"], "seg2")
        self.assertEqual(results[2]["id"], "seg3")


if __name__ == "__main__":
    unittest.main()

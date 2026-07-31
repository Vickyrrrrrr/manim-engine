"""Unit tests for engine/render.py code generation and builder resolution."""
import os
import tempfile
import unittest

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


if __name__ == "__main__":
    unittest.main()

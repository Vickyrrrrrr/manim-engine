"""Unit tests for engine/plan.py schema loading and validation."""
import json
import os
import tempfile
import unittest

from engine import plan


class TestPlanValidation(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()

    def tearDown(self):
        self.temp_dir.cleanup()

    def _write_plan(self, data):
        path = os.path.join(self.temp_dir.name, "test_plan.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f)
        return path

    def test_valid_minimal_plan(self):
        p_data = {
            "id": "test-vid",
            "segments": [
                {
                    "id": "seg1",
                    "kind": "title",
                    "lines": [{"role": "heading", "text": "Hello"}]
                }
            ]
        }
        path = self._write_plan(p_data)
        loaded = plan.load_plan(path)
        self.assertEqual(loaded["id"], "test-vid")
        self.assertEqual(loaded["resolution"], [1920, 1080])
        self.assertEqual(loaded["fps"], 60)

    def test_invalid_json(self):
        path = os.path.join(self.temp_dir.name, "bad.json")
        with open(path, "w", encoding="utf-8") as f:
            f.write("not json")
        with self.assertRaises(ValueError):
            plan.load_plan(path)

    def test_missing_id(self):
        path = self._write_plan({"segments": [{"id": "s1", "kind": "title"}]})
        with self.assertRaises(ValueError) as cm:
            plan.load_plan(path)
        self.assertIn("non-empty string 'id'", str(cm.exception))

    def test_invalid_resolution(self):
        path = self._write_plan({
            "id": "vid",
            "resolution": [1920],
            "segments": [{"id": "s1", "kind": "title"}]
        })
        with self.assertRaises(ValueError):
            plan.load_plan(path)

    def test_unknown_kind(self):
        path = self._write_plan({
            "id": "vid",
            "segments": [{"id": "s1", "kind": "invalid_kind"}]
        })
        with self.assertRaises(ValueError) as cm:
            plan.load_plan(path)
        self.assertIn("unknown kind", str(cm.exception))

    def test_custom_segment_missing_file(self):
        path = self._write_plan({
            "id": "vid",
            "segments": [{
                "id": "s1",
                "kind": "custom",
                "module": "non_existent_scene.py",
                "class": "MyScene"
            }]
        })
        with self.assertRaises(ValueError) as cm:
            plan.load_plan(path)
        self.assertIn("custom module file not found", str(cm.exception))


if __name__ == "__main__":
    unittest.main()

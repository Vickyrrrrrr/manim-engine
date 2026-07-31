"""Unit tests for engine/cli.py stream separation and entrypoint logic."""
import json
import sys
import unittest
from io import StringIO
from unittest.mock import patch

from engine import cli, console


class TestCLICommands(unittest.TestCase):

    @patch("sys.argv", ["manim-engine", "--json", "plan", "examples/ring-disc/plan.json"])
    def test_cli_json_stream_output(self):
        stdout_capture = StringIO()
        stderr_capture = StringIO()

        with patch("sys.stdout", stdout_capture), patch("sys.stderr", stderr_capture):
            with patch.object(console._h, "stream", stderr_capture):
                with self.assertRaises(SystemExit) as cm:
                    cli.main()

        self.assertEqual(cm.exception.code, 0)
        raw_stdout = stdout_capture.getvalue().strip()
        doc = json.loads(raw_stdout)
        self.assertTrue(doc["ok"])
        self.assertEqual(doc["plan"], "ring-disc")
        self.assertIn("segments", doc)

    @patch("sys.argv", ["manim-engine", "plan", "examples/ring-disc/plan.json"])
    def test_cli_human_stream_output(self):
        stdout_capture = StringIO()
        stderr_capture = StringIO()

        with patch("sys.stdout", stdout_capture), patch("sys.stderr", stderr_capture):
            with patch.object(console._h, "stream", stderr_capture):
                with self.assertRaises(SystemExit) as cm:
                    cli.main()

        self.assertEqual(cm.exception.code, 0)
        raw_stderr = stderr_capture.getvalue()
        self.assertIn("PLAN SUMMARY", raw_stderr)
        self.assertIn("Resolution:", raw_stderr)

    @patch("sys.argv", ["manim-engine", "--json", "doctor"])
    def test_cli_doctor_json(self):
        stdout_capture = StringIO()
        stderr_capture = StringIO()

        with patch("sys.stdout", stdout_capture), patch("sys.stderr", stderr_capture):
            with patch.object(console._h, "stream", stderr_capture):
                with self.assertRaises(SystemExit) as cm:
                    cli.main()

        self.assertEqual(cm.exception.code, 0)
        doc = json.loads(stdout_capture.getvalue().strip())
        self.assertTrue(doc["ok"])
        self.assertIn("checks", doc)

    @patch("sys.argv", ["manim-engine", "schema"])
    def test_cli_schema_json(self):
        stdout_capture = StringIO()
        stderr_capture = StringIO()

        with patch("sys.stdout", stdout_capture), patch("sys.stderr", stderr_capture):
            with patch.object(console._h, "stream", stderr_capture):
                with self.assertRaises(SystemExit) as cm:
                    cli.main()

        self.assertEqual(cm.exception.code, 0)
        doc = json.loads(stdout_capture.getvalue().strip())
        self.assertIn("schema", doc)
        self.assertIn("segments", doc["schema"]["properties"])

    @patch("sys.argv", ["manim-engine", "docs"])
    def test_cli_docs_output(self):
        stdout_capture = StringIO()
        stderr_capture = StringIO()

        with patch("sys.stdout", stdout_capture), patch("sys.stderr", stderr_capture):
            with patch.object(console._h, "stream", stderr_capture):
                with self.assertRaises(SystemExit) as cm:
                    cli.main()

        self.assertEqual(cm.exception.code, 0)
        raw_stdout = stdout_capture.getvalue()
        self.assertIn("AGENT.md", raw_stdout)
        self.assertIn("INSTRUCTION FOR AI AGENTS", raw_stdout)


if __name__ == "__main__":
    unittest.main()

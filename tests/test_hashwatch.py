import tempfile
import unittest
from pathlib import Path

from hashwatch.core import diff, snapshot
from hashwatch.cli import main


class T(unittest.TestCase):
    def test_diff(self):
        a, r, c = diff({"x": "1", "y": "2", "z": "3"}, {"x": "1", "y": "9", "n": "4"})
        self.assertEqual((a, r, c), (["n"], ["z"], ["y"]))

    def test_cli_flow(self):
        with tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as b:
            base = str(Path(b, "base.json"))
            Path(d, "a.txt").write_text("one")
            self.assertEqual(main(["init", d, "-b", base]), 0)
            self.assertEqual(main(["check", d, "-b", base]), 0)
            Path(d, "a.txt").write_text("two")
            Path(d, "b.txt").write_text("new")
            self.assertEqual(main(["check", d, "-b", base]), 1)

    def test_check_json(self):
        import contextlib
        import io
        import json
        with tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as b:
            base = str(Path(b, "base.json"))
            Path(d, "a.txt").write_text("one")
            Path(d, "gone.txt").write_text("x")
            self.assertEqual(main(["init", d, "-b", base]), 0)
            Path(d, "a.txt").write_text("two")
            Path(d, "gone.txt").unlink()
            Path(d, "b.txt").write_text("new")
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                self.assertEqual(main(["check", d, "-b", base, "--json"]), 1)
            self.assertEqual(json.loads(out.getvalue()),
                             {"added": ["b.txt"], "removed": ["gone.txt"], "changed": ["a.txt"]})

    def test_baseline_inside_dir_is_excluded(self):
        with tempfile.TemporaryDirectory() as d:
            Path(d, "a.txt").write_text("one")
            base = str(Path(d, ".hashwatch.json"))
            main(["init", d, "-b", base])
            self.assertEqual(main(["check", d, "-b", base]), 0)

    def test_missing_baseline(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(main(["check", d, "-b", str(Path(d, "nope.json"))]), 2)

    def test_missing_directory(self):
        with tempfile.TemporaryDirectory() as d:
            base = str(Path(d, "base.json"))
            missing = str(Path(d, "nope"))
            self.assertEqual(main(["init", missing, "-b", base]), 2)
            self.assertFalse(Path(base).exists())
            Path(base).write_text("{}")
            self.assertEqual(main(["check", missing, "-b", base]), 2)

    def test_malformed_baseline(self):
        with tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as b:
            Path(d, "a.txt").write_text("one")
            base = Path(b, "base.json")
            for bad in ("{not json", "null", "[]", '["a.txt"]', '{"a.txt": 1}'):
                base.write_text(bad)
                self.assertEqual(main(["check", d, "-b", str(base)]), 2, bad)

    def test_snapshot_skips_git(self):
        with tempfile.TemporaryDirectory() as d:
            Path(d, ".git").mkdir()
            Path(d, ".git", "x").write_text("1")
            Path(d, "k").write_text("1")
            self.assertEqual(list(snapshot(d)), ["k"])


if __name__ == "__main__":
    unittest.main()

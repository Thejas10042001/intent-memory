"""起骨架的脚本自己也得有两条测试，否则它坏了没人知道。"""

from __future__ import annotations

import contextlib
import importlib.util
import io
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load():
    spec = importlib.util.spec_from_file_location("new_preset", HERE / "new_preset.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules["new_preset"] = module
    spec.loader.exec_module(module)
    return module


class NewPresetTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = load()

    def test_skeleton_is_python_not_braces(self):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            self.mod.print_skeleton("nurse", "护士", "排班")
        out = buf.getvalue()
        self.assertIn('"key": "nurse"', out)
        self.assertIn('"role": "护士"', out)
        self.assertNotIn("{{", out)
        self.assertNotIn("}}", out)

    def test_unknown_key_fails(self):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = self.mod.check("does-not-exist")
        self.assertEqual(code, 1)
        self.assertIn("没有 key", buf.getvalue())

    def test_qa_preset_passes(self):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = self.mod.check("qa")
        self.assertEqual(code, 0, buf.getvalue())


if __name__ == "__main__":
    unittest.main()

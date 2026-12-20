"""打包相关的两条保护：自带演示库和仓库里的副本不许漂移，demo 命令能跑。"""

from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / "scripts" / "intent.py"


def json_files(base: Path) -> dict[str, str]:
    return {
        str(p.relative_to(base)): p.read_text(encoding="utf-8")
        for p in sorted(base.rglob("*.json"))
    }


class PackagingTest(unittest.TestCase):
    def test_demo_copy_matches_examples(self) -> None:
        packaged = json_files(ROOT / "scripts" / "demo-store")
        example = json_files(ROOT / "examples" / "demo-store")
        self.assertTrue(packaged, "打包里没带上演示库")
        self.assertIn("data/state.json", packaged, "演示库的 data/ 没进仓库（data/ 被 .gitignore 挡过）")
        self.assertGreaterEqual(len(packaged), 6, "演示库文件不齐")
        self.assertEqual(packaged, example, "scripts/demo-store 和 examples/demo-store 不一致")

    def test_demo_command_reports_the_hit(self) -> None:
        out = subprocess.run(
            [sys.executable, "-X", "utf8", str(CLI), "demo"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=True,
        )
        payload = json.loads(out.stdout)
        top = payload["candidates"][0]
        self.assertEqual(top["statement"], "接口超时不能超过 8 秒")
        self.assertAlmostEqual(top["similarity"], 0.267, places=3)
        self.assertIn("离线批处理", top["exclusions"][0])


if __name__ == "__main__":
    unittest.main()

"""打包相关的保护：自带演示库和仓库里的副本不许漂移，demo 命令能跑，且不建目录。"""

from __future__ import annotations

import json
from pathlib import Path
import os
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / "scripts" / "intent.py"


def json_files(base: Path) -> dict[str, str]:
    return {
        p.relative_to(base).as_posix(): p.read_text(encoding="utf-8")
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
        # 从 checkout 跑说是 examples/，装进包里就该说 bundled——
        # 否则 pipx 装完的用户会看到一条自己机器上不存在的路径。
        self.assertTrue(payload["store"].endswith("(read-only, three synthetic judgments)"))
        packaged = ROOT / "scripts" / "demo-store"
        if packaged.exists():
            self.assertTrue(payload["store"].startswith("bundled demo store"), payload["store"])

    def test_demo_writes_nothing(self) -> None:
        # demo 是「装完第一眼看什么」，它不该在用户家里建目录。
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp) / "not-yet"
            env = dict(os.environ, INTENT_HOME=str(home))
            subprocess.run(
                [sys.executable, "-X", "utf8", str(CLI), "demo"],
                capture_output=True,
                text=True,
                encoding="utf-8",
                env=env,
                check=True,
            )
            self.assertFalse(home.exists(), "demo 建了 INTENT_HOME 目录")


if __name__ == "__main__":
    unittest.main()

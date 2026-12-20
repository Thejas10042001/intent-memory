"""MCP 面：四个工具、写入走同一条授权路径、写进去的下一问能查到。"""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SKILL_ROOT = Path(__file__).resolve().parents[1]


def load_mcp():
    spec = importlib.util.spec_from_file_location(
        "mcp_server", SKILL_ROOT / "scripts/mcp_server.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


mcp = load_mcp()


class McpLearnTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        subprocess.run(
            [sys.executable, "-X", "utf8", str(SKILL_ROOT / "scripts/intent.py"),
             "--root", str(self.root), "init"],
            check=True, capture_output=True, text=True, encoding="utf-8",
        )

    def tearDown(self):
        self.tmp.cleanup()

    def authorize(self):
        (self.root / "data/authorization.json").write_text(
            json.dumps({"enabled": True, "source": "test", "quote": "自己写"}, ensure_ascii=False),
            encoding="utf-8",
        )

    def learn(self, **overrides):
        args = {
            "statement": "接口超时不能超过 8 秒",
            "reason": "超过 8 秒的请求会被网关先掐断，用户只看到报错。",
            "quote": "这个接口不许超过八秒。",
            "conditions": ["对外接口"],
            "exclusions": ["导出和批量任务"],
            "reference": "synthetic-fixture",
        }
        args.update(overrides)
        return mcp.learn_call(self.root, args)

    def test_tools_list_carries_a_write_tool(self):
        names = [tool["name"] for tool in mcp.TOOLS]
        self.assertEqual(
            names,
            ["memory_brief", "memory_show", "memory_check", "memory_learn", "memory_withdraw"],
        )

    def test_learn_is_refused_until_writes_are_enabled(self):
        with self.assertRaises(RuntimeError) as caught:
            self.learn()
        self.assertIn("Learning disabled", str(caught.exception))

    def test_learn_then_brief_finds_the_rule_it_just_wrote(self):
        self.authorize()
        result = self.learn()
        self.assertFalse(result["already_applied"])
        brief = mcp.run_cli(
            self.root, ["brief", "--query", "接口 超时 时间"]
        )
        statements = [rule["statement"] for rule in brief["rules"]]
        self.assertIn("接口超时不能超过 8 秒", statements)
        rule = next(r for r in brief["rules"] if r["statement"] == "接口超时不能超过 8 秒")
        self.assertEqual(rule["exclusions"], ["导出和批量任务"])

    def test_same_words_twice_reuses_the_event(self):
        self.authorize()
        first = self.learn()
        second = self.learn()
        self.assertTrue(second["already_applied"])
        self.assertEqual(first["event_id"], second["event_id"])

    def withdraw(self, **overrides):
        args = {
            "target": "",
            "reason": "换成异步重试，超时不再在这条链路上判断。",
            "quote": "超时那套规则废了，改成异步重试。",
            "reference": "synthetic-fixture",
        }
        args.update(overrides)
        return mcp.withdraw_call(self.root, args)

    def test_withdraw_retires_the_rule_and_keeps_the_history(self):
        self.authorize()
        learned = self.learn()
        target = learned["event_id"]
        result = self.withdraw(target=target)
        self.assertFalse(result["already_applied"])
        brief = mcp.run_cli(self.root, ["brief", "--query", "接口 超时 时间"])
        self.assertEqual(brief["rules"], [])
        shown = mcp.run_cli(self.root, ["show", "--id", target])
        self.assertNotEqual(shown.get("status"), "active")

    def test_withdraw_refuses_unknown_target_and_missing_quote(self):
        self.authorize()
        with self.assertRaises(ValueError) as caught:
            self.withdraw(target="e-does-not-exist")
        self.assertIn("No judgment with id", str(caught.exception))
        learned = self.learn()
        with self.assertRaises(ValueError) as caught:
            mcp.withdraw_call(
                self.root,
                {"target": learned["event_id"], "reason": "改主意了", "quote": "  "},
            )
        self.assertIn("target, reason and quote", str(caught.exception))

    def test_project_scope_needs_a_registered_project(self):
        self.authorize()
        with self.assertRaises(RuntimeError) as caught:
            self.learn(project="nowhere")
        self.assertIn("Register the project", str(caught.exception))


if __name__ == "__main__":
    unittest.main()

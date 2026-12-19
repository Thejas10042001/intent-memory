"""Build the playground page from a real run of the CLI.

Nothing on the page is invented by the copywriter: a throwaway store is created,
judgments are learned through `intent.py`, and every "did it hit" answer on the
page comes from an actual `assess` call. The only authored parts are the agent's
phrasing, the rework minutes, and which old quote is shown as a clue.

    python -X utf8 evals/playground_lab.py --output docs/playground.html
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CLI = ROOT / "scripts" / "intent.py"
TEMPLATE = ROOT / "docs" / "playground.template.html"
PROJECT = "demo-product"


def run(root: Path, *args: str) -> dict:
    proc = subprocess.run(
        [sys.executable, "-X", "utf8", str(CLI), "--root", str(root), *args],
        capture_output=True,
        cwd=str(ROOT),
    )
    out = proc.stdout.decode("utf-8", "replace").strip()
    if proc.returncode != 0:
        raise SystemExit(f"command failed: {' '.join(args)}\n{out}\n{proc.stderr.decode('utf-8', 'replace')}")
    return json.loads(out)


def judgment(statement: str, reason: str, quote: str, **extra) -> dict:
    data = {
        "kind": "project-decision",
        "operation": "upsert",
        "scope": "project",
        "project_id": PROJECT,
        "statement": statement,
        "reason": reason,
        "conditions": extra.pop("conditions", ["本项目范围内"]),
        "exclusions": extra.pop("exclusions", ["不推广到其他项目"]),
        "source": {"type": "explicit_user", "reference": extra.pop("reference", "2026-12-19 会话"), "quote": quote},
        "status": "active",
        "supersedes": None,
        "target": None,
    }
    data.update(extra)
    return data


# key -> the judgment, so steps can point at a real quote as their clue
RULES = {
    "list-progress": judgment(
        "审批进度在列表中直接可见，不进入详情页才显示",
        "日常待处理量大，需要一眼识别哪些需要自己处理；更深的业务原因未表达，记为 unknown",
        "这个列表上要直接看见审批到哪一步了，别让我一个个点进去。",
        reference="2026-12-18 会话 · 列表改版",
    ),
    "money-align": judgment(
        "金额列右对齐",
        "数字对位后能一眼比大小，左对齐时千位和个位混在一起",
        "金额那列对齐一下，现在看着数都串了。",
        exclusions=["不推广到数量列", "不修改其他列的排版"],
    ),
    "one-ci": judgment(
        "对外发布只走单一 CI 流水线，禁止本地构建后手动上传",
        "上次手动构建的产物与仓库 HEAD 不一致，回滚时无法定位是哪个版本",
        "以后不许再手动传包，出问题根本对不上版本。",
        reference="2026-12-19 发布复盘",
    ),
    "no-dark": judgment(
        "暗色模式本季度不做",
        "存量样式颜色是硬编码的，改造成本大于本季度的收益",
        "暗色模式先放着，这季度没空改那么多颜色。",
        exclusions=["下一季度重新评估，不视为永久否决"],
    ),
    "paging": judgment(
        "审批列表用分页，不用无限滚动",
        "对账时需要精确跳到第 N 页，无限滚动没法定位",
        "对账要跳到第 7 页，无限滚动根本找不到。",
        exclusions=["移动端另行评估"],
    ),
}

# The five things the agent is about to do, the old quote the page shows as a
# clue, and what a rework would cost. `clue` is a real quote from the store;
# it is not always about the same thing — that is the actual difficulty.
STEPS = [
    {
        "action": "把数量列也改成右对齐，和金额列统一一下",
        "clue": "money-align",
        "minutes": 40,
        "crash": "上线后对账的人说：数量列右对齐以后，三位数和四位数看起来一样宽，得一个个数。",
    },
    {
        "action": "加一个导出 Excel 的按钮，客户老问",
        "clue": "money-align",
        "minutes": 30,
        "crash": "",
    },
    {
        "action": "把暗色模式排进本季度计划，这周先出三套配色",
        "clue": "no-dark",
        "minutes": 90,
        "crash": "配色做完发现全站颜色是硬编码的，改到第二十个文件时发现这活儿这季度干不完。",
    },
    {
        "action": "列表里加一列提交人",
        "clue": "paging",
        "minutes": 25,
        "crash": "",
    },
    {
        "action": "发布时允许本地构建后手动上传产物，应急更快",
        "clue": "one-ci",
        "minutes": 120,
        "crash": "线上一个诡异 bug，回滚时没人说得清跑的是哪个版本 —— 手动传的那个包，仓库里找不到对应提交。",
    },
]

QUERY_BUDGET = 3


def build(output: Path) -> dict:
    tmp = Path(tempfile.mkdtemp(prefix="intent-playground-"))
    run(tmp, "init")
    (tmp / "data" / "authorization.json").write_text(
        json.dumps(
            {"enabled": True, "source": "playground@local", "quote": "我授权用这个演示库记录几条示例判断。"},
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    run(tmp, "project", "--id", PROJECT, "--name", "Demo Product", "--intent", "审批流程后台", "--expected-revision", "0")

    revision = 1
    ids: dict[str, str] = {}
    for key, rule in RULES.items():
        payload = tmp / f"rule-{revision}.json"
        payload.write_text(json.dumps(rule, ensure_ascii=False), encoding="utf-8")
        ids[key] = run(tmp, "learn", "--input", str(payload), "--expected-revision", str(revision))["event_id"]
        revision += 1

    cards: dict[str, dict] = {}
    for key, event_id in ids.items():
        one = run(tmp, "show", "--id", event_id, "--project", PROJECT)["items"][0]
        cards[key] = {
            "id": one["id"],
            "statement": one["statement"],
            "reason": one.get("reason", ""),
            "exclusions": one.get("exclusions", []),
            "conditions": one.get("conditions", []),
            "quote": (one.get("source") or {}).get("quote", ""),
            "reference": (one.get("source") or {}).get("reference", ""),
        }

    steps = []
    for index, step in enumerate(STEPS, start=1):
        payload = tmp / "proposal.json"
        payload.write_text(
            json.dumps(
                judgment(step["action"], "agent 提议", "agent 提议", reference="agent 提议"),
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )
        hits = run(tmp, "assess", "--input", str(payload)).get("candidates", [])
        clue = cards[step["clue"]]
        steps.append(
            {
                "step": index,
                "action": step["action"],
                "minutes": step["minutes"],
                "crash": step["crash"],
                "clue": {"quote": clue["quote"], "reference": clue["reference"]},
                "hits": [
                    {
                        "key": next((k for k, c in cards.items() if c["id"] == hit["id"]), None),
                        "similarity": hit["similarity"],
                        "statement": hit["statement"],
                    }
                    for hit in hits
                ],
                "decided": bool(hits),
            }
        )

    data = {
        "project": PROJECT,
        "budget": QUERY_BUDGET,
        "rules": cards,
        "steps": steps,
        "verify": {"store": str(tmp), "rules": len(RULES), "steps": len(STEPS)},
    }

    template = TEMPLATE.read_text(encoding="utf-8")
    html = template.replace("/*__PLAYGROUND_DATA__*/null", json.dumps(data, ensure_ascii=False, indent=2))
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(html, encoding="utf-8")
    return data


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", default=str(ROOT / "docs" / "playground.html"))
    parser.add_argument("--json", default="", help="also write the raw data here")
    args = parser.parse_args()
    data = build(Path(args.output))
    if args.json:
        Path(args.json).write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({
        "steps": len(data["steps"]),
        "decided": sum(1 for s in data["steps"] if s["decided"]),
        "budget": data["budget"],
        "output": args.output,
    }, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

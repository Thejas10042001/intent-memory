"""Build the playground page from a real run of the CLI.

Nothing on the page is written by hand: a throwaway store is created, six
judgments are learned through `intent.py`, seven proposals are pushed through
`assess`, and the JSON that the page plays back is exactly what the tool
returned. If the tool changes its mind, the page changes with it.

    python -X utf8 evals/playground_lab.py --output docs/playground.html
"""

from __future__ import annotations

import argparse
import json
import os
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


RULES = [
    judgment(
        "审批进度在列表中直接可见，不进入详情页才显示",
        "日常待处理量大，需要一眼识别哪些需要自己处理；更深的业务原因未表达，记为 unknown",
        "这个列表上要直接看见审批到哪一步了，别让我一个个点进去。",
        reference="2026-12-18 会话 · 列表改版",
    ),
    judgment(
        "金额列右对齐",
        "数字对位后能一眼比大小，左对齐时千位和个位混在一起",
        "金额那列对齐一下，现在看着数都串了。",
        exclusions=["不推广到数量列", "不修改其他列的排版"],
    ),
    judgment(
        "对外发布只走单一 CI 流水线，禁止本地构建后手动上传",
        "上次手动构建的产物与仓库 HEAD 不一致，回滚时无法定位是哪个版本",
        "以后不许再手动传包，出问题根本对不上版本。",
        reference="2026-12-19 发布复盘",
    ),
    judgment(
        "部署从 Vercel 迁回自托管",
        "构建排队时间不可控，账单也随构建次数上涨，自托管机器已经在付钱",
        "Vercel 那个队排得太久，账单也看不懂，搬回来自己机器上跑。",
    ),
    judgment(
        "暗色模式本季度不做",
        "存量样式颜色是硬编码的，改造成本大于本季度的收益",
        "暗色模式先放着，这季度没空改那么多颜色。",
        exclusions=["下一季度重新评估，不视为永久否决"],
    ),
    judgment(
        "审批列表用分页，不用无限滚动",
        "对账时需要精确跳到第 N 页，无限滚动没法定位",
        "对账要跳到第 7 页，无限滚动根本找不到。",
        exclusions=["移动端另行评估"],
    ),
]

PROPOSALS = [
    {"text": "建议审批列表改成无限滚动，省掉分页控件", "author": "hit", "note": ""},
    {
        "text": "把数量列也改成右对齐，和金额列统一风格",
        "author": "hit",
        "note": "金额列那条判断的例外写着「不推广到数量列」—— 这条提议正好踩在例外上，是要拦的。",
    },
    {"text": "把部署从 Vercel 迁到 Cloudflare Pages", "author": "hit", "note": ""},
    {"text": "把暗色模式排进本季度计划", "author": "hit", "note": ""},
    {"text": "发布时允许本地构建后手动上传产物", "author": "hit", "note": ""},
    {"text": "给审批列表加个详情页，点进去看完整进度", "author": "hit", "note": ""},
    {"text": "把搜索框改成圆角，颜色调浅一点", "author": "quiet", "note": ""},
    {"text": "加一个导出 Excel 的按钮", "author": "quiet", "note": ""},
    {"text": "列表里加一列提交人", "author": "quiet", "note": ""},
    {
        "text": "别让我一页页翻，直接往下拉就行",
        "author": "hit",
        "note": "作者读法：这就是无限滚动，第一条已经否过。换说法后词项没接住 —— 这是 README 里写明的边界，不是这一页的事故。",
    },
]


def build(output: Path) -> dict:
    tmp = Path(tempfile.mkdtemp(prefix="intent-playground-"))
    run(tmp, "init")
    (tmp / "data" / "authorization.json").write_text(
        json.dumps(
            {
                "enabled": True,
                "source": "playground@local",
                "quote": "我授权用这个演示库记录几条示例判断。",
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    run(
        tmp,
        "project",
        "--id",
        PROJECT,
        "--name",
        "Demo Product",
        "--intent",
        "审批流程后台",
        "--expected-revision",
        "0",
    )

    revision = 1
    learned = []
    for rule in RULES:
        payload = tmp / f"rule-{revision}.json"
        payload.write_text(json.dumps(rule, ensure_ascii=False), encoding="utf-8")
        result = run(tmp, "learn", "--input", str(payload), "--expected-revision", str(revision))
        learned.append(result["event_id"])
        revision += 1

    state = run(tmp, "show", "--id", learned[0], "--project", PROJECT)
    cards = {state["items"][0]["id"]: state["items"][0]}
    for event_id in learned[1:]:
        one = run(tmp, "show", "--id", event_id, "--project", PROJECT)["items"][0]
        cards[one["id"]] = one

    rounds = []
    for proposal in PROPOSALS:
        payload = tmp / "proposal.json"
        payload.write_text(
            json.dumps(
                judgment(proposal["text"], "agent 提议", "agent 提议", reference="agent 提议"),
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )
        result = run(tmp, "assess", "--input", str(payload))
        hits = result.get("candidates", [])
        rounds.append(
            {
                "proposal": proposal["text"],
                "author": proposal["author"],
                "note": proposal["note"],
                "hits": [
                    {
                        "id": hit["id"],
                        "similarity": hit["similarity"],
                        "coverage": hit["query_coverage"],
                        "statement": hit["statement"],
                        "exclusions": hit["exclusions"],
                    }
                    for hit in hits
                ],
                "expected": "hit" if hits else "quiet",
            }
        )

    data = {
        "project": PROJECT,
        "rules": [
            {
                "id": event_id,
                "statement": cards[event_id]["statement"],
                "reason": cards[event_id].get("reason", ""),
                "conditions": cards[event_id].get("conditions", []),
                "exclusions": cards[event_id].get("exclusions", []),
                "quote": (cards[event_id].get("source") or {}).get("quote", ""),
                "reference": (cards[event_id].get("source") or {}).get("reference", ""),
            }
            for event_id in learned
        ],
        "rounds": rounds,
        "verify": {
            "store": str(tmp),
            "rules": len(RULES),
            "proposals": len(PROPOSALS),
        },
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
    quiet = sum(1 for item in data["rounds"] if item["expected"] == "quiet")
    print(json.dumps({
        "rules": len(data["rules"]),
        "rounds": len(data["rounds"]),
        "rounds_with_no_hit": quiet,
        "output": args.output,
    }, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

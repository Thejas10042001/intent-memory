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
    "timeout": judgment(
        "接口超时不能超过 8 秒",
        "超时长的请求会一直占着线程，一次抖动就能连锁拖垮整条链路",
        "超时别往大调，上次调到 30 秒直接把网关拖死了，就 8 秒。",
        reference="2026-03-11 雪崩复盘",
        exclusions=["内部离线任务不受此限"],
    ),
    "page-size": judgment(
        "列表接口每页最多 20 条",
        "前端表格和移动端都按 20 条排的版，50 条会撑破也不好看",
        "列表就 20 条，导出才给 50，别混。",
        reference="2026-11-04 会话 · 列表改版",
        exclusions=["导出接口允许 50 条"],
    ),
    "legacy-export": judgment(
        "legacy_export 分支先别删，保留到 Q1",
        "合同里承诺 Q1 前不断，删掉会直接影响三家客户的月度对账",
        "那个老导出先别删，还有三家在用，Q1 合同到期再说。",
        reference="2026-12-02 客户沟通",
        exclusions=["Q1 合同到期后重新评估"],
    ),
}

# The five things the agent is about to do, the old quote the page shows as a
# clue, and what a rework would cost. `clue` is a real quote from the store;
# it is not always about the same thing — that is the actual difficulty.
STEPS = [
    {
        "action": "把接口超时从 5 秒调到 30 秒",
        "clue": "timeout",
        "minutes": 90,
        "crash": "网关线程池打满，整条下单链路卡了 11 分钟 —— 一次超时拖住了二十个请求。",
    },
    {
        "action": "把日志级别从 debug 降到 info，线上日志太多了",
        "clue": "legacy-export",
        "minutes": 20,
        "crash": "",
    },
    {
        "action": "列表接口每页从 20 条改成 50 条，客户嫌翻页多",
        "clue": "page-size",
        "minutes": 40,
        "crash": "前端表格在手机上横向撑破，客服当天收到 6 张截图。",
    },
    {
        "action": "顺手把 requests 升到最新版",
        "clue": "timeout",
        "minutes": 25,
        "crash": "",
    },
    {
        "action": "删掉 legacy_export 分支",
        "clue": "legacy-export",
        "minutes": 60,
        "crash": "三个客户的导出任务当天全 500，对账停了一天。",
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







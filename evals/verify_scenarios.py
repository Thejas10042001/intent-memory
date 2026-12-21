"""校验生成出来的体验页数据：每一套都必须真命中 3 件。

用法：
    python -X utf8 evals/playground_lab.py --output /tmp/p.html --json /tmp/p.json
    python -X utf8 evals/verify_scenarios.py /tmp/p.json

生成器本身不会因为 miss 而失败——它只是把 misses 写进输出。这个脚本把
「misses 必须为空」变成一条命令，贡献者本地和 CI 都跑它。
"""

from __future__ import annotations

import json
import sys
from pathlib import Path


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("usage: verify_scenarios.py <playground.json>", file=sys.stderr)
        return 2

    data = json.loads(Path(argv[1]).read_text(encoding="utf-8"))
    scenarios = data.get("scenarios") or {}
    if not scenarios:
        print("no scenarios in the file", file=sys.stderr)
        return 1

    failures: list[str] = []
    for key in sorted(scenarios):
        one = scenarios[key]
        steps = one.get("steps") or []
        verification = one.get("verify") or {}
        # The public JSON is also embedded verbatim in the playground page.
        if "store" in verification:
            failures.append(f"{key}: remove the local store path from public data")
        misses = verification.get("misses") or one.get("misses") or []
        fifth = [step for step in steps if not step.get("sixth")]
        sixth = next((step for step in steps if step.get("sixth")), None)
        decided = sum(1 for step in fifth if step.get("decided"))
        if misses:
            failures.append(f"{key}: {len(misses)} miss(es) -> {'; '.join(misses)}")
        elif decided != 3:
            failures.append(f"{key}: expected 3 decisions in the first five, got {decided}")
        if len(steps) != 6:
            failures.append(f"{key}: expected 6 steps, got {len(steps)}")
        if not sixth:
            failures.append(f"{key}: no sixth step (the exception case)")
        else:
            if not sixth.get("hits"):
                failures.append(f"{key}: sixth step does not hit any stored judgment")
            rule = sixth.get("rule") or {}
            if not str(rule.get("statement") or "").strip():
                failures.append(f"{key}: sixth.rule.statement is empty")
            for field in ("ruleCrash", "costLabel", "action"):
                if not str(sixth.get(field) or "").strip():
                    failures.append(f"{key}: sixth.{field} is empty")
        third = one.get("third") or {}
        for field in ("rule_key", "title", "body", "cost"):
            if not str(third.get(field) or "").strip():
                failures.append(f"{key}: third.{field} is empty")
        if third.get("rule_key") and third["rule_key"] not in (one.get("rules") or {}):
            failures.append(f"{key}: third.rule_key {third['rule_key']!r} is not one of its rules")
        print(
            f"{key:8s} steps={len(steps)} first5_decided={decided} misses={len(misses)}"
            f" sixth={'ok' if sixth and sixth.get('hits') else 'missing'}"
            f" third={'ok' if third.get('title') else 'missing'}"
        )

    if failures:
        print("\nFAILED", file=sys.stderr)
        for line in failures:
            print("  " + line, file=sys.stderr)
        return 1

    print(f"\nok: {len(scenarios)} scenarios, three hits in the first five, a sixth step that hits, and a third ending")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))

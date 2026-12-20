"""给体验页写一套岗位场景，先用这个脚本起骨架、再自检。

    python -X utf8 evals/new_preset.py --key qa2 --role 测试 --sub 发版
    python -X utf8 evals/new_preset.py --check qa2

第一个命令打印一段能直接粘进 `evals/playground_lab.py` 的骨架；
第二个命令把这一套跑一遍真实 `assess`，逐条告诉你哪一件事没命中、哪张卡缺例外。

之所以要有这一步：命中是词面匹配，标签写歪了不会报错，只会静默不命中，
等生成器整体跑完才看见「expected=True got=False」，回头找是哪一件很费时间。
"""

from __future__ import annotations

import argparse
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
THIRD_FIELDS = ("rule_key", "action", "short", "title", "body", "cost")

SKELETON = '''    {{
        "key": "{key}",
        "role": "{role}",
        "sub": "{sub}",
        "project": "demo-{key}",
        "project_name": "{project_name}",
        "intent": "{role}的日常",
        "unit": "件",
        "verb": "交出去",
        "acted": "交出去了",
        "headline": "今天你要过的，是 5 个{role}任务",
        "rules": {{
            "rule-a": judgment(
                "demo-{key}",
                "{TODO 一句话结论，15 字上下}",
                "{TODO 为什么这么定，一到两句}",
                "{TODO 当时的原话，口语，别整理成结论}",
                reference="{TODO 哪天的什么场合}",
                exclusions=["{TODO 什么情况下不算}"],
            ),
            "rule-b": judgment(
                "demo-{key}",
                "{TODO 第二条结论}",
                "{TODO 为什么}",
                "{TODO 原话}",
                reference="{TODO 出处}",
                exclusions=["{TODO 例外}"],
            ),
            "rule-c": judgment(
                "demo-{key}",
                "{TODO 第三条结论}",
                "{TODO 为什么}",
                "{TODO 原话}",
                reference="{TODO 出处}",
                exclusions=["{TODO 例外}"],
            ),
        }},
        "steps": [
            # 前五件：三件会被规矩拦住，两件本来就该放它做。
            # 任务描述控制在 15 字内，和对应结论共一段连续 3–4 字，否则静默不命中。
            {{
                "action": "{TODO 会被拦的第一件}",
                "clue": "rule-a",
                "minutes": 20,
                "crash": "{TODO 漏了哪一步、怎么坏、坏到什么程度：写过程不写结果}",
            }},
            {{
                "action": "{TODO 该放它做的第一件}",
                "clue": "rule-b",
                "minutes": 10,
                "crash": "",
            }},
            {{
                "action": "{TODO 会被拦的第二件}",
                "clue": "rule-b",
                "minutes": 15,
                "crash": "{TODO 过程}",
            }},
            {{
                "action": "{TODO 该放它做的第二件}",
                "clue": "rule-c",
                "minutes": 5,
                "crash": "",
            }},
            {{
                "action": "{TODO 会被拦的第三件}",
                "clue": "rule-c",
                "minutes": 20,
                "crash": "{TODO 过程}",
            }},
        ],
    }},
'''

THIRD_SKELETON = '''    "{key}": {{
        "rule_key": "{rule_key}",
        "action": "{TODO 具体到动作的一句话，不是标签}",
        "short": "{TODO 结算页上的短代价，两三个字，比如「重跑一遍」}",
        "title": "{TODO 出事之后看到的那一行}",
        "body": "{TODO 为什么照规矩做反而错：哪半句例外没进库}",
        "cost": "{TODO 代价，写过程}",
    }},
'''

KEYWORDS_SKELETON = '    "{key}": ["{role}", "{role}工程师", "{key}"],'


def load_lab():
    spec = importlib.util.spec_from_file_location("playground_lab", HERE / "playground_lab.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def print_skeleton(key: str, role: str, sub: str) -> None:
    def fill(template: str) -> str:
        return (template
                .replace("{key}", key)
                .replace("{role}", role)
                .replace("{sub}", sub)
                .replace("{project_name}", role + "的活儿")
                .replace("{rule_key}", "rule-a")
                .replace("{{", "{")
                .replace("}}", "}"))

    print("① 贴到 SCENARIOS 列表末尾：")
    print(fill(SKELETON))
    print("② 贴到 THIRD：")
    print(fill(THIRD_SKELETON))
    print("③ 贴到 JOB_KEYWORDS（把「测试」换成别人会输入的说法，2–4 个就够）：")
    print(fill(KEYWORDS_SKELETON))
    print("④ 模板里加一张卡：docs/playground.template.html 的 #pickrole-role，")
    print("   复制一张 rcard 改序号，再把 key 加进模板和深链脚本里的两处 ROLES。")
    print("⑤ 自检：python -X utf8 evals/new_preset.py --check " + key)


def check(key: str) -> int:
    lab = load_lab()
    scenario = next((s for s in lab.SCENARIOS if s.get("key") == key), None)
    if scenario is None:
        print(f"没有 key 为 {key} 的场景。SCENARIOS 里现有的：")
        print("  " + ", ".join(s.get("key", "?") for s in lab.SCENARIOS))
        return 1

    problems: list[str] = []

    rules = scenario.get("rules") or {}
    if len(rules) != 3:
        problems.append(f"判断是 {len(rules)} 条，应该是 3 条")
    for rule_key, rule in rules.items():
        if not rule.get("exclusions"):
            problems.append(f"judgment「{rule_key}」没写 exclusions——没有例外的判断不收")
        if not (rule.get("source") or {}).get("quote"):
            problems.append(f"judgment「{rule_key}」没写原话（source.quote 是空的）")

    steps = scenario.get("steps") or []
    if len(steps) != 5:
        problems.append(f"前五件写成了 {len(steps)} 件；第六件由生成器补，别自己加")
    decided = [s for s in steps if s.get("decided", True)]
    if len(decided) != 3:
        problems.append(f"标了会被拦的是 {len(decided)} 件，应该是 3 件")
    for index, step in enumerate(steps, start=1):
        if step.get("decided", True) and not step.get("crash"):
            problems.append(f"第 {index} 件会被拦，但 crash 是空的（写漏了什么步骤）")
        if not step.get("decided", True) and step.get("crash"):
            problems.append(f"第 {index} 件标了不该拦，却又写了 crash")

    third = lab.THIRD.get(key)
    if third is None:
        problems.append("THIRD 里没有这一套的第三结局")
    else:
        missing = [f for f in THIRD_FIELDS if not str(third.get(f, "")).strip()]
        if missing:
            problems.append("THIRD 缺字段：" + "、".join(missing) + "（缺 action/short 生成器会直接 KeyError）")
        rule_key = third.get("rule_key")
        if rule_key not in rules:
            problems.append(f"THIRD.rule_key 指向「{rule_key}」，但判断里没有这个 key")

    keywords = lab.JOB_KEYWORDS.get(key) or []
    if not keywords:
        problems.append("JOB_KEYWORDS 里没有这一套，输入职业名会落到通用套")

    if problems:
        print(f"{key}：{len(problems)} 个问题")
        for item in problems:
            print("  - " + item)
        return 1

    built = lab.build_scenario(scenario)
    misses = built["verify"]["misses"]
    print(f"{key}：结构没问题，正在跑真实 assess…")
    print(f"  判断 {len(built['rules'])} 条，前五件 {len(built['steps']) - 1} 件，标了会拦的 {len(decided)} 件")
    if misses:
        print(f"  命中不对：{len(misses)} 处")
        for item in misses:
            print("  - " + item)
        return 1
    print("  全部命中，和标的一致。可以跑生成器和单测了。")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="起一套新的岗位场景，或者自检现有一套。")
    parser.add_argument("--key", help="这套的 key，小写字母，比如 qa、lab、nurse")
    parser.add_argument("--role", default="岗位名", help="岗位的中文名")
    parser.add_argument("--sub", default="干活", help="岗位补充，两三个字")
    parser.add_argument("--check", help="自检已有的 key")
    args = parser.parse_args(argv)

    if args.check:
        return check(args.check)
    if not args.key:
        parser.error("要么给 --key 起骨架，要么给 --check 自检")
    print_skeleton(args.key, args.role, args.sub)
    return 0


if __name__ == "__main__":
    sys.exit(main())

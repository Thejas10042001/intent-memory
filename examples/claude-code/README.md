# Wire intent-memory into Claude Code

The MCP server exposes three read tools — `memory_brief`, `memory_show`, `memory_check` — and one write tool, `memory_learn`. The write tool goes through the same gate as the CLI, so an agent cannot silently rewrite *"what counts as done"*: it records, with the user's quoted words, and only where writes were authorized.

## 1. Put a store next to your repo

```bash
git clone https://github.com/leongaooo/intent-memory ~/tools/intent-memory
cd ~/tools/intent-memory
python -X utf8 scripts/intent.py init          # revision 0, read-only
```

A fresh clone refuses to learn. Every write — including registering a project — needs the gate below, so do it first or you will spend ten minutes reading "Learning disabled".

## 2. Unlock writes, once, with a real quote

```bash
cat > data/authorization.json <<'JSON'
{"enabled": true, "source": "your-name@local", "quote": "我授权这个仓库记录并整理我的判断。"}
JSON
```

The quote is not decoration: `authorize()` requires a non-empty `source` and `quote`, so "silence is not consent" is enforced by the code, not by a policy paragraph.

## 3. Register the project

```bash
python -X utf8 scripts/intent.py project --id your-project --name your-project \
  --intent "把这个项目已确认的判断记在这里" --expected-revision 0   # → revision 1
```

## 4. Register the MCP server

Either copy `.mcp.json` from this folder to your project root and fix the absolute path, or:

```bash
claude mcp add intent-memory -- python -X utf8 /absolute/path/to/intent-memory/scripts/mcp_server.py
```

Check it: `claude` → `/mcp` should list `intent-memory` with four tools.

## 5. Seed one real judgment

Do not seed a toy. Take the most recent decision your team re-litigated, and write down what actually happened:

```bash
cat > /tmp/one.json <<'JSON'
{
  "kind": "project-decision",
  "scope": "project",
  "project_id": "your-project",
  "status": "active",
  "statement": "发布走单一 CI 流水线，禁止本地手动构建后上传",
  "reason": "上次手动构建的产物与仓库 HEAD 不一致，回滚时无法定位版本",
  "conditions": ["所有对外发布"],
  "exclusions": ["紧急线上修复仍需人工审批后手动上传"],
  "source": {
    "type": "explicit_user",
    "reference": "2026-12-19 发布复盘",
    "quote": "以后不许再手动传包，出问题根本对不上版本。"
  }
}
JSON

python -X utf8 scripts/intent.py learn --input /tmp/one.json --expected-revision 1   # → revision 2
python -X utf8 scripts/intent.py brief --project your-project --query "发布 手动"
```

## What to expect

| In the session | What happens |
|---|---|
| "开始做发布流程" | the agent may call `memory_brief` and get the statement, conditions and exceptions — not the reason |
| "为什么不能手动传包" | it calls `memory_show` and gets the reason plus the original quote |
| "就这样，别再问第二次" | it may call `memory_learn` with the sentence you just said, and the next task sees it |
| The store is empty | `brief` returns `deferred_count: 0`, and that is *not* the same as "nothing was ever decided" |

## What not to expect

- No semantic search. Query with the words that actually appear in the judgment; paraphrase recall is weak by design (see the README's honest-limits section).
- No automatic capture from your chat. You write the judgment, deliberately. If that feels heavy, that is real signal — the README asks about exactly that trade-off in "Two questions I have not settled".
- No unattended capture. `memory_learn` still needs the user's own sentence as `quote`, and it stays refused until step 2 is done. What it removes is the shell step, not the decision.

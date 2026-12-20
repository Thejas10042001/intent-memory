# Wire intent-memory into Cursor (read-only)

Cursor has no skills directory, so it takes two pieces: the same read-only MCP server, and one project rule that tells the model when to call it. Without the rule, the tools are available and never used.

## 1. Put a store somewhere stable

```bash
git clone https://github.com/leongaooo/intent-memory ~/tools/intent-memory
cd ~/tools/intent-memory
python -X utf8 scripts/intent.py init
```

## 2. Unlock writes once, with a real quote

```bash
cat > data/authorization.json <<'JSON'
{"enabled": true, "source": "your-name@local", "quote": "我授权这个仓库记录并整理我的判断。"}
JSON
```

Writes stay off until this file exists. A fresh clone is read-only on purpose.

## 3. Register the project and seed one real judgment

```bash
python -X utf8 scripts/intent.py project --id your-project --name your-project \
  --intent "把这个项目已确认的判断记在这里" --expected-revision 0   # → revision 1
```

Then `learn --input <file>` with the decision you most recently re-litigated. Format is in [`../claude-code/README.md`](../claude-code/README.md), step 5.

## 4. Add the MCP server to Cursor

Copy `mcp.json` in this folder into `~/.cursor/mcp.json` (global) or `.cursor/mcp.json` (this project), and fix the absolute path. Then Cursor → Settings → MCP should list `intent-memory` with `memory_brief`, `memory_show`, `memory_check`.

## 5. Add the rule

Copy `rules/intent-memory.mdc` into `.cursor/rules/`. `alwaysApply: true` makes it load every session; if you would rather it load on demand, drop that line and name the project id in the description.

## What to expect

- `brief` returns statements, conditions and exceptions under a character budget — not the reason. `show` returns the reason and the quote.
- No semantic recall: query with the words that appear in the judgment. Paraphrase recall is weak by design.
- The server cannot write. If a session needs to store something, that goes through the CLI and the authorization file.

## Why the rule file is not optional

An MCP server in the tool list is a possibility, not a habit. In practice the model calls `memory_brief` when a rule tells it to, and skips it when the tools are merely present — which is the same failure the demo is about: the memory exists, and nobody looks.

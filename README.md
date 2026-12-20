# intent-memory

<!-- mcp-name: io.github.leongaooo/intent-memory -->

[![ci](https://github.com/leongaooo/intent-memory/actions/workflows/ci.yml/badge.svg)](https://github.com/leongaooo/intent-memory/actions/workflows/ci.yml) [![PyPI](https://img.shields.io/pypi/v/intent-memory.svg)](https://pypi.org/project/intent-memory/) [![intent-memory MCP server](https://glama.ai/mcp/servers/leongaooo/intent-memory/badges/score.svg)](https://glama.ai/mcp/servers/leongaooo/intent-memory) [![Python](https://img.shields.io/pypi/pyversions/intent-memory.svg)](https://pypi.org/project/intent-memory/)


[![Same task three ways: without it, with it, and with the rule but not the exception](./docs/demo.en.png)](https://leongaooo.github.io/intent-memory/en.html)

**[60-second demo, nothing to install →](https://leongaooo.github.io/intent-memory/en.html)** · **[Click through the six tasks →](https://leongaooo.github.io/intent-memory/en/playground.html)** · **[中文体验页：选你的岗位 →](https://leongaooo.github.io/intent-memory/playground.html)** · **[15-second clip, three endings →](https://leongaooo.github.io/intent-memory/watch.html)**

**Agent memory that keeps the judgment, not just the conclusion.**

Ask your agent these, then watch what it does:

- Why did we drop Vercel last month?
- What did we agree counts as "done" for this screen?
- Is that call still valid now that we moved to a monorepo?
- We hit this exact bug before — what did fixing it break?

A facts-and-preferences store answers none of them. It remembers *"we use Postgres"*, loses the *why*, and three weeks later a fresh session proposes MySQL with a straight face. You pay for the same decision twice, and nobody can tell you when it was settled.

intent-memory stores the decision **with** its reason, scope, exceptions and the quote it came from — plus an explicit `supersedes` history, so "we changed our mind, and here is what replaced it" stays readable a year later. Your agent asks `brief` before it starts work and gets back only what applies.

No service, no database, no embeddings, no API calls, no model calls. Python standard library, no dependencies.

```bash
pipx run --spec intent-memory intent demo   # nothing installed, leaves nothing behind
pipx install intent-memory
intent demo   # three shipped judgments, one hit, and the exception it keeps
intent init   # your own store, empty on purpose
```

Data lives in `~/.intent-memory`; set `INTENT_HOME` to put it elsewhere. Prefer not to install anything? Same two commands from a checkout: `git clone … && python -X utf8 scripts/intent.py init`.

Want the agent to ask on its own? One config file adds an MCP server: three read tools, and two write tools that stay refused until an authorization file enables them. Setup: [`examples/claude-code/`](examples/claude-code/). Registry config for Smithery lives in [`smithery.yaml`](smithery.yaml) (stdio, no keys). Writes need that authorization file — that is the point, not an inconvenience.

Listed on [Glama](https://glama.ai/mcp/servers/leongaooo/intent-memory): the three tools, the declared schema and the quality score, browsable before you install anything.

**The demo has three states.** Without it, with it, and [with the rule but not the exception](https://leongaooo.github.io/intent-memory/en.html?state=rule) — in the third, a nightly batch job gets capped at eight seconds, because "timeouts stay under eight" was stored without the half of the sentence that let batches off.

![Flipping the demo through without / with / rule only](./docs/three-states.gif)

**Every number here is reproducible.** [The project page](https://leongaooo.github.io/intent-memory/) shows what one stored judgment actually looks like and the moment it pays off; the [evidence page](https://leongaooo.github.io/intent-memory/evidence.html) has the 20 contract checks × 5 seeds, 72 unit tests, and a `claims` block in the report that states what this project does *not* support.

**Want the why first?** [The essay](https://leongaooo.github.io/intent-memory/note-memory-of-judgement.en.html): the day a page size got reverted to 20, and three things I wrote wrong before this page made sense. [中文版](https://leongaooo.github.io/intent-memory/note-memory-of-judgement.html). [Also on dev.to](https://dev.to/leongaooo/it-isnt-short-on-brains-its-short-on-memory-4a20) if you'd rather read it there with the canonical back to the page. The third state has its own short piece: [when following the rule is the mistake](https://dev.to/leongaooo/the-third-ending-when-following-the-rule-is-the-mistake-3d26).

**Verify a hit without writing anything.** Two commands, no store to build:

```bash
git clone --depth 1 https://github.com/leongaooo/intent-memory && cd intent-memory
python3 -X utf8 scripts/intent.py --root examples/demo-store assess --input examples/demo-store/proposal.json
```

The reply names one stored line — `接口超时不能超过 8 秒` — at `similarity: 0.267`, with the offline-batch exclusion attached. That is the same `assess` call the playground makes; the store in `examples/demo-store/` is three synthetic judgments and ships read-only.

**Or just play it.** [The English demo](https://leongaooo.github.io/intent-memory/en.html) runs six coding tasks with three toggles — without, with, and with the rule but not the exception — 60 seconds, nothing to install.

[The full playground](https://leongaooo.github.io/intent-memory/playground.html) (Chinese) does the same for eight jobs: developer, testing, designer, product manager, operations, sales, finance, legal. Pick one, then flip the switch — left is the model deciding alone, right is the same task after looking up what was decided. The gap shows on the spot, no second run.

The tasks are ordinary work for that job: bump a timeout, quiet the logs, change a page size, upgrade a dependency, delete a branch; count a skipped test as a pass, treat a Windows VM as the real machine; swap a brand colour, cut a type size; cap liability, seal before the legal sign-off. Type your own job title: if a preset matches you get it, otherwise the generic six with your title kept on screen, and the summary says so instead of pretending.

At the end you see the minutes the switch saved, which lookups stopped rework, and the third ending for your job — the rule written into a rules file without its exception, the `candidates: []` it comes back with, and what that miss cost. Hit or miss is a real `assess` call on a store the lab builds; the saved minutes are an estimate by task size, and the page says so.

**Adding your own job takes one file.** Two of the eight presets came from other people (testing and legal, both merged with their names on the commit). Start from the skeleton, fill it in, run the check — it runs a real `assess` per task and names the ones that miss:

```bash
python -X utf8 evals/new_preset.py --key nurse --role 护士 --sub 排班
python -X utf8 evals/new_preset.py --check nurse
```

**Against Mem0, Zep and Cognee, on one axis only.** Those projects answer "which memory is relevant?" — retrieval over facts and preferences, at scale, often with a graph or a service behind it. This one answers a narrower question: "does the thing we decided still apply here, and what did we replace it with?" It does not compete on recall. If you want a benchmark number, run ours and theirs on the same corpus; we will lose most of them, because we store a few hundred judgments, not millions of facts.

The one experiment worth comparing is the moment a condition gets forgotten. Give any memory layer the statement "cap the timeout at 8s", then ask it about an offline batch job three weeks later. A retrieval system returns the rule. This one is built to return the rule *and* its exclusion, or to stay silent — and the `claims` block in every report states which of those it actually did.

**Where it does not belong:** semantic recall over large corpora (use [Mem0](https://github.com/mem0ai/mem0) or [Zep](https://github.com/getzep/zep)), auto-extracting memories from chat (this tool refuses to store guesses as authority), and anything multi-tenant. If your problem is "find the right document", this is the wrong tool — and the comparison figure says so in its own caption.

---


## The shape of a record

```json
{
  "kind": "preference",
  "scope": "project",
  "project_id": "demo-product",
  "statement": "审批进度要在列表里直接可见，不点进详情",
  "reason": "用户明确说日常要快速识别待处理项；原始原因未表达，标为 unknown",
  "conditions": ["日常审批处理场景"],
  "exclusions": ["不推广到其他项目"],
  "source": {
    "type": "explicit_user",
    "reference": "2026-12-18 会话",
    "quote": "这个列表上要直接看见审批到哪一步了。"
  },
  "supersedes": null,
  "status": "active"
}
```

`reason` and `source.quote` are mandatory. A conclusion without a reason is not a judgment, it is a guess — and this tool refuses to store guesses as authority. Unknown reasons are stored as `unknown` rather than invented.

## 60 seconds

```bash
git clone https://github.com/leongaooo/intent-memory.git
cd intent-memory
python -X utf8 scripts/intent.py init
```

Writes are off by default. Turn them on with your own authorization record — the command refuses to run without both the source and the words the user actually said:

```bash
intent authorize --source chat-2026-12-20 --quote "以后这类判断记下来，不用再问。"
```

Then:

```bash
# 1. register the project scope
python -X utf8 scripts/intent.py project \
  --id demo-product --name "Demo Product" \
  --intent "审批流程后台" --expected-revision 0

# 2. save a judgment (checked for duplicates first)
python -X utf8 scripts/intent.py assess --input examples/feedback-demo.json
python -X utf8 scripts/intent.py learn  --input examples/feedback-demo.json --expected-revision 1

# 3. before the next task, ask what already applies
python -X utf8 scripts/intent.py brief --project demo-product --query "审批 列表 状态"
```

The gate covers registering a project too — do the authorization step before step 1, or you will meet `Learning disabled`.

`brief` returns the statements, conditions, exceptions and kind in scope under a character budget — not a wall of text. `show --id <event>` is what expands the reason and the original quote, so reasons stay one step away rather than bloating every prompt.

When something is left out, `brief` says why and never silently shortens: `truncated_by` is `"budget"` (the budget stopped it), `"limit"` (the `--limit` ceiling did), or `null` (nothing omitted). `deferred_count` counts the omitted rules, and `budget_exceeded` is reserved for the narrower case where even the global rules alone do not fit — read it together with `truncated_by`, never alone.

## Install as a Claude Code skill

```bash
git clone --depth 1 https://github.com/leongaooo/intent-memory.git ~/.claude/skills/intent-memory
```

Restart the editor, correct it once on a real task, and it starts asking before it acts. The skill runs `~/.claude/skills/intent-memory/scripts/intent.py`; nothing is installed globally and nothing leaves the machine. If https to GitHub gets reset on your network, the same line works over SSH: `git clone --depth 1 git@github.com:leongaooo/intent-memory.git ~/.claude/skills/intent-memory`.

## Use it from your agent (MCP)

The store is exposed over MCP so any client can ask before it acts, and record the correction right after:

From the package, no checkout needed:

```bash
claude mcp add intent-memory -- uvx intent-memory
```

From a clone, if you would rather run the file on disk:

```bash
claude mcp add intent-memory -- python -X utf8 /absolute/path/to/intent-memory/scripts/mcp_server.py
```

It is listed in the official registry as `io.github.leongaooo/intent-memory`, so clients that read `registry.modelcontextprotocol.io` can find it without a URL.

Three read tools — `memory_brief`, `memory_show`, `memory_check` — and two write tools. `memory_learn` records a judgment with the user's own words, its reason, and the exceptions that keep it from overreaching; `memory_withdraw` retires one the user has dropped, and needs their sentence too.

`memory_learn` is the same guarded write path as the CLI: it is refused until the store is authorized with `intent authorize --source ... --quote ...` (or the same three fields in `data/authorization.json`). Mounting the server on a store you have not authorized cannot mutate it.

Step-by-step walkthrough with a real seed judgment and what to expect in a session: [`examples/claude-code/`](examples/claude-code/).

Cursor has no skills directory, so it needs two pieces — the same server plus one project rule that tells the model when to call it: [`examples/cursor/`](examples/cursor/). Tools that sit in the list unused are the failure this project is about.

## Commands

| Command | What it answers |
|---|---|
| `brief` | What already applies to this task, within budget? |
| `show` | Why was this decided, by whom, with what evidence? |
| `assess` | Is this new input a duplicate, a variant, or a conflict? |
| `learn` | Commit a new judgment, atomically, under revision control |
| `review` | Did this specific event actually get applied? |
| `outcome` | Did the reused judgment hold up in practice? |
| `assets` | Which verified modules / pitfalls / workflows are reusable? |

## Why not just use an existing memory layer

| | intent-memory | Mem0 | Zep | Letta | agent-decision-memory |
|---|---|---|---|---|---|
| Unit stored | judgment + reason + scope + exceptions | facts, preferences | temporal facts | agent-edited memory files | ADR records |
| Answers "why not X" | yes | no | partial | depends on what the agent wrote | yes |
| Explicit supersede chain | yes | partial (Dream, background) | yes (bi-temporal) | yes (git history) | yes |
| Acceptance evidence attached | yes | no | no | no | linked to tests |
| Runtime | local files, stdlib | service / vector store | graph DB | its own runtime | repo-local markdown |
| Network calls | none | yes | yes | yes | none |
| Ships A/B evaluation harness | yes | vendor benchmarks | vendor benchmarks | no | no |

This is a narrower tool than a memory platform, and deliberately so. If you need multi-tenant semantic recall over millions of documents, use Mem0 or Zep. If what keeps costing you is re-deciding settled questions, this is the layer those tools do not cover.

## Reproducible comparison

![intent-memory compared on reproducible dimensions](assets/comparison.svg)

Every number on the left of that figure is measured on this repository and regenerated by one command. The columns on the right are marked from each project's public documentation, not from a benchmark we ran against them.

**We compare coverage, not ranking.** Mem0, Zep, Letta and agent-decision-memory are more mature projects that solve adjacent problems better than this one does; the table exists to show where this tool does not belong, not to claim it wins. If anything there is wrong, open an issue and it gets fixed the same day.

We would rather learn from these projects than compete on a scoreboard — several of their design decisions are the reason this one is so narrow.

## Evidence, not claims

The repository ships the harness, not a leaderboard number:

- `evals/paired_lab.py` — two fresh executors, one on an empty store and one on a synthetic learned store, same task inventory. Differences in task matching are recorded; they are **not** claimed as business value.
- `evals/independent_lab.py` — tasks revealed round by round, answers sealed, a separate executor handles the held-out work.
- `evals/simulation_lab.py` — 20 contract checks per seed: multi-round learning, correction, project isolation, budget, crash recovery, concurrent writers, negative controls for the judge, and an equal-length distractor control so a "0 → 5" recall delta cannot be a prompt-length effect.

The lab's own report carries a `claims` block listing what it can and cannot support (`improvement_over_cold: existence_only`, `agent_behavior: false`). Read that before reading the numbers: it is the boundary of the result, not a disclaimer.

Run them yourself:

```bash
python -X utf8 -m unittest discover -s evals -p "test_*.py" -v
```

75 tests, no network, no model calls.

## Add six tasks from your job

Most of the eight presets come from one person, which covers very few trades. Adding one for your job is a single file and two commands — format and the one sharp edge are in [CONTRIBUTING.md](CONTRIBUTING.md). [#2](https://github.com/leongaooo/intent-memory/issues/2) has a skeleton you can copy; two of them came in from outside: legal as PR #5, QA as PR #8, both now cards on the picker, so #4 is where that thread was tracked.

Arguments about the shape belong in [Discussions](https://github.com/leongaooo/intent-memory/discussions) — the first thread is [the third state](https://github.com/leongaooo/intent-memory/discussions/6): a rule stored correctly, looked up correctly, and still wrong.

## Design commitments

- **Writes require explicit authorization.** Silence is not consent; a public clone starts read-only.
- **Append-only inbox.** Raw events are never overwritten; state is derived and revisioned.
- **Single writer.** Lock + revision check on every commit; a crashed lock must be cleared by a human who has verified no writer is alive.
- **No silent self-modification.** The tool never rewrites its own rules, the host's rules, or platform memory.
- **Portable by construction.** One directory, `data/` holds everything; delete `data/` and nothing is left behind.

## Limits

- Retrieval is keyword matching, not embeddings. Deterministic and free, but literal — synonyms in a different language will miss.
- Single user, file-based. Not multi-tenant, not a service, not eventually consistent across machines.
- Nothing is captured automatically. The agent has to call `learn`; forgetting to call it means the judgment is lost.
- Documentation is Chinese-first; the English docs are a translation in progress.

## License

MIT. See [LICENSE](LICENSE).

Internal design notes and the full operating handbook: [docs/handbook.md](docs/handbook.md).



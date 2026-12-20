# intent-memory

[![ci](https://github.com/leongaooo/intent-memory/actions/workflows/ci.yml/badge.svg)](https://github.com/leongaooo/intent-memory/actions/workflows/ci.yml) [![PyPI](https://img.shields.io/pypi/v/intent-memory.svg)](https://pypi.org/project/intent-memory/) [![intent-memory MCP server](https://glama.ai/mcp/servers/leongaooo/intent-memory/badges/score.svg)](https://glama.ai/mcp/servers/leongaooo/intent-memory) [![Python](https://img.shields.io/pypi/pyversions/intent-memory.svg)](https://pypi.org/project/intent-memory/)


[![同一句话，装与不装的区别：动手前先查一句](./docs/demo.png)](https://leongaooo.github.io/intent-memory/playground.html)

**[60 秒看明白，什么都不用装 →](https://leongaooo.github.io/intent-memory/en.html)** · **[15 秒录屏，三种结局 →](https://leongaooo.github.io/intent-memory/watch.html)** · **[中文体验页：选你的岗位 →](https://leongaooo.github.io/intent-memory/playground.html)** · **[英文体验页：六件事点着走 →](https://leongaooo.github.io/intent-memory/en/playground.html)**

**智能体记忆要保住的是判断，不只是结论。**

开工前先问你的智能体这四句，看它怎么答：

- 上个月为什么砍掉 Vercel？
- 这个页面当时约定“做完”的标准是什么？
- 迁到 monorepo 之后，那条判断还成立吗？
- 这个 bug 之前踩过——当时修完又崩了什么？

存事实和偏好的记忆层，一句都答不上。它记住了“我们用 Postgres”，却丢了为什么；三周后新开一个会话，它会一本正经地提议换 MySQL。同一个决定你付两次钱，而且没人说得清它是什么时候定的。

intent-memory 把决定连同理由、范围、例外和原话一起存下来，再记一条 `supersedes` 替代链——一年后还读得懂“我们改主意了，换成了什么”。智能体开工前问一句 `brief`，拿回来的只有当前适用的那几条。

无服务、无数据库、无向量、无 API 调用、不调模型。纯 Python 标准库，无依赖。

**只存规则不存例外，会比不存更危险。** 页面首页有一段的例子：夜间对账任务要 120 秒，库里的规则写的是「超时不能超过 8 秒」，而当初那半句「离线批处理不受此限」没进库——它守规矩地卡在 8 秒，每晚跑死，月结拖三天。英文演示页把这件事做成了第三个开关（`Rule only`），拨过去前五件照样改对，第六件变红。

```bash
pipx install intent-memory
intent demo   # 自带三条判断，跑一次命中，连例外一起给
intent init   # 自己的库，空着是有意的
```

数据默认落在 `~/.intent-memory`，换地方就设 `INTENT_HOME`。不想装也行，clone 下来跑同样两句：`git clone … && python -X utf8 scripts/intent.py init`。

想让智能体自己来问？一个配置文件就能挂上 MCP 服务：三个读取工具，外加两个写入工具，写入在授权文件打开之前一律拒绝。接入步骤：[`examples/claude-code/`](examples/claude-code/)。写入必须先有授权文件——这是设计，不是不便。

收录在 [Glama](https://glama.ai/mcp/servers/leongaooo/intent-memory)：三个工具、声明式 schema、质量评分，装之前就能看。

**这里的每个数字都能自己跑出来。** [项目页](https://leongaooo.github.io/intent-memory/)先把一条判断长什么样、在哪一秒生效讲清楚；[证据页](https://leongaooo.github.io/intent-memory/evidence.html)放 20 项契约检查 × 5 个种子、75 个单测，以及报告里那段明说本项目**不**支持什么的 `claims`。

**想知道为什么，读长文。** [它不缺聪明，缺的是记性](https://leongaooo.github.io/intent-memory/note-memory-of-judgement.html)：分页被改回 20 的那次，和我自己写错的三条后果句。

**不想装，两条命令先看一次真命中。** 不用自己建库：

```bash
git clone --depth 1 https://github.com/leongaooo/intent-memory && cd intent-memory
python3 -X utf8 scripts/intent.py --root examples/demo-store assess --input examples/demo-store/proposal.json
```

返回里会给出「接口超时不能超过 8 秒」这一条，`similarity` 是 0.267，例外也一起带出来：离线批处理不受这条限制。体验页上那个命中就是这条命令跑出来的。`examples/demo-store/` 里是三条合成判断，导出时是只读的。

**不想读，就想玩一下。** [体验页](https://leongaooo.github.io/intent-memory/playground.html)：先选岗位——程序员、测试、设计师、产品经理、运营、销售、财务、法务——再看同一批 6 个任务。每件事左右并排，左边它自己拍板，右边装上后动手前先查一句；拨开关，差别当场翻出来，不用跑两遍。

任务都是这些岗位平常真会遇到的：调超时、降日志、改分页、升依赖、删分支；把跳过的用例算通过、用模拟机顶真机；换主色、砍字号；赔偿上限、用印前先走法务终审。找不到自己的岗位就输入职业名，命中预设进那一套，命中不了用通用六件事，标题写你输的职业，结算处说明这套是通用的。

最后告诉你装上了省多少分钟、哪几次判断真拦住了返工。第六件是留给第三种结局的：规则进了 rules file、例外没进库，`assess` 返回 `candidates: []`；第二个开关拨到「只写规则」，前五件照样查对，第六件照规则执行、赔一周，拨回来就按例外放行。命中与否来自真实 `assess`，省下的时间按任务规模估算，页面上写明了。

**给你的职业加一套，一个文件。** 现在八套里有两套是别人提的（测试、法务），提交里带着名字。起骨架、填、跑自检——自检会一件一件跑真实 `assess`，把没命中的点出来：

```bash
python -X utf8 evals/new_preset.py --key nurse --role 护士 --sub 排班
python -X utf8 evals/new_preset.py --check nurse
```

![同一件合同审查，没装 / 装上 / 只写规则三种结局](./docs/three-states-zh.gif)

**它不该用在哪儿：** 大语料语义召回（用 [Mem0](https://github.com/mem0ai/mem0) 或 [Zep](https://github.com/getzep/zep)）、从聊天里自动抽取记忆（本工具拒绝把猜测当权威存下）、任何多租户场景。如果你的问题是“找到那份对的文档”，这就是错的工具——对比图自己的图注里也这么写。

---


## 一条记录长什么样

```json
{
  "kind": "preference",
  "scope": "project",
  "project_id": "demo-product",
  "statement": "审批进度在列表中直接可见，不进入详情页才显示",
  "reason": "用户说明日常处理量大，需要一眼识别待处理项；更深的业务原因未表达，记为 unknown",
  "conditions": ["日常审批列表的批量处理场景"],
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

`reason` 和 `source.quote` 是必填。只有结论没有理由的不是判断，是猜测——这个工具不允许猜测以权威身份入库；理由缺失就写 `unknown`，不编。

## 60 秒跑通

```bash
git clone https://github.com/<you>/intent-memory.git
cd intent-memory
python -X utf8 scripts/intent.py init
```

写入默认关闭。用自己的授权记录打开：

```bash
cp templates/authorization.json data/authorization.json
# 把 enabled 改成 true，填 source（会话/任务标识）和 quote（用户真实原话）
```

然后：

```bash
# 1. 登记项目范围
python -X utf8 scripts/intent.py project \
  --id demo-product --name "示例产品" \
  --intent "审批流程后台" --expected-revision 0

# 2. 先查重，再落盘
python -X utf8 scripts/intent.py assess --input examples/feedback-demo.json
python -X utf8 scripts/intent.py learn  --input examples/feedback-demo.json --expected-revision 1

# 3. 下次开工前问一遍
python -X utf8 scripts/intent.py brief --project demo-product --query "审批 列表 状态"
```

`brief` 在字符预算内返回结论、条件和例外；理由和原始原话用 `show --id` 展开——放在一步之外，而不是每次塞进 prompt。

少给了东西必须说明原因，不许静默变短：`truncated_by` 取 `"budget"`（预算不够）、`"limit"`（`--limit` 上限）或 `null`（没有省略）；`deferred_count` 是被推迟的条数；`budget_exceeded` 只表示更窄的一种情况——连 global 判断自身都装不下。这两个字段要一起读，单独读任何一个都会把「被截断」误判成「没有」。

## 装成 Claude Code 的 skill

```bash
git clone --depth 1 https://github.com/leongaooo/intent-memory.git ~/.claude/skills/intent-memory
```

重启编辑器，在真实任务上纠一次，往后它动手前会先问。skill 跑的是 `~/.claude/skills/intent-memory/scripts/intent.py`，不往全局装东西，数据不出本机。如果网络把 https 掐了，同一条命令换 SSH 也能装：`git clone --depth 1 git@github.com:leongaooo/intent-memory.git ~/.claude/skills/intent-memory`。

## 接到智能体里（MCP）

库已按 MCP 暴露，任何客户端都能在做之前先问一句，纠正完当场把这条记进去：

装好的包，不用 clone：

```bash
claude mcp add intent-memory -- uvx intent-memory
```

想直接跑磁盘上的文件也行：

```bash
claude mcp add intent-memory -- python -X utf8 /绝对路径/intent-memory/scripts/mcp_server.py
```

官方注册表里叫 `io.github.leongaooo/intent-memory`，读 `registry.modelcontextprotocol.io` 的客户端不用再贴路径。

三个读取工具：`memory_brief`、`memory_show`、`memory_check`；两个写入工具：`memory_learn` 记的是用户原话、原因，以及让它不外溢的例外，`memory_withdraw` 把用户已经放弃的那条停掉，同样要原话。

`memory_learn` 走的是和 CLI 同一条受控写入路径：没有 `intent authorize --source ... --quote ...`（或 data/authorization.json 里那三个字段）之前，一律拒绝。挂到没授权过的库上，改不动任何东西。

Claude Code 的完整走法（含一条真实判断的种子和会话里会发生什么）在 [`examples/claude-code/`](examples/claude-code/)。Cursor 没有 skills 目录，要两件东西：同一个服务，加一条项目规则告诉模型什么时候该调它——[`examples/cursor/`](examples/cursor/)。工具挂在那儿没人调，正是这个项目要说的那种失败。

## 命令

| 命令 | 回答什么 |
|---|---|
| `brief` | 这次任务已经有哪些适用判断，预算内？ |
| `show` | 当时为什么这么定，谁定的，依据是什么？ |
| `assess` | 这条新输入是重复、变体，还是冲突？ |
| `learn` | 原子提交一条新判断，带 revision 校验 |
| `review` | 这个事件到底应用了没有？ |
| `outcome` | 复用的判断在实践里站住了没有？ |
| `assets` | 哪些验证过的模块 / 踩坑 / 流程可以复用？ |

## 和现成记忆层比

| | intent-memory | Mem0 | Zep | Letta | agent-decision-memory |
|---|---|---|---|---|---|
| 存储单元 | 判断 + 理由 + 范围 + 例外 | 事实、偏好 | 时序事实 | 智能体自己编辑的记忆文件 | ADR 记录 |
| 能回答“为什么不选 X” | 能 | 不能 | 部分 | 取决于智能体写了什么 | 能 |
| 显式替代链 | 有 | 部分（Dream，后台） | 有（双时态） | 有（git 历史） | 有 |
| 绑定验收证据 | 有 | 无 | 无 | 无 | 关联测试 |
| 运行时 | 本地文件，标准库 | 服务 / 向量库 | 图数据库 | 自有 runtime | 仓库内 markdown |
| 联网调用 | 无 | 有 | 有 | 有 | 无 |
| 自带 A/B 评测 | 有 | 厂商自测 | 厂商自测 | 无 | 无 |

这是一个比记忆平台窄得多的工具，而且是刻意的。要做百万文档的多租户语义召回，去用 Mem0 或 Zep；如果你反复付的代价是“同一个决定被重新讨论一遍”，那是它们没覆盖的那一层。

## 可复现的对比

![intent-memory 可复现维度的对比](assets/comparison.svg)

图左侧每个数字都在本仓库上实测，一条命令即可复现；右侧四列依据各项目公开文档标注，**不是我们对其做的实测**。

**我们比的是覆盖范围，不是排名。** Mem0、Zep、Letta、agent-decision-memory 都是比这个项目更成熟、在相邻问题上做得更好的工程；这张表的作用是划清它不该被用在哪，而不是宣称它赢了。有任何一处写错，开 issue，当天改。

比起在榜单上竞争，我们更想向这些项目学习——它们的一些设计取舍，正是这个工具做得这么窄的原因。

## 给证据，不给口号

仓库里给的是评测装置，不是一个跑分数字：

- `evals/paired_lab.py`：两个全新执行者，一个空库、一个合成学习库，跑同一批任务；只记录任务匹配差异，**不**声称为业务收益。
- `evals/independent_lab.py`：任务逐轮揭示、答案封存，预留任务由另一个执行者处理。
- `evals/simulation_lab.py`：每个种子 20 项契约检查——多轮学习、纠偏、项目隔离、预算、崩溃恢复、并发写者、判定器错误负对照，外加一个「等长干扰」对照，让「0 → 5」的召回差不可能是提示长度造成的。

报告自带 `claims` 区块，写清它能支撑什么、不能支撑什么（`improvement_over_cold: existence_only`、`agent_behavior: false`）。先读它再读数字：那是结论的边界，不是免责声明。

自己跑：

```bash
python -X utf8 -m unittest discover -s evals -p "test_*.py" -v
```

75 个测试，不联网，不调模型。

## 想加一套你职业的六件事

体验页八套预设大部分是我一个人写的，覆盖不了多少行业。给你的职业加一套，改一个文件、跑两条命令，不用碰前端——格式和踩坑说明在 [CONTRIBUTING.md](CONTRIBUTING.md)。不想从零想：[#2](https://github.com/leongaooo/intent-memory/issues/2) 里有一个能直接抄的骨架；目前有两套是外面的人提的：法务套（PR #5）和测试套（PR #8），都成了岗位卡。

## 设计约束

- **写入必须显式授权。** 沉默不算同意；公开克隆默认只读。
- **inbox 只追加。** 原始事件不覆盖，状态由事件派生并带 revision。
- **单写者。** 每次提交都过锁和 revision；崩溃遗留的锁必须由确认无写进程的人手工清理。
- **不静默自我修改。** 不重写自己的规则、宿主的规则或平台记忆。
- **天然可迁移。** 一个目录，`data/` 装下全部；删掉 `data/` 不留痕迹。

## 限制

- 检索是词匹配，不是向量。确定、免费，但字面——换个说法的同义表达会漏。
- 单用户、文件式。不是多租户，不是服务，不做跨机最终一致。
- 不会自动捕获。智能体必须主动调 `learn`；忘了调，判断就丢了。
- 文档以中文为主，英文文档是翻译中的版本。

## 许可

MIT，见 [LICENSE](LICENSE)。

内部设计与完整操作手册：[docs/handbook.md](docs/handbook.md)。



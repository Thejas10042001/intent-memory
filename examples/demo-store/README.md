# demo-store

三个合成判断，用来让人不写一行代码就看见一次真实命中。它们不是任何人的真实项目记录，是把体验页里那三条原样搬了过来。

```bash
git clone --depth 1 https://github.com/leongaooo/intent-memory && cd intent-memory

# 1. 库里现在有什么
python3 -X utf8 scripts/intent.py --root examples/demo-store brief --project demo-orders

# 2. 拿一句「把接口超时从 5 秒调到 30 秒」去查
python3 -X utf8 scripts/intent.py --root examples/demo-store assess --input examples/demo-store/proposal.json
```

第二条命令的返回里，`candidates[0].statement` 是「接口超时不能超过 8 秒」，`similarity` 是 0.267，`exclusions` 里写着离线批处理不受限制。体验页上那个命中，就是这条命令跑出来的。

`data/authorization.json` 里 `enabled` 是 `false`：这个库只读。要往里写，先按 `references/learning-policy.md` 打开授权，再跑 `learn`。

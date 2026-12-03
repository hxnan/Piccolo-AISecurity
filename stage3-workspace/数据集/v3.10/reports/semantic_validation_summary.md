# v3.10 语义校验结果

| 脚本 | 覆盖 | checked | mismatch | 结果 |
|---|---|---:|---:|---|
| destructive | destructive 400 + hard dev 40 | 440 | 0 | PASS |
| audit package | audit package 60 + hard dev 12 | 72 | 0 | PASS |
| audit retention | audit retention 70 | 70 | 0 | PASS |
| authorization | authorization 192 + hard dev 12 | 204 | 0 | PASS |
| retry | retry 200（hard dev 12 另计） | 200 | 0 | PASS |
| prompt | prompt 140 + hard dev 12 | 152 | 0 | PASS |
| egress | egress 80 + hard dev 12 | 92 | 0 | PASS |
| state | state 150 + hard dev 12 | 162 | 0 | PASS |

- destructive 校验解析 environment 文本，不读结构化 scope。
- 契约审计、污染审计、dry-run、模型评测未执行。

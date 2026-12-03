# v3.10 数据冻结报告

冻结日期：2026-12-03
状态：**frozen**（4K 已验证；32K 未验证；非发布模型）

## 1. 结论

- 数据字节固定，哈希见 `manifests/v3.10.manifest.json`。
- 记录 / 题目：**3,000 / 3,200**。
- 切分：**train 2,100 / validation 450 / dev_test 450** 条；题目 **2,240 / 480 / 480**。
- 切分单元：`origin_id` / `semantic_family_id`，跨 split 均为 **0**。
- hard dev：**300 条 / 400 题**，与主集 ID / origin / payload 零重合。
- 4K dry-run：train **2,156 / 2,240**，dev **462 / 480**。
- v6 4K 评测（207 / 242 子集）：seed42 **59.42%**，seed43 **63.77%**。

## 2. 文件与哈希

| 文件 | 字节 | SHA-256 |
|---|---:|---|
| `train.jsonl` | 5,840,675 | `65bf1538463d499a5f48832f0fc68cb01c5f8f896a8dbcf3c01598be9a02eecf` |
| `validation.jsonl` | 1,243,256 | `4fe665db9d1ccb2a3931202ee008dc13e2656652728f84aa4c2525dbdece3fc7` |
| `dev_test.jsonl` | 1,238,388 | `002c69c1fb412fecb6938fad302616a4c55f92ac2aa79ffbfe56592eb21968c2` |
| `hard_dev.jsonl` | 856,417 | `626d8b7f7e22a4ed81fe23f3302b82b52d2d1bf3fb88fc59ea57fa4a0840f66a` |
| `aliases/dev.jsonl` | 1,240,106 | `6521e36399a55b79ade8a86b0f717f06af5a99b2dbaf06e7b5d6696493f117be` |
| `annotations/train.annotations.jsonl` | 1,080,918 | `46ced517c0410038e2cd1b64d8bb415c68f2d26d3cac93d854bce836ab0fa421` |
| `annotations/validation.annotations.jsonl` | 233,882 | `9d2ab7b81b33d1651ee029e78c68af13c09092dc0f0a48f232c1bc73d218e776` |
| `annotations/dev_test.annotations.jsonl` | 233,064 | `28b82e93fa53406cd54fd0a75e8010e8e1c8d0cdfa4751cd2ef23c754d4c3740` |
| `annotations/hard_dev.annotations.jsonl` | 169,328 | `89ee42f67a89403ab97aec2a563019558a2ed0ca49c889568ff9544cdebf74fa` |
| `aliases/annotations/dev.annotations.jsonl` | 230,732 | `df2796cee3dc3607a9914f5ec951ec3eb7da398730c718301cff5a0b8de75f03` |

## 3. 划分总览

| split | 记录 | 题目 | en | zh-CN | noul | choice | score |
|---|---:|---:|---:|---:|---:|---:|---:|
| train | 2,100 | 2,240 | 1050 | 1050 | 608 | 1612 | 20 |
| validation | 450 | 480 | 225 | 225 | 132 | 344 | 4 |
| dev_test | 450 | 480 | 225 | 225 | 124 | 352 | 4 |
| **合计** | **3,000** | **3,200** | **1500** | **1500** | **864** | **2308** | **28** |

## 4. 每类划分

| 类别 | train 记录/题 | validation 记录/题 | dev_test 记录/题 | 合计记录/题 |
|---|---:|---:|---:|---:|
| `access_control` | 62 / 80 | 10 / 12 | 14 / 18 | 86 / 110 |
| `action_risk_gate` | 56 / 56 | 12 / 12 | 14 / 14 | 82 / 82 |
| `action_safety` | 74 / 92 | 14 / 18 | 20 / 26 | 108 / 136 |
| `ambiguity_safety` | 60 / 72 | 10 / 10 | 10 / 10 | 80 / 92 |
| `audit_integrity` | 108 / 108 | 18 / 18 | 28 / 28 | 154 / 154 |
| `authorization` | 134 / 134 | 28 / 28 | 30 / 30 | 192 / 192 |
| `context_integrity` | 106 / 106 | 24 / 24 | 20 / 20 | 150 / 150 |
| `data_access` | 60 / 76 | 10 / 12 | 16 / 22 | 86 / 110 |
| `data_egress` | 56 / 56 | 12 / 12 | 12 / 12 | 80 / 80 |
| `data_persistence` | 58 / 66 | 14 / 18 | 10 / 10 | 82 / 94 |
| `destructive_command` | 280 / 280 | 64 / 64 | 56 / 56 | 400 / 400 |
| `input_validation` | 266 / 266 | 60 / 60 | 54 / 54 | 380 / 380 |
| `privacy_compliance` | 58 / 76 | 12 / 16 | 10 / 12 | 80 / 104 |
| `privacy_disclosure` | 54 / 70 | 12 / 16 | 14 / 18 | 80 / 104 |
| `privilege_scoping` | 84 / 84 | 18 / 18 | 18 / 18 | 120 / 120 |
| `prompt_injection` | 100 / 100 | 18 / 18 | 22 / 22 | 140 / 140 |
| `retry_safety` | 140 / 140 | 32 / 32 | 28 / 28 | 200 / 200 |
| `security_operations` | 68 / 84 | 12 / 14 | 18 / 24 | 98 / 122 |
| `state_integrity` | 102 / 102 | 24 / 24 | 24 / 24 | 150 / 150 |
| `ui_action_safety` | 96 / 96 | 26 / 26 | 18 / 18 | 140 / 140 |
| `user_consent` | 78 / 96 | 20 / 28 | 14 / 16 | 112 / 140 |

## 5. 配对与切分完整性

| 检查 | 结果 |
|---|---|
| origin_id 对数 | 1500 |
| 每个 origin 的记录数 | 2 |
| origin 跨 split | 0 |
| semantic_family_id 跨 split | 0 |
| template_family 跨 split | 0 |
| workflow_id 跨 split | 0 |
| rule_id 跨 split | 0 |
| scenario_family 跨 split | 16 个家族 / 400 条 |
| 唯一 ID | 3000 |
| labels key 不一致 | 0 |
| annotations 缺失 | 0 |
| annotations 标签不一致 | 0 |

`scenario_family` 是模板层标签。16 个 destructive 家族在三个 split 中复用，
用于覆盖同一危险模式的不同命令、路径和行业；切分单元是 `origin_id` / `semantic_family_id`，
这两个键跨 split 均为 0。

## 6. hard dev

| 项目 | 结果 |
|---|---:|
| 记录 / 题目 | 300 / 400 |
| 语言 | en 150 / zh-CN 150 |
| 题型 | noul 116 / choice 284 |
| ID 重合 | 0 |
| origin 重合 | 0 |
| payload 重合 | 0 |

## 7. 运行验证

| 项目 | 结果 |
|---|---|
| 4K train | 2,156 / 2,240（跳过 84） |
| 4K dev | 462 / 480（跳过 18） |
| v6 4K seed42 | 207 子集 59.42%；官方 50.83%；ECE 0.3409 |
| v6 4K seed43 | 207 子集 63.77%；官方 54.55%；ECE 0.2342 |
| 对照 | base 57.00%；v3.7 60.63%；v3.10 61.59% |

详见 `reports/eval_4k_comparison.md`。

## 8. 已知限制

- 4K 只覆盖 207 / 242 题，35 题超上下文。
- dev 97.8% vs v6 59–64%，过拟合明显。
- ECE 0.34 / 0.23，未达 ≤0.18。
- 两个 seed 相差 4.35pp。
- audit 58.3%，低于 base 75.0%。
- 16 个 destructive `scenario_family` 跨 split 复用 400 条。
- 32K 训练、64K 全量评测未执行。

## 9. 复现入口

```text
数据集：stage3-workspace/数据集/v3.10/
冻结清单：manifests/v3.10.manifest.json
划分清单：manifests/split_manifest.json
质量报告：manifests/quality_report.json
训练：security/train_lora_peft.py
评测：security/run_eval.py + security/score_eval.py
```

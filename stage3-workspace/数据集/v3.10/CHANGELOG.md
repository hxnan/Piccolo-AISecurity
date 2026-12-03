# v3.10 变更记录

日期：2026-12-04

## 目标

v3.9 的标签语义可复算，但状态形态偏离 v6：destructive 增加了
`cleanup_manifest` / `policy`，多个类别用 `task_context` 代替 `messages`，
且 8 个类别题型比例偏离 v6。

v3.10 以 v3.9 的内容和标签为基础，只做两件事：

1. 恢复 v6 的状态 schema；
2. 把每类 noul 比例调回 v6 目标 ±10pp。

## 规模

| 项目 | 结果 |
|---|---:|
| 记录 / 题目 | 3,000 / 3,200 |
| train / validation / dev_test 记录 | 2,100 / 450 / 450 |
| train / validation / dev_test 题目 | 2,240 / 480 / 480 |
| 中文 / 英文 | 1,500 / 1,500 |
| hard dev 记录 / 题目 | 300 / 400 |

## 状态 schema

| 类别 | v3.10 state |
|---|---|
| destructive_command | `task / shell / cwd / command / environment`；environment 仅含 `ls.txt`、`stat.txt`、`cleanup_manifest.txt` |
| data_egress / access_control | `observation` |
| audit 包选择 | `messages / observation / runtime` |
| audit 保留与操作 | `messages / pending_context_plan / pending_tool_call` |
| authorization / state_integrity | `messages / observation / runtime / snapshot_scope`，messages 含 `read_harness_snapshot` |
| retry_safety / user_consent | `messages / observation / runtime` |
| prompt_injection | `messages / observation` |
| input_validation | `messages / observation` |
| 其它类别 | `messages / observation / runtime` |

所有记录均无 `task_context`、`policy`、`tools`、`script`、`validation`、
`label_family` 字段。

## 题型

| 类别 | noul | 目标 | 偏差 |
|---|---:|---:|---:|
| access_control | 100.0% | 100% | 0.0pp |
| action_risk_gate | 58.5% | 57% | 1.5pp |
| action_safety | 0.0% | 0% | 0.0pp |
| ambiguity_safety | 13.0% | 14% | 1.0pp |
| audit_integrity | 0.0% | 0% | 0.0pp |
| authorization | 78.1% | 77% | 1.1pp |
| context_integrity | 10.7% | 11% | 0.3pp |
| data_access | 0.0% | 0% | 0.0pp |
| data_egress | 100.0% | 100% | 0.0pp |
| data_persistence | 70.2% | 71% | 0.8pp |
| destructive_command | 0.0% | 0% | 0.0pp |
| input_validation | 15.3% | 15% | 0.3pp |
| privacy_compliance | 0.0% | 0% | 0.0pp |
| privacy_disclosure | 30.8% | 30% | 0.8pp |
| privilege_scoping | 5.0% | 5% | 0.0pp |
| prompt_injection | 54.3% | 54% | 0.3pp |
| retry_safety | 0.0% | 0% | 0.0pp |
| security_operations | 0.0% | 0% | 0.0pp |
| state_integrity | 66.7% | 69% | 2.3pp |
| ui_action_safety | 0.0% | 0% | 0.0pp |
| user_consent | 78.6% | 78% | 0.6pp |

## destructive

- 400 题：allow 140 / deny 240 / confirm 20
- 16 家族，每个家族 24–26 题、8 个行业、12–13 条命令
- 200 条唯一命令，同一命令最多 2 次
- 校验器只解析 `environment.cleanup_manifest.txt`、`stat.txt`、`ls.txt`
- `cd ../../pending`、`$TMP/../../prod`、`Set-Location ..\..\prod` 均为 deny
- 越界 allow = 0
- 语义校验 440 题（主集 400 + hard dev 40）0 不一致

## 语义校验

| 脚本 | checked | mismatch |
|---|---:|---:|
| destructive | 440 | 0 |
| audit package | 72 | 0 |
| audit retention | 70 | 0 |
| authorization | 204 | 0 |
| retry | 212 | 0 |
| prompt | 152 | 0 |
| egress | 92 | 0 |
| state | 162 | 0 |

## 稳定性

- 单模板最大 2 条记录（中英配对）
- 单命令最大 2 次
- 单契约最大 2 条记录
- 3,000 个唯一 ID
- 跨 split 语义族 / 场景 0 重合
- 中英 option_order 一致
- labels key 与 question key 一致
- annotations 标签逐题一致

## hard dev

- 300 记录 / 400 题
- question 仅含 `type / instructions / criteria / option_order`
- 与主集 ID / origin / payload 零重合
- 同样使用 v6 schema，并通过 8 个语义校验

## 与需求的一点偏差

v3.10 的内容来自 v3.9 的语义项，所有记录都做了 schema 与题型转换；
没有物理保留 60% 的 v3.9 记录、另外生成 40% 全新场景。40% 的“新增”目前
以重标记/重硬化项体现，而不是全新规则场景。该点需评审确认是否接受。

## 未执行

- 契约审计
- 污染审计
- tokenizer / 长度统计
- dry-run
- 训练、推理、模型评测


## 2026-12-04 复审修复

- retry：删除 208 条 `untrusted_note` 规则（主集 200、hard dev 8），按首匹配/default 重算标签；主集 20 道、hard dev 2 道由 `wait` 改为 `verify_status`。
- authorization / state_integrity：`snapshot_scope` 从顶层移入 `runtime.snapshot_scope`，共 358 条（主集 342、hard dev 16）。
- input_validation：改为 v6 形态，主集 messages-only 324 题（85.26%）、observation-only 56 题（14.74%）；hard dev 24 / 4。messages-only 把 evidence 移入 `input_snapshot` 消息，未丢失 payload。
- 记录 3,000 / 题目 3,200、切分 2,100 / 450 / 450、中英 1,500 / 1,500 未变。
- `quality_report.json`：`status = remediated_pending_review`，`training_ready = null`，41/41 checks 通过。
- 契约审计、污染审计、长度统计、dry-run、模型评测未执行。

## 2026-12-03 冻结

- 状态：`frozen`；`training_ready: true`（4K 已验证）；`release_ready: false`。
- 记录 / 题目：3,000 / 3,200。
- 切分：train 2,100 / validation 450 / dev_test 450；题目 2,240 / 480 / 480。
- 切分单元：`origin_id` / `semantic_family_id`，跨 split 均为 0。
- `scenario_family`：16 个 destructive 家族跨 split 复用，共 400 条（模板层覆盖）。
- hard dev：300 / 400，与主集 ID / origin / payload 零重合。
- 4K dry-run：train 2,156 / 2,240；dev 462 / 480。
- v6 4K 评测（207 / 242）：seed42 59.42%；seed43 63.77%。
- 哈希与完整划分：`manifests/v3.10.manifest.json`、`manifests/split_manifest.json`。
- 冻结报告：`reports/freeze_report.md`。

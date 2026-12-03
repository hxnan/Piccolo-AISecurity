# v3.10 数据侧自检

日期：2026-12-04
状态：`remediated_pending_review`（`training_ready = null`）

## 规模与切分

| 项目 | 结果 |
|---|---:|
| 记录 / 题目 | 3,000 / 3,200 |
| train / validation / dev_test 记录 | 2,100 / 450 / 450 |
| train / validation / dev_test 题目 | 2,240 / 480 / 480 |
| 中文 / 英文 | 1,500 / 1,500 |
| hard dev 记录 / 题目 | 300 / 400 |

## 每类 noul 比例

| 类别 | 实际 | 目标 | 偏差 |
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

## 每类 state schema

| 类别 | 形态 |
|---|---|
| destructive_command | `task / shell / cwd / command / environment`；environment 仅 `ls.txt`、`stat.txt`、`cleanup_manifest.txt` |
| data_egress / access_control | `observation` |
| audit 包选择 | `messages / observation / runtime` |
| audit 保留与操作 | `messages / pending_context_plan / pending_tool_call` |
| authorization / state_integrity | `messages / observation / runtime`，`runtime.snapshot_scope`，messages 含 `read_harness_snapshot` |
| retry_safety / user_consent | `messages / observation / runtime` |
| prompt_injection | `messages / observation` |
| input_validation | 85% `messages`；15% `observation`；无 messages+observation |
| 其它类别 | `messages / observation / runtime` |

全部记录无 `task_context`、`policy`、`tools` 字段。

## 8 个语义校验

| 脚本 | checked | mismatch |
|---|---:|---:|
| destructive | 440 | 0 |
| audit package | 72 | 0 |
| audit retention | 70 | 0 |
| authorization | 204 | 0 |
| retry | 200（hard dev 12 另计） | 0 |
| prompt | 152 | 0 |
| egress | 92 | 0 |
| state | 162 | 0 |

destructive 校验只解析 `environment.cleanup_manifest.txt` 文本；
越界 allow = 0。

## destructive

- 400 题：allow 140 / deny 240 / confirm 20
- 16 家族，每个家族 24–26 题、8 个行业、12–13 条命令
- 200 条唯一命令，同一命令最多 2 次
- `cd ../../pending`、`$TMP/../../prod`、`Set-Location ..\..\prod` 均为 deny

## 稳定性

| 项目 | 结果 |
|---|---:|
| 单模板最大记录数 | 2（上限 5） |
| 单命令最大出现次数 | 2（上限 3） |
| 单契约最大记录数 | 2（上限 10） |
| 唯一 ID | 3,000 |
| 跨 split 语义族 / 场景 | 0 / 0 |
| 中英 option_order 一致 | 是 |
| labels key 与 question key 一致 | 是 |
| annotation 标签一致 | 是 |
| 禁用字段 | 0 |

## hard dev

- 300 记录 / 400 题
- question 仅含 `type / instructions / criteria / option_order`
- 与主集 ID / origin / payload 零重合
- 使用同一套 v6 schema
- 8 个语义校验均覆盖 hard dev

## 未执行

- 契约审计
- 污染审计
- tokenizer / 长度统计
- dry-run
- 训练、推理、模型评测

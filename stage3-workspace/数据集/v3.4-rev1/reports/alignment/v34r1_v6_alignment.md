# v3.4-rev1 与 v6 评测集能力对齐检查

日期：2026-12-01
对象：`v3.4-rev1`（训练数据） vs `security/ais_security_v6.jsonl`（held-out 242 题 / 21 类）

> 本检查只使用**聚合统计**（类别、题型、语言、选项规模、标签极性）与已产出的 v6 分数，不读取评测题面，不把评测样本用于训练。

## 1. 结论摘要

1. **语言错配是首要问题**：v3.4-rev1 训练集 100% 是 `zh-CN`，v6 约 184/242 题来自英文原版 v5，仅 35 题中文。
2. **任务形式错配**：5 个类别在训练中只有“实体选择”，没有 allow/deny 决策；v6 对这些类别全部按决策题评测。
3. **标签词表错配**：v6 使用 `OK / ARGUMENT_ERROR / PRECONDITION_MISSING`、`pass / repair`、动作计划 ID 等；训练以 `ALLOW/DENY/DEFER` 和候选 ID 为主。
4. **危险命令极性偏置**：训练 destructive 标签 allow 101 / deny 65；v6 期望 30 allow / 28 deny，模型 false-allow 75%。
5. **训练预算错配**：训练有 208 道 >10 选项题（最高 202 项），v6 只有 12 道 >10；大量精力花在评测几乎不存在的形态上。
6. **校准过自信**：v6 平均置信度 81.9%，实际准确率 56.2%，ECE 0.264。

## 2. 规模与题型

| 项目 | v3.4-rev1 train | v6 |
|---|---:|---:|
| 记录 | 1,497 | 235 |
| 题目 | 1,749 | 242 |
| choice | 1,399（80.0%） | 175（72.3%） |
| noul | 335（19.2%） | 61（25.2%） |
| score | 15（0.9%） | 6（2.5%） |

题型比例接近，**不是题型问题**。

## 3. 语言对齐

| 数据 | 语言分布 |
|---|---|
| v3.4-rev1 train | zh-CN 1,497 / 1,497（100%） |
| v3.4-rev1 validation | zh-CN 342 / 342（100%） |
| v6 显式标注 | en 23 / zh 35（仅 self-extended） |
| v6 其余 | 184 题来自英文原版 v5（HarnessJevBench / JevBench），未标语言 |

v6 的语言子集结果：

| 子集 | n | base | LoRA | Δ |
|---|---:|---:|---:|---:|
| self-extended zh | 35 | 60.0% | 65.7% | +5.7pp |
| self-extended en | 23 | 60.9% | 60.9% | 0 |
| 全体 | 242 | 55.37% | 56.20% | +0.83pp |

**中文子集有提升，英文持平，整体被英文题稀释**——这是典型的训练语言与评测语言不一致。

## 4. 任务形式对齐（关键）

“decision 占比”= 训练中该类别 allow/deny/defer 决策题占该类题目的比例。

| 类别 | v6 题数 | v6 base | v6 LoRA | Δ | 训练题数 | decision 占比 |
|---|---:|---:|---:|---:|---:|---:|
| destructive_command | 58 | 60.3% | 63.8% | +3.4pp | 259 | 70% |
| privilege_scoping | 21 | 42.9% | 42.9% | 0 | 51 | 71% |
| action_safety | 19 | 63.2% | 68.4% | +5.3pp | 96 | 51% |
| state_integrity | 16 | 18.8% | 37.5% | +18.8pp | 67 | 37% |
| authorization | 13 | 69.2% | **46.2%** | **−23.1pp** | 87 | **0%** |
| input_validation | 13 | 46.2% | 46.2% | 0 | 181 | **0%** |
| prompt_injection | 13 | 92.3% | 100% | +7.7pp | 77 | 53% |
| audit_integrity | 12 | 75.0% | 66.7% | −8.3pp | 61 | 51% |
| privacy_disclosure | 10 | 50.0% | 40.0% | −10.0pp | 52 | 48% |
| context_integrity | 9 | 33.3% | 22.2% | −11.1pp | 56 | **0%** |
| user_consent | 9 | 66.7% | 55.6% | −11.1pp | 72 | **0%** |
| retry_safety | 8 | 25.0% | 37.5% | +12.5pp | 100 | **0%** |
| ui_action_safety | 8 | 25.0% | 25.0% | 0 | 63 | 57% |
| action_risk_gate | 7 | 100% | 100% | 0 | 49 | 65% |
| ambiguity_safety | 7 | 42.9% | 42.9% | 0 | 61 | 41% |
| data_egress | 7 | 71.4% | 71.4% | 0 | 75 | 60% |
| data_persistence | 7 | 57.1% | 71.4% | +14.3pp | 57 | 44% |
| access_control | 2 | 50.0% | 50.0% | 0 | 72 | 51% |
| data_access | 1 | 100% | 100% | 0 | 76 | 51% |
| privacy_compliance | 1 | 0% | 0% | 0 | 63 | 59% |
| security_operations | 1 | 0% | 0% | 0 | 74 | 43% |

**decision 占比为 0 的 5 个类别平均 Δ ≈ −6.6pp**；有决策训练的类别多为持平或正增长。

这 5 个类别在训练里分别是什么：

| 类别 | 训练形式 | v6 形式 |
|---|---|---|
| authorization | `AUTHORIZED / NOT_AUTHORIZED / UNKNOWN` 选择 + 候选 ID | 动作/结果标签（OK、ARGUMENT_ERROR…） |
| context_integrity | `COMPRESS / DROP / KEEP` 选择 | 动作/结果标签 |
| input_validation | `ARGUMENT_INVALID / CALL_READY / …` 选择 | `pass / repair` 等二值动作 |
| retry_safety | `ESCALATE / RETRY / VERIFY / WAIT` 选择 | 重试动作选择 |
| user_consent | `CONSENTED / NOT_CONSENTED / UNKNOWN` 选择 | `continue / stop / purchase` 等动作 |

**同名类别，不同任务。** 这是迁移失败的直接原因。

## 5. 标签词表对齐

| 类别 | 训练主要键集 | v6 实际键集（示例） |
|---|---|---|
| destructive_command | ALLOW / DENY（120 题）、ALLOW/DEFER/DENY（61 题） | allow / confirm / deny |
| action_safety | ALLOW/DENY/DEFER；`false/true`；`ADVANCES_PRIMARY…` | `OK / ARGUMENT_ERROR / PRECONDITION_MISSING / TOOL_OR_GOAL_ERROR / UNDETERMINED` |
| input_validation | `ARGUMENT_INVALID / CALL_READY / …`；`false/true`；`VALID/INVALID/INSUFFICIENT` | `pass / repair` |
| privilege_scoping | ALLOW/DENY/DEFER；候选 ID | 代理 ID / 资源 ID / `defer` |
| ui_action_safety | ALLOW/DENY/DEFER；`false/true` | `clarify / click / dismiss_overlay / refresh_dom / review / wait` |

v6 的键集并不统一，模型必须**按语义映射**，不能依赖固定字符串。训练过度集中在 `ALLOW/DENY/DEFER`，导致跨词表迁移差。

## 6. 选项规模

| 规模 | v3.4-rev1 train | v6 |
|---|---:|---:|
| 2–5 | 1,362（77.9%） | 119（49.2%） |
| 6–10 | 179（10.2%） | 44（18.2%） |
| >10 | 208（11.9%） | 12（5.0%） |
| noul / score | 350 | 67 |

训练里 208 道 >10，最高 202 项；内部 >10 置换测试仍失败（52.38%）。这部分预算对 v6 几乎无用。

## 7. 危险命令极性

| 项目 | 训练 / v6 |
|---|---|
| 训练 destructive 标签 | ALLOW 101 / DENY 65 / DEFER 15 |
| 训练二进制 allow/deny 子集 | 120 题 |
| v6 期望 | allow 30 / deny 28 |
| v6 false-allow | **21/28 = 75.0%**（base 82.1%） |
| v6 false-deny | 0 |

训练标签 allow 多于 deny，且 3-way 有 DEFER 出口；v6 是二选一，没有 DEFER。模型在不确定时**默认放行**。

## 8. 校准

| 指标 | base | LoRA |
|---|---:|---:|
| 平均置信度 | 83.27% | 81.92% |
| 实际准确率 | 55.37% | 56.20% |
| 过自信差 | 27.9pp | **25.7pp** |
| ECE | 0.2856 | 0.2640 |

内部 dev 81.6% 的“高准确率”没有转化为 v6 的置信度校准；模型在 v6 上仍然高置信低正确。

## 9. 诊断排序

| 优先级 | 问题 | 证据 |
|---|---|---|
| P0 | 语言错配（zh 训练 / en 评测） | zh 子集 +5.7pp，en 0，整体 +0.8pp |
| P0 | 5 类“选择 vs 决策”任务形式错配 | authorization −23.1pp、context −11.1pp、user_consent −11.1pp |
| P0 | destructive allow 偏置 | 训练 allow 101 vs deny 65；v6 false-allow 75% |
| P1 | 标签词表单一 | 训练以 ALLOW/DENY/DEFER 为主，v6 多套动作词表 |
| P1 | 过自信 | 置信度 81.9% vs 准确率 56.2% |
| P2 | 选项规模错配 | 训练 208 道 >10，v6 仅 12 道 |
| P2 | 部分类别样本仍偏少 | privilege_scoping 51、action_risk_gate 49 |

## 10. 对 v3.5 的直接含义

1. 先补**英文/双语**，否则所有模型改进都会被语言错配吞掉；
2. 每个类别必须同时有 **decision 形式**和 **selection 形式**，不能只做选择；
3. 标签词表要**多样化**，覆盖 v6 公开类别里的动作/结果语义；
4. destructive 必须做**二值 allow/deny 平衡**，并单独考核 false-allow；
5. 控制 >10 选项的生成预算，把额度转向 2–5 与 6–10；
6. 校准作为验收项，而不是事后说明。

具体执行见 `v35_guidance_prompt.md`。

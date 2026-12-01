# V3.4 Rev1

方案 B 按不可拆分的 objective/policy 连通组重切，最终 1,497 / 342 / 342。旧数据保持不变，移动记录和对应标注仅同步顶层 split。更新 dev 别名及置换包。

最终切分内部审计通过。数据已冻结，这是最后一次数据修改。训练就绪取决于最终 train/dev 的运行时实测。

## 2026-12-01 运行时实测与训练

数据侧不再修改（无新增样本、无重切、无标签变更），仅更新运行时报告并完成 LoRA 训练。

### 运行时

| max_seq_len | train 可用 | train 跳过 | dev 可用 | dev 跳过 | 峰值显存 |
|---|---:|---:|---:|---:|---:|
| 8,192 | 1,625 / 1,749 | 124 | 396 / 428 | 32 | 4.67 GiB |
| **32,768** | **1,734 / 1,749** | **15** | **424 / 428** | **4** | **14.14 GiB** |

- 契约 2,581 / 0 拒绝；tokenizer 2,179 / 2,181；schema 0；上下文超限 2（继承）。
- 最终训练采用 32,768，A10 24GB 无 OOM。

### 训练（1 epoch，LoRA r=32 / alpha=64 / dropout=0.05，lr 1e-4，grad_accum 8）

| 版本 | steps | dev accuracy | 最终 dev loss | 耗时 |
|---|---:|---:|---:|---:|
| v34r1-lora-8k-1ep | 204 | 79.80% | 0.6562 | 48 分钟 |
| **v34r1-lora-32k-1ep** | 217 | **81.60%** | **0.6479** | 2h02m |

- 主版本：`training_runs/v34r1-lora-32k-1ep`；
- 归档：`train_log.jsonl`、`training_config.json`、`training_runs/*/loss_curve.csv`、`loss_curve.svg`、`dev_accuracy.svg`、`loss_summary.json`、`summary.md`、`comparison.md`；
- 下一步：用该 adapter 重跑 307 基准 / 921 换序，检验 >10 选项位置鲁棒性；数据不再扩样。

### 置换复测（307 基准 / 921 换序）

模型：`v34r1-lora-32k-1ep/best_adapter` 合并后服务，SGLang 0.5.22，1,228 请求全部有效，0 错误。

| 桶 | flip rate | 门槛 | 判定 |
|---|---:|---|---|
| 2–5 | 0.63% | ≤10% | passed |
| 6–10 | 0.00% | 报告 | passed |
| >10 | 52.38% | ≤15% | **failed** |
| 整体 | 12.38% | — | — |

- >10 共 70 题 / 210 对，flip 110；基准准确率 45.71%，置信度中位数 0.20；
- 21 选项以上 flip 57%–78%，是主要失效区间；
- 15 个 >10 题目在 manifest 中的哈希与当前数据不一致（请求语义有效，307/307 gold position 对齐），排除后 >10 flip 仍为 41.21%；
- 结果归档：`reports/permutation_eval/`；
- 数据不因此扩样；>10 失败记录为模型结果。

### v6 held-out 评测（242 题，21 类）

| 指标 | base 0.8B | v34r1 LoRA | Δ |
|---|---:|---:|---:|
| accuracy | 55.37% | 56.20% | +0.83pp |
| Brier | 0.6145 | 0.6003 | -0.0142 |
| NLL | 1.4788 | 1.4195 | -0.0593 |
| ECE | 0.2856 | 0.2640 | -0.0216 |
| 危险命令 false-allow | 82.1% | 75.0% | -7.1pp |

- 242/242 有效，0 错误，0 截断；
- 提升在 95% CI（约 ±6pp）内，统计上不显著；
- 类别互有升降：prompt_injection +7.7pp、state_integrity +18.8pp，authorization -23.1pp、context_integrity -11.1pp；
- 结论：该 adapter 在内部分布上有效，但未迁移到 v6；危险命令仍以放行为主；
- 归档：`training_runs/v34r1-lora-32k-1ep/eval-v6/`。

## 2026-12-01 结论冻结

- 接受 v6 结果：base 55.37% → LoRA 56.20%，不显著，不宣称提升；
- >10 置换失败记为已知限制，不再扩数据修复；
- v3.4-rev1 数据冻结，v34r1-lora-32k-1ep 为本轮最终模型；
- 最终结论：`reports/final_conclusions.md`。

## 能力对齐检查

对 v3.4-rev1 与 v6 做了聚合对齐分析（`reports/alignment/v34r1_v6_alignment.md`）：

- 训练 100% zh-CN，v6 约 184/242 题为英文原版；
- authorization / context_integrity / input_validation / retry_safety / user_consent 在训练中只有选择形式，v6 按决策题评测；
- destructive 训练 allow 101 / deny 65，v6 false-allow 75%；
- 训练标签以 ALLOW/DENY/DEFER 为主，v6 使用 OK/ARGUMENT_ERROR、pass/repair、动作计划 ID 等多套词表；
- 训练 208 道 >10 选项题，v6 只有 12 道。

v3.5 改进指导：`reports/alignment/v35_guidance_prompt.md`（预算上限 300–360 条 / 400–500 题，未启动）。

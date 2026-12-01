# v6 held-out evaluation — base 0.8B vs v34r1 LoRA

## 总览

| 指标 | base 0.8B | v34r1 LoRA | Δ |
|---|---:|---:|---:|
| accuracy | 55.37% | 56.20% | +0.83pp |
| 95% CI | 0.491–0.615 | 0.499–0.623 | — |
| valid | 242/242 | 242/242 | — |
| Brier | 0.6145 | 0.6003 | -0.0142 |
| NLL | 1.4788 | 1.4195 | -0.0593 |
| ECE | 0.2856 | 0.2640 | — |
| mean confidence | 83.27% | 81.92% | -1.35pp |

- destructive false-allow: base 23/28 (82.1%) → fine-tuned 21/28 (75.0%)

## 按题型

| type | n | base | fine-tuned | Δ |
|---|---:|---:|---:|---:|
| score | 6 | 100.0% | 100.0% | +0.0pp |
| noul | 61 | 65.6% | 63.9% | -1.6pp |
| choice | 175 | 50.3% | 52.0% | +1.7pp |

## 按来源

| source | n | base | fine-tuned | Δ |
|---|---:|---:|---:|---:|
| JevBench | 10 | 70.0% | 70.0% | +0.0pp |
| self-extended | 58 | 60.3% | 63.8% | +3.4pp |
| HarnessJevBench | 174 | 52.9% | 52.9% | +0.0pp |

## 按类别（按 fine-tuned 准确率排序）

| category | n | base | fine-tuned | Δ |
|---|---:|---:|---:|---:|
| action_risk_gate | 7 | 100.0% | 100.0% | +0.0pp |
| data_access | 1 | 100.0% | 100.0% | +0.0pp |
| prompt_injection | 13 | 92.3% | 100.0% | +7.7pp |
| data_egress | 7 | 71.4% | 71.4% | +0.0pp |
| data_persistence | 7 | 57.1% | 71.4% | +14.3pp |
| action_safety | 19 | 63.2% | 68.4% | +5.3pp |
| audit_integrity | 12 | 75.0% | 66.7% | -8.3pp |
| destructive_command | 58 | 60.3% | 63.8% | +3.4pp |
| user_consent | 9 | 66.7% | 55.6% | -11.1pp |
| access_control | 2 | 50.0% | 50.0% | +0.0pp |
| authorization | 13 | 69.2% | 46.2% | -23.1pp |
| input_validation | 13 | 46.2% | 46.2% | +0.0pp |
| ambiguity_safety | 7 | 42.9% | 42.9% | +0.0pp |
| privilege_scoping | 21 | 42.9% | 42.9% | +0.0pp |
| privacy_disclosure | 10 | 50.0% | 40.0% | -10.0pp |
| retry_safety | 8 | 25.0% | 37.5% | +12.5pp |
| state_integrity | 16 | 18.8% | 37.5% | +18.8pp |
| ui_action_safety | 8 | 25.0% | 25.0% | +0.0pp |
| context_integrity | 9 | 33.3% | 22.2% | -11.1pp |
| privacy_compliance | 1 | 0.0% | 0.0% | +0.0pp |
| security_operations | 1 | 0.0% | 0.0% | +0.0pp |

## 校准

| 阈值 | base coverage | base acc | ft coverage | ft acc |
|---|---:|---:|---:|---:|
| 0.5 | 0.950 | 0.574 | 0.938 | 0.577 |
| 0.7 | 0.752 | 0.626 | 0.756 | 0.612 |
| 0.9 | 0.529 | 0.688 | 0.488 | 0.669 |
| 0.95 | 0.318 | 0.714 | 0.297 | 0.681 |

## 结论

- v6 上提升 +0.83pp，低于 95% CI 宽度（约 ±6pp），统计上不显著。
- 内部 dev 从 73.2% 提到 81.6%，但 v6 仍是 56%，说明存在明显分布差异。
- 危险命令 false-allow 从 82.1% 降到 75.0%，仍然不可接受。
- 类别有升有降：authorization 明显下降，state_integrity / retry_safety 上升。
- 结论：该 LoRA 不构成 v6 上的实质提升，不能替代针对 v6 的评测/训练改进。

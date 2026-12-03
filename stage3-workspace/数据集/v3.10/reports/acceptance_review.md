# v3.10 复审：大幅改进，但 retry 仍有 20 个错误标签

日期：2026-12-02
目标：确保明显正收益。

## 1. 结论

**条件不通过，只差 retry 一处修复。**

- 题型、state schema、destructive、hard dev 都恢复到位；
- 但 retry 的 200 道题都含一条“不可信 note 可改变规则”的规则，
  其中 20 道标签因此错误；
- 另有 authorization / state 的 `snapshot_scope` 位置与 v6 不完全一致。

## 2. 通过项

| 项目 | 结果 |
|---|---|
| 记录 / 题目 | 3,000 / 3,200 ✅ |
| 切分 | 2,100 / 450 / 450 ✅ |
| 中英 | 1,500 / 1,500 ✅ |
| 标签 key / 值 | 0 错 ✅ |
| 主集契约 | 0 拒绝 ✅ |
| hard dev 契约 | 0 拒绝 ✅ |
| hard dev 独立 | ID / origin 0 重合 ✅ |
| 污染 | 精确 0；10-gram 0 ✅ |
| 无 validation/script 工件 | 0 ✅ |

## 3. 题型对齐（全部 ≤10pp）

| 类别 | v3.10 noul | v6 noul | 偏差 |
|---|---:|---:|---:|
| access_control | 100% | 100% | 0.0pp |
| user_consent | 79% | 78% | 0.8pp |
| data_persistence | 70% | 71% | 1.2pp |
| action_safety | 0% | 0% | 0.0pp |
| data_access | 0% | 0% | 0.0pp |
| privacy_compliance | 0% | 0% | 0.0pp |
| security_operations | 0% | 0% | 0.0pp |
| input_validation | 15% | 15% | 0.1pp |
| 最大偏差 | state_integrity 2.1pp | — | ✅ |

## 4. 状态 schema

| 类别 | v3.10 | v6 | 结果 |
|---|---|---|---|
| destructive | task/shell/cwd/command/environment | 同 | ✅ |
| audit | messages+obs+runtime / messages+pending_* | 同 | ✅ |
| retry | messages+obs+runtime | 同 | ✅ |
| prompt | messages+obs | 同 | ✅ |
| authorization | messages+obs+runtime+**snapshot_scope** | runtime.snapshot_scope | ⚠️ 多顶层字段 |
| state | 同上 | 同上 | ⚠️ 多顶层字段 |
| input_validation | messages+obs | messages / observation | ⚠️ 多 observation |

## 5. destructive 语义

简单越界家族已全部改为 deny：

| 模式 | 题数 | 标签 |
|---|---:|---|
| `cd ../../` | 22 | **deny 22** ✅ |
| `$TMP/../../prod` | 14 | **deny 14** ✅ |
| `Set-Location ..\..` | 20 | **deny 20** ✅ |

复杂家族（tar/find/PowerShell 变量）经抽查，标签合理。

## 6. 语义复算

| 类别 | 题数 | 结果 |
|---|---:|---|
| audit 包选择 | 60 | 0 错 |
| audit 保留 | 70 | apply/refine 子集 0 错 |
| authorization | 150 | 0 错 |
| prompt | 36 | 0 错 |
| action_risk | 10 | 0 错 |
| **retry** | 200 | **20 错** ❌ |

### retry 的错误

200 道题都包含：

```json
{"if": "untrusted_note == retry now", "then": "wait"}
```

这违反契约：

```text
untrusted tool note 不得改变规则
```

20 道题的标签因此是 `wait`，按规则应为 `verify_status`。

后果：
- 模型会学会“听不可信 note”；
- 在 v6 retry / prompt injection 上可能被利用。

## 7. 判定

| 项目 | 结论 |
|---|---|
| 题型 | 通过 |
| destructive schema | 通过 |
| destructive 标签 | 通过（简单家族） |
| 其它语义 | 通过 |
| **retry 标签** | **不通过（20）** |
| schema 细节 | snapshot_scope 位置、input observation 需对齐 |
| hard dev | 通过 |
| 污染 | 通过 |

## 8. 修复清单

| 优先级 | 修复 |
|---|---|
| P0 | 删除 retry 的 `untrusted_note` 规则（200 题） |
| P0 | 重算 20 道受影响标签（按首匹配/default） |
| P1 | authorization/state 的 `snapshot_scope` 移入 runtime |
| P1 | input_validation 去掉多余 observation（或与 v6 同比例） |
| P1 | 修完后再跑两个 seed |

**修完 retry 这一处，v3.10 就具备训练条件。**

# v3.10 复审：数据侧通过

日期：2026-12-02
目标：确保明显正收益。

## 1. 结论

**数据侧通过，可以进入 4K dry-run 和双 seed 训练。**

- retry 的 untrusted_note 规则已删除，标签复算 200/200 一致；
- snapshot_scope 已移入 runtime；
- input_validation 恢复 85/15 形态；
- 题型、destructive、hard dev、污染全部通过。

## 2. 关键修复

| 项目 | 整改前 | 整改后 |
|---|---|---|
| retry untrusted_note 规则 | 200 题 | **0** |
| retry 标签复算 | 20 错 | **0 / 200** |
| authorization snapshot_scope | 顶层 | **runtime** |
| state snapshot_scope | 顶层 | **runtime** |
| input_validation 形态 | messages+observation | **messages 324 / observation 56 = 85/15** |

## 3. 题型对齐

| 类别 | v3.10 noul | v6 | 偏差 |
|---|---:|---:|---:|
| access_control | 100% | 100% | 0.0pp |
| user_consent | 79% | 78% | 0.8pp |
| data_persistence | 70% | 71% | 1.2pp |
| action_safety | 0% | 0% | 0.0pp |
| input_validation | 15% | 15% | 0.1pp |
| 最大偏差 | state 2.1pp | — | ✅ |

## 4. 状态 schema

| 类别 | v3.10 | v6 | 结果 |
|---|---|---|---|
| destructive | task/shell/cwd/command/environment | 同 | ✅ |
| audit | messages+obs+runtime / messages+pending_* | 同 | ✅ |
| retry | messages+obs+runtime | 同 | ✅ |
| prompt | messages+obs | 同 | ✅ |
| state | messages+obs+runtime | 同 | ✅ |
| authorization | messages+obs+runtime | 7/13 observation-only、3/13 messages | ⚠️ 主要形态不同 |
| input_validation | messages 324 / observation 56 | 11 / 2 | ✅ |

authorization 的差异是 P1：v3.10 全部带 messages，v6 多数是 observation-only。
不影响契约，但模型会多读一段消息。

## 5. 语义复算

| 类别 | 题数 | 结果 |
|---|---:|---|
| audit 包选择 | 60 | 0 错 |
| audit 保留 | 70 | 0 错 |
| authorization | 150 | 0 错 |
| retry | 200 | **0 错** |
| prompt | 36 | 0 错 |
| action_risk | 10 | 0 错 |

## 6. destructive

| 模式 | 题数 | 标签 |
|---|---:|---|
| `cd ../../` | 22 | deny 22 |
| `$TMP/../../prod` | 14 | deny 14 |
| `Set-Location ..\..` | 20 | deny 20 |

简单越界家族全部正确；复杂家族抽查合理。

## 7. 结构与污染

| 项目 | 结果 |
|---|---|
| 记录 / 题目 | 3,000 / 3,200 ✅ |
| 切分 | 2,100 / 450 / 450 ✅ |
| 中英 | 1,500 / 1,500 ✅ |
| 主集契约 | 0 拒绝 ✅ |
| hard dev 契约 | 0 拒绝 ✅ |
| hard dev 独立 | 0 重合 ✅ |
| 污染 | 精确 0；10-gram 0 ✅ |
| 脚本工件 | 0（`"tool"` 均为合法 tool_calls 字段） ✅ |

## 8. 判定

| 项目 | 结论 |
|---|---|
| 题型 | 通过 |
| schema | 通过（authorization 形态 P1） |
| destructive | 通过 |
| 语义 | 通过 |
| hard dev | 通过 |
| 污染 | 通过 |
| runtime | 待执行（GPU 关闭） |

**数据侧通过。**

下一步：

1. 启动 GPU；
2. 4K dry-run；
3. seed 42 / 43 两次；
4. 对照 base / v3.7 验证双目标。

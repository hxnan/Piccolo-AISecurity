# v3.10 收尾修复提示词（retry + schema 细节）

> 原地修改 v3.10。修完即进入训练。

```text
# 任务：修复 v3.10 的 retry 规则与 3 处 schema 细节

你是 Piccolo AISecurity 数据集 Agent。

【范围】
  直接修改 stage3-workspace/数据集/v3.10/。
  不新建版本。
  不修改 v3.9。

【只做数据】
  不训练、不推理、不评测、不跑 dry-run。
  不做契约审计、污染审计、长度统计。
  只做修复与自检。

【输入】
  stage3-workspace/数据集/v3.10
  stage3-workspace/数据集/v3.10/reports/acceptance_review.md

【目标】
  1. retry 不再有 untrusted_note 规则；
  2. snapshot_scope 移入 runtime；
  3. input_validation 恢复 v6 形态；
  4. 其它全部不变。

════════════════════════════════════════════════════════════
修复 1：retry 删除 untrusted_note 规则（200 题）
════════════════════════════════════════════════════════════

现状：每道 retry 题都有：

  {"if": "untrusted_note == retry now", "then": "wait"}

这违反契约：untrusted tool note 不得改变规则。

要求：
- 从 200 道 retry 的 ordered_rules_first_match 中删除所有
  引用 untrusted_note 的规则；
- status 里可以保留 untrusted_note 字段作为干扰项，
  但规则不得引用它；
- 删除后重新按首匹配计算标签：
  - 第一条满足的规则 → 该动作；
  - 无匹配 → default_action；
- 预计 20 道标签从 wait 改为 verify_status；
- 中英一致；
- 不新增记录。

脚本：
  tools/validate_retry.py 重新运行；
  输出 reports/retry_check.json；
  checked 200 / mismatch 0。

════════════════════════════════════════════════════════════
修复 2：snapshot_scope 移入 runtime（192 + 150 题）
════════════════════════════════════════════════════════════

现状：

  state.snapshot_scope = "..."

v6 是：

  state.runtime.snapshot_scope = "..."

要求：
- authorization 192 题、state_integrity 150 题；
- 把顶层 snapshot_scope 移到 runtime.snapshot_scope；
- 删除顶层字段；
- 不改其它 state 字段；
- 中英一致。

════════════════════════════════════════════════════════════
修复 3：input_validation 恢复 v6 形态（380 题）
════════════════════════════════════════════════════════════

现状：state 统一为 messages + observation。

v6 的 input_validation：
  - 85% messages-only；
  - 15% observation-only；
  - 没有 messages+observation。

要求：
- 85% 的题保留 messages，删除 observation；
- 15% 的题改为 observation-only，删除 messages；
- 保留原 evidence，不得丢失关键信息；
- 中英一致；
- 不新增记录。

════════════════════════════════════════════════════════════
保持不变
════════════════════════════════════════════════════════════

- 记录 3,000 / 题目 3,200；
- 切分 2,100 / 450 / 450；
- 中英 50/50；
- 题型比例；
- destructive 400，140/240/20；
- audit / authorization / prompt / egress / state 的标签；
- hard dev 400，契约 0 拒绝，零重合。

════════════════════════════════════════════════════════════
允许的自检
════════════════════════════════════════════════════════════

- 计数、配对、切分；
- retry 规则是否还引用 untrusted_note；
- retry 标签首匹配复算；
- authorization/state 的 runtime.snapshot_scope；
- input_validation 形态比例；
- 契约字段（question 仅 4 个键）。

不要做：
- 契约校验；
- 污染审计；
- dry-run；
- 模型调用。

════════════════════════════════════════════════════════════
交付
════════════════════════════════════════════════════════════

原地更新 v3.10：
  train.jsonl / validation.jsonl / dev_test.jsonl
  hard_dev.jsonl（如涉及同样字段）
  annotations/
  aliases/
  manifests/quality_report.json
    status = "remediated_pending_review"
    training_ready = null
  reports/fix_report.json
    追加：
    - retry 删除规则数量
    - retry 标签变更数量
    - snapshot_scope 迁移数量
    - input_validation 形态变更数量
  reports/retry_check.json
  CHANGELOG.md

完成后回复：
  - retry 规则/标签修复数量；
  - retry 复算结果；
  - snapshot_scope 迁移数量；
  - input_validation 形态比例；
  - 记录/题数/切分是否未变；
  - 明确说明：契约、污染、dry-run 未执行。
```

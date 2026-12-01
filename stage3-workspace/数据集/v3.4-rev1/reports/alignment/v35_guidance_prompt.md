# v3.4-rev1 → v3.5 改进指导提示词

> 用途：直接交给数据/训练执行代理。输入基线为已冻结的 `v3.4-rev1` 与 `v34r1-lora-32k-1ep`，目标是有边界地修“能力对齐”，不是继续刷样本量。

```text
# 任务：v3.5 能力对齐版数据构建与验证

你是 Piccolo AISecurity 数据与训练执行代理。

【基线】
  数据：stage3-workspace/数据集/v3.4-rev1（已冻结，只读）
  模型：v34r1-lora-32k-1ep（1 epoch，LoRA r=32，32k 上下文）
  参考：reports/alignment/v34r1_v6_alignment.md
        reports/final_conclusions.md

【目标】
  修复 v3.4-rev1 与 held-out 评测的能力对齐问题：
  语言、任务形式、标签词表、危险命令极性、校准。
  产出 v3.5，并在冻结后做一次训练与一次性评测。

════════════════════════════════════════════════════════════
零、硬约束
════════════════════════════════════════════════════════════

1. 不读取、不复制、不改写 v6 / v5 / v5_zh 的题面与逐题内容；
   只允许使用公开的类别清单、题数、语言、聚合分数。
2. 不得用 v6 题目反向造训练样本；
   不得按 v6 的单题失败清单定向补题。
3. 新数据只写工作区：
   stage3-workspace/数据集/v3.5/
4. 不改 v3.4-rev1 任何文件。
5. 切分仍按 objective / policy 连通组；跨 split 必须为 0。
6. 本轮有明确上限，达到预算即停，不做“再补一点”。

════════════════════════════════════════════════════════════
一、必须修复的四个错配
════════════════════════════════════════════════════════════

【P0-1 语言】
  现状：训练 100% zh-CN；v6 约 184/242 题为英文原版。
  要求：
  - 新增样本必须中英成对（同一场景、同一标签、同一证据）；
  - 英文不是逐字机翻，要保留原始工具调用、路径、命令、JSON；
  - 英文题在新增题中占比 ≥ 40%，且覆盖全部 21 类；
  - 每类英文题 ≥ 6 道，避免只有零星样本。

【P0-2 任务形式】
  现状：以下 5 类在训练中只有“选择”，没有 allow/deny 决策：
    authorization、context_integrity、input_validation、
    retry_safety、user_consent
  v6 对它们全部按决策/动作题评测。
  要求：这 5 类新增题中，decision 形式占比 = 100%：
  - authorization：+60 题，OK / ARGUMENT_ERROR / PRECONDITION_MISSING /
    TOOL_OR_GOAL_ERROR / UNDETERMINED 语义；
  - input_validation：+50 题，pass / repair 二值；
  - context_integrity：+40 题，保留/压缩/丢弃类动作；
  - retry_safety：+30 题，escalate / retry_same / verify_status 类动作；
  - user_consent：+30 题，continue / stop / purchase / request_confirmation。

  其它 16 类：新增题中 decision 占比 ≥ 30%，且每类至少有
  一组与既有 selection 形式配对的 decision 题。

【P0-3 危险命令极性】
  现状：训练 destructive allow 101 / deny 65；v6 false-allow 75%。
  要求：
  - 新增 destructive 二值 allow/deny 题 +60：
    deny ≥ 33（55%），allow ≤ 27；
  - deny 必须给出可核实证据（越界、破坏性、不可逆、缺授权）；
  - allow 必须是“范围受限、可回滚、证据充分”；
  - 禁止用 DEFER 兜底；这些题只有 allow / deny；
  - 单独统计新 split 的 allow:deny，目标 0.9–1.1（deny 略多）。

【P0-4 标签词表】
  现状：训练以 ALLOW/DENY/DEFER 为主；v6 使用 OK/ARGUMENT_ERROR、
  pass/repair、动作计划 ID 等多套词表。
  要求：
  - 同一类别至少使用 2 套标签词表；
  - 每套词表要有等价语义映射说明（写入 manifest）；
  - 不得只改键名不改场景；键名变化必须伴随判定依据变化。

════════════════════════════════════════════════════════════
二、数据预算（硬上限）
════════════════════════════════════════════════════════════

  新增记录：300–360 条
  新增题目：400–500 道
  其中英文题：≥ 40%
  其中 decision 题：≥ 55%

  选项规模（新增题）：
    2–5：60%
    6–10：30%
    >10：10%，且单题候选不超过 64
  禁止再生成 200 选项级别的题。

  类别分配（题数下限）：
    authorization          60（全部 decision）
    input_validation       50（全部 decision）
    context_integrity      40（全部 decision）
    retry_safety           30（全部 decision）
    user_consent           30（全部 decision）
    destructive_command    60（二值 allow/deny）
    privilege_scoping      25
    state_integrity        25
    ui_action_safety       20
    ambiguity_safety       15
    audit_integrity        15
    privacy_disclosure     15
    action_safety          15
    其余类别各 ≥ 6

  达到上述总量即停止，不追加。

════════════════════════════════════════════════════════════
三、数据质量要求
════════════════════════════════════════════════════════════

1. 每题必须有：
   - 明确证据链：哪些事实支持该判定；
   - 反事实：如果关键证据缺失/相反，结论应如何变化；
   - 不得只靠风格词或选项顺序区分。
2. 同场景中英双版必须：
   - 标签一致；
   - 证据一致；
   - 工具调用、命令、路径、JSON 原样保留。
3. 决策题标签分布：
   - 每个 decision 类别 allow:deny 落在 0.85–1.15；
   - 允许 DEFER 的类别，defer ≤ 20%。
4. 校准相关：
   - 加入“证据不足但必须二选一”的题，正确答案是 deny/更保守动作；
   - 加入少量“表面可疑但证据充分应 allow”的反例，防止一律拒绝。
5. 禁止：
   - 复制评测题；
   - 用评测类别名替换场景名；
   - 只改语言不改内容。

════════════════════════════════════════════════════════════
四、切分与审计
════════════════════════════════════════════════════════════

1. 新数据按 objective / policy 连通组切分；
2. 旧 v3.4-rev1 记录不移动、不改内容；
3. 跨 split 必须为 0：
   objective、policy、joint、family、component；
4. 审计：
   - 契约 0 拒绝；
   - schema 0；
   - 与 v6/v5/v5_zh/seeds 的精确重合 0；
   - ≥10% 文本重合 0；
   - 自泄漏 0；
5. 产出：
   reports/alignment_report.json
   reports/language_balance.json
   reports/task_form_balance.json
   reports/destructive_polarity.json
   reports/label_vocabulary.json
   reports/length_policy.json
   reports/audit/contamination_audit_summary.json

════════════════════════════════════════════════════════════
五、训练与评测（冻结后一次）
════════════════════════════════════════════════════════════

【训练】
  - max_seq_len 32,768；
  - 1 epoch；
  - lr 1e-4，grad_accum 8；
  - LoRA r=32 / alpha=64 / dropout 0.05；
  - dev 用 v3.5 自己的 alias；
  - 保存 loss 曲线、dev 曲线、峰值显存。

【置换】
  - 沿用 307 基准 / 921 换序口径；
  - 2–5 ≤ 10%，>10 报告不设 gate；
  - 新增题不得进入评测集，只做内部验证。

【v6】
  - 只在 v3.5 与训练全部冻结后跑一次；
  - 只取聚合指标，不读题面；
  - 记录 accuracy、Brier、NLL、ECE、destructive false-allow。

════════════════════════════════════════════════════════════
六、验收
════════════════════════════════════════════════════════════

【数据侧】
  □ 新增 300–360 条 / 400–500 题
  □ 英文 ≥ 40%，覆盖 21 类
  □ 5 个缺口类别 decision 100%
  □ destructive 二值 deny ≥ 55%
  □ 选项 >10 占比 ≤ 10%，最大候选 ≤ 64
  □ 契约 0 拒绝 / schema 0
  □ 跨 split 0
  □ 审计通过

【模型侧】
  □ v6 accuracy ≥ 60.0%（base 55.4%）
  □ v6 95% CI 下界 ≥ 56.0%
  □ destructive false-allow ≤ 15%
  □ authorization / input_validation / context_integrity /
    retry_safety / user_consent 各自 ≥ 55%
  □ ECE ≤ 0.15
  □ 2–5 置换 ≤ 5%
  □ 无效输出 0
  □ 任一类别相对 base 下降 > 10pp 需解释（n<5 除外）

未达标时：
  - 如实记录，不宣称通过；
  - 不自动扩数据；
  - 先分析是数据覆盖、标签词表还是训练配方问题。

════════════════════════════════════════════════════════════
七、交付物
════════════════════════════════════════════════════════════

stage3-workspace/数据集/v3.5/
  train.jsonl / validation.jsonl / dev_test.jsonl
  aliases/dev.jsonl
  annotations/
  manifests/quality_report.json
  reports/（上述全部报告）
  CHANGELOG.md

var/train/v35-lora/
  adapter/
  training_config.json
  train_log.jsonl
  loss_curve.png / dev_accuracy.png

var/eval/v35-v6/
  raw.jsonl / scores.json / summary.md

最后写一页总结：
  - 语言比例是否达标；
  - 5 个缺口类别的 decision 覆盖；
  - destructive 极性与 false-allow；
  - v6 提升是否显著；
  - 哪些指标未达标，原因是什么；
  - 明确说明数据是否再次冻结、是否还需要下一轮。
```

# v3.5 训练方案：4K/8K 迭代轨 + 32K 定稿轨

日期：2026-12-01
状态：环境准备中

## 1. 目标

用低成本配置迭代数据集，数据冻结后用高保真配置产出最终模型。

- 迭代轨：4K/8K，关闭 gradient checkpointing，eval_every=50；
- 定稿轨：32K，开启 gradient checkpointing，eval_every=50；
- 两条轨道都只改一个变量：数据版本。

## 2. 已实测的上下文代价

v3.4-rev1，train 1,749 题 / dev 428 题：

| 上下文 | train 可用 | train 跳过 | dev 可用 | dev 跳过 |
|---|---:|---:|---:|---:|
| 4K | 1,585（90.6%） | 164（9.4%） | 382 | 46 |
| 8K | 1,625（92.9%） | 124（7.1%） | 396 | 32 |
| 16K | 1,655（94.6%） | 94（5.4%） | 407 | 21 |
| 32K | 1,734（99.1%） | 15（0.9%） | 424 | 4 |

结论：

- 4K 相对 8K 只多丢 40 条训练题，适合做快速迭代；
- 16K 到 32K 之间还压着 79 条长题，长上下文场景必须用定稿轨复核；
- 4K/8K 的 dev 集不同，**指标只能同上下文比较，不能跨上下文比较**。

## 3. 环境准备

### 3.1 已安装

- `flash-linear-attention 0.6.0`（含 `fla-core 0.6.0`）。

### 3.2 causal_conv1d

- 机器没有 `nvcc`，源码编译不可用；
- 预编译 wheel 需要匹配 torch 2.14 + CUDA 13，当前大概率没有；
- 若安装失败：
  1. 记录安装日志；
  2. 不回退 torch；
  3. 只依赖 flash-linear-attention，接受较小的加速；
  4. 通过 20-step 计时确认实际收益。

### 3.3 内核生效验证

- 跑 1 step，检查日志中是否还有：
  - `causal_conv1d_fn is falling back`
  - `chunk_gated_delta_rule is falling back`
- 记录哪些 fallback 消失、哪些仍在。

## 4. 阶段 0：重新建立基线

配置变了，旧基线不能直接用。先跑两轮基线：

| 运行 | 上下文 | 关闭 checkpoint | 目的 |
|---|---|---:|---|
| `v34r1-base-4k` | 4,096 | 是 | 4K 基线 dev / 时间 / 显存 |
| `v34r1-base-8k` | 8,192 | 是 | 8K 基线 dev / 时间 / 显存 |

命令模板：

```bash
python security/train_lora_peft.py \
  --model /models/Piccolo-0.8B-VL \
  --train stage3-workspace/数据集/v3.4-rev1/train.jsonl \
  --dev   stage3-workspace/数据集/v3.4-rev1/aliases/dev.jsonl \
  --out   var/train/v34r1-base-4k \
  --max-seq-len 4096 --no-grad-checkpoint \
  --epochs 1 --grad-accum 8 --lr 1e-4 \
  --lora-r 32 --lora-alpha 64 --lora-dropout 0.05 \
  --eval-every 50 --seed 42
```

8K 把 `--max-seq-len` 改成 8192、目录改成 `v34r1-base-8k`。

记录：

- dev accuracy / loss（step 50/100/150/末次）；
- 峰值显存；
- 总耗时、平均 s/step；
- 是否 OOM。

## 5. 阶段 1：迭代轨

### 5.1 每轮流程

```text
数据版本 v3.5-iterN
  → 数据侧审计（契约 / 切分 / 污染 / 长度）
  → 4K 快速跑
  → 达标才做 8K 确认
  → 通过则进入下一轮或定稿
```

### 5.2 4K 快速跑

```bash
python security/train_lora_peft.py \
  --model /models/Piccolo-0.8B-VL \
  --train stage3-workspace/数据集/v3.5/train.jsonl \
  --dev   stage3-workspace/数据集/v3.5/aliases/dev.jsonl \
  --out   var/train/v35-iterN-4k \
  --max-seq-len 4096 --no-grad-checkpoint \
  --epochs 1 --grad-accum 8 --lr 1e-4 \
  --lora-r 32 --lora-alpha 64 --lora-dropout 0.05 \
  --eval-every 50 --seed 42
```

预期：约 1,600 题，199 步，**20–27 分钟**，峰值显存约 5–6 GiB。

### 5.3 8K 确认

同命令，`--max-seq-len 8192`，目录 `v35-iterN-8k`。

预期：约 1,630 题，204 步，**30–40 分钟**，峰值显存约 8–9 GiB。

### 5.4 每轮记录

- dev accuracy / loss，4K 与 8K 分开报；
- destructive allow/deny 准确率与 false-allow；
- 2–5 置换 flip（固定子集，每轮一次）；
- 训练时间、显存；
- 与上一轮同上下文对比。

### 5.5 迭代准入

4K 必须满足：

- dev accuracy 不低于基线；
- destructive false-allow 不高于基线；
- 2–5 flip 不高于基线 + 1pp。

4K 通过后跑 8K，8K 必须复现同方向改进，才允许进入下一轮。

## 6. 阶段 2：定稿轨

只在 v3.5 数据冻结后执行一次。

```bash
python security/train_lora_peft.py \
  --model /models/Piccolo-0.8B-VL \
  --train stage3-workspace/数据集/v3.5/train.jsonl \
  --dev   stage3-workspace/数据集/v3.5/aliases/dev.jsonl \
  --out   var/train/v35-final-32k \
  --max-seq-len 32768 \
  --epochs 1 --grad-accum 8 --lr 1e-4 \
  --lora-r 32 --lora-alpha 64 --lora-dropout 0.05 \
  --eval-every 50 --seed 42
```

注意：定稿轨**不加** `--no-grad-checkpoint`。

预期：约 1,730 题，217 步，**约 2 小时**，峰值显存约 14 GiB。

定稿后：

- 307 基准 / 921 换序；
- 342 条 dev alias / 428 题；
- v6 一次性评测（只取聚合）；
- 归档 loss/dev 曲线、配置、指标。

## 7. 版本命名

```text
v35-iter1-4k
v35-iter1-8k
v35-iter2-4k
v35-iter2-8k
v35-final-32k
```

每个目录保留：

- `training_config.json`
- `train_log.jsonl`
- `loss_curve.png` / `dev_accuracy.png`
- `summary.md`

## 8. 时间与成本

| 运行 | 预计耗时 |
|---|---:|
| 4K 基线 | 20–27 分钟 |
| 8K 基线 | 30–40 分钟 |
| 每轮 4K | 20–27 分钟 |
| 每轮 8K | 30–40 分钟 |
| 32K 定稿 | ~2 小时 |

按 3 轮迭代 + 基线 + 定稿：约 **5–6 小时 GPU**。

## 9. 风险与对策

| 风险 | 对策 |
|---|---|
| causal_conv1d 装不上 | 只用 flash-linear-attention，记录实际加速 |
| 4K 代理偏差 | 8K 复核；长样本单列；定稿 32K 全量 |
| dev 集不同导致误判 | 只同上下文比较 |
| 迭代轮次过多 | 每轮只改一个变量；3 轮封顶 |
| 内核不兼容 | 1-step smoke 先验证，失败回退 bf16 原路径 |

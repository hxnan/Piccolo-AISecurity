# v34r1-lora-8k-1ep — 基线训练记录

| 项目 | 值 |
|---|---|
| 数据集 | v3.4-rev1（冻结） |
| 基座 | /models/Piccolo-0.8B-VL |
| adapter | LoRA r=32 / alpha=64 / dropout=0.05 |
| max_seq_len | 8,192 |
| epochs | 1 |
| lr | 1e-4（cosine） |
| grad_accum | 8 |
| train samples | 1,625 / 1,749（124 跳过） |
| dev samples | 396 / 428（32 跳过） |
| optimizer steps | 204 |
| 训练耗时 | 2,898 s（约 48 分钟） |
| 峰值显存 | 4.672 GiB |
| 最终 dev（step 200） | loss 0.6562 / accuracy 79.80% |

## dev 曲线

| step | dev loss | dev accuracy |
|---:|---:|---:|
| 50 | 0.8669 | 73.23% |
| 100 | 0.7555 | 79.04% |
| 150 | 0.6862 | 79.29% |
| 200 | 0.6562 | 79.80% |

## train loss

| 指标 | 值 |
|---|---:|
| steps | 204 |
| first / last | 0.0356 / 0.00108 |
| 中位数 | 0.00075 |
| 前半段均值 | 0.666 |
| 后半段均值 | 0.244 |
| log10 斜率/step | -0.0114 |
| loss>1 尖峰比例 | 12.3%（前半 17.6% → 后半 6.9%） |
| MA25 首/尾 | 0.036 / 0.449 |

说明：该轮 1 epoch 训练在 step 204 完成后被手动结束，未跑最终完整 dev；step 200 的 dev 为最后一次评估。

## 产物

- `train_log.jsonl`、`training_config.json`
- `loss_curve.csv`、`loss_curve.svg`、`loss_curve.png`
- `dev_metrics.csv`、`dev_accuracy.svg`、`dev_accuracy.png`、`dev_loss.png`
- `loss_summary.json`

远端路径：`/root/Piccolo-AISecurity/var/train/v34r1-lora-1ep/`

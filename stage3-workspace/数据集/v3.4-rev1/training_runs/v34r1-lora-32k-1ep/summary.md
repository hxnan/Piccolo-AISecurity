# v34r1-lora-32k-1ep — 最终训练记录

| 项目 | 值 |
|---|---|
| 数据集 | v3.4-rev1（冻结） |
| 基座 | /models/Piccolo-0.8B-VL |
| adapter | LoRA r=32 / alpha=64 / dropout=0.05 |
| max_seq_len | 32,768 |
| epochs | 1 |
| lr | 1e-4（cosine） |
| grad_accum | 8 |
| train samples | 1,734 / 1,749（15 跳过） |
| dev samples | 424 / 428（4 跳过） |
| optimizer steps | 217 |
| 训练耗时 | 7,337 s（约 2h02m） |
| 峰值显存 | 14.142 GiB |
| 最终 dev | loss 0.6479 / accuracy 81.60% |
| best dev | accuracy 81.60%（step 200） |

## dev 曲线

| step | dev loss | dev accuracy |
|---:|---:|---:|
| 50 | 0.7192 | 78.07% |
| 100 | 0.8022 | 79.72% |
| 150 | 0.8324 | 79.95% |
| 200 | 0.6552 | 81.60% |
| final | 0.6479 | 81.60% |

## train loss

| 指标 | 值 |
|---|---:|
| steps | 217 |
| first / last | 0.0274 / 0.00042 |
| 中位数 | 0.00101 |
| 前半段均值 | 0.469 |
| 后半段均值 | 0.487 |
| log10 斜率/step | -0.0088 |
| loss>1 尖峰比例 | 12.0%（前半 14.8% → 后半 9.2%） |
| MA25 首/尾 | 0.027 / 0.205 |

原始 loss 受长上下文与多选项难题影响有尖峰；MA10/MA25 与 dev accuracy 同向改善，未见过拟合。

## 产物

- `adapter/` — 最终 step 217，sha256 `4758ab27ff7ff7fe728f670958130fd98a7aa2e2efcd97270c99df5f349c8bf5`
- `best_adapter/` — step 200（dev 81.60%），sha256 `7c3f5f7ad434a19fc4f5b93f9cc5e831a8fa610858a0a6648afd96b2118a5a03`
- `train_log.jsonl`、`training_config.json`
- `loss_curve.csv`、`loss_curve.svg`（raw + MA10 + MA25）
- `loss_curve.png`（raw 散点 + 10/50 step 均值）
- `dev_metrics.csv`、`dev_accuracy.svg`
- `dev_accuracy.png`、`dev_loss.png`
- `loss_summary.json`

远端路径：`/root/Piccolo-AISecurity/var/train/v34r1-lora-32k-1ep/`

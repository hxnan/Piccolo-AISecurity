# Rev1 LoRA smoke

使用 max_seq_len 8,192，传入 `--dev aliases/dev.jsonl --max-seq-len 8192`。别名 342 条记录、428 题。报告实际 dev samples 和 skips。

源版 train 1,655/1,779，跳过 124。新切分有 1749 道训练题。如全部新入 train 的样本符合长度，上限 1625 道可用。先运行 1–3 step smoke，核对运行日志，再全量训练。

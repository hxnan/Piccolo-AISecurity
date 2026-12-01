# Rev1 外部运行验证

最终切分已冻结，内部切分审计通过。下一步按 tokenizer_check_request.md 和 lora_smoke_plan.md 验证最终训练集合及当前 dev 别名在 8,192 下的真实 samples / skips。确认运行验收后开展 0.8B LoRA，训练后以 permutation_runbook.md 重跑 921 个换序。

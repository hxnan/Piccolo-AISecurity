# AISecurity

当前 AISecurity 黄金评测使用 **v6，235 条记录、242 道题**，覆盖 21 个原类别。v6 由冻结的 v5 整条移出 20 条种子记录得到，保留其余记录的原始字节、顺序和按题评分口径。评测和评分入口默认使用 v6。

- [v6 黄金评测集](ais_security_v6.jsonl)
- [v6 清单与聚合分布](ais_security_v6.manifest.json)
- [冻结 v5 原件](ais_security_v5.jsonl)及其 [历史清单](ais_security_v5.manifest.json)
- [V5 历史评测统计](历史V5评测统计.md)
- [数据集规范](数据集规范要求.md)和[种子泛化方向](../docs/superpowers/plans/2026-11-28-aisecurity-dataset-rebuild.md#种子泛化方向)
- [第三方来源与许可](THIRD_PARTY.md)

本地种子目录为 `var/aisecurity-v6-bootstrap/`。其中的 20 条记录、21 道题仅供生成侧参考，不直接作为训练接入文件。除该种子包外，生成侧只领用当前任务白名单中的规范和独立素材。v6、冻结 v5、旧译本、旧结果和退役阶段 3 产物留在各自受控范围。

v5 历史增训数据由 v5 评测题派生。引用历史结果时应说明污染及原分母。v6 是 v5 的留出子集，既往接触过 v5 的模型不会因改用 v6 而获得独立迁移证据。新训练数据仍需通过来源、切分和污染审计。

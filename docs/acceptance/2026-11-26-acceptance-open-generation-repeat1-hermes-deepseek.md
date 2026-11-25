# 开放生成 Repeat1 Hermes × DeepSeek 验收

日期：2026-11-26（Asia/Shanghai）  
类型：acceptance（评分修复、复审与正式轮验收）  
状态：30/30 槽位均有官方 VGB 评分，已验收；保留4项原生执行异常，其中2项经评分修复。

## 范围与统计

范围为 VGB 1.0.0rc1 开放生成、`skills_off`、Repeat1（内部索引0），共30项：RDKit 10项、xTB 20项。全部30项都有 `scored` 状态和官方 VGB 评分证据；整体均分为0.400960，RDKit均分0.809629，xTB均分0.196626。原始执行异常保留4项，不影响已核实的评分结果。

| 项目 | 官方评分 | 结果与处置 |
| --- | ---: | --- |
| RDKit 010 | 0.6875 | 使用已保存的 Hermes SMILES 完成 score-only 修复，VGB 硬约束通过。 |
| xTB 010 | 0.926816 | 原始 VGB 评分有效；保留 Agent 命令退出码 1 的生命周期异常。 |
| xTB 013 | 0.0000 | 原始 VGB 评分有效；候选几何结构不连通，按官方评分为0，保留 Agent 命令退出码 1。 |
| xTB 020 | 0.0000 | 使用已保存的 Hermes SMILES 完成 score-only 修复；结构身份和取代基检查通过，能量目标得分为0。 |

RDKit 010 与 xTB 020 各完成一次评分修复，未重新运行 Agent。xTB 010、013 原有官方 VGB 产物继续作为评分依据。四项原生错误均保留；没有执行 Agent 恢复，也未发起新的 provider 调用。

## 复审与验收范围

验收前后 `hai summary` 均为30/30评分。验收后 `hai audit`仍报告 xTB 010、013 两项原生 `NonZeroAgentExitCodeError` 待审；本次人工裁定确认其已存在的官方评分有效、无需恢复，不清除底层执行异常。另两项评分修复结果由对应评分账本与 VGB 产物绑定。

用时覆盖为28/30；xTB 014、015 的恢复阶段缺少可排除离线等待的完整计时证据，因此不报告整组完整用时。验收范围限于任务身份、答案与评分产物、30/30计分覆盖及异常裁定，不声明计时完整。

正式根结果已标记 `protocol_round_status=accepted`。验收标记写入前保存根结果备份；605份原生 Trial 与 per-record 证据在标记前后哈希一致。

## 本机证据

- [验收逐项核对与30项清单](../../run-artifacts/audit/open-generation-hermes-deepseek-acceptance-20261126/acceptance-checks.json)
- [验收前后统计](../../run-artifacts/audit/open-generation-hermes-deepseek-acceptance-20261126/summary-after-acceptance.json)
- [验收后 hai audit](../../run-artifacts/audit/open-generation-hermes-deepseek-acceptance-20261126/audit-after-acceptance.json)
- [四项人工评分裁定](../../run-artifacts/formal/hermes-deepseek-open-generation-repeat1/operator-review-resolution-20261126.json)
- [验收收据](../../run-artifacts/formal/hermes-deepseek-open-generation-repeat1/operator-acceptance-20261126.json)
- [验收前根结果备份](../../run-artifacts/audit/open-generation-hermes-deepseek-acceptance-20261126/results-before-acceptance.json)
- [正式根结果](../../run-artifacts/formal/hermes-deepseek-open-generation-repeat1/results.json)

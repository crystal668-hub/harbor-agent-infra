# OpenClaw × DeepSeek 开放生成 Repeat1 合并修复

日期：2026-11-26（Asia/Shanghai）  
类型：audit（恢复对账与合并核验）  
状态：已发布最终合并，30/30计分；未设置正式实验验收标记。

## 合并结果

范围为 VGB 1.0.0rc1、skills_off、repeat1，沿用原冻结条件，无新 Agent 调用或重新评分。
[最终合并](../../run-artifacts/formal/openclaw-deepseek-open-generation-repeat1-merged/results.json)
包含21个原始代表及9个恢复代表，RDKit 10/10、xTB 20/20均有官方评分。整体49.37分，
RDKit 84.44、xTB 31.84；入选代表执行错误与取消均为0，token及Trial计时覆盖30/30。
当前代表Trial生命周期均时为RDKit 3.32分钟、xTB 12.55分钟，不累计被替代尝试。

| xTB任务 | 入选尝试 | 官方分数 | 累计工程恢复次数 |
| --- | --- | ---: | ---: |
| 017 | 原目录续跑产生的第二次原生Trial | 0.000000 | 2 |
| 018 | 原目录续跑产生的第二次原生Trial | 0.710417 | 2 |
| 019 | 首次恢复 | 0.000000 | 1 |
| 020 | 第二次恢复 | 1.000000 | 2 |

## 对账与保留规则

017、018第一次恢复已有父会话和离线官方评分，但没有持久化原生Trial UUID。
用户明确授权在身份无法找回后重派，并保留第一次证据、选择第二次成功结果。
新增合并专用`interrupted-recovery.v1`校验：原槽位、第二次结果UUID／哈希、旧配置、
人工授权、两次额度账本及完整证据文件哈希一致才允许合并。首次记录保持无UUID，
单列为`interrupted_attempts`并归档；没有伪造原生结果或把第二次标成第一次。
017采用第二次的0分，不选择第一次较高的已保存评分。

020第二次批准已更正为绑定首次恢复失败Trial，原始槽位锚点不变；更正前清单、Job元数据和
控制账本已备份，账本保留历史批准并追加更正证据。首次provider额度错误按既有人工授权
判为工程失败，第二次正常评分入选。未更改原生Trial、Verifier或会话内容。

batch1的`recovery-result.json`已按9项终态重建，但该目录包含viewer复制结果。
正式合并使用互不重复的对账输入，分别保存首次原生尝试、017／018续跑尝试及020第二次尝试。
原批次与viewer副本保留；它们不作为重复样本计入合并。

## 已执行核验与边界

- 非集成回归1095项通过、109项集成测试未执行；其中合并测试130项通过。
- 新增测试覆盖证据篡改、授权缺失、配置漂移、额度不连续／超额、目录越界、
  已有原生身份、重复尝试及有效原始结果保护；未放宽其他合并门禁。
- `hai merge`预览0冲突，正式发布成功；`hai summary`为30/30计分，`hai audit`为0待审／待恢复项。
- 通过真实viewer应用API核验单个代表Job和30个Trial；017–020代表UUID及分数与选定原件一致。
- 合并前后输入文件集合哈希一致；中断证据在最终快照内逐项哈希复核通过，020首次失败仍在历史中。
- 核验覆盖本轮合并与实现回归，不代表已部署到其他环境；没有自动设置`protocol_round_status=accepted`。

本机证据（Git忽略）：[来源修正收据](../../run-artifacts/audit/openclaw-deepseek-orphan-scoring-20261126/merge-reconciliation/receipt.json)、
[合并预览](../../run-artifacts/audit/openclaw-deepseek-orphan-scoring-20261126/merge-reconciliation/merge-preview.json)、
[最终核验](../../run-artifacts/audit/openclaw-deepseek-orphan-scoring-20261126/merge-reconciliation/final-checks.json)、
[summary](../../run-artifacts/audit/openclaw-deepseek-orphan-scoring-20261126/merge-reconciliation/merged-summary.json)、
[audit](../../run-artifacts/audit/openclaw-deepseek-orphan-scoring-20261126/merge-reconciliation/merged-audit.json)。

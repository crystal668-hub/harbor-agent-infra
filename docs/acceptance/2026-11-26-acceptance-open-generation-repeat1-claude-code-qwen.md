# 开放生成 Repeat1 Claude Code × Qwen 2h 验收

日期：2026-11-26（Asia/Shanghai）  
类型：acceptance（原始轮逐项核验与正式验收）  
状态：已验收；30/30计分，保留19项正常Agent超时协议零分及原生执行错误。

## 范围与结果

范围为VGB 1.0.0rc1开放生成、`skills_off`、repeat1（内部索引0），以[原始2h轮](../../run-artifacts/formal/claude-code-qwen-open-generation-repeat1/results.json)为代表；Agent预算7200秒、Verifier预算180秒。本次未发起加时补跑或重新评分。

| Track | 计分覆盖 | 均分（百分制） | 平均input＋output tokens / slot | 平均Trial用时（分钟/slot） |
| --- | ---: | ---: | ---: | ---: |
| RDKit | 10/10 | 85.86 | 2,837,888（10/10） | 36.29（10/10） |
| xTB | 20/20 | 8.29 | 7,843,534（20/20） | 115.45（20/20） |

整体均分34.15。token取入选原生Trial的input＋output，不重复累加cache；用时为Trial生命周期，包含setup／Verifier，不累计其他尝试。

## 验收核对

- 冻结协议及30个唯一slot、任务身份、`skills_off`和repeat索引逐项一致；根记录、per-record及原生Trial UUID逐项匹配。全部任务的Agent／Verifier预算分别为7200／180秒。
- 11项正常完成且官方VGB评分与原生reward一致；19项达到Agent 2h预算后保留 `AgentTimeoutError`，按既有协议计零。其中RDKit 1项、xTB 18项；各项原生Agent阶段计时至少7190秒。原生错误不因验收清除，也不把协议零分称为官方Verifier评分。
- xTB 017的超时原生Trial没有Verifier reward，依照已有 `protocol_zero` 领域结果计0；不将缺失的原生reward改写为官方评分。19项超时记录的历史 `track` 字段为完整任务名，本次按冻结任务身份拆分track并与 `hai summary` 交叉核验，未改写原生记录。
- 各track得分、token及Trial用时覆盖完整并与summary一致。验收前后 `hai audit` 均退出0，0项待审／可替代／批准恢复；验收前后summary一致。
- 用户授权正式验收；仅原始轮根 `results.json` 新增 `protocol_round_status=accepted`。验收前逐字节备份，收据绑定新旧结果SHA-256；763份受保护文件在写入前后哈希一致。本次未调用provider、重跑Agent或Verifier，也未启动超时补跑。已运行的其他Qwen队列不属于本次验收范围。

## 本机证据

[逐项核验](../../run-artifacts/audit/open-generation-claude-code-qwen-acceptance-20261126/acceptance-checks.json)、
[验收前audit](../../run-artifacts/audit/open-generation-claude-code-qwen-acceptance-20261126/audit-before.json)、
[验收后audit](../../run-artifacts/audit/open-generation-claude-code-qwen-acceptance-20261126/audit-after.json)、
[summary](../../run-artifacts/audit/open-generation-claude-code-qwen-acceptance-20261126/summary-after.json)、
[根结果备份](../../run-artifacts/audit/open-generation-claude-code-qwen-acceptance-20261126/results-before-acceptance.json)、
[验收收据](../../run-artifacts/formal/claude-code-qwen-open-generation-repeat1/operator-acceptance-20261126.json)。

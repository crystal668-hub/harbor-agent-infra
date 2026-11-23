# 开放生成 Repeat1 Claude Code × Claude／GPT 验收

日期：2026-11-23（Asia/Shanghai）
类型：acceptance（正式原始轮审核与计分结案）
状态：两组均已验收，各30/30计分；Claude保留1项正常Agent超时协议零分与原生执行错误，GPT无执行错误。

## 范围与结果

范围为VGB 1.0.0rc1开放生成、skills_off、Repeat1（内部索引0），采用各组原始run作为正式代表。Agent时限7200秒、Verifier时限180秒；无恢复合并、加时替代或重新评分。

Claude于2026-11-23 06:21:24、GPT于2026-11-23 09:40:03（均为上海时间）结束，进程退出码均为0。

| 模型 | Track | 计分覆盖 | 均分（百分制） | 平均input+output tokens / slot | 平均Trial用时（分钟/slot） |
| --- | --- | ---: | ---: | ---: | ---: |
| Claude | RDKit | 10/10 | 95.75 | 69,463（10/10） | 0.55（10/10） |
| Claude | xTB | 20/20 | 82.97 | 1,889,126（20/20） | 52.51（20/20） |
| GPT | RDKit | 10/10 | 95.81 | 196,809（10/10） | 2.20（10/10） |
| GPT | xTB | 20/20 | 92.15 | 3,075,381（20/20） | 18.54（20/20） |

## 审计与验收边界

- 两组分别执行验收前、验收后hai audit，四次命令均退出0；均为0个待恢复slot、0个待审项、0个批准恢复项。
- 每组的冻结协议、完整任务清单、30个唯一slot、原生Trial UUID和根记录一一对应；全部skills_off、repeat_index=0，Job已结束且无取消。根记录与per-record逐项一致，Trial reward、VGB evaluation产物及有效根分数数值一致。
- Claude有29项正常完成，xTB 014达到7200秒AgentTimeoutError；原生failed状态和有效代表的protocol_zero来源保留，按协议计0，不将协议零分表述成正常完成。GPT的30项均正常完成，无执行异常。
- token统计仅取每个入选代表原生agent_result的input+output，不重复加cache；覆盖均为30/30。用时沿用现有台账的Trial生命周期时长口径，覆盖均为30/30；不替换为Agent阶段时长，不累计其他尝试。
- 用户已批准在核验无待处理问题后验收；两组根结果仅新增protocol_round_status=accepted。验收前根结果已逐字节备份，用户裁定收据绑定新旧结果哈希。每组90份原生Trial、Verifier及per-record文件的集合哈希在写入前后相等，protocol、slots、run-manifest也未改写。
- 本次无Agent重跑、provider调用或Verifier重评，不触碰正在执行的Qwen组，不自动验收后续组合。

## 本机证据

- Claude：[原审计](../../run-artifacts/audit/open-generation-repeat1-claude-code-anthropic-20261123/audit.json)、[逐项核验](../../run-artifacts/audit/open-generation-repeat1-claude-code-anthropic-20261123/acceptance-checks.json)、[summary](../../run-artifacts/audit/open-generation-repeat1-claude-code-anthropic-20261123/summary.json)、[验收后审计](../../run-artifacts/audit/open-generation-repeat1-claude-code-anthropic-20261123/audit-after-acceptance.json)、[结果备份](../../run-artifacts/audit/open-generation-repeat1-claude-code-anthropic-20261123/results-before-acceptance.json)、[用户裁定收据](../../run-artifacts/formal/claude-code-anthropic-open-generation-repeat1/operator-acceptance-20261123.json)。
- GPT：[原审计](../../run-artifacts/audit/open-generation-repeat1-claude-code-openai-20261123/audit.json)、[逐项核验](../../run-artifacts/audit/open-generation-repeat1-claude-code-openai-20261123/acceptance-checks.json)、[summary](../../run-artifacts/audit/open-generation-repeat1-claude-code-openai-20261123/summary.json)、[验收后审计](../../run-artifacts/audit/open-generation-repeat1-claude-code-openai-20261123/audit-after-acceptance.json)、[结果备份](../../run-artifacts/audit/open-generation-repeat1-claude-code-openai-20261123/results-before-acceptance.json)、[用户裁定收据](../../run-artifacts/formal/claude-code-openai-open-generation-repeat1/operator-acceptance-20261123.json)。

分轨成绩与状态见[结果台账](../experiments/formal-experiment-results.md#22-repeat-1)。

# 开放生成 Repeat1 Codex × GPT／Claude 验收

日期：2026-11-24（Asia/Shanghai）
类型：acceptance（最终统计与正式验收）
状态：两组已验收，各30/30计分；GPT无执行错误，Claude保留RDKit 010一项原生执行错误及人工能力零分。

## 范围与最终统计

范围为VGB 1.0.0rc1开放生成、skills_off、repeat1（内部索引0）。GPT采用原始`codex-openai-open-generation-repeat1`；Claude采用`codex-anthropic-open-generation-repeat1-merged`，由28个原始代表、xTB 010的batch1成功代表及RDKit 010的batch2人工能力零分构成。两组Agent 7200秒、Verifier 180秒；没有12h加时或条件变更。

| 模型 | Track | 计分覆盖 | 均分（百分制） | 平均input+output tokens / slot（覆盖） | 平均Trial用时（分钟/slot；覆盖） |
| --- | --- | ---: | ---: | ---: | ---: |
| GPT | RDKit | 10/10 | 95.86 | 175,804（10/10） | 2.15（10/10） |
| GPT | xTB | 20/20 | 98.48 | 2,344,444（20/20） | 12.21（20/20） |
| Claude | RDKit | 10/10 | 87.37 | 44,778（10/10） | 0.83（10/10） |
| Claude | xTB | 20/20 | 85.03 | 770,219（20/20） | 28.41（20/20） |

得分按hai summary分轨均分乘100，四舍五入显示两位小数；token为最终入选代表原生agent_result的input+output，input中的cache不重复累加，按既有格式保留整数（Claude RDKit精确均值44,778.5，显示采用Python默认舍入）。用时取最终代表Trial从started_at至finished_at的生命周期时长，包含setup／Verifier，不是Agent阶段时长，也不累加被替代尝试。完整精度与覆盖数保存在本机summary及acceptance-checks.json。

## 验收核对

- 两组均核对冻结协议、30个唯一slot、10个RDKit及20个xTB任务，全部skills_off、repeat_index=0。最终根记录、per-record记录、原生Trial UUID／内容及任务身份逐项一致。
- 60个最终代表均具有有效评分；GPT为30项官方VGB评分，Claude为29项官方VGB评分和1项operator_capability_zero。有效domain与最终reward一致；官方项另与Verifier产物交叉核对。取消均为0，原始错误不因验收清除。
- Claude的RDKit 010在两次获批工程恢复后仍为空回答，按用户“额度耗尽仍空则能力错误计0”的条件裁定。最后一次恢复额度为2/2，后续不再派发。该0是人工裁定，不冒充官方VGB评分；根因未确证为安全拒答。xTB 010采用batch1正常完成、官方得分1.0的代表。全部尝试与裁定依据见[恢复审计](../audit/2026-11-24-audit-codex-claude-open-generation-recovery.md)。
- 逐项核对最终物化任务均为Agent 7200秒、Verifier 180秒；两组每轨token与Trial计时覆盖完整，重新计算的均分及计时总和与hai summary一致。
- 两组验收前后分别执行hai audit，四次均退出0，0项待审、0项可替代、0项批准恢复。audit仅生成建议，不以其返回0代替以上逐项核验。
- 在两组均通过核验后，仅向各自最终代表根results.json新增protocol_round_status=accepted。GPT原始代表已验收；Claude只标记合并代表，其原始轮及恢复批次不独立计作验收组。
- 验收前results.json逐字节备份，人工验收收据记录新旧结果SHA-256。GPT保护218份文件，Claude保护745份（含合并代表、原始轮及两次恢复的原生结果／日志／per-record／冻结及授权证据），验收前后集合哈希相同；protocol、slots、run-manifest未修改。本次未调用provider、重跑Agent或Verifier，不新增恢复，不验收其他组合。

## 本机证据

全部证据被Git忽略，版本库仅登记聚合统计与验收边界：

- GPT：[逐项核验](../../run-artifacts/audit/open-generation-codex-final-acceptance-20261124/codex-openai-open-generation-repeat1/acceptance-checks.json)、[summary](../../run-artifacts/audit/open-generation-codex-final-acceptance-20261124/codex-openai-open-generation-repeat1/summary.json)、[验收前audit](../../run-artifacts/audit/open-generation-codex-final-acceptance-20261124/codex-openai-open-generation-repeat1/audit-before.json)、[验收后audit](../../run-artifacts/audit/open-generation-codex-final-acceptance-20261124/codex-openai-open-generation-repeat1/audit-after.json)、[结果备份](../../run-artifacts/audit/open-generation-codex-final-acceptance-20261124/codex-openai-open-generation-repeat1/results-before-acceptance.json)、[验收收据](../../run-artifacts/formal/codex-openai-open-generation-repeat1/operator-acceptance-20261124.json)。
- Claude：[逐项核验](../../run-artifacts/audit/open-generation-codex-final-acceptance-20261124/codex-anthropic-open-generation-repeat1-merged/acceptance-checks.json)、[summary](../../run-artifacts/audit/open-generation-codex-final-acceptance-20261124/codex-anthropic-open-generation-repeat1-merged/summary.json)、[验收前audit](../../run-artifacts/audit/open-generation-codex-final-acceptance-20261124/codex-anthropic-open-generation-repeat1-merged/audit-before.json)、[验收后audit](../../run-artifacts/audit/open-generation-codex-final-acceptance-20261124/codex-anthropic-open-generation-repeat1-merged/audit-after.json)、[结果备份](../../run-artifacts/audit/open-generation-codex-final-acceptance-20261124/codex-anthropic-open-generation-repeat1-merged/results-before-acceptance.json)、[验收收据](../../run-artifacts/formal/codex-anthropic-open-generation-repeat1-merged/operator-acceptance-20261124.json)。

开放生成repeat1正式验收进度由3/16更新为5/16。Claude Code × Qwen继续保持已结束待验收；其余10组合及repeat2/3未启动，Codex × DeepSeek仍按用户安排延期。

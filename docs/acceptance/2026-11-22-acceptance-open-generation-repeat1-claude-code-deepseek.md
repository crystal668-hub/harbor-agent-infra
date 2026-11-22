# 开放生成 Repeat1 Claude Code × DeepSeek 验收

日期：2026-11-22（Asia/Shanghai）
类型：acceptance（正式原始轮审核与计分结案）
状态：已验收；30/30个唯一slot计分，保留2项Agent超时原生执行错误和协议零分。

## 范围与结果

范围为VGB 1.0.0rc1开放生成、skills_off、Repeat1（内部索引0），代表为原始快照claude-code-deepseek-open-generation-repeat1。运行于2026-11-22 20:33:55（上海）结束，RDKit 10题、xTB 20题；Agent时限7200秒、Verifier时限180秒。没有恢复合并或加时替代。

| Track | 计分覆盖 | 正常完成 | 超时协议零分 | 均分（百分制） | 平均input+output tokens / slot | 平均Trial用时（分钟/slot） |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| RDKit | 10/10 | 10 | 0 | 81.12 | 380,862（10/10） | 8.28（10/10） |
| xTB | 20/20 | 18 | 2 | 22.22 | 1,157,721（20/20） | 28.17（20/20） |

## 核验与裁定

- 冻结协议、锁定任务清单、slots和根结果一一对应：30个唯一slot，全部属于skills_off且repeat_index为0。Job已结束，30个Trial中28个正常完成、2个原生执行失败，无取消。
- 30份根记录与per-record逐条一致；逐项核对30份原生Trial reward、30份VGB evaluation产物及根分数，数值一致。30条token和Trial计时均有效；分轨均分与hai summary一致，90份原生及逐条证据文件的集合哈希已保存。
- xTB 014、015均因7200秒AgentTimeoutError保留failed生命周期；两条代表的score_source为protocol_zero、得分为0。即使原生Verifier目录有零分产物，正式代表仍按协议零分标注，不将30/30计分解释为30条正常完成。
- 验收前后hai audit均为0个待恢复slot、0个批准项；这不清除上述2条执行错误。用户批准本组验收后，根结果新增protocol_round_status=accepted。验收前结果已逐字节备份，收据绑定源结果及证据哈希；原生Trial、Verifier与per-record未改写，没有Agent重跑、provider调用或Verifier重评。

证据：[冻结协议](../../run-artifacts/formal/claude-code-deepseek-open-generation-repeat1/protocol.json)、[已验收根结果](../../run-artifacts/formal/claude-code-deepseek-open-generation-repeat1/results.json)、[逐项核验](../../run-artifacts/audit/open-generation-repeat1-claude-code-deepseek-20261122/acceptance-checks.json)、[summary](../../run-artifacts/audit/open-generation-repeat1-claude-code-deepseek-20261122/summary.json)、[原审计](../../run-artifacts/audit/open-generation-repeat1-claude-code-deepseek-20261122/claude-code-deepseek-open-generation-repeat1-audit.json)、[验收后审计](../../run-artifacts/audit/open-generation-repeat1-claude-code-deepseek-20261122/audit-after-acceptance.json)、[验收前备份](../../run-artifacts/audit/open-generation-repeat1-claude-code-deepseek-20261122/results-before-acceptance.json)、[用户裁定收据](../../run-artifacts/formal/claude-code-deepseek-open-generation-repeat1/operator-acceptance-20261122.json)。

本次验收仅覆盖此一原始run；不代表开放生成其余15个repeat1组合或repeat2/3已经启动、计分或验收。

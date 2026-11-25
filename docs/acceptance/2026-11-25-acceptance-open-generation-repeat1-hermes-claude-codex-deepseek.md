# 开放生成 Repeat1 Hermes × Claude／Codex × DeepSeek 验收

日期：2026-11-25（Asia/Shanghai）
类型：acceptance（恢复审核、正式合并与最终验收）
状态：两组均已验收，各30/30计分；Hermes × Claude保留xTB 020一项正常超时协议零分与原生执行错误，Codex × DeepSeek最终代表无执行错误。

## 范围与最终统计

范围为VGB 1.0.0rc1开放生成、skills_off、repeat1（内部索引0），Agent 7200秒、Verifier 180秒。Hermes × Claude采用原始轮；Codex × DeepSeek采用`codex-deepseek-open-generation-repeat1-merged`，由29项原始代表及xTB 001的batch1成功代表构成。没有加时、任务／模型／provider／镜像条件变更，本次未启动其余队列组。

| 组合 | Track | 计分覆盖 | 均分（百分制） | 平均input+output tokens / slot（覆盖） | 平均Trial用时（分钟/slot；覆盖） |
| --- | --- | ---: | ---: | ---: | ---: |
| Hermes × Claude | RDKit | 10/10 | 95.80 | 53,822（10/10） | 1.47（10/10） |
| Hermes × Claude | xTB | 20/20 | 82.97 | 1,418,757（20/20） | 42.98（20/20） |
| Codex × DeepSeek | RDKit | 10/10 | 87.59 | 184,921（10/10） | 3.03（10/10） |
| Codex × DeepSeek | xTB | 20/20 | 35.14 | 1,339,752（20/20） | 22.58（20/20） |

得分为hai summary分轨均分乘100；token只取最终入选原生Trial的input+output，cache不重复相加；用时为最终代表Trial生命周期，包含setup／Verifier，不是Agent阶段时长。覆盖两组均为30/30，不把被替代尝试累加到每题平均；整数显示沿用Python默认舍入（Hermes RDKit精确token均值53,821.5）。

## 恢复与验收证据

- Codex × DeepSeek原始xTB 001因HTTP 429重试耗尽而无有效评分，用户已批准工程恢复。batch1完成、无执行异常，官方VGB得分1.0；恢复audit退出0，无待审或可替代／批准slot。入选恢复Trial为`556bca2b-d93c-4ba2-8dee-daff7d95820f`。合并dry-run无冲突，正式merge仅选入该slot；原始失败与批准证据保留，未擅自消费第2次额度。
- 两组逐项核对冻结协议、30个唯一slot、RDKit 10题／xTB 20题、skills_off、repeat_index=0；根记录、per-record、原生Trial UUID／内容及任务名一致。最终物化任务均为Agent 7200秒、Verifier 180秒，无取消。
- Hermes × Claude为29项官方评分和xTB 020正常AgentTimeoutError协议零分；该项7200秒预算证据、failed生命周期及原生错误保留，不把protocol_zero冒充官方评分。Codex × DeepSeek最终30项均为官方VGB评分，无执行错误；有效domain、reward及官方Verifier产物逐项一致。
- 分轨得分、input+output token及Trial时长重新计算，并与hai summary均分、时长总和及覆盖数交叉核验。两组验收前后各执行hai audit，四次均退出0、0项待审／可替代／批准恢复。
- 用户授权核验通过后验收；仅Hermes原始代表和Codex合并代表根results.json新增protocol_round_status=accepted。结果写入前逐字节备份，收据绑定新旧结果SHA-256。Codex原始轮与恢复批次不单独增加验收组数。
- Hermes保护217份原生结果／日志／per-record／冻结文件，Codex保护701份（含最终合并、原始及恢复源证据），验收前后集合哈希一致。原始条件、失败及恢复历史不改写。本次未调用provider、重跑Agent或Verifier，不新增恢复、不启动Hermes × DeepSeek／GPT。

## 本机证据

- Hermes × Claude：[逐项核验](../../run-artifacts/audit/open-generation-hermes-claude-codex-deepseek-acceptance-20261125/hermes-anthropic-open-generation-repeat1/acceptance-checks.json)、[summary](../../run-artifacts/audit/open-generation-hermes-claude-codex-deepseek-acceptance-20261125/hermes-anthropic-open-generation-repeat1/summary.json)、[验收前audit](../../run-artifacts/audit/open-generation-hermes-claude-codex-deepseek-acceptance-20261125/hermes-anthropic-open-generation-repeat1/audit-before.json)、[验收后audit](../../run-artifacts/audit/open-generation-hermes-claude-codex-deepseek-acceptance-20261125/hermes-anthropic-open-generation-repeat1/audit-after.json)、[结果备份](../../run-artifacts/audit/open-generation-hermes-claude-codex-deepseek-acceptance-20261125/hermes-anthropic-open-generation-repeat1/results-before-acceptance.json)、[验收收据](../../run-artifacts/formal/hermes-anthropic-open-generation-repeat1/operator-acceptance-20261125.json)。
- Codex × DeepSeek：[逐项核验](../../run-artifacts/audit/open-generation-hermes-claude-codex-deepseek-acceptance-20261125/codex-deepseek-open-generation-repeat1-merged/acceptance-checks.json)、[summary](../../run-artifacts/audit/open-generation-hermes-claude-codex-deepseek-acceptance-20261125/codex-deepseek-open-generation-repeat1-merged/summary.json)、[验收前audit](../../run-artifacts/audit/open-generation-hermes-claude-codex-deepseek-acceptance-20261125/codex-deepseek-open-generation-repeat1-merged/audit-before.json)、[验收后audit](../../run-artifacts/audit/open-generation-hermes-claude-codex-deepseek-acceptance-20261125/codex-deepseek-open-generation-repeat1-merged/audit-after.json)、[结果备份](../../run-artifacts/audit/open-generation-hermes-claude-codex-deepseek-acceptance-20261125/codex-deepseek-open-generation-repeat1-merged/results-before-acceptance.json)、[验收收据](../../run-artifacts/formal/codex-deepseek-open-generation-repeat1-merged/operator-acceptance-20261125.json)。

恢复批次的[批准与源哈希](../../run-artifacts/audit/open-generation-codex-deepseek-recovery-20261125/authorization.json)及[batch1审计](../../run-artifacts/audit/open-generation-codex-deepseek-recovery-20261125/batch1-post-audit.json)保存在本机忽略目录，不将评分私有数据或凭据纳入Git。

开放生成repeat1已验收由5/16更新为7/16，原始轮已结束8/16；Claude Code × Qwen仍为已结束待验收，Hermes × DeepSeek／GPT仍未启动。原四组队列的停止记录保持为历史证据，不因验收自动重启。

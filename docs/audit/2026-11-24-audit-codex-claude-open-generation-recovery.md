# Codex × Claude 开放生成恢复复核与空回答诊断

日期：2026-11-24（Asia/Shanghai）
类型：audit（恢复结果与协议转换诊断）
状态：batch2仍为空回答且恢复额度2/2耗尽，已按用户条件裁定能力零分；合并快照30/30计分、audit无待处理项，后续已按用户授权正式验收（见文末）。

## 恢复结果

范围为开放生成repeat1、skills_off、Codex × Claude，两项均为第1次获批工程恢复。保持原Agent 7200秒、Verifier 180秒及固定镜像条件；本次仅执行audit、合并dry-run、静态核对和无provider调用的合成转换探测。

| 任务 | 原始Trial的Agent用时 | batch1 Agent用时 | batch1结果 |
| --- | ---: | ---: | --- |
| RDKit 010 | 11.023秒 | 11.425秒 | VgbVerifierError；无评分，待审 |
| xTB 010 | 241.533秒 | 1071.045秒 | 正常完成，官方VGB得分1.0，无执行异常 |

恢复目录hai audit退出0：1项pending_review、0项可替代、0项批准。审计另存batch1-post-audit.json，恢复根recovery-manifest.json保留派发时批准清单；没有把本次审计覆盖到恢复授权历史。合并dry-run无冲突，选择xTB恢复作为有效代表，RDKit恢复为scoring_pending；两项substitution_count均为1，尚余1次工程替代额度，但不得复用batch1批准自动派发。

## RDKit 010为何再次没有答案

原始与恢复两次均先出现WebSocket 403并回退HTTP，然后产生空agent_message、turn.completed。原生会话的assistant output_text也是空串，task_complete.last_agent_message为null；两次均为input 15291、output 0，未进行工具调用。错误发生在评分器读取空回答时，而非化学评分超时；ATIF转换没有漏掉一份实际存在的非空原生答案。恢复会话对应上海时间19:53:41—19:53:52。

这说明问题在Codex接收的回答或其上游转换链，不能仅凭两次空输出来区分provider、网关、LiteLLM转换及Codex对响应的处理。两次输入计数相同仅表明计数一致，不足以证明请求全部字段逐字节相同。403不是充分根因：同组成功Trial也有相同回退，且两次失败都走到了turn.completed。

## 是否为模型安全拒答

**目前未证实，但协议转换存在丢失拒答文本的可能。** 已保存的Codex会话没有非空拒答、refusal、content_filter或原生安全异常；这不能反证上游没有拦截，因为桥接日志没有保留原始Chat响应体、finish_reason和流式终态字段。应区分模型自行拒答、provider／网关过滤、转换丢字段和普通空响应，不将它们统称模型安全拒答。

当前桥接对Claude使用LiteLLM的Chat Completions→Responses转换。本机LiteLLM 1.102.1中消息转换读取message.content，未转出独立refusal字段。使用当前流式转换器执行6个离线合成用例，content=null、refusal为合成标记或null，分别搭配finish_reason=stop/content_filter/refusal：

- refusal合成标记在三种结束原因下均未保留，输出文本为空。
- finish_reason=stop转换为response.completed且response.status=completed；content_filter/refusal则仍使用response.completed事件，但内层response.status=incomplete。
- 普通空响应和仅refusal字段的拒答都可能在可见文本层表现为空。原始运行未保存这些SSE终态字段，因此不能用此合成结果倒推当时的真实结束原因。

合成探测只证明转换行为，不是同题provider复现，也未调用provider或重跑任务。同模型Claude Code在该题原始轮已正常完成，官方分数0.6875；这削弱“该题必然拒答”的解释，但不同harness的系统提示、工具和协议不同，不能排除特定上下文触发拦截。

下一步诊断需要获取这两次请求的provider／网关侧结束原因、refusal及响应内容是否为空的元数据，或另行授权一项留存转换前后元数据的受控探测。没有这些证据前，RDKit恢复保持pending_review，不改判安全拒答或能力零分，不自动使用最后一次恢复额度。

## 证据

本机忽略目录中的[原始及恢复结果与日志哈希](../../run-artifacts/audit/open-generation-codex-claude-recovery-20261124/batch1-review-evidence.json)、[恢复审计](../../run-artifacts/audit/open-generation-codex-claude-recovery-20261124/batch1-post-audit.json)、[合并预览](../../run-artifacts/audit/open-generation-codex-claude-recovery-20261124/batch1-merge-preview.json)、[离线探测脚本](../../run-artifacts/audit/open-generation-codex-claude-recovery-20261124/refusal-conversion-probe.py)及[六用例事件输出](../../run-artifacts/audit/open-generation-codex-claude-recovery-20261124/refusal-conversion-probe.json)。仅将聚合结果及诊断边界写入文档，不纳入私有评分数据或凭据。

## 后续批准：RDKit 010最后一次恢复

2026-11-24用户将batch1的RDKit 010再次判为工程错误，批准第2次恢复；同时明确若第2次仍为空回答且已耗尽两次恢复额度，则改按能力失败计0，不再恢复。这是对当前失败的新裁定与后续条件授权，不改变上方安全拒答未证实的诊断结论。

batch2仅派发RDKit 010，xTB 010的成功结果保留；Agent 7200秒、Verifier 180秒、模型／镜像／输入不变。dry-run通过，批准绑定batch1 Trial及结果、条件、日志哈希，budget_used=1、next_ordinal=2。为定位原始冻结Job，本机恢复配置仅将run.output_dir指向原始正式目录，不改变实际任务条件；配置变更及哈希保存在证据目录。

[最终恢复批准及条件授权](../../run-artifacts/audit/open-generation-codex-claude-recovery-20261124/batch2/authorization.json)、[启动记录](../../run-artifacts/audit/open-generation-codex-claude-recovery-20261124/batch2/launch.json)。本节启动状态不预记为再次空回答或恢复成功，需终态核实后才能应用计零条件。

## batch2终态与条件裁定应用

2026-11-24 20:32:59（上海），最后一次RDKit 010恢复结束，Trial 8760e98d-5233-4885-8129-ee0339b286d7仍为VgbVerifierError。原生会话再次记录空assistant output_text及task_complete，input 15291、output 0，无工具调用；共享工程替代账本确认ordinal 1、2均已完成派发，恢复额度2/2耗尽。按上述用户条件授权写入operator-scoring-disposition.json，category=capability、score=0、further_reruns_allowed=false，绑定当前Trial、评分证据与原日志哈希。此为人工能力零分，不冒充官方VGB评分，也不宣称安全拒答根因已证实。

`hai merge`发布`codex-anthropic-open-generation-repeat1-merged`：28个原始代表＋xTB 010的batch1成功代表＋RDKit 010的batch2人工零分代表，共30/30计分。RDKit／xTB均分分别87.37／85.03；token与Trial计时均覆盖30/30。原生RDKit执行错误仍保留1项，原始轮与两次恢复的全部历史证据保留；新增裁定及合并后源Trial／日志／Verifier文件哈希复核不变。没有运行第3次恢复。

合并预览无冲突；batch2裁定后audit与merged audit均退出0、0项待审／可替代／批准恢复。尚未写入protocol_round_status=accepted，不将合并结案视作正式验收。证据：[条件裁定及额度](../../run-artifacts/audit/open-generation-codex-claude-recovery-20261124/batch2/terminal-disposition.json)、[合并预览](../../run-artifacts/audit/open-generation-codex-claude-recovery-20261124/batch2/merge-preview.json)、[合并后audit](../../run-artifacts/audit/open-generation-codex-claude-recovery-20261124/batch2/merged-audit.json)、[summary](../../run-artifacts/audit/open-generation-codex-claude-recovery-20261124/batch2/merged-summary.json)。上方“待审／未合并”均为此前快照，最终状态以本节为准。

2026-11-24后续验收：用户授权完成Codex × GPT／Claude最终统计与验收；Claude最终合并代表已新增protocol_round_status=accepted，原始轮、恢复批次及本审计历史快照保持不变。最终分轨统计、逐项核验、源证据保护哈希及验收收据见[正式验收记录](../acceptance/2026-11-24-acceptance-open-generation-repeat1-codex-gpt-claude.md)。

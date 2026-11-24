# Codex × Claude 开放生成恢复复核与空回答诊断

日期：2026-11-24（Asia/Shanghai）
类型：audit（恢复结果与协议转换诊断）
状态：batch1已结束；xTB 010恢复有效，RDKit 010再次空回答待审。未发布合并快照、未验收、未批准或启动batch2。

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

# Repeat3 超时加时轮准备

日期：2026-11-19（Asia/Shanghai）
类型：plan
状态：2026-11-22已正式合并并验收；38/38候选评分完成，最终16组1120/1120计分，台账表格已登记。

2026-11-22 退役更新：本轮已结案，临时续跑监测、尝试重置队列和单slot等待脚本及其专属测试
已按用户批准移除；不再提供这些自动接续入口。后续加时操作遵循[加时补跑手册](../TIMEOUT-RERUN-GUIDE.md)，
按明确批准范围人工预检和派发。下文保留当时的进程、批准、归档和执行记录，历史结果及重置证据不变。

## 范围与统计

范围为VGB 1.0.0rc1性质计算、Repeat3内部索引2、`skills_off`。
从正式轮16组1120个已验收代表逐项核对原生终态、任务预算及Agent执行时钟，
仅选正常7200秒`AgentTimeoutError`：38项（Advanced 24、Basic 14），涉及7个组合。
其余9个组合零候选，不另起Job。每个组合仅选一个最终快照：Codex × DeepSeek及
OpenClaw四组使用merged，其他11组使用已验收原轮目录；未选入的历史失败尝试不重复计数。

A表示Advanced，B表示Basic；表中编号对应当前19题/51题任务集。

| Harness | Model | 超时数 | 任务 |
| --- | --- | ---: | --- |
| Claude Code | DeepSeek | 3 | A007、A017、B029 |
| Claude Code | GPT | 0 | — |
| Claude Code | Claude | 1 | A006 |
| Claude Code | Qwen | 12 | A006、A007、A011、A014、A016、A018；B002、B013、B014、B029、B032、B039 |
| Codex | DeepSeek | 0 | — |
| Codex | GPT | 0 | — |
| Codex | Claude | 0 | — |
| Codex | Qwen | 10 | A006、A007、A011、A015、A016、A018、A019；B018、B029、B031 |
| Hermes | DeepSeek | 0 | — |
| Hermes | GPT | 0 | — |
| Hermes | Claude | 0 | — |
| Hermes | Qwen | 7 | A001、A007、A012；B013、B014、B018、B044 |
| OpenClaw | DeepSeek | 0 | — |
| OpenClaw | GPT | 0 | — |
| OpenClaw | Claude | 2 | A006、A011 |
| OpenClaw | Qwen | 3 | A012、A016、A019 |
| 合计 |  | 38 | Advanced 24；Basic 14 |

OpenClaw × Qwen A016、A019来自首轮恢复的最终代表，仍是本轮同一slot。
Claude A018的120秒模型空闲超时最终人工能力零分、Qwen A006的压缩超时官方零分、
非零退出但已评分项及其他工程/评分故障均不是正常7200秒超时，不入选本加时清单。
已有正式评分及能力零分继续保留；加时发布使用独立结果口径，不覆盖2h正式轮。

## 准备条件与执行边界

沿用前两轮加时参数准备：Agent 7200→43200秒（12h）、并发2、Verifier预算120秒，
保持每项原冻结任务、模型、资源和镜像条件。38项初始预算上限为456 Trial小时，
这是累计预算上限，不是预计墙钟完成时间；新增工程替代或评分修复单独记录。
工程替代最多2次、仅评分修复最多2次，遵循[加时手册](../TIMEOUT-RERUN-GUIDE.md)。

Campaign：`run-artifacts/timeout-rerun/repeat3-12h-20261119/`。
冻结plan SHA256：`3e97b0faa01b8403135e1a82328cdd1f91259cf4fe907bee3d517ee88be54406`。
来源结果、协议、slot、原生Trial、输入任务、目标Job、运行锁及实现文件已绑定哈希；
条件或实现变化后不得直接编辑旧manifest绕过校验。

默认各组合依次执行、组内并发2，不设跨组并行修订、不设自动等待器。
当前执行器按run名排序，有候选的组合顺序为Claude Code Claude → DeepSeek → Qwen → Codex Qwen →
Hermes Qwen → OpenClaw Claude → Qwen。没有候选的组合仅保留baseline来源，不派发。

预览命令（已通过）：

```bash
uv run --locked --python 3.12 hai timeout-rerun run \
  run-artifacts/timeout-rerun/repeat3-12h-20261119/manifest.json --dry-run
```

用户明确要求启动后使用持久终端或独立后台进程执行：

```bash
uv run --locked --python 3.12 hai timeout-rerun run \
  run-artifacts/timeout-rerun/repeat3-12h-20261119/manifest.json
```

## 已完成检查与限制

- 16个来源均为70/70计分、终态；各最终代表正常超时集合与38项候选集合严格相等。
- 原生预算均7200秒，执行起止时钟满足现行超时证据校验；每项原UUID和结果哈希已冻结。
- 38项dry-run均pending、attempts为空，未创建jobs目录、没有模型或Verifier调用。
- Docker当前可达且无活动容器；宿主机Data剩余约43GiB。未执行镜像拉取或缓存清理。
- dry-run仅验证冻结输入与调度状态；模型凭据/额度、Docker/VGB实际执行预检在正式启动时核验。
- 本文为准备记录，不表示加时结果已验收，也不授权自动启动。

证据：[冻结manifest](../../run-artifacts/timeout-rerun/repeat3-12h-20261119/manifest.json)、
[逐项TSV](../../run-artifacts/timeout-rerun/repeat3-12h-20261119/slots.tsv)、
[来源与候选覆盖检查](../../run-artifacts/timeout-rerun/repeat3-12h-20261119/inventory-checks.json)、
[dry-run结果](../../run-artifacts/timeout-rerun/repeat3-12h-20261119/preflight-dry-run.json)。


## 启动记录（2026-11-19）

用户明确“审核完毕，请启动”后，于21:43（上海）以独立后台进程启动冻结campaign，
Agent预算43200秒、并发上限2，未启用跨组并行。启动前再次dry-run确认38项均pending且无旧尝试。
首次核查执行器PID 96193存活、state为running；首个Job为Claude Code × Claude单项A006，
对应Trial容器运行。首组只有1项，因此当时1个活动容器，其余组合按现有执行器依次派发。
[授权及启动记录](../../run-artifacts/audit/repeat3-timeout12h-launch-20261119/launch.json)
和[运行日志](../../run-artifacts/audit/repeat3-timeout12h-launch-20261119/execution.log)已保存。
本记录仅确认成功启动，不表示加时实验已完成或验收。


## 2026-11-20 中断对账与授权续跑

用户确认Advanced 018、Basic 002无完整终答，要求清理孤儿容器并重新执行这两项，
已完成结果不重复执行。Advanced 011最终回答、ATIF及官方评分0.995一致，
原stdout第4975行损坏导致此前对账误列review；原stdout完整备份，工作副本移除该损坏行，
重新核验官方评分对应同一终答后恢复完成状态，没有模型调用或重评。

两项失败Trial目录完整归档到campaign外审计目录，采用已有`timeout-attempt-reset.v1`
受控原目录重置机制；归档前后结果SHA256一致，保留9项官方评分结果的原生文件哈希。
续跑预览核准9项completed、29项pending（27项首次执行加2项明确重派），不重复已完成项。
工作区迁至外置磁盘后旧路径作为符号链接保留；修复reset与manifest路径比较的规范化，
实现变化由重置授权绑定旧/新哈希，原manifest、原始任务和预算不改写。
13项reset测试及18项reset/plan相关测试通过。

两个已无运行进程的孤儿容器删除卡在Docker removing；在没有其他活动容器的情况下
重启Docker Desktop后，两项容器均已删除。没有清理镜像、缓存或其他实验产物。
[重派授权与证据](../../run-artifacts/timeout-rerun/repeat3-12h-20261119/attempt-reset.json)、
[续跑预览](../../run-artifacts/audit/repeat3-timeout12h-restart-20261120/restart-preview.json)、
[启动记录](../../run-artifacts/audit/repeat3-timeout12h-restart-20261120/launch.json)及独立运行日志已保存。

续跑启动尝试于2026-11-20 16:03（上海）进入化学预检，但预检容器正常退出0后，
Docker的自动删除卡在removing，使`docker run --rm`等待直至90秒超时。
仅输出固定文本的最小容器也复现此问题，完整停止并重启Docker Desktop后仍复现；
不是模型或化学包检查不通过。故本次未派发任何新实验Trial，不能记为续跑成功。
原孤儿容器及本次预检/最小测试残留均已通过Docker删除；未清理其他历史容器。
`state.json`已按实际扫描更新为interrupted，9项completed、29项pending，
`attempt-reset.json`及冻结输入校验有效。
[启动受阻记录](../../run-artifacts/audit/repeat3-timeout12h-restart-20261120/restart-blocker.json)
保留预检故障及重派范围；修复Docker自动删除后可继续同一campaign，不重复9项已评分结果。


2026-11-20后续诊断更正：自动/手动删除共享的阻塞点为containerd同步等待overlayfs垃圾回收。
旧Basic 002计算脚本以100000/100001为目录索引，并连续创建全部中间slot目录，
导致数百万目录留在已删除容器层中；GC仍在递归删除，153秒内观察到至少105万目录消失，
并非已证实的永久死锁。应等待回收结束再复测，不再反复重启打断。
存储已持续返还宿主机；本次只诊断，尚未重新启动实验。
详见[存储与删除阻塞诊断](../audit/2026-11-20-audit-docker-container-removal.md)。

16:22（上海）后台回收完成后，Docker自动删除、手动删除和完整化学预检均通过，
本次诊断容器已全部清理，宿主机可用约62GiB。此前启动阻塞已解除，campaign仍为
interrupted、9项完成和29项待执行，本次诊断未重新派发。
[最终回收验证](../../run-artifacts/audit/docker-auto-remove-20261120/final-verification.json)。


## 2026-11-20 16:29重新派发

Docker GC清理和完整化学预检恢复后，用户明确要求重新派发剩余实验。再次dry-run
核准9项completed、29项待执行，9份原生有效结果SHA256不变。独立后台执行器PID 13786
已进入running，首个新Job为Claude Code × Qwen的7项余下任务、组内并发2，
首次核查两个Trial容器正常运行；后续组合按原清单依次执行。
原Advanced 018、Basic 002失败尝试继续保留在审计归档内，未重复9项已完成任务。
[重新派发记录](../../run-artifacts/audit/repeat3-timeout12h-restart-20261120/redispatch-launch.json)
及[运行日志](../../run-artifacts/audit/repeat3-timeout12h-restart-20261120/redispatch-execution.log)已保存。

## 外置卷改名后的续跑监测（2026-11-21）

续跑执行器仍以旧挂载名启动，当前卷名变化会使它在当前Job结束后读取下一Job前的旧manifest路径失效。
`/Volumes`不允许普通用户创建兼容符号链接，且sudo需要交互凭据，因此不修改系统挂载点。
当时使用临时续跑监测器，等待当前Claude Code × Qwen Job、旧执行器及其容器全部结束，
之后用当前真实卷路径运行只读dry-run，再启动同一campaign。它由单实例锁保护；预览未完成但没有可运行任务时拒绝派发。
已在2026-11-21 00:31（上海）启动监测器PID 11623；当时旧Job仍运行，
两项重派及全部活动任务现场保持原样。此监测器不会结束或重复派发当前Job；
重启后的campaign继续以attempt-reset保留的9项哈希和已完成Trial为准，当前Job结束时再逐项对账。

证据：[监测器启动记录](../../run-artifacts/audit/repeat3-timeout12h-restart-20261120/continuation-supervisor-launch.json)、
[监测事件日志](../../run-artifacts/audit/repeat3-timeout12h-restart-20261120/continuation-events.jsonl)。

随后确认旧执行器已因旧绝对实现路径`harness_runner.py`不存在而退出，当前Job停在3/7项完成；
Advanced 018与Basic 029的Agent容器仍存活。Basic 029的Claude CLI已退出并写出完整最终答案，
但旧Harbor父进程未生成Trial结果/Verifier评分；Advanced 018仍在计算。
已重启续跑监测器，等待campaign所有容器内Agent/计算进程结束后，清除仅剩基础sleep的孤儿容器，
再以新卷路径dry-run并派发pending项。中断checkpoint将由新dry-run分类，不会直接重复已完成结果。
监测器本身有单实例锁；第二次进程检查异常后已修复并替换，当前PID见
`continuation-supervisor-final2-launch.json`。修复后测试4项通过。


## 2026-11-21 工程恢复审批

本轮当前25/38项计分完成，另13项按用户人工审批进入下一轮：

| 组合 | 下一轮任务 | 数量 | 核验与尝试身份 |
| --- | --- | ---: | --- |
| Claude Code × Qwen | Basic032 | 1 | 已清除无效空结果并归档，campaign为pending，下一ordinal=1 |
| Codex × Qwen | A006、A007、A011、A015、A016、A018、A019；B018、B029、B031 | 10 | 全部provider high-demand重复重连失败，未形成终答或评分；首次工程替代，下一ordinal=2 |
| OpenClaw × Qwen | A012、A016 | 2 | 均为模型调用网络连接错误，无终答或评分；首次工程替代，下一ordinal=2 |

12条失败对应的active-review-decisions工程批准已绑定实际Trial UUID、ordinal和结果SHA256；
Basic032保留已清除现场的审计证据，不伪造活动尝试。dry-run确认25项completed保持不变、
12项engineering_approved与1项pending，共13项可派发；当前不启动，等待用户执行指示。
预算仍为43200秒、并发2、skills_off，模型、镜像和任务冻结条件不变。
[人工批准及逐项检查](../../run-artifacts/audit/repeat3-timeout12h-engineering-approvals-20261121/approval-and-checks.json)、
[下一轮预览](../../run-artifacts/audit/repeat3-timeout12h-engineering-approvals-20261121/preview.json)。

Codex × Qwen人工批准的10项后续重派当时已排入专用尝试重置监测队列，
队列进程PID 51342等待当前Campaign执行器PID 17332及活动容器结束。之后会归档20个Codex失败尝试，
保留先前Claude Code Advanced018/Basic002重置记录及当前所有有效完成项，再将10项置为新的ordinal 1；
dry-run必须恰好显示这10项才启动。当前Hermes A007仍是待审中断，若到队列接续时仍未解决，
门禁会停止而不会跳过或并行越过。


### 2026-11-21 10:58启动记录

用户明确“请立刻启动”后，重新dry-run核准25项completed、12项engineering_approved、
1项pending，13项派发范围一致。独立后台执行器PID31507已running，
首组Claude Code × Qwen Basic032新Trial容器启动；本组只有1项，后续Codex Qwen10项、
OpenClaw Qwen2项依次执行，组内并发上限2、单项43200秒。
[启动记录](../../run-artifacts/audit/repeat3-timeout12h-engineering-approvals-20261121/launch.json)
及[运行日志](../../run-artifacts/audit/repeat3-timeout12h-engineering-approvals-20261121/execution.log)保存。


### 2026-11-21 Hermes × Qwen A007追加工程重跑

用户确认A007为工程错误并要求加入队列。核验首次加时Trial
`ea1307cb-ecc9-4f81-bec0-960860ffa4c7`因provider连续5次stale无响应而中止；
已评分0分文本仅为“Your request was not processed. Send it again if you still want me to carry it out.”，
不是题目终答。active-review-decisions以invalid_answer绑定原答、原结果及官方评分产物哈希，
批准首次工程替代ordinal2，原始评分与失败证据保留。
当前13项执行器已固定work，追加队列监测器等待其退出后以同一campaign新路径预检并继续；
维持并发上限2、43200秒预算、不修改模型或镜像。
[批准记录](../../run-artifacts/audit/repeat3-hermes-qwen-a007-engineering-20261121/approval.json)、
[接续队列记录](../../run-artifacts/audit/repeat3-hermes-qwen-a007-engineering-20261121/queue-start.json)。


### 2026-11-21 23:03 Codex协议桥修复后重置与启动

Hermes × Qwen A007第二次尝试已正常结束，官方得分0.8655；当前有效计分完成27项。
用户明确授权归档Codex × Qwen十项前两次失败共20份Trial，将它们移出活动尝试链，
保留审计证据和有效完成结果，然后重置为新一轮首次尝试并启动。

原队列因误将verifier错误报告当作有效评分而在任何归档写入前停止；本次修复该检查，
并保留此前A018/B002受控重置的归档链、Hermes A007的invalid-answer工程审批。
只移除Codex目标slot的过时审批，其他未结状态保持不变。修复相关22项测试和静态检查通过。

两个Codex旧Job完整移动到审计目录，20份原生结果与归档前SHA256逐一相等，
源目录不存在；27项有效完成结果哈希均未变化。新的签名attempt-reset合并旧两项归档证据，
Codex十项重新变为pending、next_ordinal=1，dry-run确认仅这十项可启动，
另保留OpenClaw Qwen A012待审，不在本次重派范围。
23:03（上海）执行器已启动，首批两个新Trial容器运行，预算43200秒、并发2。

[重置后预览](../../run-artifacts/audit/repeat3-timeout12h-engineering-approvals-20261121/codex-reset-preview.json)、
[新一轮启动记录](../../run-artifacts/audit/repeat3-timeout12h-engineering-approvals-20261121/codex-reset-launch.json)、
[归档目录](../../run-artifacts/audit/repeat3-timeout12h-engineering-approvals-20261121/codex-qwen-repeat3-prior-attempts)、
[执行日志](../../run-artifacts/audit/repeat3-timeout12h-engineering-approvals-20261121/codex-reset-execution.log)。


### 2026-11-21 OpenClaw × Qwen A012/A016最终裁定

用户明确A012为工程失败、批准重跑；A016为能力失败计0、不批准重跑。
A012最新Trial `3bfedb9d-c5d4-45f5-a2cb-357487d0bf1c`的DNS `EAI_AGAIN`失败
已按结果SHA256登记ordinal2工程审核，下一次为ordinal3，即第二次且最后一次工程替代，
预算仍43200秒、并发上限2、原任务和镜像不变。本次仅登记，未启动或设置自动接续。
A016最新Trial `b4581684-2cbb-40d6-aa4d-55d9eea2bee4`以final_text_missing结束，
无FINAL ANSWER的中间进度文本已由官方VGB评分为parse_error零分；用户最终接受能力零分，
现有官方评分文件及执行异常保持原样，不补写伪造答案，不再恢复。
当前Codex十项执行队列不受影响；本次未重跑Agent或Verifier。
[人工裁定与核验](../../run-artifacts/audit/repeat3-openclaw-qwen-a012-a016-final-ruling-20261121/rulings-and-verification.json)。


### 2026-11-21 23:24 A012后续等待队列

按用户要求，当时为OpenClaw × Qwen Advanced012启动专用等待器，PID61487。它等待当前Codex新一轮
执行器PID39888及其子进程退出，核验该轮10项Trial均有终态、campaign无活动容器，
随后调用同一manifest的dry-run；必须只有A012是可派发项且next_ordinal=3时才启动。
Codex终态失败待审不自动获批，也不会被此等待脚本重跑。A016已按能力零分结案，不派发。
A012仍使用43200秒预算、原冻结模型/镜像，ordinal3为最后一次工程替代。
等待器使用单实例锁，若A012已结案则退出，不重复执行；预检失败保存blocked事件并停止。
脚本6项门禁测试及静态检查通过，已核实等待器存活、事件为waiting，未启动A012。
[等待器启动记录](../../run-artifacts/audit/repeat3-openclaw-qwen-a012-waiter-20261121/waiter-launch.json)、
[状态事件](../../run-artifacts/audit/repeat3-openclaw-qwen-a012-waiter-20261121/events.jsonl)。


## 2026-11-22 最终发布、token恢复与验收

用户要求正式合并并登记最终验收，同时检索本轮缺失token元数据。
执行`hai timeout-rerun merge`发布`run-artifacts/formal/repeat3-timeout12h-20261122/`，
16组各70个唯一slot，共1120/1120计分；38项替换、1082项沿用，无待评分或deferred。
原冻结plan、源快照、替换原生结果和归档失败证据哈希均核验通过。

64次尝试含归档22次，缺token字段26次：4次OpenClaw从原生session恢复input/output/cache，
2次归档Claude Code按message.id去重恢复已记录input/output（cache未知），
20次归档Codex无完成turn的usage，继续保留未知。
最终代表中的OpenClaw Qwen A016恢复后，本轮38项及合并视图1120项input/output覆盖均完整。
原始与合并证据不可变，恢复结果发布为独立元数据视图；旧2h视图3项已恢复代表同步承接。

逐组`hai audit`及总体`hai summary`已完成；8项诊断建议均与已有有效评分/人工裁定对账，
不新增恢复。最终整体均分76.55，Advanced58.91、Basic83.12；保留11项生命周期异常。
42项合并与正式汇总相关测试通过，台账14.4.2的16行均已登记“已验收”、分轨均分、
平均分钟/slot及平均input+output tokens/slot。正式2h结果继续独立保留。

[验收选择清单](../../run-artifacts/formal/repeat3-timeout12h-20261122/accepted-selected-snapshots.json)、
[最终验收记录](../acceptance/2026-11-22-acceptance-repeat3-timeout12h.md)、
[token恢复证据](../../run-artifacts/audit/repeat3-timeout12h-completion-check-20261122/rerun-token-recovery.json)。

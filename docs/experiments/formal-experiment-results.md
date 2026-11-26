# 正式实验结果与分 track 台账

**文档类型**：实验结果记录（持续维护）
**最后核对日期**：2026-11-26（Asia/Shanghai）
**状态**：性质计算三轮正式2h矩阵已验收48/48组；开放生成repeat1已验收10/16组，Claude Code × Qwen旧2h轮已验收（含19项协议超时零分）。Claude Code × Qwen直接12h中断运行已按用户授权删除；Codex × Qwen直接12h已重新启动，Hermes／OpenClaw按序等待。其他组合以本台账各段记录为准（2026-11-26局部核对）。
**协议**：[正式实验方案](formal-experiment-plan.md)。本文件记录统计视图和来源；原始Trial、评分细节与私有答案只保存在本机忽略的产物目录，不纳入版本控制。

## 1. 性质计算

**最后核对日期**：2026-11-22（完成Repeat3加时轮正式合并、最终验收及补跑token恢复；16行加时结果已登记）。第一阶段共48个正式2h子实验（harness × model × repeat），仅统计`skills_off`。
当前已验收48/48个正式子实验：repeat1、repeat2、repeat3各16个组合。OpenClaw四组Repeat3均已合并验收，DeepSeek A006第二轮官方得分0.5；Claude A018两次恢复后按用户能力失败裁定计0分，不再恢复。各轮代表快照每组70/70计分；历史冻结视图及加时口径独立保留。
Repeat1并列展示两套VGB RC迁移视图，按70题目标清单投影为Advanced 19题与Basic 51题。
历史执行及人工评分来源保留在第1.5节，当前分数由第1.6节的迁移产物核对。

### 1.1 更新与统计口径

- 按 repeat1 → repeat2 → repeat3 跟踪，每轮列出全部 16 个组合；repeat 对应内部索引 0、1、2。
- 每个 repeat 的最终结果分为“限时2h正式轮”和“合并12h超时补跑轮”两张表；各表按16个 harness × model 组合列示 Advanced、Basic 两个 track 的计分样本数与均分。
- 正常评分中的零分保留；`AgentTimeoutError` 或明确达到 7200 秒协议上限且未产生分数的记录，按可评分 `0.0` 纳入对应 track 分母。本轮 Claude Code 与 Hermes 的 Claude Advanced 安全限制拒答也按用户决定计为 `0.0`；其他安全拒答、工程失败及无评分记录不默认补零，并在备注中单独列出。`—` 表示尚无可核实的分 track 统计，不代表零分或已确认未启动。
- 均分在表格中按百分制显示：VGB 均分乘以100，四舍五入保留小数点后两位。表格的“进度”栏只使用“未启动”“进行中”“已验收”三种状态；恢复、异常、缺失、队列顺序及其他说明放在表格外的证据备注中。
- 每种评价口径内，每个原始run只选一个代表快照；2h正式轮与12h超时补跑合并轮分别统计，不混算、不将补跑当作新repeat。变更镜像或其他冻结条件时记录条件身份，按[正式方案第5.4节](formal-experiment-plan.md#54-环境与镜像)处理。
- 平均用时使用 timing 模块统计入选slot的Trial时长总和，再除以入选slot数；表中单位为分钟/slot，仅统计当前评价视图选中的代表，不累计历史及失败替代尝试。计时不完整时填“—”并在表外记录覆盖情况。
- 平均token用量按每个入选slot的 input + output tokens 求均值，并标注已知计数/70；Harbor 的 input token 已包含 cache token，不重复相加。缺少token计数的slot不按0处理，覆盖不全时仅对已知值求均值并显示覆盖数。
- 2026-11-23缓存披露修订：旧表只列含缓存的总token；新增[缓存分项报告](../../run-artifacts/analysis/property-calculation-2h-final-20261120/cache-breakdown-20261123/REPORT.md)，按最终代表原生`agent_result.n_cache_tokens`单列分轨均值及独立覆盖。范围为性质计算三次repeat的skills_off：2h视图3345/3360项有有效缓存字段，12h合并视图3357/3360项；缺失不按0计。总token、得分、时间及其原有覆盖字段逐项与旧报告一致，冻结来源哈希复核通过。缓存沿用harness上报口径（Hermes含read与write），不作为统一命中率；归档尝试和开放生成不在本次报告范围内。
- 每次更新保留来源与审核证据；分数由`hai summary`的`run_track`核对，不使用混合track均分替代，也不在两种评价口径之间混算。

2026-11-19元数据复核：按Repeat3→Repeat2→Repeat1检查全部已验收2h视图及Repeat1/2已验收12h视图，共80份快照、5600个代表视图项（含跨口径重复Trial）。22个不同Trial的token用量可从保存的会话/轨迹恢复，作用于25个视图项；15个不同Hermes Trial无可恢复用量证据，仍保留未知。各表token均值与覆盖数已更新；计时统计未发现缺项，平均用时不变。两项Repeat1历史Trial仍缺准确Agent阶段起止时钟，现有生命周期计时含已注明的历史重建证据，不冒充新恢复的Agent时钟。为保持正在运行的Repeat3加时轮源哈希不变，12份有修复的快照发布为独立元数据视图，其他68份继续引用原快照；原始评分、选样和冻结源不改写。各表当前元数据统计入口及剩余缺失见[完整复核记录](../audit/2026-11-19-audit-final-slot-metadata-restoration.md)。

### 1.2 Repeat 1：VGB 1.0.0rc1 任务集双口径视图

两表均采用RC目标任务集70题（Advanced 19、Basic 51），分数投影自0.10.0历史执行，
没有用RC重新评分。每种口径16个组合均为Advanced 304/304、Basic 816/816计分；
原始执行错误与全部尝试保留在来源证据中。

#### 1.2.1 限时2h正式轮

采用`baseline-2h/summary.json`的`run_track`，对应统一7200秒Agent预算。

| Harness | Model | 进度 | Advanced：计分样本 / 19；均分 | Basic：计分样本 / 51；均分 | 平均用时（分钟/slot） | 平均token（input+output/slot；覆盖/70） |
| --- | --- | --- | --- | --- | ---: | ---: |
| Claude Code | DeepSeek | 已验收 | 19 / 19；38.65 | 51 / 51；62.61 | 20.29 | 997,465（70/70） |
| Claude Code | Qwen | 已验收 | 19 / 19；37.52 | 51 / 51；82.77 | 54.11 | 4,010,725（70/70） |
| Claude Code | GPT | 已验收 | 19 / 19；72.78 | 51 / 51；88.57 | 14.40 | 805,522（70/70） |
| Claude Code | Claude | 已验收 | 19 / 19；63.88 | 51 / 51；85.90 | 4.09 | 237,038（70/70） |
| Codex | DeepSeek | 已验收 | 19 / 19；28.93 | 51 / 51；69.77 | 12.45 | 1,065,513（70/70） |
| Codex | Qwen | 已验收 | 19 / 19；58.35 | 51 / 51；88.65 | 43.24 | 3,360,832（70/70） |
| Codex | GPT | 已验收 | 19 / 19；64.83 | 51 / 51；90.81 | 4.89 | 959,159（70/70） |
| Codex | Claude | 已验收 | 19 / 19；71.46 | 51 / 51；88.68 | 4.43 | 259,349（70/70） |
| Hermes | DeepSeek | 已验收 | 19 / 19；51.65 | 51 / 51；75.31 | 8.73 | 456,324（69/70） |
| Hermes | Qwen | 已验收 | 19 / 19；51.59 | 51 / 51；79.73 | 45.28 | 1,312,068（61/70） |
| Hermes | GPT | 已验收 | 19 / 19；64.30 | 51 / 51；90.51 | 5.45 | 451,415（70/70） |
| Hermes | Claude | 已验收 | 19 / 19；68.04 | 51 / 51；86.96 | 5.98 | 297,967（69/70） |
| OpenClaw | DeepSeek | 已验收 | 19 / 19；36.54 | 51 / 51；61.16 | 11.23 | 1,608,871（70/70） |
| OpenClaw | Qwen | 已验收 | 19 / 19；40.05 | 51 / 51；90.06 | 35.36 | 4,740,008（70/70） |
| OpenClaw | GPT | 已验收 | 19 / 19；66.77 | 51 / 51；88.79 | 6.72 | 695,983（70/70） |
| OpenClaw | Claude | 已验收 | 19 / 19；66.22 | 51 / 51；91.41 | 5.89 | 427,273（70/70） |

跨组合Advanced均分55.10、Basic均分82.61。

#### 1.2.2 合并12h超时补跑轮

采用`amended-12h/summary.json`的`run_track`；原2h尝试与获选超时slot的12h重跑合并，
不是全部任务都执行12小时。两套结果不混算。

| Harness | Model | 进度 | Advanced：计分样本 / 19；均分 | Basic：计分样本 / 51；均分 | 平均用时（分钟/slot） | 平均token（input+output/slot；覆盖/70） |
| --- | --- | --- | --- | --- | ---: | ---: |
| Claude Code | DeepSeek | 已验收 | 19 / 19；38.65 | 51 / 51；64.23 | 21.78 | 1,039,887（70/70） |
| Claude Code | Qwen | 已验收 | 19 / 19；70.55 | 51 / 51；86.15 | 64.10 | 4,544,484（70/70） |
| Claude Code | GPT | 已验收 | 19 / 19；72.78 | 51 / 51；88.57 | 14.40 | 805,522（70/70） |
| Claude Code | Claude | 已验收 | 19 / 19；63.88 | 51 / 51；85.90 | 4.09 | 237,038（70/70） |
| Codex | DeepSeek | 已验收 | 19 / 19；28.93 | 51 / 51；71.53 | 12.63 | 1,121,963（70/70） |
| Codex | Qwen | 已验收 | 19 / 19；68.14 | 51 / 51；90.80 | 47.23 | 4,380,686（70/70） |
| Codex | GPT | 已验收 | 19 / 19；64.83 | 51 / 51；90.81 | 4.89 | 959,159（70/70） |
| Codex | Claude | 已验收 | 19 / 19；71.46 | 51 / 51；88.68 | 4.43 | 259,349（70/70） |
| Hermes | DeepSeek | 已验收 | 19 / 19；51.65 | 51 / 51；75.31 | 8.82 | 503,293（70/70） |
| Hermes | Qwen | 已验收 | 19 / 19；64.66 | 51 / 51；83.17 | 46.78 | 1,751,779（70/70） |
| Hermes | GPT | 已验收 | 19 / 19；64.30 | 51 / 51；90.51 | 5.45 | 451,415（70/70） |
| Hermes | Claude | 已验收 | 19 / 19；68.04 | 51 / 51；86.96 | 5.98 | 297,967（69/70） |
| OpenClaw | DeepSeek | 已验收 | 19 / 19；36.54 | 51 / 51；61.16 | 11.23 | 1,608,871（70/70） |
| OpenClaw | Qwen | 已验收 | 19 / 19；45.31 | 51 / 51；90.06 | 36.54 | 5,918,779（70/70） |
| OpenClaw | GPT | 已验收 | 19 / 19；66.77 | 51 / 51；88.79 | 6.72 | 695,983（70/70） |
| OpenClaw | Claude | 已验收 | 19 / 19；66.22 | 51 / 51；91.41 | 5.89 | 427,273（70/70） |

本合并口径跨组合Advanced均分58.92、Basic均分83.38；两份报告入口见run-artifacts/formal/CURRENT.md。

### 1.3 Repeat 2

#### 1.3.1 限时2h正式轮

| Harness | Model | 进度 | Advanced：计分样本 / 19；均分 | Basic：计分样本 / 51；均分 | 平均用时（分钟/slot） | 平均token（input+output/slot；覆盖/70） |
| --- | --- | --- | --- | --- | ---: | ---: |
| Claude Code | DeepSeek | 已验收 | 19 / 19；29.10 | 51 / 51；64.51 | 16.17 | 1,071,116（70/70） |
| Claude Code | Qwen | 已验收 | 19 / 19；30.19 | 51 / 51；81.54 | 55.91 | 3,258,251（70/70） |
| Claude Code | GPT | 已验收 | 19 / 19；72.61 | 51 / 51；88.98 | 4.55 | 585,481（70/70） |
| Claude Code | Claude | 已验收 | 19 / 19；66.32 | 51 / 51；89.88 | 5.73 | 277,789（70/70） |
| Codex | DeepSeek | 已验收 | 19 / 19；30.17 | 51 / 51；66.80 | 16.38 | 1,205,677（70/70） |
| Codex | Qwen | 已验收 | 19 / 19；45.10 | 51 / 51；89.47 | 47.64 | 4,504,464（70/70） |
| Codex | GPT | 已验收 | 19 / 19；57.34 | 51 / 51；88.93 | 4.98 | 888,913（70/70） |
| Codex | Claude | 已验收 | 19 / 19；70.64 | 51 / 51；85.29 | 6.55 | 244,076（70/70） |
| Hermes | DeepSeek | 已验收 | 19 / 19；64.18 | 51 / 51；73.38 | 10.14 | 665,173（70/70） |
| Hermes | Qwen | 已验收 | 19 / 19；50.14 | 51 / 51；71.84 | 46.66 | 1,983,319（70/70） |
| Hermes | GPT | 已验收 | 19 / 19；69.51 | 51 / 51；88.83 | 4.80 | 409,669（70/70） |
| Hermes | Claude | 已验收 | 19 / 19；66.03 | 51 / 51；89.92 | 9.08 | 307,502（66/70） |
| OpenClaw | DeepSeek | 已验收 | 19 / 19；39.56 | 51 / 51；63.02 | 11.05 | 1,291,868（70/70） |
| OpenClaw | Qwen | 已验收 | 19 / 19；53.92 | 51 / 51；86.16 | 30.30 | 3,761,524（70/70） |
| OpenClaw | GPT | 已验收 | 19 / 19；64.75 | 51 / 51；90.36 | 4.26 | 600,477（70/70） |
| OpenClaw | Claude | 已验收 | 19 / 19；61.24 | 51 / 51；89.56 | 7.22 | 679,380（70/70） |

前两组各70个唯一slot和70份原生Trial结果，hai audit均无工程/评分故障；全部异常为
AgentTimeoutError。普通恢复不批准替代，16个超时slot留待后续独立加时轮。
两组整体均分分别为54.90与67.60；核验范围及原始清单见[审核记录](../acceptance/2026-11-01-acceptance-repeat2-first-two.md)。

2026-11-02用户裁定：Claude Code × GPT 70/70原生评分、无执行异常，直接验收；
Claude Code × Claude的1项AgentSafetyRefusalError按能力错误计0，70/70计分并验收。
两组原生Job/Trial与Verifier证据保留，见[验收记录](../acceptance/2026-11-02-acceptance-repeat2-claude-gpt.md)。
Codex × DeepSeek 70/70原始Trial结束，55项原评分＋1项正常超时计0，仍有14项HTTP 429
工程错误未评分。hai audit将429低置信度兜底归为能力失败；原生证据及用户裁定支持
工程分类，已逐项批准替代并通过14项恢复预览，尚未启动实际重跑。详见[审核记录](../audit/2026-11-02-audit-codex-deepseek-repeat2.md)。

2026-11-03：Codex × Claude/Qwen各70个Trial全部结束。hai audit分别列1项评分异常与8项
正常Agent超时；Claude的ATIF末条为空消息，锁定VGB对原始空回复离线评为0，按现有输出
修复计分后70/70验收；Qwen的8项超时均有原生VGB零分证据，按正式轮协议计0后70/70验收。
两组原生执行错误与证据保留，未重新执行Agent；见[验收记录](../acceptance/2026-11-03-acceptance-repeat2-codex-claude-qwen.md)。

2026-11-03 19:50（上海）：Codex × GPT 2h正式轮启动，冻结70个slot；
Codex × DeepSeek的14项已批准HTTP 429工程替代排在其后。顺序控制仅在GPT进程返回0、
70个Trial均终态且根结果齐全时复核锁/配置/批准清单和恢复dry-run，再启动该批恢复；
正常超时slot不在工程清单中，12h超时补跑轮未启动。控制状态见本机
`logs/formal-experiments/codex-repeat2-gpt-then-deepseek-recovery-20261103.state.json`。

2026-11-03 23:57（上海）：Codex × DeepSeek恢复中的14个approved slot结束且控制器成功后，
依次启动Hermes × DeepSeek、Hermes × Claude。当前独立等待器为
`harbor-repeat2-hermes-after-codex-recovery-20261103`，初始状态`waiting_for_predecessor`；
Codex恢复尚未结束，因此尚未派发Hermes。若恢复批次失败或未达14/14终态，等待器停止，
后续两组保持未启动。

2026-11-04：Hermes × Claude原根视图67项标记已评分；用户裁定Advanced 007、009正常超时及
Advanced 013安全拒答均计0且本轮不补跑，Advanced 018保留已有完整答案评分。
授权零分处置后经`hai summary`核对Advanced 19/19、Basic 51/51、整体70/70，
原生四项执行异常保留；该正式轮已验收，见[验收记录](../acceptance/2026-11-04-acceptance-repeat2-hermes-claude.md)。
Hermes × GPT已按Claude→GPT顺序启动；Codex × GPT原运行已结束但尚未完成本节验收核对，
因此其成绩仍留空。Hermes × DeepSeek的旧等待队列未恢复。

2026-11-04 23:36（上海）：Hermes × GPT于23:32:45结束，Claude→GPT队列完成；
与此前结束的Codex × GPT分别有70个唯一Trial、70条已评分根结果，`hai audit`均为0项失败。
`hai summary`分轨成绩已核对并暂列上表，两组仍待正式验收，已验收总数不增加。
来源与范围见[进度审核](../audit/2026-11-04-audit-repeat2-gpt-progress.md)。

2026-11-04按用户要求正式验收Codex／Hermes × GPT：两组各70个原生Trial无异常、
70/70项评分与原生Verifier产物一致，`hai audit`均检出0项失败。
无需恢复或人工零分；分轨成绩保持上表值，总验收进度由23/48变为25/48。
具体证据和验收范围见[验收记录](../acceptance/2026-11-04-acceptance-repeat2-codex-hermes-gpt.md)。

2026-11-05按用户授权完成Codex × DeepSeek原始轮＋恢复batch1/batch2的`hai merge`，
代表快照为`codex-deepseek-repeat2-merged`：保留56项原始结果，选入batch1的10项及batch2的4项。
Advanced 019、Basic 039第二次恢复仍报ApiRateLimitError，按用户最终裁定由待审工程缺口
改为能力失败、各计0且不再重跑；原始异常保留，不将该裁定追溯为前次429的技术根因。
Advanced 006、Basic 029正常Agent超时沿用协议零分；70/70计分，整体均分56.86。
Hermes × DeepSeek于08:07退出0，70项均终态；Basic 029正常超时计0，70/70计分，整体均分70.88。
两组均已验收，repeat2由9/16更新为11/16，总进度由25/48更新为27/48；原始执行异常不清除。
本次未启动Agent或重评，也未启动12h加时轮；详见[DeepSeek两组验收](../acceptance/2026-11-05-acceptance-repeat2-codex-hermes-deepseek.md)。

2026-11-06用户裁定OpenClaw × Claude直接验收：69项原评分与原生Verifier产物逐项一致，
Advanced 006正常7200秒超时按既定协议计0，70/70计分，整体均分81.87；原生异常保留。
repeat2已验收由11/16变为12/16，总进度由27/48变为28/48；
详见[验收记录](../acceptance/2026-11-06-acceptance-repeat2-openclaw-claude.md)。
OpenClaw × GPT原始轮70项终态，Advanced 015收尾检测错误按用户裁定为工程失败；
仅该题的首次恢复通过带配置dry-run后启动，后续完成情况见下述合并验收记录。
Hermes × Qwen原始轮也已结束，但不属于本次验收；12h加时轮仍未启动。

2026-11-06 23:57（上海）按用户授权发布OpenClaw × GPT恢复合并快照
`openclaw-openai-repeat2-merged`并标记验收：保留69项原始结果、替换Advanced 015一项（复跑1.0），
70/70计分，整体均分83.41；发布后audit零失败，70项入选评分与原生Verifier产物逐项一致。
原始/恢复共71份尝试保留，源文件哈希不变，首次工程替代已用1/2；
repeat2已验收13/16，总进度29/48。详见[验收记录](../acceptance/2026-11-06-acceptance-repeat2-openclaw-gpt.md)。

2026-11-07 00:12（上海）按用户指示排队本repeat最后两组：当前Hermes × Qwen工程恢复批次
退出后直接启动OpenClaw × DeepSeek，随后OpenClaw × Qwen，仅skills_off、各70题、原2h正式条件。
独立tmux控制状态为waiting_for_predecessor，两组queued；进程结束即接续、不等待前序合并验收，
失败留后续人工审核。配置/锁、镜像与目标冲突预检通过；详见[repeat2执行计划](2026-10-31-plan-property-calculation-repeat2.md#2026-11-07-最后两组串行队列)。
本次尚未派发两组，不增加13/16已验收数量，也未启动repeat3或12h加时轮。

2026-11-07 12:18（上海）按用户授权发布`hermes-qwen-repeat2-merged`并验收：58项原始代表＋12项恢复代表，69项原生评分及Advanced 006一项正常超时协议零分，共70/70计分，整体均分65.95。14项原生生命周期异常保留，发布后13项audit能力建议均沿用既有裁定；无新增工程／评分缺口。repeat2由13/16更新为14/16，总进度30/48。详见[验收记录](../acceptance/2026-11-07-acceptance-repeat2-hermes-qwen.md)。

2026-11-08 13:17（上海）按用户授权启动OpenClaw × DeepSeek的6项首次工程恢复，
本批使用用户指定单并发，启动读回1项运行、5项等待；此前OpenClaw × Qwen正式轮已结束。
恢复批次6/6成功后发布并验收合并快照，70/70计分、整体均分56.65，post-merge audit零失败；
repeat2已验收15/16、总进度31/48。见[验收记录](../acceptance/2026-11-08-acceptance-repeat2-openclaw-deepseek.md)。

2026-11-08 15:41（上海）按用户要求使用已部署的OpenClaw compaction backport镜像，
启动Qwen五项恢复，正式输出目录保持`openclaw-qwen-repeat2-recovery-batch1`原名。
15:46复核时Advanced 014已评分91.15、Advanced 015已评分0.00，均无执行异常；
Advanced 018和Basic 018运行中、Basic 043等待。恢复批次未结束，不代表Qwen轮已验收；
进度与Basic 018覆盖边界见[恢复审计记录](../audit/2026-11-08-audit-openclaw-qwen-repeat2.md)。

2026-11-08 18:52（上海）按用户最终裁定，OpenClaw × Qwen首次恢复Advanced 018能力计0，
补齐严格OpenClaw镜像条件转换后发布`openclaw-qwen-repeat2-merged`并验收。
65项原始代表＋5项恢复代表，66项VGB评分、3项超时零分、1项裁定能力零分，共70/70计分，
整体均分77.41；原生4项生命周期异常保留，无工程/评分缺口。
repeat2由15/16更新为16/16，16份代表实际汇总1120/1120计分，总进度32/48；
范围见[Qwen验收记录](../acceptance/2026-11-08-acceptance-repeat2-openclaw-qwen.md)。

#### 1.3.2 合并12h超时补跑轮

2026-11-08用户批准12h、并发2及4项OpenClaw采用当前修复镜像；19:58（上海）启动
`repeat2-12h-20261108`，43项/9个Job，仅skills_off。首组Claude Code × DeepSeek运行，
其他8个候选组合排队；7个无候选组合在发布时保留原代表。清单及启动证据见
[审计记录](../audit/2026-11-08-audit-repeat2-timeout-inventory.md#2026-11-08-用户授权启动)。
2026-11-09首轮9项正常完成、34项Docker环境创建失败且Agent未启动；用户批准绑定
首次Trial证据后重新派发。Docker重启及桥接网络冒烟测试通过，同campaign 12:44启动
34项首次工程替代，见[审核记录](../audit/2026-11-08-audit-repeat2-timeout-inventory.md#2026-11-09-docker故障审核与首次工程替代)。
2026-11-09按用户要求暂停：本次替代的A015/A016在Qwen网关连接重置后待审，
A018/A019由Harbor取消，30项尚未第二次尝试；9项首轮完成结果保留。
模型字段未发现错派，网关请求是否到达服务端待确认。原本监听4141的本地协议桥
当前未运行，但Qwen配置走独立远端Messages网关；详见
[暂停与模型调用核对](../audit/2026-11-08-audit-repeat2-timeout-inventory.md#2026-11-09-暂停与模型调用核对)。
2026-11-09协议桥恢复；旧campaign将34个失败slot按绑定证据退休，
独立中间视图保留9项有效12h结果。新campaign冻结34项、8个Job，未派发；
原Docker Desktop手动代理127.0.0.1:7892已恢复配置，等待用户启动代理并通知，
届时须重新做容器真实模型测试。见
[代理等待记录](../audit/2026-11-08-audit-repeat2-timeout-inventory.md#2026-11-09-协议桥恢复错误尝试退休与代理等待)。
2026-11-09 15:21（上海）在用户已启动的本机代理及独立Docker客户端代理配置下，
新34项campaign启动；四类harness预检通过，Claude Code × Qwen首批A015/A016
均记录真实qwen3.8-max模型响应。代理配置和真实最小请求证据见
[启动记录](../audit/2026-11-08-audit-repeat2-timeout-inventory.md#2026-11-09-本机代理恢复与新campaign启动)。
用户随后要求在原目录保留9项有效结果、归档38次失败尝试并重派34项。
2026-11-09 15:42（上海）原repeat2-12h-20261108目录受控重置后启动，
原退休授权证据仍供已发布中间视图核验；首两项Qwen已有真实响应。
此前独立新campaign已归档，不作为调度入口。见
[原目录重派记录](../audit/2026-11-08-audit-repeat2-timeout-inventory.md#2026-11-09-原输出目录有界重置与重派)。
下表记录2026-11-09原目录重派启动时的12h候选slot数（共43项、9组），是历史候选清单，不是最终进度或结果表。

| Harness | Model | 12h候选slot数 |
| --- | --- | ---: |
| Claude Code | DeepSeek | 3 |
| Claude Code | Qwen | 13 |
| Claude Code | GPT | 0 |
| Claude Code | Claude | 0 |
| Codex | DeepSeek | 2 |
| Codex | Qwen | 8 |
| Codex | GPT | 0 |
| Codex | Claude | 0 |
| Hermes | DeepSeek | 1 |
| Hermes | Qwen | 10 |
| Hermes | GPT | 0 |
| Hermes | Claude | 2 |
| OpenClaw | DeepSeek | 0 |
| OpenClaw | Qwen | 3 |
| OpenClaw | GPT | 0 |
| OpenClaw | Claude | 1 |
| **合计** | | **43** |

2026-11-09 15:42启动时，Claude Code × DeepSeek的3项已完成，Claude Code × Qwen的6项已完成、2项运行、5项等待；其余有候选组合当时待派发，无候选组合沿用2h代表。以上是历史启动状态，最终结果见第1.3.3节。

2026-11-11用户批准在原campaign中对Claude Code × Qwen A018、Hermes × Qwen A007、
OpenClaw × Qwen A006实施首次工程替代。旧活动尝试与39项有效结果保留，A019独立恢复结果
仍待正式选择；三项采用单题Job、跨harness全局并发2，其中仅A006显式切换到已验收新镜像。
14:01首批Claude Code与Hermes Trial已创建，A006按令牌上限排队；未发布最终合并成绩。
冻结原始条件及派发证据见[后续计划](../plan/2026-11-11-plan-repeat2-timeout-followup.md#2026-11-11-派发记录1401)。

2026-11-11 23:58（上海）完成最终12h修订快照`repeat2-timeout12h-merged`。Campaign状态
`complete=true`，43/43候选终态、退出码0、无deferred slots；正式视图共16个唯一组合、
1120个slots，43项采用12h补跑代表、1077项沿用2h代表。`hai summary`复核1120/1120计分，
Advanced 304/304（均分59.39）、Basic 816/816（均分83.11），整体均分76.67；
所有slot执行计时完整，缺失和无效计时均为0。保留15项原生执行错误标记及完整尝试链，
不将结案解释为所有Trial均无异常。A019恢复尝试、A007恢复答复及三项工程补跑均按各自证据记录。

16份入选快照的`run-manifest.json`、`runtime-manifest.json`、`protocol.json`、
`timeout-amendment.json`、`slots.jsonl`、`results.json`、`events/trials.jsonl`及
`frozen-jobs/skills_off.json`均存在；每份含70个唯一slot，repeat_index=1、组别`skills_off`、
VGB 1.0.0rc1任务身份一致，分轨为19项Advanced与51项Basic。发布报告、合并清单和
选择清单位于本机`run-artifacts/formal/repeat2-timeout12h-merged/`。

#### 1.3.3 Repeat2 12h合并结果

| Harness | Model | 进度 | Advanced：计分样本 / 19；均分 | Basic：计分样本 / 51；均分 | 平均用时（分钟/slot） | 平均token（input+output/slot；覆盖/70） |
| --- | --- | --- | --- | --- | ---: | ---: |
| Claude Code | DeepSeek | 已验收 | 19 / 19；30.80 | 51 / 51；66.37 | 15.44 | 1,080,174（70/70） |
| Claude Code | Qwen | 已验收 | 19 / 19；57.98 | 51 / 51；86.99 | 68.53 | 4,688,048（70/70） |
| Claude Code | GPT | 已验收 | 19 / 19；72.61 | 51 / 51；88.98 | 4.55 | 585,481（70/70） |
| Claude Code | Claude | 已验收 | 19 / 19；66.32 | 51 / 51；89.88 | 5.73 | 277,789（70/70） |
| Codex | DeepSeek | 已验收 | 19 / 19；32.80 | 51 / 51；68.57 | 16.33 | 1,260,867（70/70） |
| Codex | Qwen | 已验收 | 19 / 19；70.46 | 51 / 51；91.27 | 51.21 | 4,962,770（70/70） |
| Codex | GPT | 已验收 | 19 / 19；57.34 | 51 / 51；88.93 | 4.98 | 888,913（70/70） |
| Codex | Claude | 已验收 | 19 / 19；70.64 | 51 / 51；85.29 | 6.55 | 244,076（70/70） |
| Hermes | DeepSeek | 已验收 | 19 / 19；64.18 | 51 / 51；75.05 | 10.18 | 718,067（70/70） |
| Hermes | Qwen | 已验收 | 19 / 19；59.89 | 51 / 51；80.63 | 46.25 | 2,064,790（70/70） |
| Hermes | GPT | 已验收 | 19 / 19；69.51 | 51 / 51；88.83 | 4.80 | 409,669（70/70） |
| Hermes | Claude | 已验收 | 19 / 19；71.29 | 51 / 51；89.92 | 8.76 | 350,794（68/70） |
| OpenClaw | DeepSeek | 已验收 | 19 / 19；39.56 | 51 / 51；63.02 | 11.05 | 1,291,868（70/70） |
| OpenClaw | Qwen | 已验收 | 19 / 19；58.22 | 51 / 51；86.16 | 27.30 | 3,722,396（70/70） |
| OpenClaw | GPT | 已验收 | 19 / 19；64.75 | 51 / 51；90.36 | 4.26 | 600,477（70/70） |
| OpenClaw | Claude | 已验收 | 19 / 19；63.87 | 51 / 51；89.56 | 8.22 | 788,263（70/70） |

本表采用最终`formal-selected-snapshots.json`并运行`hai summary`复核；正式2h基线仍单独保留。
原始2h尝试、12h重跑、工程恢复及经审查选样的统计口径与来源见
[`REPORT.md`](../../run-artifacts/formal/repeat2-timeout12h-merged/REPORT.md)和
[`amendment-report.json`](../../run-artifacts/formal/repeat2-timeout12h-merged/amendment-report.json)。

### 1.4 Repeat 3

#### 1.4.1 限时2h正式轮

2026-11-12：16份正式配置已按当前`runtime-lock.json`核验任务清单与预装镜像，repeat3专用
矩阵dry-run通过并生成16条命令；本机四个锁定镜像均可检查到。所需`.env`路由变量、Docker、
本地代理和协议桥端口均通过启动前本机检查。

2026-11-12 00:29（上海）：按用户指定顺序启动Claude Code四组正式repeat3队列：DeepSeek → GPT →
Claude → Qwen，仅`skills_off`。顺序控制器为tmux session
`harbor-repeat3-claude-code-20261112`，队列日志位于
`logs/formal-experiments/repeat3-claude-code-sequence-20261112.queue.log`，各组独立日志使用正式run名。
00:30首组Job `d36c3b1a-c880-4830-abf5-c19dbc73ea4b`已创建，两个Trial容器正在运行；
当时尚无可用分数结果。

2026-11-13 17:10（上海）按用户指示，将正式时限内的`AgentTimeoutError`作为可评分协议零分，
不冒充官方VGB评分。Claude Code × DeepSeek的3项、Claude的1项以哈希绑定的
`baseline_score_dispositions`计0分；原始Trial结果与执行错误保留。重新运行`hai summary`后，
DeepSeek 70/70计分（Advanced 36.67、Basic 68.78），GPT 70/70计分（70.60、90.32），
Claude 70/70计分（73.38、87.06）；各组平均用时、token均值见下表。授权及应用清单位于本机
`run-artifacts/audit/repeat3-timeout-zero-20261113/`。

2026-11-14 06:29（上海）Claude Code × Qwen结束；12项7200秒`AgentTimeoutError`按同一授权
绑定为协议零分，原生错误保留。最终`hai summary`为70/70计分，Advanced 37.17、Basic 75.51；
平均用时与token见下表。应用记录追加在
`run-artifacts/audit/repeat3-timeout-zero-20261113/application.json`。

2026-11-13 23:43（上海）已登记Codex后续队列，tmux session
`harbor-repeat3-codex-follow-on-20261113`等待Claude Code队列正常退出（exit=0），随后依次派发
Codex × DeepSeek、GPT、Claude、Qwen。Codex四组在实际启动前均保持“未启动”。队列日志见
`logs/formal-experiments/repeat3-codex-sequence-20261113.queue.log`。

2026-11-14 14:59（上海）Codex × DeepSeek结束，70个slot均终态、62项计分；另有8项非超时错误
未评分（5项`ApiRateLimitError`、3项`VgbVerifierError`）。这些错误不适用超时零分规则，暂留待审；
分轨均分为Advanced 47.14、Basic 70.78。随后四个Codex批次均已结束；OpenAI、Anthropic、Qwen
已分别完成验收，DeepSeek的5项HTTP 429工程错误已按批准清单启动batch1恢复，尚未发布合并快照。

2026-11-16：Codex × DeepSeek 的batch1、batch2均已结束。用户将Basic 005、013、027按能力失败各计0；Advanced 018在两次批准恢复均以HTTP 429失败、替代额度耗尽后按能力失败计0且不再恢复。正式合并快照`codex-deepseek-repeat3-merged`保留65项原始代表、选入5项恢复代表，70/70计分；Advanced均分50.23、Basic均分67.30、整体均分62.67。原生执行错误4项保留，恢复尝试和授权证据未改写。发布后audit仍将三项未输出答案按底层`VgbVerifierError`列为scoring/pending-review建议；它们均有哈希绑定的能力零分裁决，不构成未评分缺口或新增恢复批准。验收证据见[Codex × DeepSeek Repeat3验收记录](../acceptance/2026-11-16-acceptance-repeat3-codex-deepseek.md)。

2026-11-16 12:35（上海）：按用户指定顺序将Hermes Repeat3队列改为GPT → Claude → Qwen → DeepSeek，并通过tmux session`harbor-repeat3-hermes-20261116`启动。GPT正式run`hermes-openai-repeat3`于15:17以exit 0结束；Basic 051原始Verifier导出解析失败，后按保存的Hermes session恢复并由官方VGB评分为0.924。16:30完成该组summary与最终验收，70项计分、保留1项原生`VgbVerifierError`。Claude正式run`hermes-anthropic-repeat3`随后启动；在该次记录时Claude运行中，Qwen与DeepSeek排队。会话恢复证据见[Basic 051恢复审计](../audit/2026-11-16-audit-hermes-openai-basic051-session-recovery.md)，最终验收见[Hermes × GPT Repeat3验收记录](../acceptance/2026-11-16-acceptance-repeat3-hermes-openai.md)。队列及启动清单位于本机`logs/formal-experiments/hermes-repeat3-sequence-20261116.{sh,launch.json}`，队列日志记录每组派发与结果。

2026-11-16 22:32（上海）：Hermes × Claude于19:19以exit 0结束，70个唯一slot均为原生官方VGB评分；`hai audit`检出0个失败和待审项，Trial reward、VGB产物与根结果70/70逐项一致。`hai summary`为Advanced 19/19（均分75.52）、Basic 51/51（均分88.92）、整体均分85.28；正式轮已验收，见[Hermes × Claude Repeat3审核与验收](../acceptance/2026-11-16-acceptance-repeat3-hermes-claude.md)。Qwen于19:19启动，截至本次核对仍在运行；DeepSeek未启动、保持排队。本次没有Agent重跑或重新评分。

2026-11-17 19:53（上海）：Hermes × Qwen Repeat3于18:46结束，70个Trial终态、9项原生执行错误。人工核验确认7项为正常7200秒`AgentTimeoutError`，按正式轮协议计0；另2项`NonZeroAgentExitCodeError`均在Hermes输出完整最终答案后达到`max_iterations_reached(90/90)`，Harbor记录命令exit 1，Verifier已生成原生评分：Advanced 019为0.0、Advanced 017为1.0。按用户裁定纳入评分，正式`hai summary`为70/70，Advanced均分59.03、Basic均分78.35、整体均分73.11；平均用时40.17分钟/slot，token覆盖70/70。9项生命周期错误仍保留；事后`hai audit`列9项待审、无批准恢复，不覆盖评分裁定。正式轮已验收，见[Hermes × Qwen Repeat3最终验收](../acceptance/2026-11-17-acceptance-repeat3-hermes-qwen.md)。Hermes × DeepSeek于11月18日00:35退出0，完成70/70原生评分、无执行错误并通过audit，正式轮已验收，见[Hermes × DeepSeek Repeat3最终验收](../acceptance/2026-11-18-acceptance-repeat3-hermes-deepseek.md)。本次未重跑Agent或Verifier。

2026-11-18 11:20（上海）：用户批准OpenClaw × DeepSeek/GPT五项未评分slot各作首次恢复：DeepSeek A006/B015/B016、GPT A015/A017。按冻结Job、模型和镜像生成两份审核版manifest，`hai recover --dry-run`分别核准3项和2项。OpenClaw四组正式队列仍在运行；恢复不会自动接续，须待当前队列结束后按用户后续逐项指示启动。自动audit manifest与正式结果未改写，恢复输出目录尚不存在。批准及调度边界见[OpenClaw Repeat3失败审计](../audit/2026-11-18-audit-openclaw-repeat3-deepseek-gpt.md)。

2026-11-19：OpenClaw × Qwen Repeat3于13:41（上海）结束，70项终态。用户裁定Advanced 012为正常7200秒超时，按哈希绑定的`baseline_score_dispositions`计0分、无需恢复；Advanced 001、006、016、018、019各批准首次恢复，加入下一轮计划，等待用户明确启动，不设置等待器。当前65/70计分（64项VGB评分、1项协议零分），5项未评分，尚未验收；表中均分仅覆盖当前计分项。审核manifest已补齐原始audit缺失的Trial身份，`hai recover --dry-run`核准5项，未执行恢复；人工执行门禁覆盖不改变技术根因判断。证据：[评分授权](../../run-artifacts/formal/openclaw-qwen-repeat3/operator-scoring-authorization-20261119.json)、[恢复批准](../../run-artifacts/formal/openclaw-qwen-repeat3/operator-recovery-approval-20261119.json)、[审核版manifest](../../run-artifacts/audit/openclaw-qwen-repeat3-20261119/operator-approved-recovery-manifest.json)。

2026-11-19首次恢复已全部结束：按用户裁定，7项官方评分（含0分）及Qwen A016/A019两项7200秒超时协议零分合计9项成功；仅DeepSeek A006、Claude A018两项未评分。第二轮审核清单各1项，冻结配置dry-run通过；用户随后明确要求并行启动，两项已于20:18（上海）同时进入第2/2次恢复，首检两个进程和容器均运行。四组均未发布正式合并验收。详见[首次恢复最终裁定表](../plan/2026-11-19-plan-openclaw-repeat3-recovery-sequence.md#首次恢复最终裁定2026-11-19)。

2026-11-19：OpenClaw × GPT与Qwen已执行`hai merge`并完成最终验收，各70/70计分，分别选入2项和5项恢复代表。GPT为70项官方评分、无代表执行错误；Qwen为67项官方评分及A012/A016/A019三项正常7200秒超时协议零分，保留4项代表执行错误。Qwen A006官方0分已按人工裁定确认恢复成功，事后audit的1项历史异常不再恢复。两组分轨均分、代表耗时与token覆盖已登记下表；正式统计仅使用merged快照。详见[GPT与Qwen合并验收](../acceptance/2026-11-19-acceptance-repeat3-openclaw-gpt-qwen.md)。

2026-11-19最终结案：DeepSeek A006第二轮恢复官方评分0.5；Claude A018第二轮再次120秒模型空闲超时、无完整终答，用户最终裁定能力失败、可评分0分且不再恢复。两组均实际完成`hai merge`和逐项验收，70/70计分；DeepSeek选入3项恢复代表、无代表执行错误，Claude选入1项恢复代表，67项官方评分与A006/A011协议零分、A018能力零分合计70项计分，保留3项代表执行错误。台账表格如下；正式矩阵总进度48/48组。详见[DeepSeek与Claude合并验收](../acceptance/2026-11-19-acceptance-repeat3-openclaw-deepseek-claude.md)。

| Harness | Model | 进度 | Advanced：计分样本 / 19；均分 | Basic：计分样本 / 51；均分 | 平均用时（分钟/slot） | 平均token（input+output/slot；覆盖/70） |
| --- | --- | --- | --- | --- | ---: | ---: |
| Claude Code | DeepSeek | 已验收 | 19 / 19；36.67 | 51 / 51；68.78 | 21.81 | 1,081,250（70/70） |
| Claude Code | Qwen | 已验收 | 19 / 19；37.17 | 51 / 51；75.51 | 57.46 | 4,122,202（70/70） |
| Claude Code | GPT | 已验收 | 19 / 19；70.60 | 51 / 51；90.32 | 5.64 | 646,783（70/70） |
| Claude Code | Claude | 已验收 | 19 / 19；73.38 | 51 / 51；87.06 | 6.98 | 271,702（70/70） |
| Codex | DeepSeek | 已验收 | 19 / 19；50.23 | 51 / 51；67.30 | 14.60 | 954,905（70/70） |
| Codex | Qwen | 已验收 | 19 / 19；37.78 | 51 / 51；83.37 | 45.70 | 3,893,365（70/70） |
| Codex | GPT | 已验收 | 19 / 19；60.22 | 51 / 51；89.56 | 3.39 | 783,588（70/70） |
| Codex | Claude | 已验收 | 19 / 19；73.40 | 51 / 51；88.50 | 4.79 | 280,240（70/70） |
| Hermes | DeepSeek | 已验收 | 19 / 19；49.93 | 51 / 51；71.69 | 9.65 | 399,027（70/70） |
| Hermes | Qwen | 已验收 | 19 / 19；59.03 | 51 / 51；78.35 | 40.17 | 1,702,970（70/70） |
| Hermes | GPT | 已验收 | 19 / 19；59.11 | 51 / 51；90.44 | 4.54 | 387,439（70/70） |
| Hermes | Claude | 已验收 | 19 / 19；75.52 | 51 / 51；88.92 | 6.87 | 465,892（70/70） |
| OpenClaw | DeepSeek | 已验收 | 19 / 19；35.47 | 51 / 51；63.70 | 11.15 | 1,522,139（70/70） |
| OpenClaw | Qwen | 已验收 | 19 / 19；39.22 | 51 / 51；83.06 | 28.90 | 3,744,592（70/70） |
| OpenClaw | GPT | 已验收 | 19 / 19；62.56 | 51 / 51；88.86 | 4.13 | 655,674（70/70） |
| OpenClaw | Claude | 已验收 | 19 / 19；60.62 | 51 / 51；90.80 | 9.13 | 760,017（70/70） |

#### 1.4.2 合并12h超时补跑轮

2026-11-22：正式合并发布并完成最终验收，16/16组、1120/1120计分。
冻结campaign的38项候选全部完成官方评分，其中27项非零分、11项有效零分；
选入38项12h补跑代表，其余1082项沿用原代表，无deferred或待评分项。
本视图为“原2h尝试 + 超时slot的12h补跑”，不作为统一单次12h实验，也不覆盖第1.4.1节正式2h基线。
整体均分76.55，Advanced 304/304、均分58.91；Basic 816/816、均分83.12。

| Harness | Model | 进度 | Advanced：计分样本 / 19；均分 | Basic：计分样本 / 51；均分 | 平均用时（分钟/slot） | 平均token（input+output/slot；覆盖/70） |
| --- | --- | --- | --- | --- | ---: | ---: |
| Claude Code | DeepSeek | 已验收 | 19 / 19；41.93 | 51 / 51；70.52 | 19.75 | 1,065,552（70/70） |
| Claude Code | Qwen | 已验收 | 19 / 19；57.34 | 51 / 51；86.26 | 64.85 | 4,785,907（70/70） |
| Claude Code | GPT | 已验收 | 19 / 19；70.60 | 51 / 51；90.32 | 5.64 | 646,783（70/70） |
| Claude Code | Claude | 已验收 | 19 / 19；76.01 | 51 / 51；87.06 | 9.51 | 277,527（70/70） |
| Codex | DeepSeek | 已验收 | 19 / 19；50.23 | 51 / 51；67.30 | 14.60 | 954,905（70/70） |
| Codex | Qwen | 已验收 | 19 / 19；54.52 | 51 / 51；87.06 | 41.49 | 3,352,450（70/70） |
| Codex | GPT | 已验收 | 19 / 19；60.22 | 51 / 51；89.56 | 3.39 | 783,588（70/70） |
| Codex | Claude | 已验收 | 19 / 19；73.40 | 51 / 51；88.50 | 4.79 | 280,240（70/70） |
| Hermes | DeepSeek | 已验收 | 19 / 19；49.93 | 51 / 51；71.69 | 9.65 | 399,027（70/70） |
| Hermes | Qwen | 已验收 | 19 / 19；67.25 | 51 / 51；85.90 | 42.14 | 1,725,593（70/70） |
| Hermes | GPT | 已验收 | 19 / 19；59.11 | 51 / 51；90.44 | 4.54 | 387,439（70/70） |
| Hermes | Claude | 已验收 | 19 / 19；75.52 | 51 / 51；88.92 | 6.87 | 465,892（70/70） |
| OpenClaw | DeepSeek | 已验收 | 19 / 19；35.47 | 51 / 51；63.70 | 11.15 | 1,522,139（70/70） |
| OpenClaw | Qwen | 已验收 | 19 / 19；42.90 | 51 / 51；83.06 | 25.59 | 3,269,799（70/70） |
| OpenClaw | GPT | 已验收 | 19 / 19；62.56 | 51 / 51；88.86 | 4.13 | 655,674（70/70） |
| OpenClaw | Claude | 已验收 | 19 / 19；65.59 | 51 / 51；90.80 | 6.35 | 600,048（70/70） |

统计入口为[最终验收选择清单](../../run-artifacts/formal/repeat3-timeout12h-20261122/accepted-selected-snapshots.json)，
已逐组运行`hai audit`、并以`hai summary`复核16组与1120个唯一slot；
根结果、分轨统计、最终Trial身份及38份替换原生结果SHA256一致。
全部代表计时完整，缺失/无效均为0；时长仅统计所选代表，不累计失败重试。
原2h结果、加时执行产物、审批与归档的失败尝试完整保留。

已承接3项未替换代表此前恢复的token元数据，另从日志恢复本轮6次尝试的记录用量。
其中OpenClaw Qwen A016最终代表恢复input 2,556,846、output 125,443、cache 2,396,800；
排除1条CLI累计摘要，cache已包含在input内。最终38项补跑代表和1120项合并代表的
input/output覆盖均完整；两次归档Claude Code仅恢复已记录input/output，cache未知；
20次归档Codex网络协议桥失败无有效用量证据，不补0、不计入代表均值。
所有恢复写入独立元数据视图，冻结源、原生失败记录及正式合并回执哈希均未改写。

发布后保留11项原生生命周期异常；audit另列8项历史诊断建议，均已与有效官方评分或
既有人工零分裁定逐项对账，属于已结案计分结果，无新增恢复授权或未评分缺口。
OpenClaw Qwen A012最后补跑得分0.698；A016按人工能力失败接受已有官方parse-error 0分，继续保留异常。
本轮64次尝试（含归档尝试）的累计耗时约84.02 Trial小时，仅用于消耗披露，不混入本表代表均值。

[正式合并报告](../../run-artifacts/formal/repeat3-timeout12h-20261122/amendment-report.json)、
[最终验收记录](../acceptance/2026-11-22-acceptance-repeat3-timeout12h.md)、
[逐项验收证据](../../run-artifacts/audit/repeat3-timeout12h-completion-check-20261122/final-acceptance.json)、
[token恢复依据](../../run-artifacts/audit/repeat3-timeout12h-completion-check-20261122/rerun-token-recovery.json)。
执行中断、卷名迁移、恢复审批与尝试重置的历史过程见
[Repeat3超时补跑计划及执行记录](2026-11-19-plan-repeat3-timeout12h.md)。

### 1.5 结果来源与后续更新

本节 A–S 来源表记录 VGB 0.10.0、71题原始执行/恢复来源及冻结条件，不再重复列示旧视图均分；
当前19题 Advanced 台账见第1.2节，RC任务身份迁移见第1.6节。

| 来源 | 来源 run／补跑目录 | 本次入选快照（相对 `run-artifacts/formal/`） | 核对日期 | 缺失与验收备注 |
| --- | --- | --- | --- | --- |
| A | `claude-code-deepseek-repeat1` | `claude-code-deepseek-repeat1-merged` | 2026-10-16 | 已验收；advanced/basic 缺失均为 0。3 条 basic 记录为 7200 秒正常超时，属于有效能力观测，保留分数且不再补跑；其余工程失败已由 recovery batch1/2 处理 |
| B | `claude-code-qwen-repeat1` | `claude-code-qwen-repeat1` | 2026-10-17 | 旧条件根汇总已从 20 份原生 Trial 结果重建；JobConfig、协议范围、slot 清单与 tasks 已收敛为 advanced 20 题，51 个未执行 basic 预定项移除并归档原 71 题版本。12 个原始结果已评分，7 个 setup 工程失败转为来源 F 的新条件恢复；020 为超时记录 |
| C | `claude-code-qwen-repeat1-preinstalled` | `claude-code-qwen-repeat1-preinstalled` | 2026-10-17 | 预装镜像条件；51 个 basic slots 全部结束，49 个有原始评分，另 2 个为 7200 秒 AgentTimeoutError；最终均分按 51 个 slots 计，两个超时各按 0 |
| D | `claude-code-openai-repeat1` | `claude-code-openai-repeat1` | 2026-10-18 | 预装镜像条件；71 个 slots 全部结束，70 个有 VGB 评分，Advanced 004 为 7200 秒 `AgentTimeoutError`，按 0 计入。 |
| E | `claude-code-anthropic-repeat1` | `claude-code-anthropic-repeat1` | 2026-10-18 | 预装镜像条件；71 个 slots 全部结束。advanced 有 18 个原始评分，1 个 `AgentSafetyRefusalError` 与 1 个 `AgentTimeoutError` 均按用户决定计 0。 |
| F | `claude-code-qwen-repeat1-advanced-preinstalled-recovery-batch1` | `claude-code-qwen-repeat1-advanced-preinstalled-recovery-batch1` | 2026-10-18 | 7 个获批 setup 工程失败均已结束；4 个补跑 Job 成功，3 个虽生命周期失败但保留有效 VGB 证据。按用户批准的临时条件变更参与来源 G 的 advanced 合并选择。 |
| G | `claude-code-qwen-repeat1` + 来源 F | `claude-code-qwen-repeat1-merged` | 2026-10-18 | 临时允许原始 `runtime_install` 与补跑 `preinstalled` 条件合并；advanced 20 个 slots 中两个 7200 秒超时按 0 计入。该快照仅用于本轮最终统计，条件变更记录在 `merge-metadata.json`。 |
| H | `hermes-anthropic-repeat1` + recovery batch1 | `hermes-anthropic-repeat1-merged` | 2026-10-20 | 按用户批准在独立 reconciled 快照中补充 7 个缺失 slot 的合成占位锚点，实际评分取自 recovery 原生结果；原始 run 与原 recovery 保留。71/71 可评分；`AgentSafetyRefusalError` 标准化为 `safety_refusal_error`，与 Advanced 004 的 `AgentTimeoutError` 均按 0 计入且不可重跑。`hai summary` 保留 2 条执行错误，但全部 71 条参与评分；内部 run ID 为 `hermes-anthropic-repeat1-reconciled`。来源与人工评分记录见 `operator-reconciliation.json`、`operator-scoring-override.json`。 |
| I | `codex-openai-repeat1` | `codex-openai-repeat1` | 2026-10-20 | Audit 未发现失败 slot；71/71 完成评分。 |
| J | `hermes-openai-repeat1` | `hermes-openai-repeat1` | 2026-10-20 | Audit 未发现失败 slot；71/71 完成评分。 |
| K | `openclaw-anthropic-repeat1` + recovery batch1/2 | `openclaw-anthropic-repeat1-merged` | 2026-10-20 | 按已审核决定将 batch1 Advanced 004、012 判为 DNS 工程失败，选入 batch2；共 6 项恢复结果入选。batch2 新预装镜像的显式条件变更保留在快照证据中。Advanced 004 的无最终答案终态零分和原始 Advanced 014 的安全拒答零分均保留，不再补跑。合并后 audit 无失败 slot；人工决定及应用记录见 `operator-merge-decisions-20261020.json`、`operator-merge-application.json`。 |
| L | `hermes-deepseek-repeat1` | `hermes-deepseek-repeat1` | 2026-10-21 | 用户验收；按人工评分裁定 71/71 全部计分。Advanced 008 与 Basic 030 保留执行错误并各计 0；Basic 025 采用官方 VGB 评分 0.544，并按批准从最终错误计数中移除。底层 Harbor Trial 证据保留；评分与状态裁定见 `operator-scoring-override.json`。 |
| M | `openclaw-openai-repeat1` + recovery batch1/2 | `openclaw-openai-repeat1-merged` | 2026-10-22 | 已正式合并并验收；56 个原始结果、6 个 batch1 结果、9 个 batch2 结果构成 71 个独立 slots。Advanced 004 的 provider 超时零分按用户裁决保留；Advanced 019 从父会话提取实际终态回答（answer=null），经官方 verifier 评分为 0，并清除误报的 incomplete 错误状态；Basic 025 的真实零分保留。合并后 audit 无失败 slot，summary 错误和取消均为 0。显式镜像条件变更、24 条绑定 Trial ID/结果哈希的替换裁决及完整尝试记录保留在 merge-metadata.json 和证据目录；提取重评记录见对应 Trial 的 manual-verification.json。 |
| N | `hermes-qwen-repeat1` | `hermes-qwen-repeat1` | 2026-10-22 | 用户人工验收当前 71/71 计分结果；62 项官方 VGB 评分 + 9 项 7200 秒协议超时按批准各计 0。Advanced 004 经离线产物校验后使用实际最后回复重评为 0；原容器已清理，历史环境最终校验超时记录保留。Advanced 016、018、Basic 030 达到 90 轮预算后仍输出总结，CLI exit 1 与已有评分并存，原分数保留。13 条执行异常保留（Advanced 10、Basic 3），不以验收状态清除错误。根评分汇总已按真实 Trial 重建，来源见 operator-scoring-override.json、Advanced 004 的 manual-verification.json 及 run-artifacts/analysis/hermes-qwen-resolution-20261022/REVIEW.md。 |
| O | `codex-anthropic-repeat1` + recovery batch1 | `codex-anthropic-repeat1-merged` | 2026-10-22 | 已按用户裁决正式合并；27 个原始结果 + 44 个恢复结果构成 71 个独立 slots。Advanced 004 达到 7200 秒，保留官方零分；Advanced 014 空输出按用户裁决视为能力失败、可评分零分，标记 operator_capability_zero，不冒充官方 verifier 评分。两项原始执行错误保留，合并后 audit 无待处理 slot，summary 为 71/71 计分、2 项执行错误。替换裁决绑定原始 Trial ID/结果哈希，见 merge-metadata.json；计零证据见对应 Trial 的 operator-scoring-disposition.json。 |
| P | `codex-deepseek-repeat1` + recovery batch1/2 | `codex-deepseek-repeat1-merged` | 2026-10-23 | 正式合并，14 个 batch1 与 10 个 batch2 替换结果入选；恢复使用已批准的自定义 Responses provider 条件，并按 `new_condition_observation` 保留。Advanced 020 使用已评分答案 0.148854，429 不阻止选样；Advanced 002 两次恢复耗尽后按用户裁定计 0。Basic 029、030 为原始 7200 秒超时，按本台账规则计 0。71/71 计分；`hai summary` 保留 3 项执行错误；merged audit 仍列出 Basic 029/030 两个不可补跑超时槽位，错误证据保留。评分裁定见 merged `operator-scoring-override.json` 与 Trial disposition 记录。 |
| Q | `openclaw-deepseek-repeat1` + recovery batch1 | `openclaw-deepseek-repeat1-merged` | 2026-10-23 | 正式合并，5 个经日志确认的 API 429 恢复结果入选。Advanced 004 原始 7200 秒超时按正式协议计 0，原始 Trial 错误保留。71/71 计分；`hai summary` 保留 1 项执行错误，merged audit 仍列出 Advanced 004 待复核；评分覆盖见 merged `operator-scoring-override.json`，原始结果与覆盖前快照均保留。 |
| R | `codex-qwen-repeat1` + recovery batch1 | `codex-qwen-repeat1-merged` | 2026-10-26 | 通过 native Trial 结果重建完整 71-slot viewer 投影后合并。Advanced 013 网络中断补跑成功，VGB 得分 1.0；Advanced 014 从完整 Codex turn 重建 trajectory 并用正式 VGB artifact 恢复 0.65 分。71/71 可评分，保留 7 项执行错误；其中 7 项能力超时均有有效 VGB 零分。 |
| S | `openclaw-qwen-repeat1` + recovery batch1/2 | `openclaw-qwen-repeat1-merged` | 2026-10-26 | Advanced 004 两次获批补跑均因工程故障失败，恢复预算耗尽后按用户裁定计可评分 0；另 5 个 7200 秒能力超时按用户裁定各计 0。执行错误与三次尝试证据均保留。71/71 可评分；`hai audit` 无待处理 recovery slot。 |

来源 A 的 `summary` 内部原始 run ID 为历史名称 `claude-code-vgb-deepseek-cross-provider`，
与规范目录的对应关系见[恢复与目录迁移记录](../plan/2026-10-15-plan-native-recovery-concurrency-merge.md)。
Qwen 的首轮 71 个 slot 跨两个冻结环境；本轮按用户明确授权，将来源 F 作为 advanced 的临时新条件观测纳入来源 G 的最终选择，不新增正式 repeat。来源 F 的条件 ID 为 `claude-code-qwen-repeat1-advanced-preinstalled-20261017`，通过 manifest 的显式 `condition_change` 绑定目标材料化快照与锁文件哈希；每个恢复 Job 记录 `statistical_role: new_condition_observation`。basic 仍使用来源 C 的预装结果，7 个任务的来源关联和实际尝试次数保留。

条件变更、批准清单、材料化快照及旧 71 题范围归档位于本地 `run-artifacts/analysis/qwen-repeat1-preinstalled-recovery-20261017/`；范围修订说明另存于旧 run 的 `scope-amendment.json`。旧 basic 任务文件移至归档，仅预装 basic 目录拥有实际执行结果。历史 `interrupted-assessed` 快照保留为证据，正式查阅旧 advanced 使用修复后的来源 B。

本台账已收录 16/48 个 repeat1 子实验的最终验收结果。来源 H 按人工批准的临时补充与终态错误计零口径验收；来源 I、J、K、M 均经 audit 确认无失败 slot，71/71 计分结果完整；来源 K 按人工审核保留 Advanced 004、014 的零分及其未输出答案的事实。来源 L 按用户验收口径计分 71/71，其中两个保留的执行错误各计 0；Basic 025 的执行错误状态在正式评分视图中关闭，原始 Trial 失败证据仍保留。来源 M 按用户裁决保留 Advanced 004 零分，Advanced 019 提取真实回答重评为零分；两批补跑不新增 repeat，正式统计仅选取合并快照。来源 N 经用户人工验收，62 项官方评分与 9 项协议超时零分合计 71/71 计分；13 条原始执行异常继续保留，不将人工验收等同于无错误执行。来源 O 已合并并按用户裁决保留 Advanced 004、014 零分及两项执行错误；来源 P 按自定义 provider 条件变更与人工评分裁定合并，71/71 计分且保留 3 项执行错误；来源 Q 合并 5 个恢复结果并按协议将 Advanced 004 超时计零，仍保留 1 项执行错误。来源 R、S 为 Codex × Qwen 与 OpenClaw × Qwen repeat1；两组均 71/71 计分并保留各自 execution error。来源 S 的 Advanced 004 在两次补跑均失败、额度耗尽后按用户裁定计零；来源 R 的 Advanced 014 轨迹与评分文件从已验证证据恢复后纳入合并。正式统计仅使用各来源的 merged 快照，不重复计入原始 run。

核对现有结果的只读命令：

```bash
uv run --locked --python 3.12 hai summary \
  run-artifacts/formal/claude-code-deepseek-repeat1-merged
```

新增子实验遵循[正式方案第7.1节](formal-experiment-plan.md#71-输出目录结构)的目录命名规则。
将其选定快照加入命令，并在对应 repeat 行填写两个 track 的已评分数与均分；
若存在未评分项，在来源表注明数量、原因及恢复状态。跨 repeat 汇总时继续按 track、harness、model 分开统计，
同时报告各 repeat 的覆盖情况。

---

### 1.6 RC任务集迁移与当前正式结果（2026-10-30）

旧2小时基线与已发布12小时补跑合并版均由1136条投影为1120条，删除16个旧IR题slot；
16个后续Advanced ID在每个组合中改名。原始Trial、slot、回答、评分版本、人工计分和历史成本均保留。

| 视图 | 组合 | 每组题数 | 计分记录 | 均分 |
| --- | ---: | ---: | ---: | ---: |
| 原始2小时基线迁移 | 16 | 70 | 1120 | 0.751390559868 |
| 当前补跑合并迁移 | 16 | 70 | 1120 | 0.767389621830 |

本机入口：`run-artifacts/formal/CURRENT.md`；机器入口：`run-artifacts/formal/current-selection.json`。
原始文件哈希、逐条评分和证据相等性已核验，不重评、不改写历史冻结条件。
旧日期研究报告保持原样；新入口提供两套口径切换。历史尝试消耗包含退役题，不作为70题运行成本。
详见[接入验收](../acceptance/2026-10-30-acceptance-vgb-rc-upgrade.md)。

2026-10-31 完成状态复核：campaign `state.json` 为 `complete=true/status=completed`，
2026-10-30 发布检查确认 1136 个旧 slots 中 36 个替换、1100 个保留（含 8 个冻结项），
`summary_exit_code=0`。发布入口为 `run-artifacts/formal/repeat1-timeout12h-20261027/`；
RC迁移后的当前入口见本节。早期 `effective-scope-state.json` 是历史快照，
其中 pending/interrupted 数量不代表最终 campaign 状态；本轮未改写该证据。

---

## 2. 开放生成

### 2.1 统计口径与验收边界

- 每个repeat覆盖16个harness × model组合；RDKit为10题，xTB为20题，均仅统计skills_off。两条track的得分、token和用时分别列示，不使用混合均值代替分轨结果。
- 得分是hai summary的run_track均分乘以100，保留两位小数；计分覆盖包含明确的协议零分，但协议零分不冒充官方VGB评分。
- 平均token为每个入选slot最终原生Trial的agent_result.n_input_tokens + n_output_tokens，按该track已知计数求均值并标注覆盖数；input已包含cache，不重复相加。缺失值不按0计。
- 平均用时沿用性质计算台账口径：该track入选slot的Trial生命周期时长总和除以入选slot数，单位分钟/slot，标注计时覆盖。它不是单独的Agent阶段用时，也不累计被替代尝试。
- 未启动的指标记为“—”，不表示0分。原始轮已结束但尚无正式验收时标为“已结束待验收”；恢复或合并后的代表需另行核对并更新同一repeat，不能计作新repeat。

### 2.2 Repeat 1

2026-11-26验收更新：Claude Code × Qwen旧2h原始轮由“已结束待验收”更新为“已验收”；11项官方评分与19项正常Agent超时协议零分合计30/30，原生错误保留。超时补跑尚未启动，详见[验收记录](../acceptance/2026-11-26-acceptance-open-generation-repeat1-claude-code-qwen.md)。

2026-11-26 15:32（上海）启动Qwen直接12h串行队列；15:46按用户要求中断Codex并回收容器，15:49删除失败启动记录并在协议桥恢复后重新启动；Hermes及OpenClaw未派发，尚无最终统计或验收。详见[运行方案](formal-experiment-plan.md#2026-11-24-qwen直接12h协议)。

2026-11-26局部更新：OpenClaw × DeepSeek由“已合并待验收”更新为“已验收”，
以30/30计分的最终合并代表为依据，整体49.37分，入选代表无执行错误、audit无待审。
017／018／020选入获批第二次成功Trial；首次中断／失败证据及两次恢复额度保留，
不按分数择优。本次仅更新该组合，其余组合状态仍为各自注明日期的历史核对。
证据与边界见[验收记录](../acceptance/2026-11-26-acceptance-open-generation-repeat1-openclaw-deepseek.md)及[合并修复核验](../audit/2026-11-26-audit-open-generation-openclaw-deepseek-merge.md)。

#### 2.2.1 RDKit（10题）

| Harness | Model | 进度 | 计分样本 / 10；均分 | 平均token（input+output/slot；覆盖/10） | 平均用时（分钟/slot；覆盖/10） |
| --- | --- | --- | --- | ---: | ---: |
| Claude Code | DeepSeek | 已验收 | 10 / 10；81.12 | 380,862（10/10） | 8.28（10/10） |
| Claude Code | Qwen | 已验收（2h） | 10 / 10；85.86 | 2,837,888（10/10） | 36.29（10/10） |
| Claude Code | GPT | 已验收 | 10 / 10；95.81 | 196,809（10/10） | 2.20（10/10） |
| Claude Code | Claude | 已验收 | 10 / 10；95.75 | 69,463（10/10） | 0.55（10/10） |
| Codex | DeepSeek | 已验收（合并代表） | 10 / 10；87.59 | 184,921（10/10） | 3.03（10/10） |
| Codex | Qwen | 未启动 | — | — | — |
| Codex | GPT | 已验收 | 10 / 10；95.86 | 175,804（10/10） | 2.15（10/10） |
| Codex | Claude | 已验收（合并代表） | 10 / 10；87.37 | 44,778（10/10） | 0.83（10/10） |
| Hermes | DeepSeek | 进行中 | — | — | — |
| Hermes | Qwen | 未启动 | — | — | — |
| Hermes | GPT | 排队未启动 | — | — | — |
| Hermes | Claude | 已验收 | 10 / 10；95.80 | 53,822（10/10） | 1.47（10/10） |
| OpenClaw | DeepSeek | 已验收（合并代表） | 10 / 10；84.44 | 172,115（10/10） | 3.32（10/10） |
| OpenClaw | Qwen | 未启动 | — | — | — |
| OpenClaw | GPT | 排队未启动 | — | — | — |
| OpenClaw | Claude | 排队未启动 | — | — | — |

#### 2.2.2 xTB（20题）

| Harness | Model | 进度 | 计分样本 / 20；均分 | 平均token（input+output/slot；覆盖/20） | 平均用时（分钟/slot；覆盖/20） |
| --- | --- | --- | --- | ---: | ---: |
| Claude Code | DeepSeek | 已验收 | 20 / 20；22.22 | 1,157,721（20/20） | 28.17（20/20） |
| Claude Code | Qwen | 已验收（2h） | 20 / 20；8.29 | 7,843,534（20/20） | 115.45（20/20） |
| Claude Code | GPT | 已验收 | 20 / 20；92.15 | 3,075,381（20/20） | 18.54（20/20） |
| Claude Code | Claude | 已验收 | 20 / 20；82.97 | 1,889,126（20/20） | 52.51（20/20） |
| Codex | DeepSeek | 已验收（合并代表） | 20 / 20；35.14 | 1,339,752（20/20） | 22.58（20/20） |
| Codex | Qwen | 未启动 | — | — | — |
| Codex | GPT | 已验收 | 20 / 20；98.48 | 2,344,444（20/20） | 12.21（20/20） |
| Codex | Claude | 已验收（合并代表） | 20 / 20；85.03 | 770,219（20/20） | 28.41（20/20） |
| Hermes | DeepSeek | 进行中 | — | — | — |
| Hermes | Qwen | 未启动 | — | — | — |
| Hermes | GPT | 排队未启动 | — | — | — |
| Hermes | Claude | 已验收 | 20 / 20；82.97 | 1,418,757（20/20） | 42.98（20/20） |
| OpenClaw | DeepSeek | 已验收（合并代表） | 20 / 20；31.84 | 937,778（20/20） | 12.55（20/20） |
| OpenClaw | Qwen | 未启动 | — | — | — |
| OpenClaw | GPT | 排队未启动 | — | — | — |
| OpenClaw | Claude | 排队未启动 | — | — | — |

2026-11-22核对：Claude Code × DeepSeek原始轮30个唯一slot均已终态并计分；RDKit 10/10均为完成记录，xTB 20/20中有两项7200秒Agent超时，按协议零分纳入均分。原始生命周期仍保留2项失败；hai audit检出0个待恢复slot，不等于30项均有官方VGB评分。该组已按用户授权正式验收；原生执行错误和协议零分仍保留。token与Trial计时均覆盖30/30，指标只取该原始轮代表。

本机证据：[冻结协议](../../run-artifacts/formal/claude-code-deepseek-open-generation-repeat1/protocol.json)、[原始结果](../../run-artifacts/formal/claude-code-deepseek-open-generation-repeat1/results.json)、[运行清单](../../run-artifacts/formal/claude-code-deepseek-open-generation-repeat1/run-manifest.json)、[hai audit清单](../../run-artifacts/audit/open-generation-repeat1-claude-code-deepseek-20261122/claude-code-deepseek-open-generation-repeat1-audit.json)。这些产物被Git忽略；本表仅登记聚合指标与审计边界。正式裁定见[本组验收记录](../acceptance/2026-11-22-acceptance-open-generation-repeat1-claude-code-deepseek.md)。

2026-11-22启动记录：用户批准Claude Code后续三组按Claude → GPT → Qwen串行执行。Claude原始轮已通过化学预检，冻结30个唯一skills_off slot并启动Trial；GPT、Qwen尚未派发。前一组正常结束且30条Trial结果完整后，队列才启动下一组；异常则停止待审。本记录不是这三组的完成或验收。实时状态见[本机串行队列](../../run-artifacts/temporary/open-generation-claude-code-followups-20261122/status.json)。

2026-11-23验收更新：Claude、GPT依次完成并经用户授权验收，新增2组使repeat1已验收3/16。两组各30/30计分、token与Trial计时覆盖完整；Claude保留xTB 014的一项正常超时协议零分，GPT无执行错误。验收前后audit均无待处理项，原生证据哈希不变。Qwen已由队列接续运行，其未完成指标仍记“—”；上述2026-11-22启动记录保留为历史状态。详见[Claude／GPT验收记录](../acceptance/2026-11-23-acceptance-open-generation-repeat1-claude-code-claude-gpt.md)。

2026-11-24终态更新：旧状态“Qwen运行中”改为“已结束待验收”。串行队列于上海时间08:15结束，Qwen原始轮30/30计分；RDKit正常完成9项、超时协议零分1项，xTB正常完成2项、超时协议零分18项。19项原生执行错误保留，token及Trial计时覆盖均为30/30。今日重新执行hai summary与hai audit，0个待恢复／待审／批准slot；根结果仍无protocol_round_status=accepted，故已验收计数维持3/16。依据见[终态复核](../audit/2026-11-23-audit-open-generation-execution-behavior.md#2026-11-24-qwen终态复核)及[本次审计](../../run-artifacts/temporary/open-generation-next-batch-20261124/qwen-audit.json)。未重跑、重评或改写原始结果。下一批Codex repeat1的准备范围见[实验方案](formal-experiment-plan.md#2026-11-24下一批准备)。

2026-11-24后续计划修订：优先各harness的DeepSeek → GPT → Claude，Qwen延后；新Qwen原始轮直接使用43200秒上限，并按Agent阶段时长分为≤2h完成、>2h且≤12h完成、达到12h预算未完成三类。上表Claude Code × Qwen repeat1仍为旧2h历史观察，不能改归12h未完成。适用范围与异常单列口径见[协议修订](formal-experiment-plan.md#2026-11-24-qwen直接12h协议)。

2026-11-24 11:40（上海）按用户最新安排启动Codex × GPT → Claude串行批次；DeepSeek明确延期，Qwen不在本批。GPT已进入启动流程、化学预检通过；Claude须等前组30个唯一slot计分完整且audit无待处理项后接续。本记录仅说明启动与排队，不计作完成或验收；实时状态见[本机队列](../../run-artifacts/temporary/open-generation-codex-gpt-claude-20261124/status.json)。

2026-11-24恢复更新：GPT、Claude两组原始轮均已结束；依次hai audit，GPT无待处理项，Claude的RDKit 010、xTB 010为待审项。用户明确裁定两项均为工程错误并批准恢复；原自动分类不改写，批准绑定原始Trial UUID、原生结果／条件及日志哈希。RDKit为空原生回答、0输出token，尚不能区分上游与桥接根因；xTB在宽泛pkill命令后退出143，已有零分来自被中断的进度说明，不是有效最终提交。原始结果、错误及评分保留。

两项hai recover dry-run均通过，已启动`codex-anthropic-open-generation-repeat1-recovery-batch1`，两个Trial容器均确认运行。仅skills_off、第1/2次工程替代、Agent 7200秒、Verifier 180秒、并发2，未改模型、提示或镜像，未自动合并／验收。证据：[用户批准与源哈希](../../run-artifacts/audit/open-generation-codex-claude-recovery-20261124/authorization.json)、[冻结批准清单](../../run-artifacts/audit/open-generation-codex-claude-recovery-20261124/approved-manifest.json)、[启动记录](../../run-artifacts/audit/open-generation-codex-claude-recovery-20261124/launch.json)、[实时恢复状态](../../run-artifacts/formal/codex-anthropic-open-generation-repeat1-recovery-batch1/recovery-state.json)。原清单保存在证据目录manifest-before-approval.json；恢复完成后另行审计代表选择。

2026-11-24 batch1复核：两项恢复均已结束，xTB 010正常完成、官方VGB得分1.0；RDKit 010再次空回答，input 15291／output 0，Agent阶段11.425秒，未获得评分。hai audit仍有1项待审、无批准恢复；合并dry-run无冲突但RDKit仍为scoring_pending，未发布合并或验收。安全拒答尚无直接证据；当前协议转换可丢失独立refusal字段，不能仅由空文本认定或排除拒答，详见[恢复复核与空回答诊断](../audit/2026-11-24-audit-codex-claude-open-generation-recovery.md)。

2026-11-24 batch2结案：用户再次批准RDKit 010为工程错误，并授权“最后一次仍空且额度耗尽则能力零分”。batch2再次input 15291／output 0，已确认2/2次工程替代耗尽，按授权记录operator_capability_zero=0、不再恢复。发布`codex-anthropic-open-generation-repeat1-merged`，28项原始＋xTB 010 batch1＋RDKit 010 batch2构成30/30计分；1项原生错误保留，merged audit无待处理项，尚未正式验收。安全拒答仍未证实，历史失败分类及证据未改写；详见[最终裁定与合并记录](../audit/2026-11-24-audit-codex-claude-open-generation-recovery.md#batch2终态与条件裁定应用)。

2026-11-24正式验收：Codex × GPT原始轮与Codex × Claude合并代表均经用户授权验收，开放生成repeat1已验收5/16。两组各30/30计分；GPT为30项官方评分、无执行错误，Claude为29项官方评分＋RDKit 010人工能力零分，保留1项原生错误。两组每轨token及Trial计时覆盖完整，验收前后audit无待处理项；源证据、冻结条件及恢复历史哈希不变，仅最终代表新增protocol_round_status=accepted。完整指标、代表来源和证据见[Codex × GPT／Claude验收](../acceptance/2026-11-24-acceptance-open-generation-repeat1-codex-gpt-claude.md)。

2026-11-24 20:56（上海）按用户最新指令启动四组串行队列：Hermes × Claude → Codex × DeepSeek → Hermes × DeepSeek → Hermes × GPT。此前Codex × DeepSeek延期状态由本次显式启动授权取代；当前仅Hermes × Claude已创建Job、冻结30个skills_off slot并启动两个Trial容器，后三组排队。四组各30题，共120个slot，均为repeat1、Agent 7200秒、Verifier 180秒、每Job并发2；不含Qwen。Hermes及Codex固定镜像与宿主化学预检passed，完整矩阵配置校验通过。前组正常退出、30个唯一slot全部计分且audit无待处理项后接续，异常停止待审；不自动恢复或验收。运行状态与配置／runtime-lock哈希、授权见[本机队列](../../run-artifacts/temporary/open-generation-hermes-codex-four-20261124/status.json)及[启动授权](../../run-artifacts/temporary/open-generation-hermes-codex-four-20261124/launch-authorization.json)。此记录不将排队组计作已启动或已完成。

2026-11-25进度与恢复：Hermes × Claude于上海时间04:59结束，30/30计分；xTB 020为7200秒超时协议零分，audit无待处理项，尚未验收。Codex × DeepSeek于09:28结束，29/30计分，xTB 001因HTTP 429耗尽请求重试、无有效评分而待审，四组队列按预定门禁停止；Hermes × DeepSeek／GPT正式目录均未创建。用户随后明确批准xTB 001恢复，已按工程错误登记一项recovery-approval.v2，绑定原始Trial、结果／条件／日志哈希，保留自动pending_review建议。hai recover dry-run验证仅该slot、第1/2次额度，已启动`codex-deepseek-open-generation-repeat1-recovery-batch1`；沿用skills_off、Agent 7200秒、Verifier 180秒及原固定镜像／provider配置，不自动批准其他slot、不合并或验收。证据：[授权与源哈希](../../run-artifacts/audit/open-generation-codex-deepseek-recovery-20261125/authorization.json)、[批准清单](../../run-artifacts/audit/open-generation-codex-deepseek-recovery-20261125/approved-manifest.json)、[启动记录](../../run-artifacts/audit/open-generation-codex-deepseek-recovery-20261125/launch.json)、[恢复实时状态](../../run-artifacts/formal/codex-deepseek-open-generation-repeat1-recovery-batch1/recovery-state.json)。后两组保持未启动，原队列停止状态不改写。

2026-11-25正式验收：Codex × DeepSeek的xTB 001 batch1恢复正常完成、官方得分1.0，恢复audit无待处理项；无冲突合并为`codex-deepseek-open-generation-repeat1-merged`，保留29项原始代表、选入1项恢复。用户授权后完成Hermes × Claude原始轮与Codex × DeepSeek合并代表验收，各30/30计分，分轨token／Trial计时覆盖完整；Hermes保留xTB 020正常超时协议零分与1项原生错误，Codex最终代表无错误。验收前后audit无待处理项，原生与恢复源证据哈希不变；两组新增accepted状态，开放生成repeat1已验收7/16。详见[最终统计与验收记录](../acceptance/2026-11-25-acceptance-open-generation-repeat1-hermes-claude-codex-deepseek.md)。后两组Hermes × DeepSeek／GPT尚未启动，未自动重启旧队列。

2026-11-25 12:39（上海）按用户新授权启动五组串行队列：Hermes × DeepSeek → Hermes × GPT → OpenClaw × Claude → OpenClaw × DeepSeek → OpenClaw × GPT。首组已冻结30个slot、创建Job并启动两个Trial容器，其余四组排队。本批均skills_off、repeat1、Agent 7200秒、Verifier 180秒、每Job并发2；新规则允许前组错误Trial、未评分及audit待审登记后接续，不自动补跑／改分／验收。只在前组全量Trial终态证据落盘后启动后组；配置／锁变更、目录冲突或启动预检故障仍阻止派发。详见[策略修订](formal-experiment-plan.md#2026-11-25五组接续与trial错误策略修订)与[实时队列](../../run-artifacts/temporary/open-generation-hermes-openclaw-five-20261125/status.json)。此前“后两组尚未启动／旧队列停止”均为历史快照，本批采用独立队列，不改写旧授权和状态。

2026-11-25中断接管：15:37（上海）核对五组队列时，控制器及原hai run宿主进程已退出，旧status.json仍为running；Hermes × DeepSeek已终态23/30（RDKit 10、xTB 13），xTB 014／015容器内Agent仍活跃、016–020未派发，后四组未启动。用户授权等待两容器内Agent退出，恢复其原生会话后先调用官方VGB评分，再hai resume原目录续跑。已启动独立监测进程，原Trial UUID、checkpoint备份及23份终态原生结果哈希已保全；每20秒检查进程，仅在Agent退出且原生session ended_at存在后采集。正式评分、resume及后续接续尚待实际完成，不预记为成功；旧队列状态保留。接管证据与实时阶段见[监测状态](../../run-artifacts/audit/hermes-deepseek-orphan-resume-20261125/monitor-state.json)、[授权与身份](../../run-artifacts/audit/hermes-deepseek-orphan-resume-20261125/authorization.json)。采集与评分后停止已退出Agent的容器，hai resume沿原冻结Job仅处理未完成任务；后续四组仍按既有授权次序接续，Trial错误不构成停止理由。

### 2.3 Repeat 2

#### 2.3.1 RDKit（10题）

| Harness | Model | 进度 | 计分样本 / 10；均分 | 平均token（input+output/slot；覆盖/10） | 平均用时（分钟/slot；覆盖/10） |
| --- | --- | --- | --- | ---: | ---: |
| Claude Code | DeepSeek | 未启动 | — | — | — |
| Claude Code | Qwen | 未启动 | — | — | — |
| Claude Code | GPT | 未启动 | — | — | — |
| Claude Code | Claude | 未启动 | — | — | — |
| Codex | DeepSeek | 未启动 | — | — | — |
| Codex | Qwen | 未启动 | — | — | — |
| Codex | GPT | 未启动 | — | — | — |
| Codex | Claude | 未启动 | — | — | — |
| Hermes | DeepSeek | 未启动 | — | — | — |
| Hermes | Qwen | 未启动 | — | — | — |
| Hermes | GPT | 未启动 | — | — | — |
| Hermes | Claude | 未启动 | — | — | — |
| OpenClaw | DeepSeek | 未启动 | — | — | — |
| OpenClaw | Qwen | 未启动 | — | — | — |
| OpenClaw | GPT | 未启动 | — | — | — |
| OpenClaw | Claude | 未启动 | — | — | — |

#### 2.3.2 xTB（20题）

| Harness | Model | 进度 | 计分样本 / 20；均分 | 平均token（input+output/slot；覆盖/20） | 平均用时（分钟/slot；覆盖/20） |
| --- | --- | --- | --- | ---: | ---: |
| Claude Code | DeepSeek | 未启动 | — | — | — |
| Claude Code | Qwen | 未启动 | — | — | — |
| Claude Code | GPT | 未启动 | — | — | — |
| Claude Code | Claude | 未启动 | — | — | — |
| Codex | DeepSeek | 未启动 | — | — | — |
| Codex | Qwen | 未启动 | — | — | — |
| Codex | GPT | 未启动 | — | — | — |
| Codex | Claude | 未启动 | — | — | — |
| Hermes | DeepSeek | 未启动 | — | — | — |
| Hermes | Qwen | 未启动 | — | — | — |
| Hermes | GPT | 未启动 | — | — | — |
| Hermes | Claude | 未启动 | — | — | — |
| OpenClaw | DeepSeek | 未启动 | — | — | — |
| OpenClaw | Qwen | 未启动 | — | — | — |
| OpenClaw | GPT | 未启动 | — | — | — |
| OpenClaw | Claude | 未启动 | — | — | — |

### 2.4 Repeat 3

#### 2.4.1 RDKit（10题）

| Harness | Model | 进度 | 计分样本 / 10；均分 | 平均token（input+output/slot；覆盖/10） | 平均用时（分钟/slot；覆盖/10） |
| --- | --- | --- | --- | ---: | ---: |
| Claude Code | DeepSeek | 未启动 | — | — | — |
| Claude Code | Qwen | 未启动 | — | — | — |
| Claude Code | GPT | 未启动 | — | — | — |
| Claude Code | Claude | 未启动 | — | — | — |
| Codex | DeepSeek | 未启动 | — | — | — |
| Codex | Qwen | 未启动 | — | — | — |
| Codex | GPT | 未启动 | — | — | — |
| Codex | Claude | 未启动 | — | — | — |
| Hermes | DeepSeek | 未启动 | — | — | — |
| Hermes | Qwen | 未启动 | — | — | — |
| Hermes | GPT | 未启动 | — | — | — |
| Hermes | Claude | 未启动 | — | — | — |
| OpenClaw | DeepSeek | 未启动 | — | — | — |
| OpenClaw | Qwen | 未启动 | — | — | — |
| OpenClaw | GPT | 未启动 | — | — | — |
| OpenClaw | Claude | 未启动 | — | — | — |

#### 2.4.2 xTB（20题）

| Harness | Model | 进度 | 计分样本 / 20；均分 | 平均token（input+output/slot；覆盖/20） | 平均用时（分钟/slot；覆盖/20） |
| --- | --- | --- | --- | ---: | ---: |
| Claude Code | DeepSeek | 未启动 | — | — | — |
| Claude Code | Qwen | 未启动 | — | — | — |
| Claude Code | GPT | 未启动 | — | — | — |
| Claude Code | Claude | 未启动 | — | — | — |
| Codex | DeepSeek | 未启动 | — | — | — |
| Codex | Qwen | 未启动 | — | — | — |
| Codex | GPT | 未启动 | — | — | — |
| Codex | Claude | 未启动 | — | — | — |
| Hermes | DeepSeek | 未启动 | — | — | — |
| Hermes | Qwen | 未启动 | — | — | — |
| Hermes | GPT | 未启动 | — | — | — |
| Hermes | Claude | 未启动 | — | — | — |
| OpenClaw | DeepSeek | 未启动 | — | — | — |
| OpenClaw | Qwen | 未启动 | — | — | — |
| OpenClaw | GPT | 未启动 | — | — | — |
| OpenClaw | Claude | 未启动 | — | — | — |

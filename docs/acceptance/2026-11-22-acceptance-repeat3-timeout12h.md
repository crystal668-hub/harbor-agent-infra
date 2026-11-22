# Repeat3 12h超时补跑最终验收

日期：2026-11-22（Asia/Shanghai）
类型：acceptance
状态：已验收；正式合并及台账16组结果登记完成。

## 范围与结果

VGB 1.0.0rc1性质计算、Repeat3内部索引2、仅`skills_off`。
从正式2h轮选出的38项正常7200秒超时，在冻结43200秒预算下补跑并经过批准的工程恢复。
38项均有可核验的官方评分产物，包括27项非零与11项有效零分。
本次选入38项补跑代表、沿用1082项原代表，共16组1120个唯一slot。
原2h基线及全部尝试、异常和人工裁定保留，补跑不新增repeat。

| 范围 | 计分覆盖 | 均分（百分制） |
| --- | --- | ---: |
| Advanced | 304/304 | 58.91 |
| Basic | 816/816 | 83.12 |
| 整体 | 1120/1120 | 76.55 |

分组最终分轨成绩、平均用时及token已登记在
[结果台账1.4.2](../experiments/formal-experiment-results.md#142-合并12h超时补跑轮)，
16行进度栏统一为“已验收”。正式2h矩阵仍为48/48组，该加时视图独立统计。

OpenClaw Qwen A012第三次尝试得分0.698；A016按人工能力失败接受已有官方parse-error零分，
仍保留`OpenClawAgentIncompleteError`。Hermes Qwen B013虽非零退出，完整答案与官方0.85分保留。
本次没有模型调用、Agent重跑或Verifier重评。

## Token恢复

检查本轮64次尝试，包含活动链42次及此前归档22次，共26次缺token字段。
4次OpenClaw恢复完整已记录input/output/cache，2次归档Claude Code恢复已记录input/output；
20次归档Codex协议桥失败无完成turn用量，不能恢复，不将未知补为0。

| 组合/尝试 | 恢复input | 恢复output | 恢复cache | 是否最终入选 |
| --- | ---: | ---: | ---: | --- |
| OpenClaw Qwen A012首次 | 2,305,393 | 53,000 | 2,196,608 | 否 |
| OpenClaw Qwen A012第二次 | 1,239,609 | 32,004 | 1,160,576 | 否 |
| OpenClaw Qwen A016首次 | 1,979,751 | 27,760 | 1,914,368 | 否 |
| OpenClaw Qwen A016第二次 | 2,556,846 | 125,443 | 2,396,800 | 是 |
| Claude Code Qwen A018归档中断尝试 | 4,855,608 | 0 | 未知 | 否 |
| Claude Code Qwen B002归档失败尝试 | 1,857,290 | 0 | 未知 | 否 |

OpenClaw逐记录ID去重，仅汇总真实模型请求；A016排除1条与前缀累计值一致的CLI摘要，
避免重复计数。input已包含cache，不再次相加。Claude Code按message.id去重，
分别排除291/160条重复内容块，输出0沿用日志明确记录，不推估未上报流式用量；
没有最终result累计值，cache字段保持未知。恢复范围仅限保存的父会话请求，
未记录的在途/内部压缩调用及真实账单仍未知。

恢复副本位于独立元数据发布目录，不改写冻结Trial、归档证据或正式合并回执；
另承接此前恢复的3项未替换基线代表元数据。
最终38个补跑代表和1120个合并代表input/output覆盖均完整；
所有代表计时完整、无缺失或无效值。评分、答案、代表选择和执行时间逐项不变。

## 验收检查与边界

- 实际执行`hai timeout-rerun merge`，发布16份完整70-slot快照；分轨19/51、repeat_index=2、skills_off一致。
- 38项最终Trial UUID、官方评分和复制的原生结果SHA256逐一一致；1082项未替换记录与冻结源逐项相等。
- 合并回执、来源快照与归档失败结果哈希有效；重置的20次Codex失败及两次Claude Code失败仍可审计。
- 逐组执行`hai audit`，8项历史诊断建议均已对应有效官方评分或既有人工裁定，无未评分缺口，无新增恢复授权。
- 选入代表保留11项生命周期异常；评分验收不等于无异常执行，也不删除原始错误记录。
- 当前验收选择清单运行`hai summary`确认16组、1120/1120计分及分轨成绩；完整统计与发布结果一致。
- 合并和正式汇总相关42项测试通过；台账16行逐字段回读验证。

统计是“原2h尝试 + 超时slot的12h补跑及获批工程恢复”，不作为统一单次12h实验。
64次补跑/归档尝试累计约84.02 Trial小时；全部尝试消耗与代表平均用时分开。
费用仍有49次缺失，不以已知153.97美元小计冒充总成本。

## 统计入口与证据

- [最终验收选择清单](../../run-artifacts/formal/repeat3-timeout12h-20261122/accepted-selected-snapshots.json)：16份当前统计快照，含独立元数据修复视图。
- [正式合并回执](../../run-artifacts/formal/repeat3-timeout12h-20261122/amendment-report.json)：冻结选样与原始发布哈希，保持不变。
- [最终验收回执](../../run-artifacts/formal/repeat3-timeout12h-20261122/final-acceptance.json)。
- [hai summary](../../run-artifacts/audit/repeat3-timeout12h-completion-check-20261122/hai-summary.json)。
- [逐组台账统计](../../run-artifacts/audit/repeat3-timeout12h-completion-check-20261122/ledger-statistics.json)。
- [逐Trial token恢复依据](../../run-artifacts/audit/repeat3-timeout12h-completion-check-20261122/rerun-token-recovery.json)。
- [合并后audit逐项对账](../../run-artifacts/audit/repeat3-timeout12h-completion-check-20261122/post-merge-audit-dispositions.json)。

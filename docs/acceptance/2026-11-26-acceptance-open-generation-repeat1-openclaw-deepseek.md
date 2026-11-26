# 开放生成 Repeat1 OpenClaw × DeepSeek 验收

日期：2026-11-26（Asia/Shanghai）  
类型：acceptance（合并代表逐项核验与正式验收）  
状态：已验收；30/30项官方 VGB 评分，最终代表无执行错误或取消。

## 范围与结果

范围为 VGB 1.0.0rc1 开放生成、`skills_off`、repeat1（内部索引0）。正式代表为
[合并结果](../../run-artifacts/formal/openclaw-deepseek-open-generation-repeat1-merged/results.json)，
包含21项原始代表和9项工程恢复代表；Agent预算7200秒、Verifier预算180秒。恢复没有改变任务、
模型、provider或镜像条件，也没有启动新repeat。

| Track | 计分覆盖 | 均分（百分制） | 平均 input＋output tokens / slot | 平均 Trial 用时（分钟/slot） |
| --- | ---: | ---: | ---: | ---: |
| RDKit | 10/10 | 84.44 | 172,115（10/10） | 3.32（10/10） |
| xTB | 20/20 | 31.84 | 937,778（20/20） | 12.55（20/20） |

整体均分49.37。token只取最终代表原生 `agent_result` 的input＋output，cache不重复累加；
用时为最终代表Trial生命周期，包含setup／Verifier，不累计被替代尝试。

## 验收核对

- 冻结协议、30个唯一slot、任务身份、`skills_off` 和repeat索引逐项一致；根记录、per-record、
  最终Trial UUID及任务名一致。30份官方Verifier产物的得分与有效domain及最终reward逐项相符。
- 017、018、020采用用户批准的第二次成功Trial，019采用首次成功Trial；最终代表均无执行异常。
  017／018首次尝试身份缺失、已保存会话和离线评分；020首次恢复的额度错误保留在历史。
  工程恢复次数、授权绑定和合并对账详见[合并修复审计](../audit/2026-11-26-audit-open-generation-openclaw-deepseek-merge.md)。
- 验收前后各执行一次 `hai audit`，均退出0，0项待审、可替代或批准恢复。验收前后summary一致。
  逐项核验分轨均分、token和Trial时长，覆盖均为30/30；验收范围不包含其他组合。
- 用户明确要求本轮验收；仅向合并代表根 `results.json` 增加 `protocol_round_status=accepted`。
  验收前根结果逐字节备份，验收收据绑定新旧SHA-256；合并快照、原始轮及恢复输入的3319份
  受保护文件在写入前后哈希一致。未重跑Agent、调用provider或重新评分。

## 本机证据

[逐项核验](../../run-artifacts/audit/open-generation-openclaw-deepseek-acceptance-20261126/acceptance-checks.json)、
[验收前audit](../../run-artifacts/audit/open-generation-openclaw-deepseek-acceptance-20261126/audit-before.json)、
[验收后audit](../../run-artifacts/audit/open-generation-openclaw-deepseek-acceptance-20261126/audit-after.json)、
[summary](../../run-artifacts/audit/open-generation-openclaw-deepseek-acceptance-20261126/summary-after.json)、
[根结果备份](../../run-artifacts/audit/open-generation-openclaw-deepseek-acceptance-20261126/results-before-acceptance.json)、
[验收收据](../../run-artifacts/formal/openclaw-deepseek-open-generation-repeat1-merged/operator-acceptance-20261126.json)。

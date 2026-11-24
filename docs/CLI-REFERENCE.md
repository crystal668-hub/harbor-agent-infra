# CLI 命令参考

面向开发者和维护者。入口由 [pyproject.toml](../pyproject.toml) 注册为 hai；
命令及参数以 [build_parser()](../src/harbor_agent_infra/cli.py) 和
[timeout-rerun 注册器](../src/harbor_agent_infra/timeout_rerun/cli.py) 为准。
本手册描述本仓库 CLI，辅助脚本参数不等于 hai 参数。

## 调用与完整命令表

在仓库根目录使用 Python 3.12 和锁定环境。下表省略统一前缀 uv run --locked --python 3.12。
大写参数为待替换值，方括号表示可选参数；占位符不能原样用于实际运行。

    uv run --locked --python 3.12 hai --help
    uv run --locked --python 3.12 hai timeout-rerun run --help

| 命令 | 语法摘要 | 执行影响 |
| --- | --- | --- |
| doctor | hai doctor | 检查 Python、Harbor、Docker 等基础条件，不代表完整实验就绪 |
| materialize | hai materialize --config CONFIG [--output FILE] | 生成任务、配置与预检产物，不启动 Trial；不是只读 dry-run |
| run | hai run --config CONFIG [--group skills_off] | 启动新运行，可能创建容器、调用付费 provider 和 VGB |
| resume | hai resume RUN [--dry-run] | 原目录恢复中断任务；执行模式可能评分、清理无答案残留并重跑 |
| audit | hai audit RUN_NAME [--artifacts-dir ROOT] [--output FILE] | 读取证据并写恢复清单，不执行恢复 |
| recover | hai recover MANIFEST --config CONFIG [--output-dir NEW_RUN] [--dry-run] | 执行清单中获批且符合预算的工程替代 |
| merge | hai merge ORIGINAL RECOVERY [RECOVERY ...] --output-dir NEW_SNAPSHOT [--dry-run] | 选择每个 slot 的代表并发布新快照，不执行 Agent 或重评 |
| summary | hai summary RUN [RUN ...] [--top-n N] [--score-bins EDGES] | 输出选定快照的正式统计 JSON |
| analyze | hai analyze RUN_DIR [--output FILE] | 输出恢复诊断统计，可另存 JSON；不替代 summary |
| view | hai view [--artifacts-dir ROOT] [--host HOST] [--port PORT] | 启动本地 Harbor Viewer 服务 |
| image | hai image {inspect,pull} --reference REF [--digest DIGEST] [--platform PLATFORM] | inspect 检查本地镜像；pull 在缺失时拉取并检查 |
| timeout-rerun | hai timeout-rerun {plan,run,merge} ... | 管理明确修订协议的 Repeat1 加时 campaign，见后表 |

## run 与 materialize

- --config 与 --experiment 互斥。分离配置形式使用 --experiment EXPERIMENT --resource-config RESOURCES，
  run 还必须有 --output-dir，materialize 还必须有 --output；run 要求 experiment.v2。
- 两者均可用 --skills-root 覆盖技能目录。使用 --config 时资源来自内嵌 resources，
  --resource-config 不覆盖该配置。run 默认选择 skills_off，也接受 skills_on；一次调用只运行单组。
- materialize 无 --group 或 --dry-run；它材料化 YAML 声明的所有 groups。
  --output 未提供时写到 run.output_dir/materialized.json。
- run 无 --dry-run。非正式输出由 --output-dir 或 run.output_dir 决定；临时验收应使用新的 temporary 目录。
- 正式运行额外提供 --formal-provider PROVIDER --formal-repeat N；两者必须一起使用且必须通过 --config。
  provider 为 openai、anthropic、qwen、deepseek；repeat 从 1 开始。
- 正式入口要求 skills_off、n_attempts=1、max_retries=0、并发 2 和匹配当前锁的预装镜像。
  任务集等完整实验要求另见 [正式实验方案](experiments/formal-experiment-plan.md)。
- --formal-root 默认为 run-artifacts/formal；正式输出名固定为 <harness>-<provider>-repeat<N>。
  如同时指定 --output-dir，必须等于规范路径；已有正式目录拒绝重新启动。

## resume

RUN 接受原始运行名称、run 目录或 Job 目录；名称默认从项目 run-artifacts/formal 查找。
--artifacts-dir 指定包含所选运行的目录，--config、--env-file 提供本机定位覆盖。
已有进程环境优先于加载的 .env。

--dry-run 只读盘点并检查活跃冲突，不评分、不写产物、不启动容器。
执行时保留已结束有效终态；有答案的中断任务仅评分，无答案的无效中断任务清理后重跑。
不消费恢复清单，不补跑已结束工程失败，不接续 recovery/merged 目录。
详见 [续跑手册](RESUME-GUIDE.md)。

## audit、recover 与 merge

- audit 的 RUN_NAME 是目录名而非 --run-dir 参数；建议显式传 --artifacts-dir run-artifacts/formal。
  默认输出到该 run 的 recovery-manifest.json；重复 audit 可能覆盖清单，保全批准记录后使用新 --output。
  --auto-approve-substitutable 仅用于临时 run、合成 fixture 和 provider-free 回归；正式实验会拒绝该选项。
  自动批准记录 approval_source=auto_test，正式恢复必须使用绑定当前证据和预算的 recovery-approval.v2 人工记录。
- recover 的 --config 执行时必需。dry-run 不传配置仅列获批项，传入后才能验证冻结 Job、任务和并发。
  无获批项返回 1。正式恢复显式指定新的输出目录；已有批次目录不能作为续跑入口。
- metadata.batch_concurrency 可将该恢复批次并发降到原冻结上限以内的正整数，不能更改每 Trial 资源。
- merge 要求至少一个 recovery 输入和新的输出目录。dry-run 校验选择冲突而不发布。
  --allow-runtime-condition-change 仅启用代码已支持且有明确授权证据的条件转换，不能任意忽略身份差异。
  当前支持声明式Codex provider转换和严格绑定新锁/快照/任务输入的OpenClaw预装镜像转换；
  后者只允许镜像身份变化，其他冻结执行条件必须一致。
- 三者不形成自动补跑循环。清单结构、选择顺序和合并产物见 [恢复手册](RECOVERY-SYSTEM-GUIDE.md)。

## score-repair 与 recovery-migrate

`hai score-repair TRIAL_RESULT [--harness HARNESS] [--review FILE] [--runtime PYTHON] [--dry-run]`
只处理终态 Trial 的可信终答，不运行 Agent。默认读 Trial 旁 `scoring-review.json`，
审核绑定当前原生结果、答案和当前已用预算；每条批准只执行一次修复，最多追加两次。
首次修复失败返回待审，第二次需新批准 ID 和 `budget_used=1`；成功保留实际分数，耗尽生成协议零分。
先用 `--dry-run`，该模式不加载 VGB、不写文件。执行后使用原有 merge 或受支持的 resume
投影流程同步选定视图；score-repair 本身不自动覆盖已发布结果。

`hai recovery-migrate MANIFEST [--output NEW_FILE]` 只读迁移预览，旧批准不自动变为新授权。
写文件时要求新路径；不会覆盖输入或启动恢复。

## summary 与 analyze

summary 只接受显式选定的 run 路径，每个原始 run 选择一个快照；不能同时加入原始与 merged，
或同一原始 run 的两个 merged 版本。无 --output / --output-dir，保存 JSON 使用 shell 重定向。

--top-n N 要求正整数，启用 Top/Bottom N 及默认分箱。--score-bins 接受逗号分隔、严格递增且
从 0 到 1 的边界；单独使用时默认 Top/Bottom 10。两者均省略时不输出 score_analysis。
分箱左闭右开，1 分单列 perfect；未评分不补零，无效数值计入 invalid_scores，不参与排名。
报告按 track 与 run_track 区分，summary 混合统计仅作辅助。

### 最终 slot 累计运行时长

summary 始终输出 summary.timing、track[track].timing、run_track[run_id][track].timing
及 run_timing[original_run_id]。无需为读取旧快照重新 merge 或改写原文件。

selected_slot_sum 累加每个最终代表 Trial 的 finished_at - started_at，涵盖完整生命周期。
被替换尝试和人工等待不计入；并发 Trial 独立相加，不除以并发数。有效零分、超时和未评分代表仍参与计时。

| 字段 | 含义 |
| --- | --- |
| method | selected_slot_sum |
| total_seconds | 非空且计时完整时的总秒数，否则 null |
| known_seconds | 有效计时的小计；无有效记录时为 0 |
| selected_slots / timed_slots | 代表记录数 / 可计时记录数 |
| missing_slots / invalid_slots | 缺失 / 无效计时记录数 |
| complete | 仅表示非空选定集合的计时完整，不表示实验完成 |

优先用 trial_result，不存在时用 raw.harbor_trial_result；只有无原生时间戳时才回退到
有限、非负 elapsed_seconds。缺失一端、时区类型混用、负时长或身份冲突不使用缓存补齐。
空集合返回 null 总数、0 已知秒数和 complete=false；不补齐假定的任务数。

analyze 用于恢复次数、失败分类与恢复统计，不是正式成绩选样入口。

## timeout-rerun

这是当前实现的 Repeat1、skills_off、7200 秒原预算 → 43200 秒补跑协议，
不支持用 CLI 任意指定新时限，也不改变普通 recovery 的能力失败处理规则。

| 子命令 | 参数与影响 |
| --- | --- |
| plan SNAPSHOT [SNAPSHOT ...] --output-dir NEW_CAMPAIGN | 冻结选定来源、任务与执行条件，写清单及输入副本；不执行 Agent |
| plan 的可选参数 | --runtime-lock LOCK（默认 runtime-lock.json）；--baseline-dispositions FILE（已批准历史计零证据） |
| run MANIFEST [--dry-run] [--reviews FILE] [--env-file FILE] | 执行或对账同一 campaign；dry-run 不写入或运行 provider |
| merge MANIFEST --output-dir NEW_PUBLICATION [--dry-run] [--reviews FILE] | 全部有效候选关闭后发布修订快照；重复发布校验同一结果 |

审核格式、冻结项、评分修复和发布产物见 [加时补跑手册](TIMEOUT-RERUN-GUIDE.md)。

## Viewer、镜像与返回值

view 默认 --artifacts-dir run-artifacts、--host 127.0.0.1、--port 8080。
扫描 `ROOT/formal/<run>/jobs`、`ROOT/timeout-rerun/**/jobs` 和 `ROOT/<run>/jobs`；
不扫描 `ROOT/temporary`。formal 与根目录仅发现一级 run，timeout-rerun 递归发现且排除 jobs 内嵌套的 jobs。
目录发现规则见 [架构](ARCHITECTURE.md)。image 默认 linux/arm64，引用必须绑定 digest；
pull 使用 if_missing，不是强制刷新；inspect 不自动拉取。

argparse 参数错误返回 2。一般命令成功返回 0，异常或操作失败返回非零，不能仅凭 exit 0
判断全部实验任务成功。recover 有执行失败或没有实际执行时返回 1；resume 预览成功或无续跑待办
返回 0，但已结束工程失败仍可使原运行处于 partial。
timeout-rerun 执行/发布仍需审查或中断协调时返回 2，校验失败返回 1；成功预览返回 0。
`timeout-rerun plan`支持`--repeat`（默认1）、`--source-timeout-sec`（7200）、
`--agent-timeout-sec`（43200，须大于原预算）及`--concurrency`（2）。一次campaign仅含
同repeat、同版本／子集／视图；策略及来源协议冻结于v2清单，不能靠改目录或清单绕过。
范围控制和旧v1读取边界见[加时手册](TIMEOUT-RERUN-GUIDE.md)。

常用步骤见 [执行速查](EXECUTION-QUICK-REF.md)。历史计划中的未注册接口不作为命令别名。

## VGB RC 正式子集与结果迁移

2026-10-30：当前包为1.0.0rc1；原始repeat1冻结版本为0.10.0。
矩阵入口要求显式子集，性质计算默认repeat2/3，开放生成默认repeat1/2/3：

```bash
bash scripts/experiments/run_formal_experiments.sh --subset property-calculation --repeats 2 3 --dry-run
bash scripts/experiments/run_formal_experiments.sh --subset open-generation --dry-run
# 仅预览下一批Codex三模型；执行顺序固定为DeepSeek → GPT → Claude
bash scripts/experiments/run_formal_experiments.sh --subset open-generation --repeats 1 --harnesses codex --models deepseek gpt claude --dry-run
```

2026-10-31 按用户要求，所有正式运行统一使用 `--formal-root run-artifacts/formal`，
输出为 `run-artifacts/formal/<run-name>/`，矩阵日志为
`logs/formal-experiments/<run-name>.log`；路径不依赖 VGB 包版本。
性质计算 run-name 为 `<harness>-<provider>-repeat<N>`，repeat2 仅将 repeat1 改为 repeat2；
开放生成 run-name 为 `<harness>-<provider>-open-generation-repeat<N>`，避免与已存在的
性质计算 repeat1 同名。配置仍选择 `configs/experiments/<subset>/<harness>/vgb-<model>.config.yaml`。
已有目录直接报错，不隐式跳过或恢复。跨版本、子集或迁移口径的summary混合输入被拒绝。

2026-11-22 操作入口更新：专用配置更新脚本已按用户批准退役。本地子集配置按
[配置接口](CONFIGURATION.md)与正式实验方案直接维护，完整任务 ID 必须匹配锁定 runtime。
使用上面的矩阵 `--dry-run` 校验任务清单和预装锁；本次退役不改变历史冻结配置或结果。

repeat1迁移命令不调用模型、不重评；输入selection显式绑定每个来源results哈希，
2小时口径还绑定原补跑campaign manifest以恢复已批准的协议零分。

```bash
uv run --locked --python 3.12 python -m harbor_agent_infra.benchmark_migration \
  --selection SELECTION.json --lock LOCK.json --migration task-id-migration.json \
  --inventory task-inventory.json --output NEW_DIRECTORY --dry-run
```

去掉`--dry-run`发布新快照；相同输入且完整输出重复执行返回已发布，篡改或冲突终止。
当前两套选择见本机`run-artifacts/formal/current-selection.json`，可读入口为`CURRENT.md`。
原始报告、Trial和冻结slot保持不变。迁移视图仅用于报告，不作为resume目标。

## 辅助脚本分类与入口

2026-11-22：按用户批准的功能分类，将 21 个脚本及 1 份配套 YAML 从 `scripts/` 根目录
迁入下列五类目录；文件名、业务参数和产物位置保持不变。旧调用路径已更新，不提供旧路径包装。
历史日志、冻结清单和证据副本保留当时的路径文字，不作为当前启动命令。

Python 入口从仓库根目录使用锁定环境及模块方式调用，例如：

```bash
uv run --locked --python 3.12 python -m scripts.setup.provision_vgb_runtime --help
uv run --locked --python 3.12 python -m scripts.reports.result_pipeline --help
bash scripts/experiments/run_formal_experiments.sh --subset property-calculation --dry-run
```

Shell 入口先定位仓库根目录；跨脚本导入使用完整分类模块路径。目录按主要用途归类，
包装入口与实现同目录，配套 YAML 跟随调用方。一次性工作包继续按[产物目录约定](ARCHITECTURE.md#本地产物目录)
保存；共享业务实现优先放在包内。路径整理不授权启动实验、构建镜像或调用 provider。

下表测试链接说明对应入口或门禁，不表示本次已执行 Docker、provider 或 VGB 验收。
所有 Python 模块的 `--help` 及 Shell 根目录定位／参数转发由
[入口测试](../tests/test_script_entrypoints.py)覆盖；Shell 测试使用命令替身，不构建镜像。

### setup：环境、镜像与配置准备（6 个）

| 入口 | 用途与范围 | 输入 → 输出 | 执行影响与控制 | 对应说明／门禁 |
| --- | --- | --- | --- | --- |
| [provision_vgb_runtime.py](../scripts/setup/provision_vgb_runtime.py) | 安装锁定的宿主 VGB 环境 | lock、wheel、runtime-dir → 环境及 runtime-manifest | 安装依赖、写文件；`--check` 仅打印 runtime 元数据 | [化学配置](experiments/chemistry.md) |
| [provision_chemistry.py](../scripts/setup/provision_chemistry.py) | 准备并绑定化学工具环境 | prefix、runtime-dir、lock → 化学环境及绑定文件 | 缺失时 conda 创建，已有环境验证；仍会写绑定文件 | [化学配置](experiments/chemistry.md) |
| [build_agent_image.py](../scripts/setup/build_agent_image.py) | 构建基础化学／Python 镜像 | reference、根锁 → 镜像及 digest 输出 | Docker 构建、断网验证；仅 `--push` 推送 | [基础镜像测试](../tests/test_agent_image_integration.py) |
| [build_agent_image.sh](../scripts/setup/build_agent_image.sh) | 基础镜像构建的 Shell 包装 | 原样转发 Python 入口参数 | 执行影响同上 | [化学配置](experiments/chemistry.md) |
| [build_preinstalled_image.py](../scripts/setup/build_preinstalled_image.py) | 构建 harness 预装候选 | harness、lock、inputs、reference、output-dir → 镜像、安装清单和候选锁 | 要求 Docker 空闲；不自动改根锁或推送；reuse 仅支持 Hermes | [预装手册](PREINSTALLED-HARNESS.md)、[构建测试](../tests/test_preinstalled_build.py) |
| [prepare_preinstalled_run.py](../scripts/setup/prepare_preinstalled_run.py) | 创建独立预装候选配置 | source、lock、output、run-directory → skills_off YAML | 只写新配置，不启动实验，不覆盖已有目标 | [预装契约测试](../tests/test_preinstalled_contracts.py) |

### experiments：正式实验启动（3 个）

| 入口 | 用途与范围 | 输入 → 输出 | 执行影响与控制 | 对应说明／门禁 |
| --- | --- | --- | --- | --- |
| [run_formal_matrix.py](../scripts/experiments/run_formal_matrix.py) | 校验并串行执行正式矩阵 | subset、repeats、可选models/harnesses、本地配置 → 正式 run 与日志 | `--dry-run` 预检并打印；执行模式启动真实任务；已有目录拒绝启动 | [执行速查](EXECUTION-QUICK-REF.md)、[正式运行测试](../tests/test_formal.py) |
| [run_formal_experiments.sh](../scripts/experiments/run_formal_experiments.sh) | 非交互矩阵入口 | 转发矩阵参数 → 同上 | 保留 `--dry-run`；实际运行可调用 provider/VGB | [执行速查](EXECUTION-QUICK-REF.md) |
| [run_formal_experiments_interactive.sh](../scripts/experiments/run_formal_experiments_interactive.sh) | 逐 run 交互确认入口 | 转发矩阵参数并添加 `--interactive` → 同上 | 每个原始 run 询问执行／跳过／退出 | [执行速查](EXECUTION-QUICK-REF.md) |

### validation：测试与验收（9 个脚本、1 份 YAML）

| 入口 | 用途与范围 | 输入 → 输出 | 执行影响与控制 | 对应说明／门禁 |
| --- | --- | --- | --- | --- |
| [build_test_image.sh](../scripts/validation/build_test_image.sh) | FakeAgent 测试镜像 | 测试 Dockerfile → 本地测试镜像 | Docker build，不调用模型 | [FakeAgent 集成测试](../tests/test_fake_smoke_integration.py) |
| [run_fake_smoke.py](../scripts/validation/run_fake_smoke.py) | 按 Harbor JobConfig 执行 smoke | config → Job 产物及结果输出 | 会执行 Job；是否调用 provider 取决于配置，不强制 FakeAgent | [FakeAgent 集成测试](../tests/test_fake_smoke_integration.py) |
| [fake-agent-job.yaml](../scripts/validation/fake-agent-job.yaml) | 配套 FakeAgent 配置，非脚本 | 固定测试任务与 Agent → 供 smoke／集成测试读取 | 单任务、单并发；配置文件本身不执行 | [生命周期测试](../tests/test_harbor_lifecycle_integration.py) |
| [verify_preinstalled_image.py](../scripts/validation/verify_preinstalled_image.py) | 预装镜像离线 setup 验收 | harness、lock、output-dir、concurrent → 双尝试及报告 | Docker、断网 install_only，不调用模型 | [预装手册](PREINSTALLED-HARNESS.md)、[镜像集成门禁](../tests/test_preinstalled_image_integration.py) |
| [verify_preinstalled_matrix.py](../scripts/validation/verify_preinstalled_matrix.py) | 四 harness × 四 provider 工程验收 | lock、dotenv、templates、筛选项 → 矩阵与报告 | 默认 16 项；调用真实模型/VGB；有验收提示前缀，不是正式成绩 | [预装手册](PREINSTALLED-HARNESS.md)、[矩阵契约](../tests/test_preinstalled_contracts.py) |
| [run_native_cross_provider_smoke.py](../scripts/validation/run_native_cross_provider_smoke.py) | Codex／Claude Code 跨 provider 工具调用 | config、output → 合成 SHA256 任务与报告 | Docker、真实模型；不做 VGB 领域评分 | [跨 provider 手册](CROSS-PROVIDER.md)、[集成门禁](../tests/test_native_cross_provider_smoke_integration.py) |
| [run_native_vgb_e2e.py](../scripts/validation/run_native_vgb_e2e.py) | 原生 CLI 单任务 VGB 验收 | agent、model、output、reasoning-effort → 轨迹、评分与报告 | 真实模型/VGB；默认 skills_off；`--paired-pilot` 仅用于明确授权对照 | [原生门禁辅助模块](../tests/native_gate.py) |
| [run_hermes_vgb_e2e.py](../scripts/validation/run_hermes_vgb_e2e.py) | Hermes × Qwen 单任务验收 | lock、model、output-dir → 评分、会话与报告 | Docker、真实模型/VGB；当前限定 Qwen 路由 | [Hermes E2E 门禁](../tests/test_hermes_vgb_e2e_integration.py) |
| [run_openclaw_vgb_e2e.py](../scripts/validation/run_openclaw_vgb_e2e.py) | OpenClaw 历史基础镜像四 track 验收 | lock、model、output-dir → 四条记录及报告 | Docker、真实模型、宿主 VGB 评分／投影 | [OpenClaw E2E 门禁](../tests/test_openclaw_vgb_e2e_integration.py) |
| [verify_acceptance.py](../scripts/validation/verify_acceptance.py) | 历史综合及配对产物验收 | 环境、根锁、可选 paired-run-dir／output → 验收 JSON | Docker／化学预检并写产物；配对参数只审计已有结果 | [验收基线](ACCEPTANCE.md) |

### services：运行期协议服务（1 个）

| 入口 | 用途与范围 | 输入 → 输出 | 执行影响与控制 | 对应说明／门禁 |
| --- | --- | --- | --- | --- |
| [native_protocol_bridge.py](../scripts/services/native_protocol_bridge.py) | 原生 CLI 协议转换、路由及输出上限 | 环境变量、host／port／model → 本地 HTTP 服务 | 默认 127.0.0.1:4141；有效请求会访问上游模型；迁移不自动重启服务 | [跨 provider 手册](CROSS-PROVIDER.md)、[协议转换测试](../tests/test_native_protocol_bridge.py) |

### reports：结果汇总与报告（2 个）

| 入口 | 用途与范围 | 输入 → 输出 | 执行影响与控制 | 对应说明／门禁 |
| --- | --- | --- | --- | --- |
| [result_pipeline.py](../scripts/reports/result_pipeline.py) | 已验收 2h／12h 视图汇总的包内入口包装 | manifest、workspace、output → CSV、JSON、Markdown | 只读源结果，要求新输出目录；不运行 Agent 或重评 | [结果流水线](RESULT-PIPELINE.md)、[结果测试](../tests/test_result_pipeline.py) |
| [render_audit_markdown.py](../scripts/reports/render_audit_markdown.py) | 审计 Markdown 转独立 HTML | source、output、可选 dek → HTML | 本地渲染，可覆盖输出；不调用 Docker／模型 | 入口测试；渲染结果需另做视觉检查 |

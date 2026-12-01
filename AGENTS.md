# LDR 工程接续

开始任何开发任务，先阅读 docs/development-progress.md，再阅读其引用的基线和工程计划；重查 Git 状态与远程变化。
用户最新方向（2026-10-16）：以生物医学文献检索和有用报告为主，引用核查仅作辅助。删除规则驱动的自动删改、硬性发布门槛与正文核验表；旧M3-A/M1/M2严格准入计划仅作历史参考。当前用户明确的来源池为PubMed、SearXNG与Europe PMC（2026-10-20）；检索恢复与改进以最新接续记录为准。先阅读docs/current-research-flow-20261016.md；后续再调研开源引用支撑核验方法，不能把恢复完整输出等同于幻觉已解决。
2026-10-21最新用户指令：5002关闭保存前逐引用审计，开启LDR原生事实一致性检查；来源预算现为500，完整摘要/分批材料选择、Europe PMC MED路由与正文提取已部署。不要自行重新开启审计、自动删改或题目专用筛选规则。现状见docs/abstract-context-20261021.md、docs/runtime-fixes-20261021.md及接续记录。
部署补丁位于 local_deep_research/，根目录 deployment/overlay-manifest.json 管理安装目标。旁置 local-deep-research/ 的改动不会自动部署。
不要把文档计划、合成样本或结构契约视为生产功能已实现。待核验/关闭核验不能等价为通过。
会话结束更新 docs/development-progress.md 的改动、验证、限制和下一步。遵守用户最新指令。


## General deep research behavior

Prefer the smallest change that fixes the underlying problem. Treat a failing prompt as a regression case. Keep task-specific rules out of the default research workflow, and consider how a change affects the quality, flexibility, and speed of unrelated research tasks.

## Avoid over-engineering

**This is a project requirement. Choose the simplest change that fully solves the current problem and preserves the behavior other users rely on. It applies to prompts and research workflows as well as code.**

- **Stay within the task.** Fix the concrete failure where it occurs. If the reader discards a downloaded PDF, fix the reader. A new writing instruction, retry loop, or review stage would leave that bug in place. Leave unrelated cleanup and hypothetical future requirements out of the change.
- **Do not tune Astro DRA specifically for the six client feedback prompts.** Use them only to reproduce failures and check for regressions. This prohibition includes indirect tuning: do not adjust shared instructions, search strategies, ranking weights, thresholds, or review steps merely because a change makes those six answers look better. A case may reveal a general defect. Fix it where it occurs, explain why the fix applies beyond the six prompts, and check its behavior on an unrelated task that was not used to design it.
- **Keep implementation local.** Reuse an existing path when it already has the information and behavior needed. Keep single-use logic at its caller. Introduce a shared helper, interface, factory, strategy, registry, or configuration option only when at least three real call sites need the same behavior. Anticipated uses do not count. Avoid single-value parameters and redundant checks on trusted internal inputs.
- **Treat additional machinery as a cost.** Every feature flag, configuration option, fallback, and model call adds behavior that someone must understand and maintain. Add one only when a current requirement or an observed failure makes it necessary and a simpler change cannot solve the problem. A model mistake alone is insufficient reason to make every future task pay for another review pass.
- **Know when the change is finished.** Once the requirement is met, stop adding layers. If a workaround introduces a new error, revisit or remove the workaround before adding an exception to compensate for it. Simplicity must preserve correctness, useful evidence, and the user's requested scope.

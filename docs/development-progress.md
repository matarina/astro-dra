# LDR 开发接续记录

## 2026-12-07 · 主分支的审读和补表修复

- 缺少有效审读判定的条目保留为未审结。经确认的标题更正保留原章节位置。
- XLSX 转写将单列纵向合并的组名交给已有数据的对应行。两份独立工作簿和一份独立气候数据表的分组数与作者原表一致。
- quick 报告保存已审单元的原句、来源、判定轮次和所审正文的 SHA-256。两份真实审读回包经 SQLite 保存和回读后，原报告正文及引文映射一致。

在同一固定上游镜像安装主分支的候选补丁，七个相关测试套件共 184 项通过，另有 17 项在基线上同样失败。另行复放了审读保存和原始 XLSX。检索覆盖、成稿判断和服务部署另行验证。

## `local-main` 合入 `main`（2026-11-10）

按用户要求，在现有 `main` 上保留 `local-main` 的当前树，并记录 `origin/main` 历史为合并提交 `dc44449`。随后将合并后的 `main` 推送到远程，并删除远程 `local-main`；本地没有单独的 `local-main` 分支可删。提交时无已跟踪改动，未部署或修改应用代码；验证时发现一个未跟踪的用户归档文件，未触碰。

## README English update (2026-11-10)

Replaced the root README with an English version, added the repository banner at `assets/banner.png`, and aligned the evidence-workflow description with the current PubMed/SearXNG/Europe PMC flow. No application code, deployment configuration, user data, or running services were changed. `git diff --check` and the banner/link checks passed. The changes are local and uncommitted; no deployment or remote push was performed.

最后整理：2026-11-04。此文件保留短接续信息；完整历史已按原始字节保留，见文末。当前事实集中在[当前状态](current-status.md)，后续任务集中在[待办](roadmap.md)，所有记录见[总索引](README.md)和[完整目录](document-catalog.md)。

## 开始开发前

1. 读取当前状态、待办和本文件最近一条记录，再按任务查阅[当前流程](current-research-flow-20261016.md)、[源码布局](source-layout.md)、[部署说明](deployment.md)。
2. 重查两个worktree的Git状态、容器实际镜像和部署入口。11月6日功能已提交合入main并部署5000；后续仍重查是否有新未提交变动。5002代码开发在UI工作区，运行配置在主工作区。
3. 先在5002开发验证，再整理合入main；5000更新单独执行。当前先做文献真实性、检索证据质量和报告准确性等核心优化，登录及开发工程问题后续处理。旧严格工程计划和旧接续中的“下一会话任务”只作历史依据。

## 合入main、推送GitHub并更新5000（2026-11-06，已完成）

按用户要求，以简短信息“同步5002界面、权限与研究流程”提交b2f2848，172文件，快进合入main并通过GitHub连接器非强制推送。保留main完整README，原未提交内容有私有备份及stash。远程tree/完整提交对象与本地一致，Git CLI认证仍缺失；UTC重建对象未匹配时未移动分支，按实际+0800复核后完成。

465回归2.72秒、模型选择与18份JS语法通过；复制32账号的无网络原生迁移/HTTP测试通过。仅清理报告模板五处空白，Jinja通过；候选基于5002最终9258c8da…，90目标计入Agent/账号转换后匹配。17:14:07部署5000为main-20261106/77df4c68…、容器9b2fcf84…，healthy/登录/root审批200，默认Flash实际短调用通过，启动ERROR0。仅镜像和子任务预算4→8变化，原模型/凭据/端口/卷保留，5002/搜索/relay/5018 ID及启动不变。

停服一致性备份8,987,402,240字节/15,570条目，112原加密/相关文件前后SHA全同。原32账号全部user，管理员0，另建独立root，总33；32迁移审计/完整性检查通过。原密码及研究数据不改、不解密。root密码只在私有0600文件；旧镜像和回退配置保留。详见[部署及验证](deploy-main-5000-20261106.md)/JSON；私有资料ldr-experiments/merge-5002-main-5000-20261106。

没有完整新研究或全量历史导出复测；原检索异常、搜索页入引用、核查覆盖/漏判、登录持久性仍未解决。不把上线和原文保全当准确率验收。文档/目录同步后另提交部署记录；下一步按核心待办定位有效检索和引用身份/语义问题。

## 5002与main/5000累计对比（2026-11-06，只读核对）

按用户要求核对实际两容器和工作区，5000仍84ea05a4…/main-20261028，5002仍9258c8da…/subtask-scope-v3-5002-20261105，均healthy。三包代码/模板/资源841对857文件，810相同、31修改、16新增、0删除，共47差异；完整路径/SHA见[累计对比](5002-vs-5000-20261106.md)/JSON。增量为工作台/中文/主题侧栏、角色审批/统一配置、子任务原文交付/预算收尾/过程及写作前原文主体阅读；另列构建/测试/代理修复，未把早已合入的三源/500池/核查/publication/trace重复算新增。

实际AST确认evidence_flow只有synthesize变化，核查函数保持；5000环境子任务上限4，5002默认8（7搜索＋1交付），不能只看构造函数默认或Git提交数。GitHub只读compare确认远程main仍e9be103，CLI fetch仍认证失败；新增功能未提交合并。新增两份对比文档及导航，文档201文件/当前链接/JSON与diff检查通过；未新跑回归/研究/模型、读取用户库、修改应用/环境或重启。昨天检索/引用/核查覆盖及登录/准确性未决保持；5018另一个验证镜像不计入5002。

下一步按用户选择处理未决项或整理合并；不因比较请求自动部署5000，不将已部署视为语义质量全部通过。

## 第三版部署5002与实测（2026-11-05，已部署重启）

按用户要求将最终测试镜像9258c8da…原样部署为astro-dra:subtask-scope-v3-5002-20261105，13:48:57新e6291b1b…启动，healthy/入口和登录200/启动ERROR0；五文件安装SHA与465回归最终版本一致。原项目/环境逐键值/挂载/端口保持，5000/搜索/relay ID和启动不变；备份后仅env镜像行变化，原报告/用户库不改。

实际容器UID1000模拟读取→写作→原生核查及读取超时回退通过，42trace权限/SHA通过。另同部署镜像/环境/网络、无生产卷的真实新检索368.404秒完成，27来源/24引用，34阅读原句逐字匹配来源、260快照SHA通过；原文阅读/原生核查实际开启。LRRC4缺失后果方向正确，但完整机制链未写出，不能验收原错误已稳定消失。两子任务7轮均空检索、partial无材料，14个Writer来源为PubMed搜索页；一组核查因预算未执行，另一组9issue/0修订，不当作全部核查通过。

旧V2/新V3同配置查询对照均三源0结果；见PubMed HTTP500/缺idlist、Europe PMC503和SearXNG Bing超时，未建立新版独有回归，不把接口错误当无相关文献。未进一步改检索/核查或默认模型；四个独立测试容器保存资料后清理，镜像保留。详见[部署测试](subtask-scope-v3-deploy-5002-20261105.md)/JSON；私有资料ldr-experiments/subtask-scope-v3-deploy-5002-20261105。未提交推送合并，fetch认证仍失败。

下一步定位有效检索/错误表达和搜索页入引用，再测子任务新材料及完整关系；核查覆盖/语义漏判单独处理。新版读取不是核验通过，不增加自动删句或硬性发布门槛。

## 第三版选段/范围/原文主体阅读候选（2026-11-05，已改测试，未部署）

按用户要求先复现后逐项修改：同源有界窗口/唯一长原文字串恢复正文，保持未定位引句标记；gap改为子任务范围内待查问题，兼容旧未核实说明；Writer获得实际选入材料范围，明确标注的草稿解读作为阅读问题，原稿/引用/普通正文/表格保留；新增source_reading，先选连续原句及其主体/状态，再按原文主体分组供写作。每批最多一次读取调用、24篇/24000引句字符，失败仍供原文继续写作，无报告门槛。默认会增加模型调用/延迟。

465回归通过（新增23），原34卡回放逐字一致，来源19无需改模型输出即恢复4908正文，总23214<24000；候选942文件仅5辅助模块变化，UID1000离线图执行/trace权限通过。最终默认模型实际读写两次固定42来源/原草稿，68.548秒，目标LRRC4/范围断言两份未复现；74条原文记录与供给及原字段完全对应，32事件SHA通过。先前仅加提示、提纲、解读边界或平铺笔记仍有反转/范围扩大，均保存；最终有限样本不当作总体语义验收。

evidence_flow仅synthesize定义改变，原核查函数/开关未改；已向用户澄清本轮是否纳入核查，未收到答复前不做依赖修改。候选9258c8da…未部署，当前5002仍90cc95ab…，5000/运行环境/卷/原报告不变；未解密用户库、提交推送合并，fetch仍认证失败。详见[第三版记录](subtask-scope-v3-20261105.md)/JSON；私有全部产物ldr-experiments/subtask-scope-v3-20261105。下一步确认核查范围后部署观察，新阅读记录不等于事实核验通过。

## 第二版真实任务0fee90a3复查（2026-11-05，只读分析）

新版90cc95ab…用户任务08:50:57–08:56:16完成，3/3子任务交付（治疗7轮自然、遗传6轮自然、机制7轮后独立收尾）；16trace/179快照字节/SHA一致、34卡逐张对应自己来源。42总来源/42Writer/39书目。LRRC4完整摘要供给Writer且最终方向正确，但未进入子任务卡/主草稿，不能用此证明子任务已稳定压缩该机制。

仍有三类具体问题：机制summary的“同模型无机制互动证据”过宽；遗传来源19删Table2/Fig3后的引句不连续，正文118240字符已取得却回退1552摘要，丢基因段细节。只改诊断选句的离线build_handoff回放可返回4908正文上下文，总23214<24000，证明是定位/回退路径，不是预算。另“摘要未提供结局”在主草稿/最终扩大为“多数研究未报告”，核查claim31/source11用“治疗很少持久恢复功能”判supported，0修订；核查漏判仍在。

详见[复查与边界](subtask-handoff-live-0fee90a3-20261105.md)/JSON；私有全部过程和回放ldr-experiments/subtask-live-review-0fee90a3-20261105。辅助查看脚本role/type兼容错误已修，应用未改；未新调用模型、重跑研究、修改配置/报告、解密用户库或重启，fetch仍认证失败，未提交合并。下一步分别讨论子任务选段/缺口、写作范围及核查支撑判定，不将收尾成功视为语义全部解决。

## 子任务第二版部署5002（2026-11-05，已部署重启）

按用户指令，将昨日最终测试镜像90cc95ab…原样加部署标签astro-dra:subtask-handoff-v2-5002-20261105。源码/测试SHA与442回归记录一致；UID1000断网实际图/工具双任务预算交付、来源隔离及0700/0600权限通过。可见3项研究均结束；原env/Compose/运行资料私有备份，候选Compose仅image变化。实际env仅更新ASTRO_DRA_IMAGE，沿原项目/卷no-build/no-deps重建应用。

北京时间08:38:14新容器bc70fe3d…启动，healthy、入口/登录200、启动ERROR/Traceback0；新控制器已安装并接入Agent，三目标安装SHA匹配，核查/共享generation/原trace不变。环境逐键值/挂载/端口保持，5000/搜索/relay ID及启动不变。Env列表直接比较因顺序不同失败，逐键值确认一致；文档补丁整行匹配失败后修正，无应用改动。没有新真实研究/模型调用，未读取解密用户库或重写历史报告；未提交合并，fetch仍认证失败。

见[部署与回退](subtask-handoff-v2-deploy-5002-20261105.md)/JSON，私有产物ldr-experiments/subtask-handoff-v2-deploy-5002-20261105。原env可恢复回第一版，卷无需变更。下一步观察新任务的实际交付与报告质量，再单独处理核查；部署健康不代表总体语义问题解决。

## 5002任务62827275监控（2026-11-05，旧版运行、只读）

跟踪用户新任务08:24:23–08:30:38完成，实际5002仍为第一版84c1b5fd…/c4783450…，新控制器未安装。3子任务83.862/87.371/96.995秒均GraphRecursionError、没有消息/作业；主任务继续用105共享来源，76条进入Writer、最终51书目。LRRC4原102/展示8完整摘要实际供给，草稿/Writer/最终该句均把保护作用归于LRRC4本身，本轮反转未复现；不能归功于未部署的第二版，也不能说明语义问题稳定解决。

19trace/100快照字节/SHA全通过，全部recorded；5组核查/33单元、54条issue均supported，0修订，非独立质量验收。1次Loguru重入错误保留；旧版缺失败前子任务逐轮/token，不能断言上下文超限。详见[监控记录](subtask-handoff-live-62827275-20261105.md)/JSON，私有产物ldr-experiments/subtask-live-review-62827275-20261105。未新增模型调用、重跑、读取解密用户库、修改应用/配置/报告或重启；fetch仍认证失败，未提交合并。下一步部署第二版再观察新任务，核查另做。

## 子任务第二版（2026-11-04，已优化测试，未部署）

在5002开发工作区实现有界搜索＋独立无工具交付：默认8次模型决策分为最多7轮搜索和1次收尾；自然完成则复用交付。按子任务隔离记录来源/更新，逐步保存消息、轮数/长度/token元数据；迭代异常/普通错误保留材料并尝试收尾，交付失败则返回真实原文和partial，取消向外传播。总结改为方向/论文用途/结构/缺口导航；原文沿用真实来源定位和预算标记，无题目规则。核查/共享generation/原trace哈希未变。

最终442回归通过；真实LangGraph/工具线程双任务预算交付、来源隔离和941文件仅三处变化检查通过。新检索全流程第一候选389.01秒，5/5子任务交付、64来源/41引用、46原文卡及255trace逐字/区间/SHA核对通过；该报告未涉及LRRC4，不算原问题语义验收。之后仅补跨轮重复tool_call_id兼容，最终镜像90cc95ab…完成回归、实际图测试和两篇原文真实模型回放：1自然＋1收尾交付、4卡/31事件完整，有限阅读LRRC4方向正确。完整新检索未在最终微调镜像上重跑；bridge代理失败测试保留，不当通过。

详见[第二版与测试边界](subtask-handoff-v2-20261104.md)/JSON。私有产物ldr-experiments/subtask-handoff-v2-20261104。5002仍运行第一版，未重启/改环境/用户库或历史报告，5000/搜索/代理不变；未提交推送合入main，fetch仍认证失败。下一步部署后观察实际用户任务，再另做核查；原文保全与小样本正确不代表总体幻觉问题解决。

## 子任务退出原因补查（2026-11-04，仅诊断与方案）

核对实际LangGraph out_of_steps分支：GraphRecursionError为未达到停止条件前步数耗尽，不等于检索零命中，也非1800秒超时。三子任务86.296/111.597/138.403秒结束；执行窗口50条PubMed原始检索日志中39有命中11为零（含重叠主任务查询、筛选前结果，不等于子任务精确轮数/有效论文数）。未发现上下文超限报错，但缺失败前输入/token，不能排除间接影响。默认8轮/2×+1图限制已确认，实际任务覆盖值未记录，不冒称已捕获配置。

方案是有界搜索＋独立有界交付，搜索将尽时关闭工具并用已有材料整理，失败仍返回原始材料和partial状态；过程中保全消息/按子任务来源及预算/长度。暂不简单加大上限，核查仍按用户方向另做。细节追加[实跑记录](subtask-handoff-live-4926df11-20261104.md)，私有iteration-analysis.json；没有改应用、配置、模型/报告或重启，未新增模型调用。

## 新版真实任务监控（2026-11-04，问题未解决）

只读跟踪用户任务4926df11…，15:28:52–15:37:08完成保存。96快照字节/SHA全通过、无省略；3子任务均GraphRecursionError，未到invoke后交付/消息记录，subtask_handoff=0。共享来源仍保留109条，85条进入Writer，LRRC4原109摘要与旧轮逐字一致且完整供给；主草稿/Writer仍将保护作用归给缺乏状态，核查claim18判supported，0修订，最终展示23仍错误（62书目）。

不能把错误只归于子任务总结；本轮未交总结时主写作仍出错。第一版未覆盖迭代失败的收尾与材料保全路径，正常路径小样本成功不能当真实问题修复。详见[监控结论](subtask-handoff-live-4926df11-20261104.md)/JSON，私有全产物ldr-experiments/subtask-live-review-4926df11-20261104。本轮无应用/配置/报告修改、无重跑/新模型调用/重启，未解密用户库；Git fetch仍认证失败，无提交推送。下一步先补可靠收尾/异常过程记录，再分别处理主写作与核查，不自行加题目规则。

## 子任务交付第一版部署5002（2026-11-04，已部署重启）

按用户要求将已验证版本部署到5002并重启应用。原accounts实际镜像ID分层，仅Agent＋新增subtask_handoff两处包文件变化（940文件比较）；断网临时镜像下ldruser双子任务交付/trace/SHA/权限检查通过。沿原项目/Compose/卷，仅env的ASTRO_DRA_IMAGE改为astro-dra:subtask-handoff-5002-20261104，再up --no-build --no-deps应用。基线构建首轮误用原始ID为FROM导致403，改本地同ID标签后成功，失败未影响服务。

14:59:45北京时间新应用c4783450…启动，镜像84c1b5fd…；healthy、入口/登录200、启动ERROR0、两个目标SHA匹配。原环境参数、挂载/端口完全一致，5000/SearXNG/relay ID及启动不变；部署前8项研究均已结束。原env/Compose/运行资料私有备份在ldr-experiments/subtask-handoff-deploy-20261104，详见[记录](subtask-handoff-20261104.md)/[部署JSON](subtask-handoff-deploy-5002-20261104.json)。

未改核查/共享写作/数据库结构/历史报告，不调用新模型或创建研究；此前422回归/两篇固定材料试跑边界保持，不作为完整质量验收。未提交推送合入main，fetch仍认证失败。下一步观察新版真实任务，再单独处理核查问题。

## 子任务交付第一版（2026-11-04，已实现验证，当时未部署）

按用户确认先改子任务，核查留待下一步。新增subtask_handoff.py及Agent接入：研究梳理＋原文选择；程序按原来源定位/复制、短摘要完整保留、长文上下文/出处/范围/预算状态明确；主任务区分组织建议与事实材料。新增子任务提示/AI及Tool消息/交付trace，沿用原脱敏权限。核查、共享generation、原trace模块及开关未变，无题目专用规则。

19新增测试、完整422回归通过；断网一次性镜像实际安装/导入通过，未改核查等模块SHA。默认模型两篇固定摘要＋模拟搜索的两个并发子任务和接收成文验证23.157秒：两份结构化作业、4卡原文/SHA/区间完全对应；有限阅读正确区分分子作用与缺失后果，非新检索/全链质量验收，接收输出未遵循中文要求。辅助脚本TypeError、早期迭代限制/无据接收输出及JSON前说明触发回退等失败保留；已修复包装JSON解析并回放原输出。

详见[实现与验证](subtask-handoff-20261104.md)；私有产物`/data/ningh/nh/ldr-experiments/subtask-handoff-20261104/`。原服务/报告/用户库不改，无部署重启、提交推送；fetch仍认证失败。下一步更多题目验证后部署，再单独处理核查；不能将材料保全视为语义核查已修复。

## LRRC4机制方向反转诊断（2026-11-04，未部署修复）

沿ea2efee8任务完整trace定位：原摘要正确，最早可见错误在research_subtopic汇总，主草稿/Writer沿用；Writer和写后核对均收到完整原摘要，核对仍把“LRRC4缺失”的保护机制判supported。排除该段截断与编号错配；模型把主体状态与机制关联判断错，非状态解析漏处理。

5次当前默认模型隔离请求：原8条批次、通用关系提醒、加入独立源发现三种原批次均漏检；只读来源可正确提取，6个中英文正反对照仍误报1个正确中文双句。未把候选提示当修复或上线，未修改应用/配置/原报告或重启，未重新检索或读取用户数据库。详细边界、代码入口与建议见[诊断](lrrc4-direction-diagnosis-20261104.md)；私有请求/回复和仅修正一段的勘误副本在`/data/ningh/nh/ldr-experiments/lrrc4-direction-review-20261104/`。下一步先验证完整关系保全/句间主语切换及跨主题正反例，再决定后端实现；保留原QC关闭及局部修订保护。Git fetch仍认证失败，未提交推送。

## 新增文献真实性要求、调整核心优先级（2026-11-04，仅记录需求）

用户明确新增：“文献真实性：返回的必须是真实存在的正式文献（有 DOI / 可打开链接）”。记录为LDR-08，要求正式出版身份与DOI/链接所指文献一致，不把预印本当正式文献；网络失败或身份不明不能算核实通过。已在roadmap写明正反例和最终参考文献/导出的验收边界，尚未实现或部署，已有身份去重与旧核验模块不作完成证明。

用户调整顺序：当前优先核心优化（真实性、检索/证据覆盖、引用语义和选文条件），登录持久性及开发工程完善保留到后续；此前先修登录的建议不再执行。核心改动仍需必要测试，继续先5002验证再合入main。本轮仅更新待办、当前状态、总索引与本记录，没有修改应用/配置/历史结果，没有模型调用、部署或重启，也未提交推送合并。

## 5002既有研究过程导出（2026-11-04，仅只读取证）

按用户要求导出任务ea2efee8-1e35-46c2-8039-02536a5faf6e的14个trace单元、76条快照；逐条字节数/SHA256一致，无容量省略。包含Agent消息/11条工具返回、72来源、实际Writer输入/草稿、7组核对、49条最终展示来源，并用运行日志补充检索和保存过程。原始gzip、可读文件、manifest和ZIP均在仓库外私有目录`/data/ningh/nh/ldr-experiments/poi-process-20261104-ea2efee8/`，不复制用户原始材料到开发文档。

未调用模型、重跑研究、解密用户库、修改应用/配置/报告或重启。子专题逐次内部模型输入输出和原始HTTP/XML未完整保存；publication_output未与数据库逐字回读比较，无修订不代表独立语义验收。复查两worktree状态，fetch仍因HTTPS认证失败；未提交推送。下一步按用户需要查看导出，不自动修改研究流程。

## 文档集中整理（2026-11-04，仅文档）

用户要求完整整理开发及记录文档。本轮盘点两工作区，合入main独有的5000部署说明/JSON到开发文档集合；补齐两个旧开发流水中独有事件的追溯入口。新增总索引、当前状态、待办、逐文件目录与整理核查记录；更新当前流程、源码布局、部署和5002说明，原文逐字节留档。日期记录标注适用阶段，JSON/截图原样保留。主工作区和工作区外资料索引增加导航，不改变main功能状态。

验证范围为目录覆盖、当前说明的本地链接、原始快照与JSON/截图完整性、变更仅文档、运行容器未变化；结果和历史缺失链接明细见[整理核查](documentation-audit-20261104.md)。本轮没有新增模型调用、研究、账号、构建、部署或重启，未提交推送合并。此前本会话403离线回归与87文件核对仍适用，文档变更不重复运行应用回归。

下一步：依据具体需求选择待办，先完成5002的相应开发与验证。当前默认模型、三源、500来源、原生事实检查开、保存前QC关、自动全文默认关和私有trace开保持。

## 本会话基线核对（2026-11-04）

main与UI分支HEAD均e9be103，远程main已通过连接器只读核对相同；Git CLI认证仍缺失。5000为main-20261028，5002为accounts-5002-20261102，均healthy/登录200。5002共87补丁及独立模块与工作区计入安装转换后相符，403离线回归和模型选择脚本通过。详见[接续概览](project-overview-20261104.md)。

## 最近功能事件

| 日期 | 事件 | 状态与记录 |
| --- | --- | --- |
| 2026-11-02 | 普通用户/管理员/root、审批及简化工作台 | 已部署5002，未合入main；[账号角色](account-roles-5002-20261102.md) |
| 2026-10-30 | 闲置掉登录 | 仅诊断，未修复；[登录诊断](auth-session-diagnosis-20261030.md) |
| 2026-10-30 | 中文界面、主题和侧栏 | 已部署5002，未合入main；[中文](ui-chinese-20261030.md)、[主题](themes-5002-20261030.json)、[侧栏](sidebar-5002-20261030.md) |
| 2026-10-28 | 代理身份断连、工作台 | 主要断连已修，工作台已部署5002；[代理](search-connectivity-20261028.md)、[工作台](ui-workspace-20261028.md) |
| 2026-10-28 | 后端main同步5000 | 已执行；[5000部署](deploy-main-5000-20261028.md) |
| 2026-10-27 | 写后核对、编排修复和身份桥 | 工程已实现，仍有语义限制；[证据流程](evidence-flow-20261027.md)、[模型对照](review-repairs-model-comparison-20261027.md) |

## 完整历史与旧基线

- [UI工作区原始开发流水](development-progress-history-20261104.md)：含工作台、中文、角色以及旧M阶段/旧下一步，均按当时时点理解。
- [main工作区原始开发流水](development-progress-main-history-20261104.md)：额外保留5000生产部署与面向使用者整理README事件，不能用UI副本替代。
- [M0基础记录](verification-foundation-20261012.md)、[旧严格计划](ldr-verification-engineering-plan.md)：历史依据，不是当前开发路线。

以后每次会话记录修改内容、验证范围、限制、提交/部署（如有）和下一步；不写入密钥、原始用户研究材料或私有全文缓存。详细过程使用单独日期记录，避免本文件再次增长成混合历史。

### 2026-11-15 — selected integrity fixes prepared for main; broader goal paused

User authorized pushing the recommended bounded fixes to remote main. The patch
was assembled in an isolated worktree from origin/main 5a1e2a04; the original dirty
workspace and immutable evaluation/independent-review artifacts were preserved.
No evaluation attempt, model call, deployment, service restart or monitoring was
started. The hallucination-reduction goal remains paused and unmet.

Selected changes:
- PubMed primary abstracts are reconstructed once, preserving nested text/tails,
  section order and labels, without merging OtherAbstract translations.
- Explicit Interpretation/解读 annotations retain their original draft paragraphs;
  trace metadata identifies annotations with scientific status unknown.
- Quarto/RIS export supplied bibliography fields and literal notes without
  inventing publication year, language, publisher or access date. The structural
  Markdown parser is an export dependency only; report claim extraction,
  publication schema and runtime review remain unchanged. The overlay manifest
  gains only the RIS exporter installation entry.
- PubMed preserves structured Boolean/field/quoted/date syntax through optimizer
  and simplification paths; topic volume no longer adds an implicit date window.
  Operator days_limit remains in the transport. No lexical fallback, provider
  ranking change, search proxy, source classifier or production setting is added.

Validation: 25 focused tests passed in an offline disposable container using the
existing astro-dra:main-20261106 image, with the isolated manifest overlays and
research_verify package installed. This includes actual Quarto/RIS exporter tests
and frozen-transport AST execution of the actual PubMed adapter methods. No model
or external source endpoint was called. The updated legacy subtask-scope suite
could not collect on the original main baseline because publication.py imports
paper_identity missing from evidence.py; that existing issue remains unresolved.
Full-suite success, scientific citation correctness, full Quarto rendering and
report-level hallucination reduction are not claimed. Experimental automatic
repair, source classification/schema changes, runtime configuration, the known
PMC URL extraction defect, evaluation bundles and temporary scripts are excluded.

Next work, upon explicit authorization: address the existing baseline import
inconsistency separately and obtain independent whole-report outcome evidence
before selecting any experimental repair chain for adoption.

### 2026-11-18 — evidence-grounding and fail-closed held-out checkpoint

Prepared an isolated collaboration branch from `origin/main` for the reusable
evidence-grounding contract and held-out review integrity fixes. The code stays
in the owned `local_deep_research/research_verify/` overlay used by the Docker
install path. The checkpoint includes explicit scope metadata, source-indexed
enrichment with conflict preservation, exact evidence locators, frozen manifest
hash checks, and acceptance checks that reject empty, missing, duplicate,
mismatched, or unbound review rows. Distinct assertions may share a case ID.
Zero-assertion reports require complete per-arm case receipts and an explicit
reason. No report text is edited and no production release gate is added.

The private held-out dataset, gold labels, arm key, blinded packets, source
bytes, provider traces, and run artifacts remain outside Git. Focused validation
passed nine tests, import/compile checks, and `git diff --check`. The existing
origin baseline publication import mismatch (`paper_identity` absent from
`evidence.py`) remains outside this narrow port. Human blinded review and any
hallucination-reduction claim remain pending.

### 2026-11-18 — opt-in observable model debug capture

Added `research_verify.debug_capture.capture_chat_completion` on the evidence
checkpoint branch. It can persist complete request payloads, raw response bytes,
parsed response JSON, hashes, usage, finish reason, timing, visible output, and
provider-returned reasoning fields for controlled runs. It does not and cannot
recover hidden model chain-of-thought that the endpoint does not expose. Capture
is opt-in, private-directory only, and unchanged for normal runs.

### 2026-11-20 — branch consolidation and streamlined runtime

Consolidated the GitHub branch histories with the current main integrity commit as an ancestor. Kept the opt-in model capture helper, its focused tests, the held-out review validators, and the deployed search, writer, source metadata, and export paths. Left 504 checkpoint additions in history, including 358 one-off scripts. Removed inactive writer variants for evidence-gap attachments, semantic reranking, source detail material, and retention retries. PubMed shares a successful XML batch across abstract and metadata readers and preserves structured queries.

The selected deployment defaults require an operator-supplied model and endpoint, use an optional search proxy and an effective 500-source limit, enable native fact checking, and keep save-time citation QC off. A local JCR catalog is still required for live metrics.

Validation used the existing base runtime in disposable containers without network access. Overlay/account installation passed. The installed core suite passed 109 tests, the focused source suite passed 163 with one installed-runtime test deselected, and all four PubMed constructor checks passed. Compose defaults, optional SearXNG proxy rendering and Git whitespace checks passed. The broader installed suite returned 561 passes and 90 failures, including legacy citation/audit contracts, old subtask fixtures, and the inventory test's missing container CLI. Live research quality and production deployment were outside this run.

### 2026-11-20 — custom report keyword coverage removed

Deleted the report keyword checker, its configuration and result model, the recheck CLI, and their strategy, build, and metadata hooks. The archived report parsers still recognize saved coverage sections. Literature search queries and article-supplied keyword metadata are outside this feature.

A clean overlay install confirmed both deleted modules are absent. The old config flag has no effect, legacy report parsing still separates the old appendix from claims, and regenerated metadata omits the obsolete private fields. The focused installed suite passed 148 tests. The broader installed suite had 554 passes and 88 existing failures, with zero new failures versus the previous main. Both Compose files and whitespace checks passed. No deployment or saved-data migration was performed.

### 2026-11-23 — remove free-text rules from prompt routing

Audited the active LangGraph, synthesis, PubMed, Europe PMC, and SearXNG paths against the 5006 baseline `05da5b4`. Removed the shared IF regex and the two tool gates that depended on it. The lead and writer offer the existing source-bound JCR tool, and each model decides whether its request needs a lookup. Ranking-only requests can omit the threshold. The adapter reports a missing catalog without creating an empty database.

PubMed and Europe PMC return the zero-hit outcome for the submitted search instead of constructing shortened searches from stopwords and fixed word windows. Removed PubMed's unused historical keyword and date-expansion helpers. The optional PubMed optimizer receives explicit scope-preservation instructions and falls back to the submitted query if its output is unusable. PubMed search syntax protection and explicit settings validation continue to apply.

Validated in disposable containers based on the 5006 image. The focused suite passed 141 tests. The expanded suite passed 159 and failed two subagent handoff cases, both reproduced against `05da5b4`. An offline tool-calling smoke check confirmed equivalent tool exposure for wrapped, paraphrased, and explicit IF requests, a source-bound lookup using the host catalog, and a plain writer completion without accessing JCR. Tool-enabled writer callbacks deliver the completed text in one chunk. The smoke check used scripted model messages.

The code is on the isolated `codex/remove-prompt-rules` worktree. Port 5006 has not been redeployed or rerun. A live IF regression still needs the JCR catalog staged for the service and successful model transport.

### 2026-11-23 — deploy prompt routing and JCR catalog to 5006

At 09:43 CST, switched the `astro-dra-5006` application service to `astro-dra:f5564c3-5006` (image digest `sha256:2c6401eca6c8e6c238800068c64b8dd63d20b4aa882cdccb16cb8eafb836cc7a`). The new image overlays the eight changed runtime files on the previously running image, retains its source-collection hook, and includes the host's read-only JCR catalog. Preflight found root-only staging permissions in the first source reconstruction and the first overlay image. The source reconstruction contained `research_verify.pmc_identity`, which was unreadable by the application user. A clean reconstruction with readable staging permissions later passed the module import and JCR lookup as `ldruser`. The deployed image passed the catalog integrity and tool-call checks as `ldruser`.

Updated only the application image selection in the existing instance environment and recreated that service. The existing data and configuration mounts, original research trace, and model relay and SearXNG container identities were verified after startup. Docker reported healthy and the external login page returned HTTP 200. A live model smoke request returned in 1.6 seconds. A separate live writer test sent a wrapped Chinese IF request and performed a source-bound JCR lookup against the 2025 metrics with the requested strict threshold.

The original 20-paper research job was not resubmitted during deployment. The short model checks do not establish long-context performance or address the prior relay idle timeout.

### 2026-11-23 — reconcile the original h100 worktree with GitHub main

The pre-fix tumor IF run exposed three failures. The stored question contained a hard line break inside the Chinese IF label. The old parser returned no threshold, which disabled the lead and writer JCR tools. Its image also lacked the JCR catalog. The agent reached its iteration limit and drafted from the first 20 source snippets, leaving seven unranked candidates. Source reading and writing then each hit three relay idle closures after 120 seconds without upstream response data. The application stored the draft and marked the job complete. The 5006 rollout above addresses the tool routing and catalog. The long-context relay failure and the number of fully eligible papers remain unverified.

Compared the original worktree and index against GitHub main and the November 20 checkpoint. Among the paths present in main, 63 worktree versions matched main, 40 matched the earlier checkpoint, and this progress log had an unpublished operational entry. Another 506 files matched checkpoint paths removed in the consolidation. The staged IFCheck changes predate the documented JCR migration. The local evaluation material, archived experiments, JCR database, and original index were retained in the source checkout.

### 2026-11-23 — report reliability and runtime simplification

Fixed the six defects from the 5006 engineering review on `codex/fix-research-reliability`. The writer selects the terminal assistant message, sizes its tool budget from the supplied sources, and retains journal receipts if plain synthesis must retry. An incomplete report preserves useful body text, stores a failure reason, and uses the existing failed status and notification path. Earlier subagent scopes cannot register sources after their deadline or a collector reset. The JCR adapter accepts a catalog in the persistent data volume, a configured file, or an explicitly staged image catalog. Advisory IF checks apply the current constraint to the recorded metric.

Quick and detailed reports now share persistence, source storage, terminal status, and notification. Removed the unused PubMed result counter, inactive report renderers and methods, unused calculations, and a redundant serialization pass. The shared path uses the search system already created for the run and retains legacy findings and report-format compatibility where callers still rely on them. Compared with `6978b82`, handwritten production and deployment code has 533 added and 1,100 removed lines. Tests have 184 added and one removed line.

Installed the overlays in network-disabled disposable containers. The full suite returned 563 passes and the same 88 failing test IDs as the base revision. Scoped mypy checks retained the same 57 existing diagnostics. Ruff correctness checks, Python parsing, Compose rendering, and Git whitespace checks passed. A Docker build probe retained the staged JCR catalog while excluding an unrelated SQLite file. Live long-context performance and behavior of external collector implementations remain unverified. These commits are local and the 5006 service still uses its earlier image.

### 2026-11-23 — simplify fragile research pipeline rules

The retrieval path preserves PubMed and Serper query syntax. PubMed ESearch reuses the paced retry transport, including Retry-After for rate limits. Failed relevance batches contribute explicitly unscreened candidates under the existing result cap. The local JCR adapter resolves journal identifiers from PubMed and Europe PMC metadata, using exact journal titles when identifiers are unavailable. Three journal aliases resolved against the read-only deployment catalog.

Removed the extra lead-agent draft over its first 20 collected hits. The normal writer receives the accumulated pool under its existing evidence budget. A failed source selection samples across each batch. Source excerpts can retain acquired appendices and use the retrieval query alongside the user question. The reader accepts short exact evidence, and active review leaves verdicts without located support unresolved. The report deadline stops the detailed path from starting a writer after the budget expires. A request already in flight remains subject to its transport timeout.

Detailed report cleanup now removes exact duplicate headings and recognized bibliography entries. Study headings and ordinary lists are kept. Save-time citations use Markdown spans and stable source identity. The renderer retains code, distinguishes unresolved references, and checks structured error fields instead of treating an answer beginning with Error as a failed run. JSON recovery only removes comments and structural trailing separators. The intentional date-template substitution and embedded bibliography conventions used by legacy publication records were preserved.

Four local implementation commits end at `606f84a`. Handwritten production code changed by 388 additions and 1,531 removals, for a reduction of 1,143 lines. Tests changed by 143 additions and four removals. There are no generated-code changes. Sixty focused tests passed in the installed runtime. The full network-disabled suite had 573 passes and the same 88 failure IDs as `6d76cde`. Scoped mypy passed for nine evidence and retrieval modules. Ruff correctness, Compose rendering with fixture values, and Git whitespace checks passed. The 5006 service remained on `f5564c3-5006` during verification.

### 2026-11-23 — live 5006 run e92ae839 and source-selection recovery

Reviewed the application, SearXNG, model relay, Strata health and the per-run synthesis trace. The task started at 09:46:49 CST. PubMed returned HTTP 429 once, several PDF or HTML requests failed, and two subagents hit their task deadline. These events left the lead agent running. It reached the LangGraph iteration limit at 11:39:57 with 142 sources. The saved source snapshot contains a numeric IF for 34 records. The app logs show 35 numeric JCR tool responses and five unresolved journal lookups.

The old fallback draft call was closed three times, at roughly 120 seconds each with zero upstream bytes. It failed at 11:45:58 and final writing started with an error-placeholder draft. The first of nine serial source-selection batches then had the same three relay timeouts and failed at 11:52:01. The old application took its fallback and started batch two. The app container and the Strata health endpoint were healthy. The available logs establish the relay's idle closure and the retry cascade. They do not establish why the upstream did not emit data within the deadline. At the last check, the task was at 90% and had no saved final report. No running container or task was restarted.

Commit `d096d3e` stops further optional model selection after an invocation error while preserving cancellation and per-batch recovery for malformed responses. In an offline replay of this run's saved 142 candidates with one injected timeout, model selection was attempted once and the nine fallback batches supplied 70 sources in 198,621 characters within the 200,000-character budget. The full suite on this revision returned 574 passes and the same 88 failed test IDs as the baseline. Scoped mypy and Ruff correctness checks passed. Across all fixes since `6d76cde`, handwritten production code is +419/-1,547 lines, tests are +164/-4, and generated code is unchanged. The branch remains local to h100 and the active task is still running the prior image.

### 2026-11-23 — deploy 34dc260 on 5006 and submit the tumor IF rerun

Built and deployed `astro-dra:34dc260-5006` from a clean archive of commit `34dc260c500e0c8ce776331a0f6edfc897553418`, over the previously deployed runtime. The image digest is `sha256:250c48ddb0de4876d75dddce1cd2b11695d52579da996f91c154d08b3bae6f83`. The prior task was terminal before restart. Preserved the 5006 data and configuration mounts and the existing SearXNG container. Changed the private model relay idle budget from 120 to 600 seconds to allow long requests to reach the model response. The prior instance configuration is backed up under `/tmp/astro-dra-5006-rollback.LmyIEF`.

Validated the image and running process, the login page response, model health via the relay, and an authenticated short model completion in 0.87 seconds. The running application account resolved Cell Reports Medicine's JCR record by its electronic ISSN. The old report remains accessible. Submitted a new quick research job, `8917393a-634d-452e-88fc-6f68064c7f51`, at 12:54:46 CST. Compared the application start log to the exact prompt copied from the user's message. The new run started successfully. Its final synthesis and eligibility count have yet to be verified.

### 2026-11-23 — 原文选段方案和匹配规则盘点

用户确认按论文结构保留材料、按字段语义排序、对缺证字段扩大阅读的方向。先写入[原文选段 README](README-evidence-selection.md)，留待后续实现。以 5006 实际安装的 `34dc260` 核对网页取证、writer、原生核查、搜索查询路由、模型索引格式、来源去重和可选路径。用运行容器中的实际函数回放显式约束、PubMed 括号识别、两套模型索引解析和来源身份去重，经合成 trace 确认第 4、10 批位置回退。旧逐引用 QC 配置为关闭。当前主链的词面选段集中在取证、写作组装和核查组装。下一步按 README 的固定原文案例比较证据覆盖和耗时。此轮仅改文档，应用、配置与部署未改。


## 2026-11-23 · README evidence-selection implementation and 5006 replay

Implemented structured task requirements, explicit PubMed/Europe PMC query plans, ordered report outlines, structured source selection with one format retry, article retrieval bound to stable identifiers, retained semantic source passages, focused rereading, per-assertion evidence receipts, task coverage, journal/year JCR reuse, shared eligibility counts, duplicate screening reuse, and partial subtask delivery.

Deployed `astro-dra:evidence-selection-5006` and submitted the exact saved `d4399cbe` prompt. Its plan described the IF requirement in prose but lacked the structured metric. That run, `14e0e10f-0ca1-4636-bdea-e75ef0de4f1d`, was suspended through the research API. The follow-up validates the fixed metric schema, recovers literal spans across copy/paste whitespace, and gives an omitted or malformed metric one narrowly scoped retry.

5006 now runs `astro-dra:evidence-selection-v2-5006`. Exact-prompt replay `6eef6482-7e81-4fb8-8bbe-a9947613cb06` is being monitored. Source snapshot replay preserved nine Xenium mentions from the acquired gastric paper and all four Visium mentions from the acquired melanoma paper in the same writer/reviewer passages. The two Nature Communications source IDs 31 and 59 share the 2025 catalog result of 18.1. The initial source tree and both deployment rollback configs are retained.

The v2 run confirmed that the original query maps to 2020–2026 search dates, 2026 report eligibility, IF ≥ 10, and a target of 20. Europe PMC reused 11 of 12 screening decisions in a repeat query. A production transport replay exposed an XML timeout on the iCCA article while the official PMC HTML returned the same DOI and article text. Added a verified PMC HTML fallback with structural paragraphs and gave fresh screened candidates priority before the result cap. The v2 probe was suspended through the API. V3 is healthy on 5006 and its exact-prompt run `816f9570-ed80-4623-968b-1c80306f9e18` is monitored. In the same isolated test setup, baseline 574 passed / 88 failed and V3 588 passed / 85 failed, with no new failing test IDs.

### 2026-11-24 · Live synthesis follow-up

The exact-prompt research stopped issuing new searches after repeated actions produced no new evidence, then handed 112 collected records and an empty lead draft to synthesis. The trace exposed a task-plan assignment onto the citation facade instead of the delegated writer. Fixed the handoff and staged a checkpoint replay against the same source snapshot and inference service. A local catalog check matched 93 of the 112 source records, of which 73 meet the requested IF threshold.

In the live run, one of six source-selection batches reached the inference queue deadline and preserved 17 unresolved candidates. The original material pack admitted no fresh selection because the earlier article views exhausted the context. A fixed-input replay preserved 35 source records under the same 200,000-character limit, including 10 fresh selections and the primary Xenium evidence from source 98. Additional repairs bound DOI validation to the existing egress policy and a batch timeout, and removed leftover title-delimiter parsing and table-specific wording in the detailed report. The 5006 job and separately launched writer checkpoint are being followed through output.

The live checkpoint's first evidence-gap pass selected all eight targets from source IDs 2–15 because the planning prompt admitted full blocks until it ran out of space. Candidate previews now share the planning budget across all eligible leads. Regression checks verify independent claim states in prose, list, and table formats and allow the last of 100 candidates to be selected for rereading. On the isolated comparison harness, v10 recorded 600 passed and 85 failed, with no new failure IDs against the 574-pass / 88-failure baseline.

Deployed `astro-dra:evidence-selection-v10-5006` at 01:51 CST and verified the app, inference health, and model list. The relay had twice closed the same source-reading request after 600 seconds without upstream bytes, while the backend queue can wait for 30 minutes. Updated the instance-specific relay idle timeout to 2,700 seconds. Suspended the obsolete v3 web job via the application API after preserving its source checkpoint. The six selection receipts and eight reread results from the isolated intermediate replay are reused using the same input digest. The final v10 checkpoint `a278becd-97e5-40b8-a312-29e419d1699d` reflects the latest writer and reviewer, with 40 original source views including the missing gastric paper. The two Compose files can be restored from `/tmp/astro-dra-5006-evidence-v10-rollback-q2iqYQ`.

The v10 checkpoint produced a 17-entry draft. The admission ledger was consistent for the historical gastric and false-platform cases, but the writer did not receive some of the validating quotes, and cumulative source size caused two review groups to be skipped. v12 attaches original admission quotes to source views and budgets every cited source in a review group. A single oversized claim can safely reuse the exact source-scoped writer views. The saved draft replays as seven review groups within the 52,000-character evidence budget and restores 12 omitted exact quotes. The deployed application is `astro-dra:evidence-selection-v12-5006`, with rollback `/tmp/astro-dra-5006-evidence-v12-rollback-6J4GEX`. The shared relay remained online. Integration checks show 603 tests passed / 85 baseline failures (zero new IDs), and final checkpoint `61dbc850-2620-408e-b5ea-be7cab43477c` is monitored through writing and consistency review.

The v10 intermediate replay finished with 17 citations and incomplete review. Three groups hit the old packing failure. The native reviewer and independent repair verifier did correct source 6, whose draft put training and validation datasets into the Xenium cohort column. v12 completed its writer call in approximately 691 seconds with the updated relay and produced 19 ranked records. Source 52 was independently verified after v13 switched joint criteria to separately located original quotes. v13 is healthy on 5006, with rollback `/tmp/astro-dra-5006-evidence-v13-rollback-ya0rL0`. The comparable suite now shows 604 passed / 85 original unchanged failures. The combined report preflight resolves 20 distinct paper DOIs including source 52 at rank 10, pending the v12 native review and final audit.

The v12 synthesis and task-coverage replay completed at 04:20 CST after about 5,884 seconds. All seven native review groups and their 21 units were processed without a material-budget skip. Four source-supported repairs were applied. The raw report contains 19 cited papers and preserves four unresolved review receipts. The separately verified v13 source 52 was added to the audited report at rank 10. The combined audit validates 20 distinct 2026 DOIs, descending 2025 JCR IF from 81.2 to 10.8, and explicit labels for unverified sample counts. The v13 application and its 2,700-second instance relay remained healthy. Final artifacts are in `/tmp/astro-dra-evidence-EBXZpQ/checkpoint/`.

The v14 coverage-only replay finished after 151.5 seconds with six answered checks, one partial grouping check and one unchecked sample-size check. Like source admission, coverage now accepts independently located exact spans, preserving unverified field states. The report independently verifies the count, dates and descending IF, and 12 rows explicitly mark at least one unavailable field. v14 is healthy on 5006. Its application-only rollback directory is `/tmp/astro-dra-5006-evidence-v14-rollback-tRzMXf`.

### 2026-11-24 · 通用任务条件复核

按用户要求先记录方案。静态检查确认了 IF 缺省触发规划重试、篇数控制写作前纳入核查，以及 IF 缺省进入工具写作流程。另记录既有 JCR 元数据影响纳入、排序和补读的边界。在[原文选段 README](README-evidence-selection.md)的「通用文献检索的任务条件解耦」一节列出位置、拟修复方向及跨学科验收场景。本轮更新文档，代码、测试和部署未改。待用户安排后实施与回放。

### 2026-11-24 · README 更新为当前版本问题

应用户要求，[原文选段 README](README-evidence-selection.md)现以 5006 的 v14 为准，仅保留当前版本问题与验证缺口。核对运行镜像和工作树的五个相关模块哈希，并在运行容器中用固定输入复现 IF 规划重试、篇数耦合、写作工具分支和已有 IF 门槛影响纳入。核查现有覆盖回放仍有分组和样本数缺口，尚待 v14 端到端复跑。历史故障及对应修复见前面的进度记录。本轮为文档更新。

### 2026-11-24 · 去掉检索前的独立任务规划调用

主智能体直接读取原问题，按需在正常搜索工具调用中提交有原话依据的纳入条件、提取问题、搜索范围及交付要求。PubMed 的查询改写只整理数据库所需的概念和年份。目标篇数不再触发纳入核查。JCR 查询、门槛与排序依据本次明确条件；带 IF 标记的旧来源在一般任务中不会因该标记影响纳入、补读或排序。

真实模型复现了将门槛和排序引文用省略号拼接导致的结构化 IF 丢失。要求引用一段连续原话，并在模型已声明指标但字段不完整或引文无法定位时，于写作前尝试一次定向核实。归一化成功后，JCR 检查结果和逐篇失败原因进入综合跟踪及 writer。常规任务直接写作。

使用候选镜像 `astro-dra:conditional-task-conditions-check` 验证。开放式教育问题的首个真实模型工具调用省略任务条件。原肿瘤提示词的首个调用识别出 IF ≥10、降序、目标 20 篇及独立搜索和报告年份。使用相同候选镜像对本任务 112 条存档来源查本地 JCR，73 条达到 IF 门槛，20 条有指标但低于门槛，19 条未查到。该计数只衡量 IF。固定模型回归验证了写作前实际查期刊、达到门槛的条目不足目标时根据实数输出，以及无篇数的纳入核查。离线全量测试为 608 通过、85 个既有失败，无新增失败用例 ID。Ruff、Python 编译、Git 空白检查及四个核心模块的定向 mypy 通过。generation.py 仍有四个可在基线复现的类型注解错误。

代码、回归测试和候选镜像已准备。5006 当前运行 v14，本轮验证范围为真实模型首个检索调用和固定输入回放。完整实时检索到报告生成仍待验证。

### 2026-11-24 · 篇数作为普通交付要求

从上一候选版移除 `goal` 和专用 `eligible_count` 字段、资格名单的篇数截断及正文计数占位符。核查入口仍由实际纳入条件决定，删除 `assess_eligibility()` 内重复的提前返回。确认与待核名单保留全部判定，篇数通过普通交付要求和用户原话交给 writer。显式报告设置中的篇数仍可传给 writer，字段取证使用既有准备预算。用交付 1 篇的设置确认字段取证仍处理默认的 6 条候选。

候选镜像 `astro-dra:delivery-count-only-check` 用三条指定提示跑固定来源回归，3 项全部通过。真实模型试验也复核了首轮工具参数和固定来源报告。只要随机对照试验触发纳入核查并列出 6 篇。给我 5 篇代表性论文跳过专项核查并列出 5 篇。给我 5 篇随机对照试验触发核查，6 个已确认 ID 均传给 writer，报告列出 5 篇。两次随机对照试验报告都在排除说明里提到观察性研究，合格名单里没有该研究。初次真实模型漏交了并存的设计与篇数，后续加固搜索工具参数说明及通用写作交付说明。此验证使用固定来源，未跑线上端到端数据库检索。

离线全量测试 611 项通过，85 个失败用例 ID 与上一候选版本完全一致。定向 Ruff、mypy、编译和空白检查通过。改动已同步到 h100 工作树。5006 在线版本仍为 v14。

### 2026-11-24 · 跨题目泛化审查

对照 5006 v14 的已安装代码和 h100 候选工作树，沿检索、纳入、取证、写作、核查及发布入口审查。固定输入复现：年份和研究设计引用同一段用户原话时，观察性来源可被仅按年份确认为合格；候选工作树两次工具调用先后提交同类纳入条件，仅保留第一次的列表；仅有权威页面 URL 的来源跳过定向补读；布尔检索编译仅保留前 8 个概念组、每组前 8 个词；条件匹配器对德法语或列表形态的英语返回未知。在 v14 的 writer 来源块上复现了仅存在于结构化字段的敏感度、特异度和随访时间未传入，平台与样本量可见。线上默认检索工具说明与通用 writer 提示包含具体空间组学示例，属于提示偏向，未测量跨任务质量差值。现有 18 题冻结来源的对照可验证写作，仍需覆盖从新检索到报告的异题评测。本次只做审查，未改服务代码或部署。

### 2026-11-24 · JCR 按需调用与交付篇数合并验证

删除任务计划里的专用 IF 字段、合成前的 IF 补问和全量查询，以及按 IF 切换 writer 的工具循环。研究智能体在现有 `search_journal` 调用里声明展示、筛选、排序或两者。参数校验随同工具调用执行；筛选要求显式门槛和操作符，排序要求显式方向。实际查证回执随来源交给普通 writer。缓存按期刊身份和指标年份保存值，门槛按本次工具用途重新计算。旧回执不参与另一任务的纳入、补读或排序。

在候选容器里回放 README 的示例。开放式教育问题的真实模型回放有零次期刊查询。展示型验证在固定候选集的检索后回放中只查 [1]，没有设置门槛。用明确的严格大于 10 的真实模型测试，工具收到大于比较符和降序，18.1 达标，10.0 与 7.9 均不达标。指定年份缺失保留 `metric_year_unavailable` 并交给 writer。本地实际 JCR 表同一期刊两次查询只读库一次，均得到 2025 年的 18.1，第二次严格比较等值不达标。三条篇数与研究设计提示的回归继续通过，公立学校与随访示例也确认了独立纳入及按字段补读。

原肿瘤提示词的三篇固定来源回放取得 18.1、10.0、7.9 的回执并输出两篇、说明少 18 篇。真实模型仍可能把长提示词的筛选和排序当作展示调用，由 writer 根据原话与回执比较。较早的并列相关候选回放也出现展示一篇但查询三篇的现象。加固工具用途后，检索后展示回放查询一篇。测试范围为固定数据及工具回放，完整线上检索尚未复跑。

离线全量 613 项通过、85 个失败用例 ID 与去 `goal` 候选版一致。定向 Ruff、mypy、编译及空白检查通过。相对上一候选版，手写生产代码新增 145 行、删除 278 行，净减 133 行；测试新增 123 行、删除 140 行。代码同步到 h100 工作树，候选镜像已构建。5006 在线镜像仍为 `astro-dra:evidence-selection-v14-5006`。

### 2026-11-24 · 多条件纳入与跨主题元数据交接

纳入核查分别检查已登记的条件，即便它们引用用户同一句话。多次检索可以补充纳入条件、待回答问题和交付要求，同一条目重复提交仅保留一份。来源中的额外结构化数据以原字段名和来源编号进入 writer 材料、子任务来源快照及回放；新扩展字段限可序列化的普通数据、最多 8 层及每个值 4096 个 JSON 字符，排除内部状态和凭据类字段。删除 PubMed、Europe PMC 默认说明的 Visium 和固定年份示例，以及 writer 公共提示里的具名单细胞平台示例。

在独立镜像中验证，三个新增回归在改前均失败，改后全部通过。相同命令和隔离环境下，全套项目补丁测试从 613 通过、85 失败变为 616 通过、85 失败，失败 ID 集合一致。另从安装后的候选包串联检索条件、资格核查和来源快照到 writer 的材料组装，复核部署默认提示。候选镜像为 `astro-dra:cross-topic-generalization-mczhjv`，日志在 `/tmp/astro-general-validation.mczhJV/`。5006 仍运行 v14，本轮未进行新联网检索或生产部署。

### 2026-11-24 · 旧 IF 标记隔离与顺序验收

将 JCR 缓存从单个来源收集器移到进程内的数据库版本，共用期刊身份和指标年份对应的值。工具门槛比较按本次调用计算，工具回执仅写入当前任务状态。旧来源即使仅保存了扁平的 `passes_threshold`，进入 writer 前也会清理旧门槛及关联指标字段。定向补读与 writer 已读材料优先级不依据该字段。确认名单跨写作批次沿用原候选顺序，只有收到明确 IF 排序方向才排序，并将保序要求交给 writer。合并时保留并行工作对任务要求合并及纳入条件核查的改动。

用 PubMed 的 INTER-ACT 随机对照试验（PMID 40466885）及本地实际 JCR 库验收。该刊 2025 年 IF 为 7.9。三个独立收集器依次得到排除、确认纳入并进入随机分组定向补读、确认纳入。三轮实际查库次数依次为 1、0、0。补读以固定 PubMed 摘要片段回放。材料预算测试比较了带旧扁平标记与基线的选材，来源、原文和优先级一致。多批写作中，仅设 IF ≥7 保留 7.9、18.1、10.0 的原顺序，附加 IF 降序要求后得到 18.1、10.0、7.9。另验证本地 JCR 库新增指标年份后 latest 缓存会刷新。

合并工作树构建的 `astro-dra:if-scope-isolation-check` 全量 619 项通过、85 个既有失败，失败用例 ID 与 JCR 按需候选版一致。定向 Ruff、mypy、编译与空白检查通过。5006 在线仍为 v14。

### 2026-11-24 · 通用任务覆盖核查与按需补查

`task_coverage()` 逐条定位报告引文，保留匹配、不匹配、重复匹配及可确定的来源范围。第二步仅以已定位片段为回答证据，按问题需要的范围判断是否采信模型原判。逐来源覆盖按范围和可定位的出处核对；一段明确适用于多个来源的原文可支撑整个范围。

对未回答、部分回答、明确缺证及待核问题，将问题、涉及来源、当前报告、已定位片段和先前查阅记录提供给模型。沿用 article/web 补查能力，模型可选择工具或停止。每份报告至多补查一轮；拿到新证据时只提出局部补全，并复用独立修订核查。报告依据来源证据区分现有材料未核实与原文明确未报告。没有新证据或修订未获支持时，保留原报告和缺口。

使用 v14 的存档模型输出和 20 篇报告复测。混合引文项保留两个精确匹配，各自记录位置，另一条单列不匹配。真实模型在整份存档重放中判为部分覆盖；最终候选镜像的单题重放确认范围为 20 篇，只确认来源 20 被有效回答，仍为部分覆盖。跨问题回归覆盖教育材料、档案政策、标准和技术文档，验证完整、多来源部分覆盖、拒绝虚假全覆盖，以及文章补读、网页补查和停止补查。重现了有精确原文支持的明确未报告，以及新材料仍不能支持该断言的情况。

候选镜像为 `astro-dra:task-coverage-check`。离线全量 626 项通过、85 个既有失败，失败用例 ID 与上一个候选版本一致。定向 Ruff、mypy、Python 编译与空白检查通过。代码已同步 h100 工作树；5006 当前仍运行 v14，验证范围为存档重放和隔离回归。

### 2026-11-24 · 核查范围由模型按任务判断

将用户原话从 LangGraph 传入报告覆盖核查。模型结合原话、报告和定位证据选择核查范围，可合并相关问题。任务笔记提供参考。去掉按来源编号集合决定核查是否完整的分支。程序保留每条引文的位置和状态，对模型引用的片段编号及来源编号核对出处。模型说明实际核查的范围及未决问题，交给已有原文和网页补查。模型可在报告格式允许、正文未交代缺口时加简短的核查范围说明。

候选镜像 `astro-dra:semantic-coverage-check` 用原始提问和 v14 存档重新核查样本数问题。两条报告引文精确匹配，一条未匹配。模型判为部分覆盖，仅指出第 1 篇与第 20 篇报告片段中的部分样本信息，并保留其余缺口。隔离回归验证了同样的来源编号可以对应不同的覆盖结论、多个问题可合并核查，以及自主补查或说明范围。全量 628 项通过、85 个既有失败，失败用例 ID 集合与上一候选版一致。定向 Ruff、mypy、编译及空白检查通过。改动已同步 h100 工作树和 README，5006 仍运行 v14。验证使用存档回放及固定数据，未触发从检索开始的整题新跑。

### 2026-11-24 · 覆盖核查修正与跨题端到端实测

修正三处交接。补证修订含多个引用时，确认器读取新证据以及原句、替换句涉及的来源，材料无法装入则保留待核。即使任务计划没有子问题，也把用户原话送入覆盖核查。核查器产生的范围说明随核查记录保存，未经确认的说明不会写入成稿。覆盖核查与其他审阅步骤共享调用预算。候选镜像为 `astro-dra:coverage-e2e-final-kyynzo`。定向回归 5 项通过，全量 628 项通过、85 项失败，与修改前基线的失败用例集合一致。5006 仍运行 v14。

取六条原始提示词中的第 6 条 Xenium 和第 2 条 RNA 质检，按此顺序用隔离容器、实际检索和线上同款模型测试。第 6 条从检索到生成用时 27 分 20 秒，取回 14 条来源。测试设置的最大输出 4096 tokens 截断了初稿与覆盖核查 JSON，原始报告标为合成未完成。复用这轮归档的 14 条写作输入，将输出上限调至 16384，重跑撰写、核查与报告输出，用时约 25 分 22 秒。重写正常结束，正文引用对应 14 条参考来源。覆盖核查给出 1 项已回答、3 项部分覆盖、2 项证据缺口。原文一致性复核仍有 4 项未决。该补跑验证下游恢复能力，未从头重复检索。

第 2 条 RNA 质检使用 16384 tokens 上限，从检索到成稿用时 60 分 08 秒。取回 9 条来源，成稿引用 5 条，程序正常完成。报告给出了有条件的继续测序建议；覆盖核查把当前样本的决策判为部分回答，把杂峰身份及污染阈值判为证据缺口。补查决策返回空请求。原文一致性复核有 3 项未决。首句保留“通常可以继续测序”，同时正文承认样本放行条件缺乏直接验证。一次事实核查达到 16384 tokens 上限并触发重试。两题均未使用按主题定制的验收关键词。

RNA 成稿还复现了独立的引用范围问题。初稿证据范围说明指向原编号 [1]–[3]；这三条来源在发表版依次改为 [1]、[4]、[5]。成稿只重排区间端点，显示 [1]–[5]，多指向两条材料。逐个链接与文末条目都匹配，单查链接无法检出集合变化。回归应比较重排前后引用指向的来源集合。该问题保留为本次实测发现。

### 2026-11-24 · 更新候选版开放问题清单

重写 [证据选择 README](README-evidence-selection.md)，移除已在候选版修复的待办。对照两题的成稿、检索与核查记录，整理引用重编号、结论力度、检索相关性、目录取证、核查范围和输出截断六项问题，各自附原因、通用策略和验收办法。保留原肿瘤题的端到端验收缺口。已核对文档中的相对链接和运行版本。本次仅更新文档。

按两题实测的用户影响重新排列 README 的六项问题，将过强建议和引用集合变化列在最前，其后为输出截断、检索缺少直接证据、目录读取受限、核查范围扩大。

### 2026-11-24 · 引用区间重编号与截断恢复

在候选镜像 `astro-dra:citation-range-recovery` 中修正旧清单第 2、3 项。新报告按来源身份展开 `[1]–[3]` 这类两端带方括号的引用区间，保存格式为 2.3。旧 2.2 仍用原规则校验，Quarto 按成稿中已有的引用导出。用 RNA 题的原始发布输入复现，原三篇在修复后显示为 1、4、5。

writer 收到长度终止时最多续写两次，续写必须复现前段末尾才能拼接，无法确认则保留已有正文和未完成状态。真实模型在原 4,096 token 配置下对 Xenium 存档续写一次并以 stop 结束，可见正文从 2,577 增至 3,540 字符，原前缀完整。事实核查收到长度终止时分拆未完成的论断组，已完成结果保留。单条再截断或共享预算耗尽时记录未决。覆盖定位截断时改传段落编号，范围核查截断时拆分问题。固定回归覆盖流式拼接、旧版兼容、截断回执、引用身份与共享预算。全量 641 项通过，85 项失败，用例 ID 与上一候选完全一致。测试与回放脚本在 h100 的 `/tmp/dra-citation-recovery.eSrc4c/`。未重新从检索开始运行两题，线上 5006 仍为 v14。

核实了 RNA 首段的来源及保存路径。存档的 0024 写作请求要求优先回答决策，0025 初稿给出条件性“通常可以继续测序”。0028 的核查包含首段，0029 和 0031 都在长度上限停止，0032 将这组记为无有效核查结果。0066 把样本决策判为部分回答，0068 补查请求为空，0069 的正文哈希与 0025 相同。本次隔离运行使用普通 synthesis trace，writer 的 raw_content 等于可见正文；未发现本次请求的独立原始响应采集回执。问题 1 继续保留。

### 2026-11-24 · 5006 研究任务的模型推理日志

在当前 `openai_endpoint` 的 Chat Completions 入口采集接口实际返回的推理字段。普通请求、流式请求及工具绑定调用各自保存私有回执，按研究 ID、调用 ID、阶段和合成 trace 关联。流式分片按 choice 和字段拼接。原有账号与普通报告输出路径保持独立。深度采集使用现有 `LDR_APP_DEBUG` 开关，可用 `LDR_REASONING_CAPTURE` 单独覆盖，日志格式和路径见[调试说明](fine-grained-debug-capture-20261118.md)。

准备从当前分支发布完整候选，包括前一提交的证据核查、引用区间和截断恢复。隔离环境全套回归 651 项通过，85 项既有失败的用例 ID 与上一候选一致。两次真实模型回执验收均涵盖普通调用与流式调用，第二次通过 web worker 使用的研究上下文验证了调用 ID 与 trace 的文件关联。未重新运行一小时的 RNA 检索题。发布镜像按提交哈希构建，运行版本可核对镜像的 OCI revision 与 Git 远端分支。

### 2026-11-24 · 5006 提示词清单

以在线镜像 `astro-dra:23cbcb6-5006` 的已安装源码为准，整理 [DRA 提示词清单](README-prompts.md)。167 个条目覆盖默认研究链、工具和字段帮助、检索和全文取证、写作及续写、事实与覆盖核查、详细报告、可选策略和其他已安装功能。静态模板保留措辞及插值位置，条件拼接与数据组装保留源码片段。文档使用占位符表示实际任务内容。

对照模型调用点、提示词构造与工具注册检查覆盖范围，验证了目录锚点、源码行号、仓库链接及同步校验值。仅新增文档和接续记录，5006 镜像未变。

核对聊天记忆时补录 `SimpleFollowUpQuestionGenerator` 的历史与新问题拼接模板，清单更新为 168 条。运行代码和部署未变。

### 2026-11-24 · 工程 README 和合并验证

将根 README 更新为技术栈、主从智能体、预算、查询与证据、writer、核查、发布、记忆和调试的工程入口。文档索引链接新版 README 和 168 条提示词清单。核验 117 个相对链接、Compose 配置、文档空白检查和根 Dockerfile 构建。

在相同的离线依赖和同一固定上游基础镜像上比较原远程 main 与候选分支。原 main 为 555 项通过、88 项失败，候选为 651 项通过、85 项失败。候选失败集合是原 main 的子集，与当前 5006 镜像复跑结果一致。两项子任务交接回归和一项年份标准化回归从失败改为通过。验证未启动或替换 5006 服务。

### 2026-12-07 · 定向审读补文与报告排序

将报告排序改动合入 `main`。写作材料只在明确要求按期刊影响因子排序时标记该顺序。06 改写的同源实际写作耗时 181.474 秒，保留 16 条引用，说明默认列表按来源编号排列。独立 SPRINT 对照耗时 43.440 秒，保留原试验范围。 [06 写作回执](/data1/maxw/astro-dra-artifacts/review-bound-reread-REPzIhnw/writer-requested-order/06-paraphrase/receipt.json) · [SPRINT 写作回执](/data1/maxw/astro-dra-artifacts/review-bound-reread-REPzIhnw/writer-requested-order/trial-origin/receipt.json)

将写前补读的扩大候选保留在隔离实验中。固定来源的反例对照中，基线用摘要并标记待核，候选全文找到了「既往已发表数据」的依据，成稿仍把该文计入符合条件的篇数，同时在正文交代数据再利用。两臂分别耗时 96.063 秒和 204.811 秒。 [基线报告](/data1/maxw/astro-dra-artifacts/main-verified-fulltext-xxb1Zo/output/synthesis-baseline-original/report.md) · [候选报告](/data1/maxw/astro-dra-artifacts/main-verified-fulltext-xxb1Zo/output/synthesis-tree-original/report.md)

05 原题的 Jalkanen 单篇对照使用相同输入哈希及 DeepSeek 后端。候选取回同篇 PMC 全文，保留八段有原文位置的摘录。成稿补回 Visium、36 份空间样本和 61,560 个 spot，两臂均有「阑尾脂垂」的解剖误译。基线耗时 127.243 秒、11,854 tokens，候选耗时 193.211 秒、42,970 tokens。 [基线](/data1/maxw/astro-dra-artifacts/main-verified-fulltext-xxb1Zo/output-primary/synthesis-baseline-original/report.md) · [候选](/data1/maxw/astro-dra-artifacts/main-verified-fulltext-xxb1Zo/output-primary/synthesis-tree-original/report.md)

将审读明确请求同篇全文的路径合入 `main`。登记时未请求过正文的论文可在现有审读预算内补取一次，成功时将带位置的原文交回同一论断的审读。独立伦敦低排放区对照使用同一份稿件与归档正文。基线零次取文，新版一次取文并让审读看到六段原文，稿件全文一致，本次审读回放耗时 108.187 秒。五个安装版测试套件共 133 项通过，五个失败与干净基线的用例 ID 完全相同。 [伦敦基线](/data1/maxw/astro-dra-artifacts/main-verified-fulltext-xxb1Zo/review-output/baseline/london/receipt.json) · [审读回执](/data1/maxw/astro-dra-artifacts/main-verified-fulltext-xxb1Zo/review-output/review-only/london/receipt.json) · [回归日志](/data1/maxw/astro-dra-artifacts/main-verified-fulltext-xxb1Zo/pytest-review-only.log)

### 2026-12-07 · 成稿 DOI 的同篇书目核对

05 原题按原始文本在 `1435a0ad` 实际检索与写作。首稿在同一项列出 PMID 41430209 和 DOI `10.3904/kjim.2025.361`，括号内又提到 .363。Europe PMC 取得的同篇已核记录、写作资料及原刊均给出 `10.3904/kjim.2025.363`。错误在写作产生，已开始的原生审读分组尚未把该错误列入论断输入。 [原刊](https://doi.org/10.3904/kjim.2025.363) · [实际首稿及追踪](/data1/maxw/astro-dra-artifacts/live-main-05-native-1435a0ad-draVyd/output/traces)

在审读前校对同一段内相邻标注的 PMID 和 DOI。只有唯一引文、明确 PMID、同篇权威记录及实际写作元数据一致时，才替换错写的 DOI 字段并保存回执。固定真实首稿经安装版合成与出版重放，仅替换一个标识符，正文其它字符及 11 条引文的映射一致。独立伦敦报告的正确标识和多 DOI 反例逐字保持，使用两篇真实论文标识构造的错配也仅换回正确的 DOI。肝癌免疫报告逐字一致。回放使用原模型已生成的稿件，未增加模型调用。五套回归基线 167 通过、候选 174 通过，12 条已有失败 ID 一致。 [05 原样发布回放](/data1/maxw/astro-dra-artifacts/local-bibliographic-identifiers-BilhjB/baseline/05-original/report.md) · [05 候选发布回放](/data1/maxw/astro-dra-artifacts/local-bibliographic-identifiers-BilhjB/candidate-final/05-original/report.md) · [异题校验](/data1/maxw/astro-dra-artifacts/local-bibliographic-identifiers-BilhjB/candidate-final-wrong-case/independent-london-wrong-pair/receipt.json) · [安装回归](/data1/maxw/astro-dra-artifacts/local-bibliographic-identifiers-BilhjB/pytest-final.log)

05 的解剖误译试验仍未通过。复制原词的审读依旧以概述性类别支持特定部位。要求逐一核对时，原题回放改为待核的原因是另一项平台字段，改写仍误判为支持。局部改稿候选在原题与改写都未通过事实修订流程，异题树冠量的正确修订两臂均保留。三个候选均留在隔离实验。另以本轮执行的查询复核，Jalkanen 不匹配 PubMed 首式，匹配 Europe PMC 第二式但未进入实际前 8 条或复查前 30 条。另一篇已下载综述的参考文献列有正式 DOI 和 PMID，未转为独立登记原刊。 [审读比较](/data1/maxw/astro-dra-artifacts/review-literal-claims-XBxUi1/audit.json) · [现场查询复查](/data1/maxw/astro-dra-artifacts/review-literal-claims-XBxUi1/query-audit.json)

### 2026-12-07 · 发布时绑定全角引文的原始编号

05 的归档首稿含 14 个全角引用。旧发布器按首见顺序重排普通引文，却保留全角的原编号。Park 论文已成为发布书目 [2]，正文的旧 `［7］` 留在原位并与另一篇论文的发布书目撞号。共享引文解析器现识别全角方括号、数字和列表，按编号映射到原始论文。代码块和链接目的地址仍由现有的 Markdown 保护规则处理。新发布记录使用 2.9，已保存的 2.8 仍由旧规则回读和校验。

用安装版重放同一原题首稿和原始来源，14 处引用均绑定到原写作登记的 URL，12 处显示号更新。原始稿件和书目总数保持。独立湿地中文报告的两处全角引文恢复到正确论文。05 改写和独立低温试验报告的输出逐字一致。安装回归 86 项通过，另 37 个已存在的失败用例与基线相同。此修复在发布和普通快速报告编号入口运行，无新增模型调用。 [四份实际稿件及来源映射对照](/data1/maxw/astro-dra-artifacts/verified-fullwidth-main-wv2d18/verified.json) · [含已恢复链接的 05 报告](/data1/maxw/astro-dra-artifacts/verified-fullwidth-main-wv2d18/candidate/original-05/published.md)

### 2026-12-07 · 05 原刊漏检与获取全文后的发表日期

两次真实 PubMed 查询各命中 60 条，均无 Jalkanen（41534526）和 Miranda（40634602）；同一查询扩大返回量也无结果。可核对的一次 Europe PMC 扩大回放在第 63 条找到 Jalkanen。已下载的综述 PMID 42495785 的 JATS 正文和书目把两篇原刊分别绑定到编号 90 与 59。用已有选段器在 12,000 字符和 6 条链接内回放，两篇原刊和独立孕期家庭空气暴露题的原始试验 PMID 36112539 都可定位。经现有取文工具读取三篇全文，再走发布入口核对 PMID、DOI 和链接。检索排序实验保持隔离。 [数据库查询回执](/data1/maxw/astro-dra-artifacts/05-retrieval-trajectory-vD3BwO/pubmed-lookup.json) · [已有综述的回链](/data1/maxw/astro-dra-artifacts/05-retrieval-trajectory-vD3BwO/reference-replay-candidate.json) · [全文和发布回执](/data1/maxw/astro-dra-artifacts/05-retrieval-trajectory-vD3BwO/reference-fetch-receipts.json)

`61629b43` 修复了对原始文献的查找入口。已实际下载的综述把范围引文 56–58 只链接到首条记录，并在该条同时给出原刊 PMID 34380013 和勘误 DOI。原刊与勘误的 PubMed 记录分别核对。相同回链保持引用标签并去重，范围只出现一个链接时不展开，单篇有唯一 PMID 时用它打开；原始书目保留两种标识。基线／候选在同一安装回归中 149／151 通过，共有两条既有失败。运行路径无新增模型调用。 [原刊和勘误 PubMed XML](/data1/maxw/astro-dra-artifacts/05-retrieval-trajectory-vD3BwO/05-cited-original-and-correction.xml) · [安装测试](/data1/maxw/astro-dra-artifacts/05-retrieval-trajectory-vD3BwO/candidate-installed.log)

`ce64d2cd` 将同篇校验通过的 PMC 正文自有 JATS 发表日期传回源记录。保留原登记日期、线上与卷期日期的区别、年月的原始精度。旧代码经 PMID 直读三篇均缺日期，现有日期筛选均返回待核。安装版再次取回的全文字节一致，并保留 Jalkanen 的 2026-02-03／2026-01-13、Miranda 的卷期年 2025／线上 2025-07-09、Johnson 的 2022-09-16，耗时 4.415–5.912 秒。相关安装套件候选 155 项通过，仍有同样两条既有失败。修复复用已取得的 XML。 [原始取文回执](/data1/maxw/astro-dra-artifacts/05-retrieval-trajectory-vD3BwO/date-handoff/reference-fetch-receipts.json) · [JATS 日期规范](https://jats.nlm.nih.gov/publishing/tag-library/1.4/element/pub-date.html) · [安装测试](/data1/maxw/astro-dra-artifacts/05-retrieval-trajectory-vD3BwO/candidate-date-handoff-installed.log)

固定已选原文、原报告输入、同一个 DeepSeek 和输出上限，只补三篇论文的真实日期，重行资格与写作。05 的两篇原刊均进入合格名单，Nature 与 Cell Metabolism 顺序及原始引文正确。原文核实 Jalkanen 的 Visium 为 36 份样本／61,560 个位点，单核测序为 34 份样本／255,273 个核。Miranda 的 Xenium 每组 4 人，约 25,000 个细胞，报告另列 70 人图谱。独立题的原始试验进入成稿，正确给出 3,195 名孕妇、两臂人数和两次随访的黑碳降幅 72%／70%。恢复日期后的两次资格加写作回放分别 23.463／17.643 秒，均正常结束，两次模型调用各一次资格和一次写作。05 开篇仍把两篇正式论文与一篇预印本合称三篇正式发表；独立题概述把另一篇暴露决定因素分析称为主要结局比较。两项写作误述保持开放。两个运行时修复已进入远端 `main`，5001 未部署。 [05 日期齐全后的报告](/data1/maxw/astro-dra-artifacts/05-retrieval-trajectory-vD3BwO/05-dates-restored-report.md) · [独立题日期齐全后的报告](/data1/maxw/astro-dra-artifacts/05-retrieval-trajectory-vD3BwO/independent-dates-restored-report.md) · [独立试验原刊](https://pmc.ncbi.nlm.nih.gov/articles/PMC9480977/)

从头联网对照用 DeepSeek V4.1 Flash、3072 输出 token、24 来源上限。05 每臂三轮及四次原生审读限额，独立题每臂六轮且沿用独立题原有关闭事实审读的设置。旧／新 05 分别为 378.100／395.275 秒、78／98 次模型响应、402,102／515,916 token、20／14 条书目。新稿保留 Jung，同样本引用恢复了 Jalkanen 的 Visium 和 8 个供者、36 份样本、61,560 个位点，仍未找到 Miranda。Jalkanen 此次从 Europe PMC 进池，单次自然跑的收益不能归因于书目回链补丁。模型曾把综述 [4] 对别人的实验转述判作合格，终稿正确将其放在综述，预印本也单列。基线自行要求五篇，候选遵循原题的开放数量。 [旧版 05](/data1/maxw/astro-dra-artifacts/05-retrieval-trajectory-vD3BwO/fresh/05-before/output/report.md) · [新版 05](/data1/maxw/astro-dra-artifacts/05-retrieval-trajectory-vD3BwO/fresh/05-after/output/report.md)

旧／新独立题分别 312.331／397.788 秒、59／54 次模型响应、425,871／356,136 token、10／11 条书目。旧版报告正确引用 Johnson 原始试验的两次随访，新版漏引。新版一条实际 PubMed 查询返回 14 条却两次均取前 8 条。按 NCBI 的分页接口保持原查询及原单页上限，偏移 8 后第 2 条为缺失原刊 PMID 36112539，证实其处于匹配结果第 10 位。日期修复无法弥补这一步的遗漏。候选也把明确包含在 2022–2024 的一篇 2022 试验写成日期可能不符，属于写作误述。本轮只记录分页原因和最小验证，未改默认检索窗口。 [旧版独立题](/data1/maxw/astro-dra-artifacts/05-retrieval-trajectory-vD3BwO/fresh/independent-before/output/report.md) · [新版独立题](/data1/maxw/astro-dra-artifacts/05-retrieval-trajectory-vD3BwO/fresh/independent-after/output/report.md) · [四份全链路与用量](/data1/maxw/astro-dra-artifacts/05-retrieval-trajectory-vD3BwO/fresh/comparison.json) · [第二页原始结果](/data1/maxw/astro-dra-artifacts/05-retrieval-trajectory-vD3BwO/fresh/independent-after/pubmed-second-page-replay.json) · [NCBI 接口说明](https://www.ncbi.nlm.nih.gov/books/NBK25499/?report=printable)

用四个真实资格请求试验要求模型先注明原句所述研究和样本，再给判断。候选把 05 综述的两条误支持改为待核，原刊及独立试验的支持保持。独立暴露决定因素论文仍被模型误判为原始试验，一条支持引文本身也无法逐字定位。范围与延迟收益不足以合入。相邻书目、出版和报告检测套件两版均为 111 项通过、17 个已存在的相同失败。5001 健康，四个隔离作业的报告保存后均退出。 [八次资格试验及用量](/data1/maxw/astro-dra-artifacts/05-retrieval-trajectory-vD3BwO/evidence-owner-probe/summary.json) · [相邻回归](/data1/maxw/astro-dra-artifacts/05-retrieval-trajectory-vD3BwO/candidate-metadata-publication-installed.log)

额外追查独立新版误述的 2022 年 Clasen 试验。日期账本已确认 2022，待核源于 PDF 原句的双空格和换行。资格回复压平空格，两条测量引文未通过逐字匹配。隔离变体复用既有定位器，仅在原材料中恢复原句及偏移。固定四份真实报告的请求和回复重放了 64 项资格记录，修好 Clasen，但同时将同一试验的暴露决定因素分析误升为原始试验，暴露了模型语义误判。候选已撤销。四次同模型写作复验改传待核条目的年份及未核条件，也未达到验收。独立候选把用户的「直接测量」收窄成必须为主要结局，05 候选把综述排列到合格榜单，并把横结肠的脂垂误写作阑尾脂垂。提示保持原样。 [资格变化与原句偏移](/data1/maxw/astro-dra-artifacts/05-retrieval-trajectory-vD3BwO/quote-spacing-difference.json) · [独立题写作候选](/data1/maxw/astro-dra-artifacts/05-retrieval-trajectory-vD3BwO/pending-evidence/independent-after-candidate-report.md) · [05 写作候选](/data1/maxw/astro-dra-artifacts/05-retrieval-trajectory-vD3BwO/pending-evidence/05-after-candidate-report.md) · [Clasen 原刊及测量数据](https://pmc.ncbi.nlm.nih.gov/articles/PMC9710426/)

### 2026-12-08 · PubMed 重试、分页和原文交接复验

重查上一轮孕期家庭空气暴露的 HTTP 顺序，确认同一 ESearch 取前 8 条之间夹着 ESummary 的 429。这一次是同一检索在摘要失败后的重跑。Johnson PMID 36112539 仍在真实数据库匹配的第 10 位。已用 `601ce010` 将 PubMed 书目及正文请求接到既有跨工作者限速与接口级重试，避免摘要失败后重跑 ESearch。安装版在真实查询的第一条摘要请求注入一次 429，验证直接重试摘要，再成功登记原页 8 条；旧版第一次工具调用无可用记录。植物物候对照继续登记首屏 8 条。安装相关套件旧／新 110／111 项通过，共 6 个相同既有失败。改动已推送，5001 仍为原部署。 [旧版接口顺序](/data1/maxw/astro-dra-artifacts/05-retrieval-trajectory-vD3BwO/fresh/independent-after/pubmed-requests.jsonl) · [仅传输候选回执](/data1/maxw/astro-dra-artifacts/pubmed-page-handoff-ELwCL7/tool-replay-transport.json)

隔离分页试验保留每页 8 条及研究轮数。带续页标记的两个安装版入口分别取得孕期家庭空气暴露 14 条及植物物候 12 条，重复第一页对照都只有 8 条。把续页标记用在另一查询时没有发出 HTTP 请求。从头跑的早期翻页臂实际从第二页登记 Johnson 与 04 大鼠电针论文 PMID 40670173。04 终稿保留两项大鼠实验的证据范围。孕期空气暴露终稿准确保留 Johnson 的 72%／70% 和两组分母，但仍把 Campbell 的二次分析列为原始试验。两篇确实都报告 7,165 个黑碳样本。作者字段与原始方法已交给写作。现有审读三次都将研究类型判为证据不足，两条对照的样本数仍判支持。加入查询绑定的自然重跑将 Campbell 单列，经直接取文也取得 Johnson。分页候选留在隔离提交 `cc9cce02`。 [双入口回执](/data1/maxw/astro-dra-artifacts/pubmed-page-handoff-ELwCL7/tool-replay-after.json) · [04 成稿](/data1/maxw/astro-dra-artifacts/pubmed-page-handoff-ELwCL7/fresh/04-after/output/report.md:44) · [独立成稿](/data1/maxw/astro-dra-artifacts/pubmed-page-handoff-ELwCL7/guarded/independent-after/output/report.md) · [两份原刊](https://pmc.ncbi.nlm.nih.gov/articles/PMC9480977/) · [二次分析](https://pubs.acs.org/doi/10.1021/acs.est.3c09991)

十一份联网报告均已保存。同模型 03 三轮为 549.405／504.602 秒，04 为 435.903／478.319 秒，05 为 274.394／446.197 秒，孕期独立题六轮为 381.349／385.661 秒，续页受限后的独立题为 353.996 秒。01 三轮为 378.281／437.069 秒。两版 01 都引用 PMID 41498390 的原刊，同样的供者 B 原句进入了各自写作材料，候选仍漏写 B 的单独分选。05 两臂均未引 Jalkanen 或 Miranda。更宽的合格集合、全题幻觉率下降和已知反馈全部解决尚无证据。 [十一份报告、调用、token 与时间](/data1/maxw/astro-dra-artifacts/pubmed-page-handoff-ELwCL7/all-runs.json) · [01 旧稿](/data1/maxw/astro-dra-artifacts/pubmed-page-handoff-ELwCL7/guarded/01-before/output/report.md:23) · [01 候选](/data1/maxw/astro-dra-artifacts/pubmed-page-handoff-ELwCL7/guarded/01-after/output/report.md:24)

03 新原刊 PMID 43118919 的完整 JATS 已下载。进入写作的逐字资格引文恰好停在 Xenium 92 张切片，原文同句后半说明 62 张脑转移和 30 张匹配原发肿瘤，同段补充质控后 81 张。隔离候选在同一来源、唯一引句和原有材料预算内保留该段。固定同一模型和原稿，写作 24.401／24.866 秒，三项数字正确恢复，旧稿 22 条书目全部保留。城市气温独立题保持 12 条原引文及八项匹配，增加的 Adelaide 45.39°C 和低于十地平均 0.24°C 保留为模拟结果。03 另新增一条引用，误用 Letter 标签否定一份含原始数据分析的研究简报。扩大原文交接留在隔离补丁，未进入运行时。 [03 原刊](https://doi.org/10.1016/j.ccell.2026.10.016) · [03 新旧回放与用量](/data1/maxw/astro-dra-artifacts/pubmed-page-handoff-ELwCL7/writer-review/03-after-report.md:15) · [独立城市结果原文](https://pmc.ncbi.nlm.nih.gov/articles/PMC11589581/) · [独立城市成稿](/data1/maxw/astro-dra-artifacts/pubmed-page-handoff-ELwCL7/writer-review/urban-after-report.md:60) · [研究简报原文](https://pmc.ncbi.nlm.nih.gov/articles/PMC13839226/)

### 2026-12-08 · 研究设计、发表体裁与阅读笔记交接

03 原题要求研究型论文、排除综述，并另外限定空间平台。旧资格回执对 iMeta 论文的重复研究类型条件给出互相冲突的结果。一项从原文找到作者的分析，另一项以 `Publication types: Letter` 和 `Document type: letter` 判定不符，后者将记录标成 `excluded`。原文报告了由 19 名患者组成的发现队列及作者自己的分析。所供正文没有核实是否使用指定平台，仍不能把它计入合格文献。美国国立医学图书馆的 MEDLINE 指南也按研究内容评估用 Letter 等体裁发表的稿件。 [资格回执原件](/data1/maxw/astro-dra-artifacts/pubmed-page-handoff-ELwCL7/fresh/03-after/output/traces/dra-page-elwcl7-03-after) · [iMeta 原文](https://doi.org/10.1002/imt2.70202) · [MEDLINE 指南](https://www.nlm.nih.gov/medline/medline_policies.html)

在相同 DeepSeek V4.1 Flash、原写作材料、3,072 输出 token 和出版解析下，03 旧写作 13.301 秒，候选 13.933 秒。候选去掉了“Letter 因此不属于研究论文”的结论，仍把未核实的平台写进“平台不合规”小节，且要求重查正文已经提供的研究设计。两版保留 Cancer Cell 的 62 张脑转移切片、30 张匹配原发肿瘤切片和质控后总计 81 个样本。独立材料中，两版都保留了含原始比较的 JAMA Research Letter 及 370 人试验，排除了勘误。另一个明确排除短函的任务中，两版都遵守了体裁限制。资格核查自身的第一次修改未通过，冻结六篇原材料时旧提示正确将该论文的研究类型判为有支持，候选两次用 Letter 判为不符。旧回执与旧提示重放的差异也表明同一模型设置仍存在输出波动。 [03 原稿](/data1/maxw/astro-dra-artifacts/writer-source-meaning-EO9HCU/03-before-report.md) · [写作候选](/data1/maxw/astro-dra-artifacts/writer-source-meaning-EO9HCU/03-genre-report.md) · [独立候选](/data1/maxw/astro-dra-artifacts/writer-source-meaning-EO9HCU/independent-genre-report.md) · [明确体裁对照](/data1/maxw/astro-dra-artifacts/writer-source-meaning-EO9HCU/explicit-format-genre-report.md) · [资格证据](/data1/maxw/astro-dra-artifacts/writer-source-meaning-EO9HCU/eligibility-03-candidate/result.json)

01 正文和阅读笔记中都有作者描述供者 B 的分选原句，只有正文保留了相应 Methods 小节名。固定来源和同一模型，为五篇有可验证字符位置的论文共 40 条阅读笔记附上原文小节名，其中 21 条来自 Papavasileiou。旧稿 22.221 秒正常结束，候选 29.266 秒触及 3,072 token 输出上限。两版仍漏掉供者 B 独立的 c-Kit 分选。孕期家庭空气暴露异题的两版都保留 Johnson 的 72% 和 70%，不把 Campbell 计入已确认的原始试验。候选漏掉旧稿正确保留的随机组分母 1,605 和 1,590，并把旧稿已明确区分的 Campbell 二次分析退回待核。现有 01 写后复核计划含 16 组，四次事实审读覆盖前三组，其中第二组审了两次。随后任务覆盖检查超时。记录的是一轮已观察到的预算分配结果。 [01 原文](https://doi.org/10.1111/all.70209) · [01 旧稿](/data1/maxw/astro-dra-artifacts/writer-source-meaning-EO9HCU/01-before-report.md) · [01 试验稿](/data1/maxw/astro-dra-artifacts/writer-source-meaning-EO9HCU/01-sections-report.md) · [独立报告旧稿](/data1/maxw/astro-dra-artifacts/writer-source-meaning-EO9HCU/household-before-report.md) · [独立报告试验稿](/data1/maxw/astro-dra-artifacts/writer-source-meaning-EO9HCU/household-sections-report.md) · [十份写作回放和用量](/data1/maxw/astro-dra-artifacts/writer-source-meaning-EO9HCU/run-summary.json)

03 的第二个资格核查提示要求按研究设计引用作者正文，按发表体裁引用书目字段。两次重放结果均不能解析为完整 JSON，留存的一次为 23.451 秒，触及 3,072 输出 token。记录显示十项条件中有五项重复表述，各对使用完全相同的用户原话，搜集器按整条字典去重。人工确认五对重复后，仅在离线诊断中保留五个实际条件。同一模型、六篇来源和调用预算下，24.958 秒和 2,980 输出 token 降为 11.917 秒和 1,502 输出 token。iMeta 仍被错误排除。运行时尚无通用规则能仅凭相同引文判断两个要求等义，本轮没有合入运行时改动。 [资格截断回执](/data1/maxw/astro-dra-artifacts/writer-source-meaning-EO9HCU/eligibility-03-scoped-spans/result.json) · [重复项诊断](/data1/maxw/astro-dra-artifacts/writer-source-meaning-EO9HCU/eligibility-03-distinct-criteria/result.json)

### 2026-12-08 · 资格核查的证据范围和排除项方向

冻结 03 旧资格回复和六篇当时的逐字材料。使用原回复重放安装版账本时，旧版以 iMeta 的 Letter 书目标签将其置为 excluded。候选只允许标为研究内容的条件引用作者正文，状态转为 pending，原回复中可定位的研究和组学证据仍保留，指定平台仍待核。回放里手工标出的研究条件仅用于隔离校验，联网试验由正常规划器决定。已核对 MEDLINE 体裁政策、iMeta 的原始 JATS 与作者公开的 Figure 2 脚本。原文证实发现队列 19 人、13/6 分组、285,911 个细胞及各组织组细胞计数，空间蛋白验证队列为 44/15 人。所查作者脚本读入已注释的空间对象，没有给出请求所列平台的明确型号。 [冻结账本旧版](/data1/maxw/astro-dra-artifacts/eligibility-study-evidence-YXvXJ1/ledger-before.json) · [冻结账本候选](/data1/maxw/astro-dra-artifacts/eligibility-study-evidence-YXvXJ1/ledger-study.json) · [iMeta 原文](https://doi.org/10.1002/imt2.70202) · [作者代码](https://github.com/Pap-Trial/iMeta-HCC/tree/98c07edf4bb6b3992de0473666b4ccddd0a35dbb) · [MEDLINE 政策](https://www.nlm.nih.gov/medline/medline_policies.html)

三轮联网的第一候选仍把「研究型论文、排除综述」标为书目条件，原稿再次把 Letter 列为排除类别。第二候选把该条件交给正文核查，审读模型仍两次提出用 Letter 排除，程序保留待核。发布稿保留了原文队列和细胞数，说明平台未核实，在研究性质上仍保守地写为待核。基线、第一候选、第二候选分别用时 349.439、255.784、287.139 秒，登记 8、15、10 条。基线本轮未检到 iMeta，联网结果使用不同来源，时间差不能归因于这个改动。 [第一候选终稿](/data1/maxw/astro-dra-artifacts/eligibility-study-evidence-YXvXJ1/03-study/output/report.md) · [第二候选终稿](/data1/maxw/astro-dra-artifacts/eligibility-study-evidence-YXvXJ1/03-scope-v2/output/report.md) · [全部运行、模型用量、计划和证据](/data1/maxw/astro-dra-artifacts/eligibility-study-evidence-YXvXJ1/natural-runs.json)

固定两篇独立住院运动试验原文，允许研究函时两版均保留 2022 年多中心试验，准确归属 103 名对照、97 名干预和 0.93 分的 SPPB 组间差。用户明确只要长文时，两版均保留 2019 年试验并排除 2022 年研究函。联网独立题发现新回归。候选把院内运动但在出院后随访的论文判为不符，并引用院内干预原句来否定「排除出院后的康复研究」这一条件，涉及 PMID 43052495 与 39846909。冻结同一批论文、模型和预算，保留原条件时两篇仍被判 contradicted，改成描述入选论文的院内干预属性后两篇都判 supported。第三候选 e3316cc9 测试该方向，前两候选保留在隔离工作树。安装版四套测试基线 162 项通过、第一和第二候选 163 项通过。 [允许函件对照](/data1/maxw/astro-dra-artifacts/eligibility-study-evidence-YXvXJ1/frozen-exercise-scope-v2-allows-letters/report.md) · [限定长文对照](/data1/maxw/astro-dra-artifacts/eligibility-study-evidence-YXvXJ1/frozen-exercise-scope-v2-full-length/report.md) · [组数与结果原文](https://pmc.ncbi.nlm.nih.gov/articles/PMC8767490/) · [联网独立题终稿](/data1/maxw/astro-dra-artifacts/eligibility-study-evidence-YXvXJ1/exercise-scope-v2/output/report.md) · [排除式重放](/data1/maxw/astro-dra-artifacts/eligibility-study-evidence-YXvXJ1/exercise-polarity-captured/receipt.json) · [入选属性重放](/data1/maxw/astro-dra-artifacts/eligibility-study-evidence-YXvXJ1/exercise-polarity-property/receipt.json)

在原预算内单独给既有任务覆盖检查两次调用，重放同一 01 原稿与原计划，耗时 36.311 秒。它找到了肥大细胞和 T 细胞原文方法缺口，但将嗜碱性粒细胞门控与平台判为已回答，未找出供者 B 遗漏。独立家庭空气暴露题耗时 24.626 秒，重复把已知的 Johnson 研究范围列为待核。04 的同样检查耗时 17.511 秒，识别到电针的人类临床疗效证据不足。冻结试验未恢复当时进程的检索摘要。01 尚无证据表明重分配调用能补回供者 B，本轮保留原预算分配。 [01 覆盖回执](/data1/maxw/astro-dra-artifacts/eligibility-study-evidence-YXvXJ1/coverage-01/result.json) · [独立覆盖回执](/data1/maxw/astro-dra-artifacts/eligibility-study-evidence-YXvXJ1/coverage-household/result.json) · [04 覆盖回执](/data1/maxw/astro-dra-artifacts/eligibility-study-evidence-YXvXJ1/coverage-04/result.json)

第三候选完成四项联网运行，累计保存十二份报告。03 仍把 iMeta 保留为待核，发布稿准确保留已知组数和细胞数，仍把研究性质写为保守待核，288.553 秒、19 次记录的模型调用。在住院运动题中，原先误排的两项院内试验在资格表均判入选，报告说明了未选入最后四篇的对象与范围理由。该题旧、二、三版分别用时 288.807、324.900、249.081 秒，记录 30、80、36 次模型调用。第三版固定原文的两个体裁对照也通过。 [03 第三候选](/data1/maxw/astro-dra-artifacts/eligibility-study-evidence-YXvXJ1/03-scope-v3/output/report.md) · [住院运动第三候选](/data1/maxw/astro-dra-artifacts/eligibility-study-evidence-YXvXJ1/exercise-scope-v3/output/report.md) · [第三候选研究函对照](/data1/maxw/astro-dra-artifacts/eligibility-study-evidence-YXvXJ1/frozen-exercise-scope-v3-allows-letters/report.md) · [第三候选长文对照](/data1/maxw/astro-dra-artifacts/eligibility-study-evidence-YXvXJ1/frozen-exercise-scope-v3-full-length/report.md)

未用于设计的树荫现场测量题中，基线把多种遮荫合并的 0.8 °C 结果所在线索计为满足限定树荫的来源，正文另注明该数不能归于树荫。候选取得另外四篇，区分实测气温、PET、UTCI 和模拟，正确归属 Assen 实测 0.6–0.9 °C 日均差，以及炎热干燥天气的最高差值。其余两项实测附研究场景和缺少直接气温差的说明，CFD 论文保留待核。相同预算设置下，本题基线 106.465 秒、13 次调用，候选 273.793 秒、52 次调用；增量主要来自研究阶段和原文段落选择。两臂检索结果不同，未建立可归因的平均耗时。第三候选 163 项安装测试通过，仍留在隔离工作树。未将这两项客户端反馈标记为解决。 [独立基线](/data1/maxw/astro-dra-artifacts/eligibility-study-evidence-YXvXJ1/tree-shade-before/output/report.md) · [独立候选](/data1/maxw/astro-dra-artifacts/eligibility-study-evidence-YXvXJ1/tree-shade-scope-v3/output/report.md) · [Assen 原文](https://doi.org/10.1007/s10661-015-4943-2) · [新加坡原文](https://doi.org/10.1016/j.scitotenv.2024.177864)

### 2026-12-08 · 资格改动的同源配对及组织归属核对

将 03、住院运动、树荫现场测量的实际来源、计划、首稿入口和检索摘要冻结，以相同 DeepSeek V4.1 Flash、来源预算和原生审读设置跑安装版合成到出版。两臂同题输入 SHA-256 一致，禁止新的外部取文。03 新旧各 8 次调用，169.142／168.932 秒。住院运动各 12 次，196.523／198.625 秒。树荫各 9 次，176.341／171.984 秒。先前树荫联网试验的 13／52 次差异在冻结来源后没有复现。该配对仅比较合成至出版，未测工具选择和取得全文的差异。 [八份固定对照与时间](/data1/maxw/astro-dra-artifacts/eligibility-frozen-equivalent-jxl0qx/comparison.json)

03 基线用索引 Letter 标签排除 iMeta，并在公开稿称其为非研究论文。候选拒收这一正文之外的反证，终稿带回了 19 人及 285,911 个细胞的原始研究信息，且将指定空间平台留作待核。候选前文称原创研究，后文仍把文献类型写为待核。独立树荫配对保留了 0.6–0.9 °C 的实测日均气温差，把主要靠 CFD 的现场验证研究从确认退到待核。独立住院运动配对两版均在资格阶段接受了 ≥18 岁混合人群的肺炎试验。候选把它放进老年人主表，虽另附人群限定，该总体描述仍过宽。将人群条件从复合条件拆出后，模型仍用 ≥18 岁的原文支持老年人条件，又用三个月随访作排除理由。两组明确老年人阳性对照在人群字段通过，其总体状态退到待核。没有用这个结果作为拆分方案已通过的依据。候选暂存隔离工作树。 [03 旧稿](/data1/maxw/astro-dra-artifacts/eligibility-frozen-equivalent-jxl0qx/03-baseline/report.md) · [03 候选](/data1/maxw/astro-dra-artifacts/eligibility-frozen-equivalent-jxl0qx/03-candidate/report.md) · [树荫候选](/data1/maxw/astro-dra-artifacts/eligibility-frozen-equivalent-jxl0qx/tree-shade-candidate/report.md) · [住院运动候选](/data1/maxw/astro-dra-artifacts/eligibility-frozen-equivalent-jxl0qx/exercise-candidate/report.md) · [人群拆分回执](/data1/maxw/astro-dra-artifacts/eligibility-frozen-equivalent-jxl0qx/cohort-independent-population/result.json) · [肺炎原研究](https://doi.org/10.1007/s40520-026-03480-7)

04 以原题的历史窗口、11 篇实际取得的论文及两份真实指南，附原报告错引句做固定出版对照。基线及候选均把 2024 年 5 月基层指南排除在两年主清单之外，均未用 2026 年老年糖尿病指南支撑 2024 年指南的身份或卷期。基线另正确链接 2024 年指南并标为背景，候选省掉该背景。各 7 次调用，103.585／101.649 秒。原运行已有关联的 60 人对照试验在冻结阶段失去经在线登记确认的书目状态。这组证据不证明重新检索可以找到注册前缺席的 236 人和 102 人两项试验。历史错引中的标题、年份和刊期正确，真正错误是它引用了另一篇文章。原 PDF 缺少生成轨迹，无法还原第一次错配发生在哪一步。 [04 匹配基线](/data1/maxw/astro-dra-artifacts/eligibility-frozen-equivalent-jxl0qx/04-baseline/report.md) · [04 匹配候选](/data1/maxw/astro-dra-artifacts/eligibility-frozen-equivalent-jxl0qx/04-candidate/report.md) · [已合入的修订防错](https://github.com/matarina/astro-dra/commit/39edb207) · [学会原指南](https://diab.cma.org.cn/cn/ncontent.aspx?oid=3033) · [另一份指南](https://pubmed.ncbi.nlm.nih.gov/41834616/)

05 的固定书目核查区分了原始脂肪组织空间分析、肿瘤空间数据和皮肤切片再分析。Jung 人内脏脂肪在两臂都确认。Campione 因论文同时出现皮肤空间数据和脂肪活检，在共现条件下被确认；要求把样本与空间测量对应后，这条退出主范围。作者公布的四例脂肪活检采用 bulk RNA 测序，原文另有公开皮肤空间数据再分析。乳腺癌论文在两臂都排除。其方法指向 GSE214571，GEO 原始提交说明为两种 ER⁺ 肿瘤 PDX，不应把同文脂肪来源间质细胞或脂肪垫模型当作那批空间测量的样本。 [共现回执](/data1/maxw/astro-dra-artifacts/eligibility-frozen-equivalent-jxl0qx/adipose-cooccurrence/result.json) · [样本关联回执](/data1/maxw/astro-dra-artifacts/eligibility-frozen-equivalent-jxl0qx/adipose-same-specimen/result.json) · [Jung](https://doi.org/10.4093/dmj.2025.1028) · [Campione](https://doi.org/10.1016/j.biopha.2026.119343) · [乳腺癌论文](https://doi.org/10.1016/j.neo.2026.101405) · [GEO 原始数据](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE214571)

04 的在线原刊对照经当前安装版网页取文，60 人临床试验和一篇独立河流水质文章均取回匹配的 DOI、中文题名和唯一的 `citation_language=zh`，用时 3.949／3.901 秒。语种资格仍将两篇标记 `publication_language_unverified`。当前规则只从匹配 PubMed 或 Europe PMC 回执的记录接受语种；直接期刊页的语种字段与身份未在此处绑定。此对照执行了当前真实读取路径，不依赖冻结报告的旧元数据。 [临床安装回执](/data1/maxw/astro-dra-artifacts/eligibility-frozen-equivalent-jxl0qx/publisher-language-clinical.json) · [河流安装回执](/data1/maxw/astro-dra-artifacts/eligibility-frozen-equivalent-jxl0qx/publisher-language-river.json) · [临床原刊](https://cjournal.hep.com.cn/1000-1824/CN/10.16068/j.1000-1824.2026.10.036) · [河流水质原刊](https://cjournal.hep.com.cn/1671-5322/CN/10.16018/j.cnki.cn32-1650/n.202501002)

依据样本绑定诊断，在现有规划提示里试验保留测量、结果与对象的对应关系。隔离版本 `6faa27fc` 与前一候选 `e3316cc9` 各跑 05 原题和独立溪流题，均为相同 DeepSeek 三轮，两臂 163 项安装回归通过。05 旧／新用时 305.578／437.792 秒，20／96 次调用，登记 5／21 条。新稿正确登记并引用 Jung，保留人内脏脂肪、SLACS 和全长测序，将 Campione 的皮肤再分析留作待核。两臂均未补回全部客户关注的原始研究。新稿把 Collins 的脂肪—关节研究计为直接脂肪样本空间研究，并以其 13.9 JIF 排首位。原文实际对小鼠膝关节矢状切片做 10x Visium，髌下脂肪垫是该切片内分析区域。资格第一次供给的材料和写作包均缺原文方法句。固定同一批来源时补入这句，资格模型仍判通过；自然运行最后一次补证后甚至把该方法句用作入选证据。问题横跨原文选段及模型区分标本与局部区域的能力。 [05 基线](/data1/maxw/astro-dra-artifacts/joint-study-conditions-kD7QkR/05-control/output/report.md) · [05 候选](/data1/maxw/astro-dra-artifacts/joint-study-conditions-kD7QkR/05-source/output/report.md) · [方法补入对照](/data1/maxw/astro-dra-artifacts/joint-study-conditions-kD7QkR/specimen-method-visible/receipt.json) · [Collins 原文](https://doi.org/10.1126/sciadv.adt5915)

独立溪流题旧／新用时 304.010／281.891 秒，记录 27／79 次调用。两臂都要求同一河段、同一采样期测得水温和溶氧。基线未取得一篇供应证据足以给出两者关联的文章；候选检到三个研究并把温度相关测量与模拟分开。抽核的 East Fork 溪流季节溶氧 7.3／10 mg/L、两条阿拉斯加溪流的 R² 0.82／0.93 与原文一致。两臂来源不同，本轮无法将收益归给规划提示。临床固定报告的混合年龄入选、05 的膝关节标本误纳与语言来源交接均继续开放，本轮候选保留在隔离工作树。 [独立基线](/data1/maxw/astro-dra-artifacts/joint-study-conditions-kD7QkR/streams-control/output/report.md) · [独立候选](/data1/maxw/astro-dra-artifacts/joint-study-conditions-kD7QkR/streams-source/output/report.md) · [两题四次运行与用量](/data1/maxw/astro-dra-artifacts/joint-study-conditions-kD7QkR/natural-runs.json) · [East Fork 原文](https://doi.org/10.1371/journal.pone.0315978) · [阿拉斯加原文](https://doi.org/10.1371/journal.pone.0132652)

### 2026-12-08 · 原刊出版语种交接与报告对照

04 的 60 人试验已进入来源登记。旧版依据 PubMed 或 Europe PMC 的匹配回执接受书目语种，原刊页面自身声明的 `citation_language=zh` 在资格核查时丢失。修复沿用现有网页读取，把唯一的语种声明与同页 DOI、题名及规范网址一起交给资格核查。索引语种优先。原刊声明只作为符合所求语种的正向依据。出版身份和同行评审仍由各自的现有证据支持。此处无需额外的检索或模型调用。PKP 的期刊插件也从文章出版记录读取 `citation_language`。 [插件源码](https://github.com/pkp/googleScholar/blob/main/GoogleScholarPlugin.php) · [临床试验原刊](https://cjournal.hep.com.cn/1000-1824/CN/10.16068/j.1000-1824.2026.10.036) · [独立河流原刊](https://cjournal.hep.com.cn/1671-5322/CN/10.16018/j.cnki.cn32-1650/n.202501002)

安装版在线抓取，临床页面旧／新用时 3.815／4.284 秒，河流页面 3.863／4.182 秒。四次均读取同一文章 DOI 与 `zh`，两篇均由语种待核变为确认。安装套件基线 162 项、新版 172 项通过。新增对照覆盖网页界面语言、实际发表语种冲突、空规范链接、DOI 和题名错配，以及法语地区变体。 [实时基线日志](/data1/maxw/astro-dra-artifacts/publisher-language-round-Uy8ohT/live-baseline/run.log) · [实时新版日志](/data1/maxw/astro-dra-artifacts/publisher-language-round-Uy8ohT/live-candidate/run.log) · [安装测试](/data1/maxw/astro-dra-artifacts/publisher-language-round-Uy8ohT/candidate-installed.log)

固定原有来源、出版社网页字节、阅读入口和 DeepSeek V4.1 Flash 后重放合成至发布。04 由 8 篇合格增至 9 篇，新增试验正确链接原刊，保留 60 例、每组 30、甲钴胺共同治疗、同一研究比较的两条运动神经传导速度，以及摘要范围。作者的长期控糖判断已归属给作者，所获摘要未给疗程，长期效应仍无法据此核查。录得旧／新 111.999／106.235 秒、各 7 次模型调用、83,740／84,019 token。新版把 2024 年基层神经病变指南链接到该指南的 PDF，2026 年老年糖尿病指南单列本身的 PubMed 书目。 [04 基线](/data1/maxw/astro-dra-artifacts/publisher-language-round-Uy8ohT/04-baseline/report.md) · [04 新版](/data1/maxw/astro-dra-artifacts/publisher-language-round-Uy8ohT/04-candidate/report.md:43) · [学会指南](https://diab.cma.org.cn/cn/ncontent.aspx?oid=3033)

独立河流水质题带语种要求时，新版在正面回答中列出该文，保留 2022 年、5 个水系、17 个断面、14 个指标和原摘要两种独立的季节顺序，且保留书目待核与摘要证据范围。旧／新 53.877／45.131 秒、各 5 次、18,151／14,614 token。去掉语种约束的对照，两个写作请求字节一致。两版均报告相同的主要结果，旧稿将一般 PCA 载荷解释归给了这篇研究，新稿仍把只列举的六项重点指标写得过于确定。旧／新 66.940／75.837 秒、各 5 次、20,359／21,908 token。两组支持本次语种交接修复，摘要之外的方法概括仍是开放问题。 [带约束基线](/data1/maxw/astro-dra-artifacts/publisher-language-round-Uy8ohT/river-baseline/report.md) · [带约束新版](/data1/maxw/astro-dra-artifacts/publisher-language-round-Uy8ohT/river-candidate/report.md) · [无语种要求基线](/data1/maxw/astro-dra-artifacts/publisher-language-round-Uy8ohT/river-unscoped-baseline/report.md) · [无语种要求新版](/data1/maxw/astro-dra-artifacts/publisher-language-round-Uy8ohT/river-unscoped-candidate/report.md)

此轮验证了已登记来源到出版的交接。原题未登记的 236 人三期试验和 102 人试验继续缺席。04 的新版仍把电针证据写成普遍只来自大鼠，手头证据支持的范围是本次取得的两份动物实验。另查见用于冻结对照的老年指南 PMID 41834616 缺语种字段，NLM 的同号原始 XML 明示 `chi`。现阶段只能确认冻结输入的缺口，直接查询 Europe PMC 本次超时。 [两项试验原文核对](/data1/maxw/astro-dra-artifacts/dpn-04-trial-discovery-tV3F0B/primary-outcomes-audit.json) · [报告相关行](/data1/maxw/astro-dra-artifacts/publisher-language-round-Uy8ohT/04-candidate/report.md:49) · [NLM 书目](https://pubmed.ncbi.nlm.nih.gov/41834616/) · [原始 XML](/data1/maxw/astro-dra-artifacts/publisher-language-round-Uy8ohT/source-41834616-pubmed.xml)

04 改写明确给出历史起止日并询问研究新进展和治疗证据。3,072 输出 token 时两版写作均截断，108.573／113.765 秒，各 7 次调用，保留截断稿。将两臂同调到 6,144 后，正稿均完整写出，163.886／156.119 秒，各 7 次、94,568／95,725 token。原生审读两版各有一次回复触顶。60 人试验仍从基线待核予以转为入选，基线正文列为线索，新稿按摘要报告试验设计与两组对照结果。 [3,072 基线](/data1/maxw/astro-dra-artifacts/publisher-language-round-Uy8ohT/04-paraphrase-baseline/summary.json) · [3,072 新版](/data1/maxw/astro-dra-artifacts/publisher-language-round-Uy8ohT/04-paraphrase-candidate/summary.json) · [完整基线](/data1/maxw/astro-dra-artifacts/publisher-language-round-Uy8ohT/04-paraphrase-6144-baseline/report.md) · [完整新版](/data1/maxw/astro-dra-artifacts/publisher-language-round-Uy8ohT/04-paraphrase-6144-candidate/report.md:35)

### 2026-12-08 · 05 实验标本与局部分析的资格核查

05 原题固定 21 条实际取得的书目、原文、计划和草稿，使用同一 DeepSeek V4.1 Flash 及 6,144 输出 token。基线与仅在资格提示中强调样本范围的对照，都把 Collins 和 Watanabe 判为直接脂肪样本研究。两臂报告把 Collins 放在主清单首位。Collins 的 Visium 实际处理小鼠膝关节切片，髌下脂肪垫是切片内有结果的区域。Watanabe 的 CytAssist Visium 样本是肾肿瘤切片，其中含脂肪成分。报告最后一版对 Watanabe 的归属已有正确说明，故资格误判与终稿错引分别计数。基线／仅改提示为 148.166／157.790 秒，均 11 次模型调用，133,337／131,583 token。 [05 基线](/data1/maxw/astro-dra-artifacts/measurement-scope-round-WJqR8P/05-baseline/report.md) · [提示候选](/data1/maxw/astro-dra-artifacts/measurement-scope-round-WJqR8P/05-candidate/report.md) · [Collins 原文](https://pmc.ncbi.nlm.nih.gov/articles/PMC12024688/) · [Watanabe 原文](https://www.nature.com/articles/s41598-025-26541-9)

四文献定位对照在两份近似研究的来源块补入原有逐字方法，保留 Jung 的人内脏脂肪和 Zhou 等的小鼠脂肪实验作为阳性。该固定方法输入下，当前基线已能区分四篇，说明把合适的方法段落交给核查本身有收益。扩回 21 条来源后，尝试从原始章节附入方法段并让模型先写范围比较。Collins 回执明确说脂肪垫属于膝关节切片中的区域，同一条回执仍给出 `supported`。Watanabe 的样本范围在该臂正确退到排除。另以“关节切片内单独分析脂肪垫也符合”的题目验证 Collins 是区域结果的阳性对照。 [四文章基线](/data1/maxw/astro-dra-artifacts/measurement-scope-round-WJqR8P/05-method-baseline/report.md) · [全来源的矛盾判定](/data1/maxw/astro-dra-artifacts/measurement-scope-round-WJqR8P/05-anchored/06-task_eligibility.reply.txt) · [区域结果对照](/data1/maxw/astro-dra-artifacts/measurement-scope-round-WJqR8P/knee-region-baseline/report.md)

仅追加原文方法的臂在原题和改写的资格表将两篇退至待核，两个直接脂肪研究仍确认。改写初稿却把另一篇血管周围脂肪研究有关人主动脉、颈动脉和脂肪样本的局限写给了 Collins。原文句子属于编号 14 的 *Biochemistry and Biophysics Reports* 论文。第三组原生审读标为证据不足，其供给材料包含被引的 Collins，与之混淆的来源 14 不在该组。这段错引留在该臂终稿第 38 行，终稿第 43 行同时将同一范围正确归给来源 14。 [改写写作请求与原文](/data1/maxw/astro-dra-artifacts/measurement-scope-round-WJqR8P/05-paraphrase-method-only/08-writer.prompt.txt) · [错引初稿](/data1/maxw/astro-dra-artifacts/measurement-scope-round-WJqR8P/05-paraphrase-method-only/08-writer.reply.txt:38) · [审读返回](/data1/maxw/astro-dra-artifacts/measurement-scope-round-WJqR8P/05-paraphrase-method-only/11-native_check.reply.txt) · [真正的来源](https://doi.org/10.1016/j.bbrep.2026.102875)

将比较结果改为结构化字段，并用程序把“证据范围只相关或待核、但模型标为支持”的组合保留为待核。安装测试 173 项通过。原题终稿正确保留 Jung 和 Zhou 的直接脂肪实验，Collins 移出确认清单。改写的同一资格表仍把 Collins 留在待核，但写作者在首稿将它列到确认清单第一，终稿也保留。报告的正式纳入表与资格回执发生分歧，写作请求将该篇列为待核编号，缺少与该编号绑定的具体待核原因。改写的另一条血管组织限制在结构化候选里正确归给来源 14。 [原题结构化候选](/data1/maxw/astro-dra-artifacts/measurement-scope-round-WJqR8P/05-consistent/report.md:11) · [改写结构化候选](/data1/maxw/astro-dra-artifacts/measurement-scope-round-WJqR8P/05-paraphrase-consistent/report.md:13) · [改写首稿](/data1/maxw/astro-dra-artifacts/measurement-scope-round-WJqR8P/05-paraphrase-consistent/08-writer.reply.txt:13) · [改写方法候选错引](/data1/maxw/astro-dra-artifacts/measurement-scope-round-WJqR8P/05-paraphrase-method-only/report.md:38)

独立树木降温题采用三篇真实论文，其中两篇的 PMC JATS 经现有正文解析保留 Methods 章节，另一篇同一归档仅有摘要。严格实测空气条件下，三臂资格均确认两项实测并排除卫星地表温度研究。允许两类温度的开放题均确认三篇。结构化候选的严格题终稿仍将 Ziter 的单城市 Madison 骑行测量误称为多城市，应以作者全文为准。区域对照三种候选均保留 Collins。 [独立严格基线](/data1/maxw/astro-dra-artifacts/measurement-scope-round-WJqR8P/heldout-jats-air-baseline/report.md) · [严格结构化候选](/data1/maxw/astro-dra-artifacts/measurement-scope-round-WJqR8P/heldout-jats-air-consistent/report.md:13) · [开放结构化候选](/data1/maxw/astro-dra-artifacts/measurement-scope-round-WJqR8P/heldout-jats-air-open-consistent/report.md) · [区域结构化候选](/data1/maxw/astro-dra-artifacts/measurement-scope-round-WJqR8P/knee-region-consistent/report.md:11) · [Ziter 作者全文](/data1/maxw/astro-dra-artifacts/measurement-scope-round-WJqR8P/published/ziter-author-copy.pdf)

原题基线／仅补原文方法／结构化范围分别为 148.166／327.233／234.530 秒，11／12／12 次调用，133,337／154,903／140,293 token。改写分别为 226.507／326.824／237.359 秒，11／12／12 次调用，157,818／162,306／125,778 token。使用相同模型及输出上限，各臂在共享后端的并发负载有差异。资格表、报告引用行号和逐阶段原始请求另行保存。四个运行时方案均保留在隔离工作树，主分支收录这一轮对照记录。 [运行对照](/data1/maxw/astro-dra-artifacts/measurement-scope-round-WJqR8P/comparison.json) · [入口回归](/data1/maxw/astro-dra-artifacts/measurement-scope-round-WJqR8P/consistent-installed.log)

### 2026-12-08 · 05 错引与改稿引用标签

把 05 改写报告的真实错引送回安装版事实审读。原句把另一篇血管组织研究的局限归给 Collins。作者原文分别描述人主动脉及颈动脉的空间分析和小鼠膝关节切片。固定第三组原始审读请求时，基线把这部分判为缺证据，补入匹配的另一篇原文后两次均判为归属矛盾。例行完整报告重放中，附入这段原文仍未稳定触发同样的判定。 [Collins 方法](https://pmc.ncbi.nlm.nih.gov/articles/PMC12024688/) · [血管论文原刊](https://doi.org/10.1016/j.bbrep.2026.102875) · [原组基线](/data1/maxw/astro-dra-artifacts/quotation-attribution-round-XU835f/probe-baseline/receipt.json) · [同组补证](/data1/maxw/astro-dra-artifacts/quotation-attribution-round-XU835f/probe-with-record-and-scope/receipt.json)

局部进入改稿后，模型正确删去错引，保留已验证的小鼠膝关节内容，同时沿用原列表的引用号。旧解析把任何字面数字引用判为非法，导致两次都未进入确认。修复只接受同时出现在原句和本次已定位证据标记中的引用号。独立确认仍核对实际来源、范围和保留的事实。专门回归覆盖了同号且有证据、原有号缺标记、新增号缺标记三种输出。安装套件 175 项通过。 [旧改稿回复](/data1/maxw/astro-dra-artifacts/quotation-attribution-round-XU835f/05-focus-baseline/02-writer_revision.reply.txt) · [新版确认后的报告](/data1/maxw/astro-dra-artifacts/quotation-attribution-round-XU835f/05-focus-revision-only/report.md) · [回归日志](/data1/maxw/astro-dra-artifacts/quotation-attribution-round-XU835f/revision-only-installed.log)

聚焦重放保留同一段真、假两部分，基线／修复分别用 14.847／14.922 秒。基线两次调用后停在解析失败，修复第三次调用完成独立确认，错引消失，正确的膝关节实验和下一段原有血管论文链接均保留。一份独立的真实树木降温报告在四臂均保持原文。用真实树木研究的两个样本构造错引对照时，四臂均修复卫星地表温度误归属，保留在地空气温度事实。 [独立真实报告](/data1/maxw/astro-dra-artifacts/quotation-attribution-round-XU835f/air-clean-revision-only/report.md) · [独立错引对照](/data1/maxw/astro-dra-artifacts/quotation-attribution-round-XU835f/air-misattribution-revision-only/report.md) · [调用和结果](/data1/maxw/astro-dra-artifacts/quotation-attribution-round-XU835f/comparison.json)

同一份完整 05 草稿在四次审读预算下，基线、出处补证、解析修复和联合候选均保留错引，各调用四次。将同一固定输入的四次预算提高为六次作诊断，基线和解析修复单独使用仍保留错引。联合候选经确认移除了错误的主动脉和颈动脉归属，并保留正确血管论文的段落，耗时 124.780 秒、六次调用、77,199 token。匹配基线为 126.112 秒、六次调用、79,898 token。联合候选同一段仍把已查实的“膝关节组织切片”简写成研究主题。它的改稿证据只有小鼠脂肪与关节串扰的摘要句，缺少原文所载制片对象。这个事实由原刊 Methods 支持，因此较宽的来源补证候选留在隔离工作树，主分支收录有证据标记的引用标签解析修复。 [完整四次预算基线](/data1/maxw/astro-dra-artifacts/quotation-attribution-round-XU835f/05-full-baseline/report.md) · [完整六次预算基线](/data1/maxw/astro-dra-artifacts/quotation-attribution-round-XU835f/05-full-six-baseline/report.md:38) · [六次预算联合候选](/data1/maxw/astro-dra-artifacts/quotation-attribution-round-XU835f/05-full-six-combined/report.md:38) · [联合候选的改稿证据与确认日志](/data1/maxw/astro-dra-artifacts/quotation-attribution-round-XU835f/05-full-six-combined/trace.jsonl)

### 2026-12-08 · 错引修复时保留原有实验标本

05 改写稿的真正引文来自人血管研究。Collins 原刊方法描述小鼠膝关节切片的 10x Visium 检测。用实际写作快照重放，同一来源的方法段在整篇审读中可见。仅补另一篇来源时，模型识别到错配，并用省略号缩写了正确的方法引文。现有改稿只接收逐字可定位原句，因此拒绝该方法引文。单独尝试回填写作视图也未使完整稿改正。 [整篇基线](/data1/maxw/astro-dra-artifacts/quote-writer-handoff-wwnhgC/05-full-six-baseline/report.md:38) · [仅补来源的模型判定](/data1/maxw/astro-dra-artifacts/quote-writer-handoff-wwnhgC/05-full-six-alternate-only/03-native_check.reply.txt) · [Collins 原刊和方法](https://pmc.ncbi.nlm.nih.gov/articles/PMC12024688/) · [真实引文出处](https://doi.org/10.1016/j.bbrep.2026.102875)

通过同一篇论文的审读原文定位省略号两端，只有唯一、连续、完整的原文片段才进入现有改稿与确认流程。两条边界分属不同段落、匹配多处、或只出现在别的来源时，继续留待核验。另一篇中唯一匹配的原句只作为审读归属证据。重放同一份已捕获审读答复时，旧版继续保留错引，新版定位了完整方法，并经确认留下正确的小鼠膝关节组织表述，血管论文的结论仍引用自身。 [捕获答复基线](/data1/maxw/astro-dra-artifacts/quote-writer-handoff-wwnhgC/captured-issue-alternate-only/report.md:38) · [修订后报告](/data1/maxw/astro-dra-artifacts/quote-writer-handoff-wwnhgC/captured-issue-expanded-quote/report.md:38) · [安装回归 183 项](/data1/maxw/astro-dra-artifacts/quote-writer-handoff-wwnhgC/expanded-quote-installed.log)

整篇改写稿用同一 DeepSeek V4.1 Flash 和同一六次审读上限重放。基线实际五次、142.959 秒，联合修复六次、111.318 秒。新版只修订一处，将错误的血管引文从 Collins 项移出，同时保留小鼠膝关节组织，单行出现同源重复链接。四次上限各臂都未改正完整稿。独立真实树木降温报告保持原文，另一个以真实论文构造的错引对照仍保留自行车实测空气温度和 Tacoma 人行道实测两项正确结论。墙钟时间受同一后端并发影响，对照保留调用及 token 数。 [整篇修订后](/data1/maxw/astro-dra-artifacts/quote-writer-handoff-wwnhgC/05-full-six-expanded-quote/report.md:38) · [独立真实报告](/data1/maxw/astro-dra-artifacts/quote-writer-handoff-wwnhgC/air-clean-expanded-quote/report.md) · [独立错引对照](/data1/maxw/astro-dra-artifacts/quote-writer-handoff-wwnhgC/air-misattribution-expanded-quote/report.md) · [逐轮数据](/data1/maxw/astro-dra-artifacts/quote-writer-handoff-wwnhgC/comparison.json)

05 原题的原有草稿在四次审读上限下也完成了安装版对照，两臂审后正文逐字一致，原有的直接脂肪样本研究和引用均保留。实测 107.013／104.395 秒，各四次。回填写作视图的实验没有并入运行时改动。 [原题基线](/data1/maxw/astro-dra-artifacts/quote-writer-handoff-wwnhgC/05-original-baseline/report.md) · [原题新版](/data1/maxw/astro-dra-artifacts/quote-writer-handoff-wwnhgC/05-original-expanded-quote/report.md)

### 2026-12-08 · 四次审读内的错引修复与覆盖取舍

固定 05 改写的真实成稿、同一来源与写作快照、DeepSeek V4.1 Flash、6,144 输出 token 和四次审读预算。基线请求的 29 个论断中收到 27 个判定，Collins 错引仍在。仅把含唯一异源引文匹配的第三组提前，与在最后一次调用保留独立确认额度的两种候选，同样返回 27 个论断结果，也都保留错引。仅提前的目标审读提示逐字相同于已存档的第三组提示，模型本次把已经定位到不同论文的直接引文标为了缺证据。单靠重排未保证产生修订提议。 [基线](/data1/maxw/astro-dra-artifacts/review-budget-round-BQW2OE/05-full-baseline/report.md:38) · [仅提前审读](/data1/maxw/astro-dra-artifacts/review-budget-round-BQW2OE/05-full-priority/02-native_check.reply.txt) · [精简修订对照](/data1/maxw/astro-dra-artifacts/review-budget-round-BQW2OE/05-full-short-repair/03-native_check.reply.txt)

对已缺证的原子断言，若它的逐字引文能唯一定位到另一篇已取得文章，则试验用两篇的已定位原文请求原有改稿，并使用最后一次独立确认。前移到第二组与第一组的试验均在四次调用内纠正完整报告，保留 Collins 的小鼠膝关节组织和另一篇的独立引用。两版分别收到 15 和 16 个论断的判定，少于原基线的 27。实际墙钟为 76.511 秒与 55.067 秒，基线 183.406 秒。各阶段在共享后端的排队条件不同。 [第二组修订后](/data1/maxw/astro-dra-artifacts/review-budget-round-BQW2OE/05-full-attribution-followup/report.md:38) · [第一组修订后](/data1/maxw/astro-dra-artifacts/review-budget-round-BQW2OE/05-full-attribution-first/report.md:38) · [调用与覆盖](/data1/maxw/astro-dra-artifacts/review-budget-round-BQW2OE/comparison.json)

独立树木降温报告的原有事实与引用在各臂保持原文。用真实 Ziter 自行车近地气温与 Schwaab 卫星地表温度材料构造两条不同位置的故障对照。短稿中的错引各臂均修复。完整稿末尾的故障在第一组优先试验中得到有原文依据的修改建议，独立确认将它判为分析不一致，报告维持原句。精确重放该确认请求时又得到批准，加入区分保留与错误分句的说明也获批准，而替换成另一篇研究的阴性对照遭拒。这些情况按是否真正应用修订计数。提前处理的完整独立稿有 12/20 个论断返回判定，普通顺序 16/20。 [Ziter 原文](https://pmc.ncbi.nlm.nih.gov/articles/PMC6462107/) · [Schwaab 原文](https://pubmed.ncbi.nlm.nih.gov/34815395/) · [独立完整错引对照](/data1/maxw/astro-dra-artifacts/review-budget-round-BQW2OE/air-late-attribution-first/review-result.json) · [确认重放](/data1/maxw/astro-dra-artifacts/review-budget-round-BQW2OE/confirmation-probe-control.json)

05 原始问题的真实草稿在基线、提前、单调用确认和缺证归属复核各臂均验证了 29/38 个论断的返回、四次模型调用和未改正文。安装级回归基线 183 项、提前 184 项、单调用确认 186 项。记录独立确认的结果和实际已审覆盖，避免将触发核查或局部模拟成功视作完整报告改善。 [05 原题归属复核](/data1/maxw/astro-dra-artifacts/review-budget-round-BQW2OE/05-original-attribution-followup/report.md) · [覆盖结果](/data1/maxw/astro-dra-artifacts/review-budget-round-BQW2OE/comparison.json)

共享来源的前两组一并审读是隔离试验。05 的方位描述引用存在两个省略号，旧定位限定两段锚点而拿不到写作原文。试验版在同一连续原文内按顺序定位各锚点，让改稿保持小鼠膝关节方法。固定同一份已捕获审读回应时，复核模型曾把这个混合断言中的正确一半当成整句已证实。对确认请求强调逐项核对复合句后，两次都能识别归属错误，已证实原句的对照两次均保持确认支持。实际完整 05 改写在同样四次预算中纠正这条错引，并收到 22/29 个论断结果，86.423 秒。在独立长稿中合并组触及 6,144 输出 token，拆组重试用光剩余额度。另一个不合并、优先审读的独立候选纠正该晚出现的错引，返回 12/20 个判定。 [05 四次预算整篇修订](/data1/maxw/astro-dra-artifacts/review-budget-round-BQW2OE/05-full-shared-complete-support/report.md:38) · [合并导致截断的独立运行](/data1/maxw/astro-dra-artifacts/review-budget-round-BQW2OE/air-late-shared-attribution-first/trace.jsonl) · [独立修订后](/data1/maxw/astro-dra-artifacts/review-budget-round-BQW2OE/air-late-complete-support/report.md) · [真实主张与引用覆盖指标参考](https://aclanthology.org/2023.emnlp-main.398/)

确认阶段的开放问题仍是证据不足与正面反证的区分。用可核查的膝关节样本和在材料中找不到的扫描放大倍率组合作为阴性对照，旧确认及两种新说明都曾把缺少证据当成不支持，并给出可替换判定。四次调度、合并组、改稿和确认候选保持隔离，主分支只记录本轮对照。 [阴性控制基线](/data1/maxw/astro-dra-artifacts/review-budget-round-BQW2OE/compound-unknown_baseline-0.json) · [阴性控制新说明](/data1/maxw/astro-dra-artifacts/review-budget-round-BQW2OE/compound-unknown_positive_only-0.json) · [真实原稿的保留对照](/data1/maxw/astro-dra-artifacts/review-budget-round-BQW2OE/air-clean-complete-support/report.md)

只采用多锚点定位和复合断言确认 wording、保留旧调度的对照，在六次上限内实际用了五次，返回 28/29 个断言判定，完整稿仍保留这条错引。六次上限为改稿留出机会，实际结果还受原生审读判定影响。 [旧调度的六次上限对照](/data1/maxw/astro-dra-artifacts/review-budget-round-BQW2OE/05-full-six-notes/report.md:38)

### 2026-12-08 · 04 试验漏检与 DOI 占位页

04 的两篇漏检试验均有原刊记录。236 人研究的正式刊期为 2026-07-20，开放索引提供同 DOI 的作者摘要。102 人研究的原刊含主要结果，SinoMed 记录也确认两组各 51 人，且两组都使用规范化治疗和同一口服方。四份历史自然报告在来源登记前已漏掉两篇。用实际原题和改写的词重搜，PubMed 精确查 DOI 和完整题名均为零。隔离 SearXNG 的 Bing 把三条不同的治疗检索返回成相同的十条，独立膝骨关节炎题的三组也各自重复同一首屏。Sogou、Google Scholar 和 360search 均未在本轮给出两条目标。现有配置的漏检仍待解决。 [四份自然报告](/data1/maxw/astro-dra-artifacts/cjournal-metadata-handoff-nTXctBdZ/natural-terminal-audit.md) · [检索回执](/data1/maxw/astro-dra-artifacts/04-trial-trace-replay-978E9V/receipt.json) · [236 人原刊](https://uatwk.yiigle.com/cn/zhtnbzz/toc/73143) · [102 人原刊](https://lcwz.cbpt.cnki.net/portal/journal/portal/client/paper/7bc340ddaf996df185e88019639849b2) · [SinoMed](https://www.sinomed.ac.cn/article.do?ui=2026123489)

直接取 236 人论文 DOI 时，安装基线在 1.273 秒把七字符 `loading` 返回为网页正文。修复复用已有动态页识别，只排除提取文本等于网页标题的动态空壳。页面若提供作者摘要，仍可作为摘要使用。URL 请求缺少实际搜索词时，保留已绑定标识符的既有索引回退，跳过空网页查询。相同链接的候选在 7.711 秒内完成三次 HTTP 请求，没有可交给写作者的材料。另用 EBSCO 同 DOI 摘要和两份 SinoMed 条目验证，可用内容哈希一致。已存档的 JCI 原刊含 JavaScript 提示和可读正文，两臂均保留逐字相同的 100,000 字符输入。 [直接 DOI 基线](/data1/maxw/astro-dra-artifacts/04-trial-trace-replay-978E9V/baseline-web/phase3-doi-reader.json) · [直接 DOI 候选](/data1/maxw/astro-dra-artifacts/04-trial-trace-replay-978E9V/candidate-web/phase3-doi-reader.json) · [JCI 正文回放](/data1/maxw/astro-dra-artifacts/04-trial-trace-replay-978E9V/candidate-web/jci-snapshot-reader.json)

独立生态题对同一已登记 DOI 注入已捕获的占位响应，后续取文使用实网索引。基线只保留占位页，新版用 7.409 秒取得同 DOI、同 PMID 的 1,467 字符作者摘要。两臂使用同一 DeepSeek V4.1 Flash，通过安装版综合和正式发布各完成两次模型调用。综合分别耗时 4.575／7.992 秒，消耗 3,079／4,171 tokens。旧报告如实说明证据缺失。新版保留 27 种鸟、17 种哺乳动物以及增加／未见显著变化／下降的 6／21／17 三项计数，正确区分栖息地结果，将因果推断留在摘要证据范围外。安装回归新版 188 项通过，基线 184 项通过并复现四个新增断言的失败。 [独立基线终稿](/data1/maxw/astro-dra-artifacts/04-trial-trace-replay-978E9V/baseline-independent-report/report.md) · [独立新版终稿](/data1/maxw/astro-dra-artifacts/04-trial-trace-replay-978E9V/candidate-independent-report/report.md) · [原作者摘要](https://pubmed.ncbi.nlm.nih.gov/28813491/) · [回归日志](/data1/maxw/astro-dra-artifacts/04-trial-trace-replay-978E9V/candidate-installed.log)

### 2026-12-08 · 原刊疗效复核与出版平台 DOI 前缀

用原题实际 PubMed 请求复查，长中文查询的上游译式只含日期和语种，返回 19,810 条，现行查询检查确实拦住。放宽为主题词及同义词得 59 条，另一次加入试验方法表达得 8 条，新增结果主要为糖尿病足等近邻，两篇期内中文目标试验均未恢复。独立法文慢阻肺题的扩展同样混入其他人群或纯预后研究。SinoMed 已知记录可访问，其普通主题检索这次出现登录入口和传输错误。现有其他 SearXNG 引擎试跑也未给出可用结果。 [PubMed 原始响应与译式](/data1/maxw/astro-dra-artifacts/04-public-index-replay-SS06LF/pubmed-query-receipts.json) · [其他引擎回执](/data1/maxw/astro-dra-artifacts/04-public-index-replay-SS06LF/search-receipt.json)

另核对原报告实际引用的资讯稿。它的书目 [19]、[25]、[23] 分别指向三项临床试验，PubMed 的完整引号题名查询均返回零，复用现有原生搜索语法按期刊、年、卷、首页、作者组合，各找回唯一匹配。独立法文论文也找回，篡改首页的阴性记录返回零。安装版局部成稿从资讯稿扩展到三个真正作者摘要后，保留美洛加巴林原本写对的效应，区分 LX9211 10 mg 的阳性主终点和 20 mg 未达预设显著性，以及 VM202 500 人主研究和 101 人延展子集。首轮候选误称原报告省略了已经写出的中国人群等限定。后续将准确卷期年月和原题日期窗送入现有资格流程，成稿按原话核对了美洛加巴林，并确认三项原研究均为期外英文，作为核查材料而不计入所求中文集合。后续综合耗时 35.184 秒，两次模型调用。以上是给定出处的原段复核，整题自然发现仍待验收。 [资讯稿](https://www.cardio-km.com/index/article/detail?id=15872) · [书目匹配回执](/data1/maxw/astro-dra-artifacts/04-public-index-replay-SS06LF/bibliographic-query-receipt.json) · [仅资讯稿的终稿](/data1/maxw/astro-dra-artifacts/04-public-index-replay-SS06LF/client-baseline-report/report.md) · [精确刊期复核终稿](/data1/maxw/astro-dra-artifacts/04-public-index-replay-SS06LF/client-dates-candidate-report/report.md)

独立教育论文的 Nature 平台 URL 只写 DOI 后缀，页面声明 `10.1057/s41599-024-03983-6`。旧版从该路径推断 `10.1038`，把原刊声明误判为冲突并拒收正文。后缀相符时让来源声明的完整 DOI 参与同一套身份比较，保留不同后缀的排错。实测两份 Palgrave 原刊从零正文恢复至 61,473 和 10,035 字符，均仅用一条 HTTP 请求。真正的 `10.1038` 原刊两臂读取文本哈希相同。教育题给定同一份摘要及原刊结果段的复测去掉虚假冲突，保留即时测试的组间差异未达显著、一个月后达到显著，实耗 19.729 秒、两次模型调用。只有 URL 的记录沿用原来的候选标识。聚焦安装回归 191 项通过。扩展检查 209 项通过，三个旧测试在两版均有相同的测试桩 `NameError`。 [在线两版取文](/data1/maxw/astro-dra-artifacts/04-public-index-replay-SS06LF/nature-candidate-reader.json) · [教育题终稿](/data1/maxw/astro-dra-artifacts/04-public-index-replay-SS06LF/education-candidate-report-new-identity/report.md) · [原刊结果](https://www.nature.com/articles/s41599-024-03983-6) · [安装检查](/data1/maxw/astro-dra-artifacts/04-public-index-replay-SS06LF/candidate-installed.log)

### 2026-12-08 · 只含文章路径的 Nature 来源

四条实际原刊地址以只有 URL 的记录进入安装版取文。基线借固定 `10.1038` 前缀给两篇 Palgrave 论文生成不存在的 DOI，后续索引和全文取得均失败。候选把文章地址保留为阅读线索，读取同篇原页头部声明的一致 DOI。旧式不同后缀的页面以原刊规范路径核对，跳转至不同文章时拒收。四篇均取得正确标识和正文，两篇原来失败的分别读到 58,758 和 16,596 字符。四篇并发读文实耗 23.064／8.300 秒。客户 05 的实际原刊正文哈希前后一致。独立 Nature Communications 对照由 PDF 改为 HTML，正文分别为 119,700／113,477 字符。 [网络与书目回执](/data1/maxw/astro-dra-artifacts/nature-locator-replay-0wwWQz/candidate-final.json) · [基线网络与书目回执](/data1/maxw/astro-dra-artifacts/nature-locator-replay-0wwWQz/baseline.json) · [旧式链接的原刊 DOI](https://www.nature.com/articles/palcomms20146.pdf)

普通取文入口已有独立 DOI 登记时，旧版为教育论文的新网页链另外登记错误 DOI。候选先取得原刊书目再登记，把作者正文放入同一来源号。05 的标准 DOI 对照仍只登记一次，保存完整正文。聚焦安装回归 193 项通过，两版的四项差异覆盖裸 URL 猜测、声明 DOI 与路径核对、原刊读取和跳转排错。 [旧版去重](/data1/maxw/astro-dra-artifacts/nature-locator-replay-0wwWQz/baseline-alias.json) · [新版去重](/data1/maxw/astro-dra-artifacts/nature-locator-replay-0wwWQz/candidate-alias.json) · [安装测试](/data1/maxw/astro-dra-artifacts/nature-locator-replay-0wwWQz/candidate-focused-installed.log)

在既有默认材料预算下，独立教育题从只列错误 DOI 的无证据回答，变为准确引用原刊，区分即时组间差异未达显著、一个月后达显著，以及不反馈测试与重读的比较。写作综合实耗 4.331／15.274 秒，两／三次模型调用。05 的 Miranda 原刊两臂均正确区分 Xenium 每组 4 人与主单核队列的 25 名配对肥胖者和 24 名瘦对照，保留腹部皮下脂肪、术中切口与减重后脐周针吸的范围。综合实耗 27.730／29.390 秒，均四次调用。这是已知原刊的局部验收。另在 36,000 字符的隔离预算下，两份 05 成稿均漏掉已取得的操作段，教育候选也缺少部分检验结果。已定位到写作材料选择，相关原句没有进入实际写作请求。 [教育基线](/data1/maxw/astro-dra-artifacts/nature-locator-replay-0wwWQz/education-baseline-report-default/report.md) · [教育候选](/data1/maxw/astro-dra-artifacts/nature-locator-replay-0wwWQz/education-candidate-report-default/report.md) · [05 候选终稿](/data1/maxw/astro-dra-artifacts/nature-locator-replay-0wwWQz/customer-adipose-candidate-report-default/report.md) · [05 窄预算复现](/data1/maxw/astro-dra-artifacts/nature-locator-replay-0wwWQz/customer-adipose-candidate-report/report.md)
### 2026-12-08 · 原文选段、图谱人数与独立对照

05 反馈第 26 项仍有两个可独立复现的缺口。将已取得的 128,424 字符原刊正文送入安装版写作入口，使用 36,000 字符材料预算时，基线仅给出约 2,800 字符原文。作者给出的腹部切口、脐周针刺活检和空间实验每条件四例，均在保存的全文中，均未出现在当次写作材料里。作者摘要的 70 人和 171,247 个细胞分别出现在读书笔记和成稿，含义是全图谱规模。实验与主单核队列各有自己的分母。 [出版全文](https://doi.org/10.1038/s41586-025-09233-2) · [基线成稿与追踪](/data1/maxw/astro-dra-artifacts/writer-excerpt-coverage-9sH3i2/customer-adipose-baseline-report-replay)

冻结来源、DeepSeek V4.1 Flash、写作预算和出版路径，试验在余量中补入方法和结果原段。宽版恢复皮下腹部脂肪、FFPE、各组人数及取样方式，却用主队列和历史注释数据解释 70 人，原文没有给出该等式。限额版恢复部分方法，省略总规模，仍未回答空间标本类型。另用当前定向重读流程从同一份全文挑选带原始偏移的片段。它同时选回皮下脂肪、Xenium、FFPE 和两种取样方式。70 人原句仍在写作请求中，却未被阅读模型摘进笔记，也没有写进终稿。阶段追踪因此能区分原文未传入与原文已传入但成稿遗漏。 [宽版](/data1/maxw/astro-dra-artifacts/writer-excerpt-coverage-9sH3i2/customer-adipose-candidate-report-replay) · [限额版](/data1/maxw/astro-dra-artifacts/writer-excerpt-coverage-9sH3i2/customer-adipose-candidate-report-capped) · [定向重读](/data1/maxw/astro-dra-artifacts/writer-excerpt-coverage-9sH3i2/customer-adipose-baseline-report-reread-v2)

独立教育题的限额版和定向重读都恢复了即时差异未达显著、一个月后显著，以及无反馈测试和重复阅读在一个月后的正确对比，同期勘误只更正图 2 的组别标签。独立 AD 对照先排除了与空间论文重叠的预印本，另以 Mathys 的独立原始研究作摘要对照。两种方法都恢复了空间研究六比六、男性、各组年龄、BA10、病理分组和 OCT 制备，保留另一篇的 48 名个体、80,660 个单核与正确引用。 [教育原文](https://doi.org/10.1057/s41599-024-03983-6) · [勘误](https://doi.org/10.1057/s41599-025-05569-2) · [空间原文](https://pmc.ncbi.nlm.nih.gov/articles/PMC11711495/) · [Mathys 书目](https://pubmed.ncbi.nlm.nih.gov/31042697/)

| 固定来源的写作对照 | 基线秒／tokens | 限额版秒／tokens | 定向重读秒／tokens |
| --- | ---: | ---: | ---: |
| 05 论文验收 | 5.780／4,279 | 9.215／10,671 | 10.022／31,085 |
| 教育反馈时机 | 8.800／5,369 | 8.605／10,637 | 16.371／20,763 |
| AD 两项独立研究 | 9.608／4,753 | 31.360／15,731 | 27.186／33,883 |

用量包括读文和写作，定向重读还包括两次或三次选段。三组对照冻结全文，不含联网发现及写后事实核查。宽版与限额版共用的写作材料回归在基线得到 214 通过、1 预期失败，候选 215 通过。因 05 的新错归或有效内容缺失，撤回补段候选，保留原文、报告、调用回执和补丁。反馈第 26 项仍待用完整原题验证。 [复验材料](/data1/maxw/astro-dra-artifacts/writer-excerpt-coverage-9sH3i2)

单独重放上述定向重读后的写作请求，将早期读文已经定位、且逐字存在于同一写作材料的摘录补进读文笔记。05 两臂均保留 FFPE、每条件四例及取样方式，均漏掉图谱 70 人和 171,247 个细胞，单次写作用时 3.992／3.594 秒，6,543／6,712 tokens。教育对照两臂均保留正确的三项组间比较，3.784／3.387 秒，7,539／7,897 tokens。这个隔离对照表明，单靠重复已见原句未能恢复缺失的图谱规模。 [05 对照](</data1/maxw/astro-dra-artifacts/writer-excerpt-coverage-9sH3i2/customer-adipose-baseline-report-note-coverage>) · [05 补笔记](</data1/maxw/astro-dra-artifacts/writer-excerpt-coverage-9sH3i2/customer-adipose-candidate-report-note-coverage>) · [教育对照](</data1/maxw/astro-dra-artifacts/writer-excerpt-coverage-9sH3i2/education-baseline-report-note-coverage>) · [教育补笔记](</data1/maxw/astro-dra-artifacts/writer-excerpt-coverage-9sH3i2/education-candidate-report-note-coverage>)

### 2026-12-08 · 出版商摘要保全与审读反证

三份早期 05 原题的来源快照均在其他论文参考文献中含 Miranda DOI 或 PMID，均未把该论文登记为独立来源。改写对照通过 Europe PMC 搜索另行登记了它。重放其中四条原题 PubMed 查询并读取全部匹配，分别返回 101、55、71、60 条，四条都没有这篇文章。记录的子任务工具文本也没有呈现对应参考文献编号与原文标识的关联。检索阶段的漏检与后续摘要遗漏可独立发生。 [早期原题日志](/data1/maxw/astro-dra-artifacts/geo-navigation-handoff-PghKdjln/natural-original-candidate/output) · [PubMed 重放](/data1/maxw/astro-dra-artifacts/reference-navigation-audit-jfqJH1/pubmed_queries.json) · [论文书目](https://pubmed.ncbi.nlm.nih.gov/40634602/)

普通原刊 HTML 获取此前在返回正文时丢弃其同页明示的作者摘要。复用已通过身份核查的响应，将摘要和全文分别交给现有原始材料入口。在三个实际出版页上，新旧 DOI 与全文逐字一致，独立摘要长度分别从 0 恢复为 1,733、1,192 和 1,224 字符。这个改动沿用原有请求。固定来源的写作对照中，05 两版都保留图谱总人数，仍缺部分实验和取样细节。教育题两版都只从摘录恢复方向和部分比较的均值，统计显著性仍待原段。独立 AD 题恢复了空间论文的六比六与男性样本，并保留 Mathys 论文的 48 名个体与 80,660 个单核各自的来源。 [原刊获取回执](/data1/maxw/astro-dra-artifacts/reference-navigation-audit-jfqJH1/candidate.json) · [05 成稿](/data1/maxw/astro-dra-artifacts/reference-navigation-audit-jfqJH1/customer-adipose-marked-report-writing/report.md) · [教育成稿](/data1/maxw/astro-dra-artifacts/reference-navigation-audit-jfqJH1/education-marked-report-writing/report.md) · [AD 成稿](/data1/maxw/astro-dra-artifacts/reference-navigation-audit-jfqJH1/ad-distinct-marked-report-writing/report.md)

同一错误草稿的原生审读把仅标为「摘录未报告」的 Xenium 和 FFPE 细节合并判成矛盾，确认后删掉了真实方法。修复让这种逐项结果进入既有补证路径，保留已有的明确反证路径。固定输入的第一次审读请求逐字相同。新版保留正确的 Xenium、FFPE 及取样事实，复读后来找到了它们，仍保留有问题的「70 人由这些队列相加」解释，因独立确认返回原陈述已获支持及修订未确认。对照实耗 60.740／96.177 秒，73,741／50,181 tokens，12／8 次调用。教育独立稿两臂均无正文改动，28.537／57.164 秒，18,564／32,850 tokens。费用变化含模型给出的补证请求。安装级 289 项通过，原实现通过 285 项，四项新增回归按预期失败。 [原审读](/data1/maxw/astro-dra-artifacts/reference-navigation-audit-jfqJH1/customer-adipose-marked-report-review) · [修复审读](/data1/maxw/astro-dra-artifacts/reference-navigation-audit-jfqJH1/customer-adipose-marked-report-consistent-review) · [安装回归](/data1/maxw/astro-dra-artifacts/reference-navigation-audit-jfqJH1/candidate-consistent-installed.log)

AD 独立长稿在新增审读协议的两臂中逐字保留。用时 124.741／141.109 秒，89,317／89,609 tokens，两臂各 12 次记录的模型调用。使用相同原题、三轮快速运行和同一模型，联网比较了摘要获取改动，事实审读开启。基线和摘要候选分别在 233.871／231.623 秒完成，登记 14／21 个来源，调用 72／83 次，315,837／404,342 tokens。当次来源池不同，因此总耗时与用量不能归因于摘要传递。两份均未发现 Miranda 或 Jalkanen。候选保留了 Jung 的正确书目、人体 VAT 和 SLACS，仍将其原始探索性测量放进待核，也把明确标注为综述和预印本的文章放进「已确认正式发表原始研究」清单。基线的「确认两篇」也与其六行的匹配表不一致。此轮未验证第 22 和第 24 项涉及的具体书目全部出现并正确登记。hEOS 没有复现「内皮特征」误译，候选仍未定位原空间样本。第 26 项继续开放。 [基线终稿](/data1/maxw/astro-dra-artifacts/reference-navigation-audit-jfqJH1/live-05-baseline/output/report.md) · [候选终稿](/data1/maxw/astro-dra-artifacts/reference-navigation-audit-jfqJH1/live-05-candidate/output/report.md) · [Jung 原始研究](https://pubmed.ncbi.nlm.nih.gov/42014051/) · [hEOS 记录](https://pubmed.ncbi.nlm.nih.gov/42107509/)

### 2026-12-08 · 资格条件与终稿分组的对照

回放上轮 05 的原始资格请求、模型回执和不可改动的来源块。Jung 原刊的核心条件已获支持，程序逐字定位到人体内脏脂肪和 SLACS。计划另给「不限平台」增加了一项需举证的条件。原刊 PDF 的连续方法段带有行尾换行，模型抄平换行的引文被拒收，整项因而待核。仅从测试计划移走这条许可，冻结同一回复的账本重放将 Jung 改为合格，前后核心引文与位置完全一致。两篇综述对此干预无变化，早在资格阶段便因综述其他研究而被判为合格。原题没有要求排除所有预印本；问题在终稿将它们称为正式发表，以及将综述当成亲自执行了测量的研究。 [冻结账本差异](/data1/maxw/astro-dra-artifacts/eligibility-criteria-audit-9gcxLP/frozen-eligibility-delta.json) · [Jung 书目](https://pubmed.ncbi.nlm.nih.gov/42014051/) · [综述书目](https://pubmed.ncbi.nlm.nih.gov/41094746/) · [第二篇综述](https://pubmed.ncbi.nlm.nih.gov/42495785/)

固定九篇实际文献、相同 DeepSeek 与写作预算，比较原计划、仅修正计划、修正计划并强调原论文亲自做了什么。三次分别为 65.025／58.092／81.447 秒、59,355／58,391／59,895 tokens，每次五次模型调用。Jung 三次都进入正式原始研究，原基线在这次采样中返回了另一组可定位引文。两篇综述三次仍获资格支持，且仍混进脂肪样本空间测量结果的主列表。仅修正计划还将只提供摘要的 hEOS 论文误升为合格，附加原文归属提示后它重新待核。独立试验对照保留了 Johnson 的两个随访暴露差异，并区分 Campbell 的暴露决定因素分析；明确要求纳入二次分析时两臂均将 Campbell 作为唯一符合该分析问题的论文。候选安装回归 289 项通过。 [九篇文献候选成稿](/data1/maxw/astro-dra-artifacts/eligibility-criteria-audit-9gcxLP/05-candidate-report-writing/report.md) · [独立原始试验对照](/data1/maxw/astro-dra-artifacts/eligibility-criteria-audit-9gcxLP/independent-candidate-report-writing/report.md) · [二次分析对照](/data1/maxw/astro-dra-artifacts/eligibility-criteria-audit-9gcxLP/reanalysis-candidate-report-writing/report.md) · [两篇原刊](https://pubmed.ncbi.nlm.nih.gov/36112539/) · [Campbell](https://pubmed.ncbi.nlm.nih.gov/38810212/)

同一模型和三轮快速运行的真实联网基线／候选在 05 分别登记 2／17 个来源，237.926／370.271 秒、15／81 次模型响应、79,952／346,960 tokens；独立试验题登记 9／10 个来源，338.507／370.223 秒、41／42 次、339,053／334,495 tokens。05 候选不再把平台许可当作资格条件，终稿正确单列综述与预印本，但资格账本仍误判两篇综述，且两份均未取得 Jung、Miranda 或 Jalkanen。独立候选漏编计划中明确要求的原始试验及随机分组条件，资格账本因此也接受了一篇暴露与出生体重的二次分析；整篇终稿随后正确单列该分析。来源池差异和模型波动妨碍把自然运行中的用量差异归因于提示。 [05 新联网成稿](/data1/maxw/astro-dra-artifacts/eligibility-criteria-audit-9gcxLP/live-05-candidate/output/report.md) · [独立新联网成稿](/data1/maxw/astro-dra-artifacts/eligibility-criteria-audit-9gcxLP/live-independent-candidate/output/report.md) · [二次分析书目](https://pubmed.ncbi.nlm.nih.gov/37164515/)

上轮原生审读已经准确发现摘要将综述和预印本混列为正式原始研究；它提出修改后，独立确认却同时给原句和替换句标为支持。实际替换句移除了「正式发表」的总体错误，但仍把综述放在实际测量的匹配集合中。另在四个冻结写作输入上作分类叙述对照，只提醒按本篇发表状态与研究设计核对标题和合计。两种 05 输入上都未能把综述移出实测研究组；两个独立输入保留了各自的原始试验或二次分析。撤回这两组提示的运行改动，保留报告、完整请求、判据回执和实验补丁。05 分类与搜索覆盖仍开放。 [审读与确认记录](/data1/maxw/astro-dra-artifacts/reference-navigation-audit-jfqJH1/live-05-candidate/output/traces) · [写作对照及调用回执](/data1/maxw/astro-dra-artifacts/eligibility-criteria-audit-9gcxLP)

### 2026-12-08 · 搜索回链可见性与精确批次核验

在三份 05 真实任务中，对齐子任务工具回复与当时的来源快照，共有 24 次搜索重复返回已经取得全文的综述 PMID 42495785。这 24 次均在来源参考文献内包含 Miranda 与 Jalkanen 的稳定标识，原工具回复均未显示这些标识。候选沿用现有选段及每篇六条书目导航上限，从当前搜索相关的原文片段带出引用线索。固定重放保留原工具正文，20/24 次至少显示一篇，合计 28 次目标出现；组件独立对照也显示了孕期空气暴露原始试验 PMID 36112539。安装级测试基线通过 294 项，新增回归按预期失败，候选通过 295 项。 [真实工具回复快照](/data1/maxw/astro-dra-artifacts/search-reference-handoff-f1rmnd/actual-search-tool-returns.json) · [候选工具结果](/data1/maxw/astro-dra-artifacts/search-reference-handoff-f1rmnd/candidate-tool-leads.json) · [JATS 引用类型](https://jats.nlm.nih.gov/archiving/tag-library/1.4/attribute/ref-type.html)

五个固定的后续决策对照包括四个 05 历史查询和一个独立题组件输入。基础回复、附稳定标识、附稳定标识及原文上下句，三个臂都没有请求预期原始记录的精确标识，模型继续做主题检索。因此工具返回能显示这些线索，尚未证明它会自主跟进。另按原工具排名对全部显示的 PubMed 标识各发一次实际 EFetch，05 耗时 1.524 秒，六条均有独立书目，含 Miranda 与 Jalkanen；独立题耗时 1.716 秒，四条均有书目，含 Johnson。复用已核对的同 DOI 全文，去除既有来源与用户时间窗外的记录，05 实际增加三条来源，独立题增加一条。批次中的其他论文仍按原证据路径判断，不预先标作合格。 [精确查询与 DOI 回执](/data1/maxw/astro-dra-artifacts/search-reference-handoff-f1rmnd/linked-pubmed-receipt.json) · [NCBI 批次接口说明](https://eutilities.github.io/site/Quick_Start/eu_quick/) · [引用追踪方法](https://www.bmj.com/content/385/bmj-2023-078384)

同一 DeepSeek 模型和三轮联网配置分别复跑 05 和独立题。05 基线／候选为 353.044／339.971 秒、14／21 个来源、76／97 次模型响应、370,407／495,223 tokens。候选登记并引用了两篇 05 原刊，明确保留 Miranda 的腹部皮下脂肪和 Jalkanen 的多脂肪库、Visium 与 36 份样本。不过两篇最终由宽泛的 Europe PMC 查询同时返回，日志未出现用导航标识查找它们的动作。候选终稿还把 25,000 个空间细胞错误归为每组，表中行序与其正确写出的影响因子次序相冲突。独立基线／候选为 334.664／311.963 秒、8／11 个来源、49／37 次响应、378,751／307,736 tokens；基线找到并引用原始试验，候选没找到，且当次独立题没有触发回链显示。此次自然结果不能证实回链显示提高召回或减少事实错误。 [05 基线](/data1/maxw/astro-dra-artifacts/search-reference-handoff-f1rmnd/live-05-baseline/output/report.md) · [05 候选](/data1/maxw/astro-dra-artifacts/search-reference-handoff-f1rmnd/live-05-candidate/output/report.md) · [独立基线](/data1/maxw/astro-dra-artifacts/search-reference-handoff-f1rmnd/live-independent-baseline/output/report.md) · [独立候选](/data1/maxw/astro-dra-artifacts/search-reference-handoff-f1rmnd/live-independent-candidate/output/report.md) · [Miranda 原文](https://doi.org/10.1038/s41586-025-09233-2)

固定原来源池并加入精确查回的候选，使用同一模型和同一写作字数。最初的实验夹具把可用卷期日期压缩为年份，导致 Jalkanen 在滚动日期边界待核；还漏了作者字段，独立试验的第一作者被误写为 Ye。随即从保存的 NLM 记录恢复完整卷期日期和作者字段，再跑同样的写作路径。独立候选正确给出 Johnson、2022 年及两次随访的 72%／70% 黑碳降幅，仍将 Campbell 的二次分析单列。独立基线／完整书目候选分别用时 104.950／93.229 秒、各 25 次模型调用、222,716／228,568 tokens。方差含重新生成的资格和读文步骤，不能据此声称候选更快。 [独立基线固定成稿](/data1/maxw/astro-dra-artifacts/search-reference-handoff-f1rmnd/independent-note-only-report-writing/report.md) · [独立完整书目成稿](/data1/maxw/astro-dra-artifacts/search-reference-handoff-f1rmnd/independent-batch-report-verified-metadata/report.md) · [原始试验](https://pubmed.ncbi.nlm.nih.gov/36112539/)

在 05 的完整书目重放中，基线／候选用时 111.015／115.522 秒、各 9 次模型调用、114,951／130,590 tokens。候选补入并正确归类 Jalkanen，复核了脂肪取样范围和 Visium，保留了其余两篇已确认的原始研究。Miranda 原文和书目已进证据，资格账本逐字确认其使用脂肪样本做空间转录组，但又把「不限平台」误列成需证实的独立条件，报告因此仍把它列作待核。仅用单细胞测序的第三条新增候选正确排除。撤回被动展示回链的运行补丁，保留精确批次、完整报告和审读记录供进一步验证。 [05 基线固定成稿](/data1/maxw/astro-dra-artifacts/search-reference-handoff-f1rmnd/05-note-only-report-writing/report.md) · [05 完整书目成稿](/data1/maxw/astro-dra-artifacts/search-reference-handoff-f1rmnd/05-batch-report-verified-metadata/report.md) · [资格核查回执](/data1/maxw/astro-dra-artifacts/search-reference-handoff-f1rmnd/05-batch-report-verified-metadata/traces/citation-evidence-05-batch/synthesis-ca9bbac27e5241a3b3e63a79e72a8988/0026-task_eligibility.json.gz) · [实验补丁](/data1/maxw/astro-dra-artifacts/search-reference-handoff-f1rmnd/rejected-reference-display.patch)

另从三份历史 05 的工具快照选出 11 次零新增搜索。对已在该子任务看到的记录和同轮重放已请求的标识去重，共发出九次 Europe PMC 精确批次查询，沿用各次运行的出版日期区间。若每份任务只在首次触发时查一次，两份查回 Miranda，一份未查回任何目标原刊。允许后续触发后，第三份查回 Miranda 和 Jalkanen；另一份请求 Jalkanen 的批次超时。九次请求耗时中位数 2.950 秒，两次在约 11 秒超时，成功回复无批次外标识。已检查的四份独立题历史任务未出现零新增的子任务工具回复，无法用其证明这个触发条件的跨题收益。此次只验证了实际接口和历史触发范围，回链未进入运行代码。 [逐请求快照与查询回执](/data1/maxw/astro-dra-artifacts/search-reference-handoff-f1rmnd/stalled-search-epmc-receipt.json) · [Europe PMC 字段规范](https://dev.europepmc.org/doc/EBI_Europe_PMC_Web_Service_Reference.pdf#page=56)

### 2026-12-08 · 05 数量归属误读与截断审读

05 的候选成稿把论文报告的约 25,000 个空间细胞写成每组约 25,000 个。原文和逐字阅读笔记完整交到写作模型，首稿首次增加了「每组」；论文方法说明每个条件为 n=4。原生审读计划有七组，线上实跑的四次审读全在第一组，包含目标句的第二组未经审读。唯一截断的原始回复引用了同一篇论文，但当时只在检查另一条平台断言。 [写作、审读和发布原始快照](/data1/maxw/astro-dra-artifacts/search-reference-handoff-f1rmnd/live-05-candidate/output/traces/search-reference-handoff-f1rmnd-05-candidate/synthesis-5be1d7b972644114ba58af92583c28fb) · [Miranda 原文方法与结果](https://pmc.ncbi.nlm.nih.gov/articles/PMC12367556/)

冻结原稿、已获取来源和入选账本，禁止新取文，用原 DeepSeek V4.1 Flash、3,072 输出 token、四次调用，经安装版审读和发布对照两个候选。第一候选限制截断重试侵占后面的首审，05 尝试组数由 2 到 4，安装版接受的核对条目由 1 到 8，含报告自述，问题句进入请求但所属组截断。独立暴露题的两个来源池分别从 4 到 2、从 12 到 13 个条目。第二候选还要求每个数量分别核对、减少重复回执字段，05 从 1 到 15 个核对条目，124.555／88.744 秒、59,373／47,954 tokens。独立题两池分别得到 5 和 13 个条目，第二池保留本来的 72%／70% 结果，但多用 19,114 tokens 和 31.578 秒。05 的第二候选确实逐字定位到包含两个数字的原文，仍错误把「约 25,000 个细胞／组」判为支持，原句在三臂终稿均保留。阶段日志里定位成功与含义正确是两项独立证据。 [九份比较回执](/data1/maxw/astro-dra-artifacts/review-truncation-coverage-zHr9a3/review-comparison.json) · [放宽重试后的原始回执](/data1/maxw/astro-dra-artifacts/review-truncation-coverage-zHr9a3/05-candidate/02-native_check.reply.txt) · [简洁回执候选的误判](/data1/maxw/astro-dra-artifacts/review-truncation-coverage-zHr9a3/05-candidate-compact/02-native_check.reply.txt)

另固定四份真实写作请求，三个题目共八次请求。基线保留原文，候选只替换既有数量归属说明。05 原样重放保留每组 n=4，省略约 25,000 个细胞；候选写出两项且未混用分组，但在建议段把正式刊发的 Nature 原刊放进以接受预印本为前提的候选建议。两个独立家庭空气暴露来源池均保留 72%／70% 及两次随访的浓度，独立树荫题的两臂都保留三处日均气温差 0.9、0.8、0.6 °C。另把同篇完整原文中缺于写作视图、在审读视图已存在的 n=4 per condition 方法句补入 05 原写作块，原提示不改，生成耗时 19.667 秒、42,493 tokens。成稿归属 n=4 正确，仍未带回约 25,000 个空间细胞。相比之下，原样及说明候选分别用时 44.932／49.288 秒、42,311／42,699 tokens，后端排队和生成长度均有变化。 [05 补原句成稿](/data1/maxw/astro-dra-artifacts/review-truncation-coverage-zHr9a3/writer-05-with-methods/report-draft.md) · [05 写作说明候选](/data1/maxw/astro-dra-artifacts/review-truncation-coverage-zHr9a3/writer-05-candidate/report-draft.md) · [家庭空气暴露原始试验](https://pubmed.ncbi.nlm.nih.gov/36112539/) · [树荫原文](https://pmc.ncbi.nlm.nih.gov/articles/PMC4636989/)

安装级定向回归候选 308 项通过，基线有 307 项通过且预期在新增的截断挤占用例失败。候选仅证明调度行为，未通过整篇事实质量对照。撤回审读运行改动，保留报告、源文本、请求、回执及补丁。该数量误读仍开放。 [实验补丁](/data1/maxw/astro-dra-artifacts/review-truncation-coverage-zHr9a3/rejected-review.patch)

### 2026-12-08 · 有界推理对照、06 装箱和快测书目校对

以 DeepSeek V4.1 Flash 重放真实 05 引用组、独立家庭暴露组及独立树温表。05 原 3,072 输出 token 配置触顶；关闭思考并提高到 6,144 后用 34.785 秒生成可解析回执，仍误判每组 25,000 个细胞为支持。保留 6,144 上限，并为思考限定 1,024 tokens，38.239 秒识别出「每组」的证据缺口，并提出保留约 25,000 与每组 n=4 的改写。家庭暴露对照的 72% 与 70% 保持正确，树温的错误测量日期仍未被模型识别，定位器另拒收了一处省略号引文。仅修改 scope_correction 指示的六份复验均未报告 05 目标错误，撤回该提示改动。 [冻结请求与安装版解析](/data1/maxw/astro-dra-artifacts/quantity-review-effort-pRLmZs/assessment.json) · [思考额度接口](https://docs.vllm.ai/en/stable/features/reasoning_outputs/#thinking-budget-control)

隔离核实已生成的局部改写。将已捕获的 05 建议显式交给既有修订确认，默认确认误判原句支持而拒绝改写。确认启用同一 1,024 思考上限后，8.244 秒批准这条保留事实的修改，21 条书目的映射仍相同；把细胞改为受试者、删除支持的观察内容这两条反例均遭拒绝。既有属性核对开关未批准正例。自动路径仍开放。固定来源与四次审读调用，关闭思考与有界思考的整稿重放均把错误句判为支持，05 分别 110.977／152.617 秒、50,529／54,824 tokens。独立家庭暴露稿保留两次随访数字，两臂分别 80.342／153.916 秒、60,677／84,959 tokens。有界思考未进入默认配置。 [局部修订后的发布稿](/data1/maxw/astro-dra-artifacts/quantity-review-effort-pRLmZs/confirmation-reviewer-thinking/report.md) · [05 整稿回执](/data1/maxw/astro-dra-artifacts/quantity-review-effort-pRLmZs/05-full-bounded/review-result.json) · [独立整稿](/data1/maxw/astro-dra-artifacts/quantity-review-effort-pRLmZs/independent-positive-full-bounded/report.md)

06 改写的安装版装箱重放仍淘汰已筛选的 Space-map。直接在每个候选渲染时压缩作者机构映射改变了装箱取舍，Space-map 仍未进入，撤回该实现。再用装箱后的原始选集做隔离试验，完整保留 15 篇的原文和作者机构映射，通过可逆的作者位置表示节约 1,172 字符，将 Space-map 的完整摘要与原书目一起补入，来源材料从 198,094 到 199,104 字符，上限 200,000。两臂均以同模型、3,072 输出 token 自然结束。基线用时 21.779 秒，57,831 tokens；候选新增一次资格核查，3.790 秒、2,007 tokens，写作用时 20.307 秒、58,166 tokens。候选保留原来 15 个参考链接，并新增 Space-map 与原本已可见的 Xen-Spat。Space-map PMID、DOI 和约 270 万 Xenium 细胞正确，摘要级报告仍未明确写成 Xenium 对应息肉、CODEX 对应健康肠组织。该装箱回放未改变运行代码。 [装箱回执](/data1/maxw/astro-dra-artifacts/quantity-review-effort-pRLmZs/06-writing-candidate/comparison.json) · [成稿核对](/data1/maxw/astro-dra-artifacts/quantity-review-effort-pRLmZs/06-writing-candidate/report.md) · [Space-map 原刊](https://www.nature.com/articles/s41592-026-03310-8)

06 基线成稿显示两处确定 DOI 错误。Naara 的 PMID 42556334 在原写作资料中对应 `10.1016/j.cell.2026.07.031`，首稿印成另一篇原刊的 `10.1016/j.cell.2026.07.016`。Tan 的 PMID 43024334 对应 `10.1097/md.0000000000051624`，首稿多写一个 0。两条可用已核书目且能与正文唯一引文绑定。主分支已有同篇匹配校对，但快测关闭模型审读时，校对也被跳过。将该校对移到写作后、模型审读开关之外，复用原有整句、同篇标识与已见元数据校验。以安装版合成和发布重放同一 06 首稿，修正两处，保留其他正文及 15 个引用映射；05 原题回放改正一处。独立伦敦原稿保持逐字一致，注入另篇真 DOI 的阴性对照改正一处。快测重放没有模型审读调用，基线 338 项通过和一项新增回归按预期失败，候选 339 项通过。 [PubMed 原始批次记录](/data1/maxw/astro-dra-artifacts/quantity-review-effort-pRLmZs/verified-06-pubmed.json) · [逐字差异及引用映射](/data1/maxw/astro-dra-artifacts/quantity-review-effort-pRLmZs/verified-doi-comparison.json) · [校对后的 06 快测稿](/data1/maxw/astro-dra-artifacts/quantity-review-effort-pRLmZs/doi-candidate/06-quick/report.md)

### 2026-12-08 · 在写作前补回已筛选来源及其依据

06 改写的 Space-map 已通过来源筛选，装箱时却被排除。阅读器选出的 74 段原文被渲染成 26,161 字符，超过 24,000 字符的阅读笔记预算，挤占了既有补回流程的空间。按来源合并重复标签保留所有原文、主体与已选状态，降至 21,482 字符，补回 Space-map 的完整摘要。在全部任务上压缩的试验中，独立住院试验成稿对分组人数给出了矛盾说法。最终实现仅在笔记用尽预算、确有已筛选来源因装箱丢失且压缩后实际补回来源时采用紧凑格式。 [笔记预算对照](/data1/maxw/astro-dra-artifacts/late-writer-packing-LrjJzg/notes-sizing-grouped.json) · [住院试验早期对照](/data1/maxw/astro-dra-artifacts/late-writer-packing-LrjJzg/exercise-candidate-report/report.md)

仅补回摘要的一次安装版回放已将 Space-map 判为合格，但写作模型仍称摘要未明确说明使用 Xenium 生成数据。复用资格回执，把补回论文已逐字定位的支持原文和同一来源编号交给作者。使用相同 DeepSeek、冻结的实际来源和筛选回执、相同写作上限，修复版将该文列入结果，正确保留约 270 万 Xenium 细胞及书目，原先 15 条参考链接全部保留且新增 1 条。合成与发布用时从 15.136 秒到 13.884 秒，模型用量从 57,944 到 59,271 tokens，其中 2,007 tokens 来自既有资格核查覆盖补回论文。两臂均自然结束。这组计时只涵盖合成与发布。 [基线报告与时序](/data1/maxw/astro-dra-artifacts/late-writer-packing-LrjJzg/06-baseline-indexed-synthesis) · [修复版报告与时序](/data1/maxw/astro-dra-artifacts/late-writer-packing-LrjJzg/06-candidate-indexed-synthesis)

Nature 原刊的两种平台与样本可以逐项核对。结肠息肉的 30 张连续切片用于 Xenium，健康十二指肠和乙状结肠材料用于 CODEX。当前全文入口用归档书目经 NCBI 找到 PMC13838638，4.792 秒返回 65,983 字符，包括明确方法段。修复版仍把两种平台与两类样本并列，未说明一一对应关系。把原刊方法句放进写作输入的隔离对照也未稳定保住对应关系，方法归属问题继续留作开放项。 [原刊](https://www.nature.com/articles/s41592-026-03310-8) · [全文回执](/data1/maxw/astro-dra-artifacts/late-writer-packing-LrjJzg/spacemap-record-receipt.json) · [方法原句对照](/data1/maxw/astro-dra-artifacts/late-writer-packing-LrjJzg/06-methods-report/report.md)

独立树木野外生长与住院试验分别检验了压缩后仍无空间和无待补来源两条路径。每组基线与候选的完整写作请求逐字一致。模型采样仍产生不同成稿，树木对照中基线达到输出上限。安装版候选 357 项通过，旧版在相同测试集上通过 355 项，新增的两项补回与书面证据交接回归按预期失败。 [树木对照与请求](/data1/maxw/astro-dra-artifacts/late-writer-packing-LrjJzg/forest-candidate-indexed-synthesis) · [住院试验对照与请求](/data1/maxw/astro-dra-artifacts/late-writer-packing-LrjJzg/exercise-candidate-indexed-synthesis) · [安装版验证](/data1/maxw/astro-dra-artifacts/late-writer-packing-LrjJzg/candidate-consistent-installed.log)

### 2026-12-08 · 保留带原文上标与下标的精读引文

独立树荫实测题复现了阅读后的证据丢失。模型从已提供的 Wang 原刊窗口中选出日均气温、日最高气温和阴晴条件分组的三个正确句子，把原始 `T [subscript:a]` 抄成普通的 `T a`。逐字定位只留下一句关于干热日的结果。精读定位现在可从已知的上标和下标标记中识别纯文本抄写，并只接受唯一的连续匹配，写回完整原句、原位置和哈希。不同标记产生相同纯文本时保持待核。数字改写或原句不在阅读窗口时仍被拒绝。没有增加模型调用。 [Wang 原刊](https://doi.org/10.1007/s10661-015-4943-2) · [冻结阅读回应及原文](/data1/maxw/astro-dra-artifacts/method-object-trace-RDbE5C/weather) · [基线定位](/data1/maxw/astro-dra-artifacts/method-object-trace-RDbE5C/weather/baseline/retained.json) · [候选定位](/data1/maxw/astro-dra-artifacts/method-object-trace-RDbE5C/weather/candidate/retained.json)

固定上述阅读结果、真实来源和其他写作资料，使用同一 DeepSeek 与同一输出上限，在相同的单篇摘录额度下各生成两份报告。2000 余字的源文本区保留精读定位后的段落，候选的完整来源块从 3,818 到 3,898 字符。基线两份都漏报日均降温 0.9、0.8、0.6 °C；候选两份均按同一引文正确写出三个比较、标准差及每日峰值，并区分气温与辐射温度。四份均保留同一组四个书目链接，均自然结束。两组写作分别耗时 14.099／18.337 与 17.717／20.009 秒，用量 16,906／17,318 与 17,324／17,546 tokens。两版均留有传感器高度缺口，原刊的 1.5 m 在另一段、未进入这次紧凑回放。另一道住院运动题五段逐字引文和全写作输入在两版完全相同，模型采样的报告及引用数仍有变化。安装版 358 项通过，基线在同一测试集上 357 项通过且新增回归按预期失败。 [真实报告及调用回执](/data1/maxw/astro-dra-artifacts/method-object-trace-RDbE5C/weather) · [住院运动对照](/data1/maxw/astro-dra-artifacts/method-object-trace-RDbE5C/exercise) · [安装版测试](/data1/maxw/astro-dra-artifacts/method-object-trace-RDbE5C/candidate-consistent-installed.log)

06 另有独立的证据归属缺口。当前 PMC 全文的初次语义选窗已含把平台对应到标本的原句，泛问实验与计数的精读试验只保留计数等信息。复用现有全文提取提示，分别追问哪种平台测量了哪类标本，两种问法均取回了同一段可逐字定位的原句。固定实际成稿请求与其他来源，通过原文资料块及正确的摘录范围标注送入这一句，各臂两份报告都保留 16 条引用和约 270 万 Xenium 细胞，但四份都未明确写出两个一一对应关系。候选两次写作 13.913／14.390 秒，基线 13.972／17.950 秒。该诊断仅手动选用已由现有全文读取定位的原句，运行代码未增加任何按题目触发的规则，平台与标本的成稿归属仍开放。 [Space-map 原刊](https://www.nature.com/articles/s41592-026-03310-8) · [全文读取与四份成稿](/data1/maxw/astro-dra-artifacts/method-object-trace-RDbE5C/06)

### 2026-12-08 · 平台与标本归属的审读、改稿及确认对照

冻结 06 改写成稿及已定位的 Space-map 原文，另取客户原报告第 1 页 [11][12] 的 Cell Reports 段落和原刊第 2、3、12、18 页。Space-map 的 Xenium 数据来自结肠息肉连续切片，CODEX 来自健康十二指肠和乙状结肠。Cell Reports 的 63 例、10 类是 Visium 主队列，三癌种是 Xenium 与 Visium 的交叉验证，规模描述是作者对当时整项数据集的评价。两组同源、同模型审读只改既有归属说明，核对并列方法与标本是否暗示共有关系。候选对两段均提出范围修订，基线分别判为支持和证据不足。Space-map 的局部作者改稿重新合并了两个平台；Cell Reports 改稿区分了验证子集，但仍直接采用范围未限定的规模形容。两条都被独立确认判作原表述受支持，报告未改。Space-map 基线／候选 6.182／9.578 秒，2,846／6,744 tokens；Cell Reports 5.279／9.384 秒，12,942／31,855 tokens。基线各一次调用，候选各三次。定向试验沿用原生解析、局部作者改稿、独立确认和发布。 [Space-map 原刊](https://www.nature.com/articles/s41592-026-03310-8) · [Cell Reports 原刊](https://doi.org/10.1016/j.celrep.2024.115229) · [真实审读和修订回执](/data1/maxw/astro-dra-artifacts/claim-binding-review-c2NyRr)

05 的真实报告将约 25,000 个细胞说成每组数。重新从 NCBI 取得原刊 XML 和作者存档。原刊 Fig. 1a 的图注明确 n=4 的单位是人，方法段及作者 GEO 记录进一步说明 4 名肥胖参与者的前后样本配对，另有 4 名瘦对照。约 25,000 个细胞是正文对空间测量报告的单独数量，复核的正文、图注及 GEO 概要均未给每组这一细胞数。两臂原生审读仍将真实错句判作支持。独立家庭暴露题已正确标注两个随访时点和效应值，两臂均检查为支持。 [Nature 原刊](https://www.nature.com/articles/s41586-025-09233-2) · [作者存档](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE295862) · [05 审读回执](/data1/maxw/astro-dra-artifacts/claim-binding-review-c2NyRr/adipose-candidate/receipt.json) · [独立对照](/data1/maxw/astro-dra-artifacts/claim-binding-review-c2NyRr/household-candidate/receipt.json)

另以 06、05、树荫实测、树木生长四个真实写作请求各做两对回放。候选只将原有归属说明改为可分别写出各方法、对象、结果和分母。四份 06 报告均保留 16 条引用，但仍未把两个平台与标本分开。05 四份均省略约 25,000 个空间细胞，未证明纠错和有用内容同时保留。两版树荫报告均保留已核实的实测温差；05 和树木候选各一次达到原有输出上限，基线均自然结束。两组提示实验保留为诊断，运行配置和代码未采用。 [写作回放日志](/data1/maxw/astro-dra-artifacts/claim-binding-review-c2NyRr/writer_bindings.log) · [06 四份报告](/data1/maxw/astro-dra-artifacts/claim-binding-review-c2NyRr)

同一组冻结审读请求也在 5001 配置的 Qwen 3.8 独立评审后端上作了隔离对照。两种说明下，Qwen 和 DeepSeek 一样未发现 05 的细胞分母问题。Qwen 保留了家庭暴露题的两个正确结果，对客户原 06 认出了范围问题，但对 Space-map 两臂都判为支持。另在相同字数下将 Space-map 的已定位原句移到摘要之前，两份都写清结肠息肉的 Xenium，均省略了 CODEX 对应的健康组织。独立树荫题保留三处实测温差。该排布候选同样撤回。 [独立评审回执](/data1/maxw/astro-dra-artifacts/claim-binding-review-c2NyRr/independent_reviewer.log) · [Space-map 段落顺序对照](/data1/maxw/astro-dra-artifacts/claim-binding-review-c2NyRr/ordering-space-map-passages-first-41/report.md)

### 2026-12-08 · 保留带标题行的原刊补表计数

Lawson 原刊结果写 92 张切片，方法写 113 张，两处均列 62 个脑转移与 30 个配对原发。取得出版社的原始 Table S3 后，以明确命名的工作表核对，筛选前 113 行为脑转移 81、原发 32，筛选后 81 行为脑转移 50、原发 31。表内筛选前记录对应 62 个不同患者 ID，原发记录对应其中 29 个 ID，不能把正文两组数和切片数直接拼成同一口径。补表按发布时的字段统计，正文为何写 92 仍未得到作者解释。当前 PMC 的开放存储只有正文，Europe PMC 补件接口明示非开放获取。此次原刊补表通过单独核实的出版社附件取得，回放固定输入已取得的表。 [期刊原文](https://doi.org/10.1016/j.ccell.2026.10.016) · [出版社 Table S3](https://ars.els-cdn.com/content/image/1-s2.0-S1535610826004824-mmc4.xlsx) · [逐行计数回执](/data1/maxw/astro-dra-artifacts/claim-binding-review-c2NyRr/lawson-table-s3-receipt.json)

补表首行只有一个标题单元格，第二行才是列名。既有计数器把标题当成一列字段，因第二行有多列而拒绝整个工作表。现允许单格标题后紧接完整表头，继续检查所有原始行号及表头宽度，计数只描述表头以下的实际行及单元格值。原表文本、标题和证据坐标完整保留。不解释合计行的统计意义，不产生独立受试者数或交叉表数。复用同一组模型选表回执和原始字节，候选恢复 113 行、脑转移 81、原发 32、`kept=True` 81 的计数。定向写作基线两份误数成 82/30 和 79/34，两份候选均写出正确计数、区分原文字段冲突，并保留平台、面板和论文引文。两臂分别 10.033／11.858 与 10.783／11.525 秒，8,210／8,445 与 8,521／8,624 tokens。现有局部审读候选识别了冲突，但改稿与确认未通过，旧终稿尚未自动改正。 [基线写作与回执](/data1/maxw/astro-dra-artifacts/claim-binding-review-c2NyRr/s3-baseline) · [候选写作与回执](/data1/maxw/astro-dra-artifacts/claim-binding-review-c2NyRr/s3-candidate)

独立使用木龟原刊 S1 工作表的完整捕获历史。固定同一工作表与模型，各写作两次。旧版两份都数错三个标签，候选两份在 186 条表内记录中均报出 Female 90、Male 43、Juvenile 53，并标明单位为工作表记录。两份旧版 4.129／4.839 秒，候选 3.528／4.209 秒。另用普通表头的脊椎动物体尺和浮岛森林访谈工作表对照，原始渲染逐字一致，已有计数数值一致。安装版 359 项通过，基线 358 项通过且新增标题行回归按预期失败。 [木龟原刊 S1](https://doi.org/10.1371/journal.pone.0302170.s001) · [独立基线](/data1/maxw/astro-dra-artifacts/claim-binding-review-c2NyRr/turtle-baseline) · [独立候选](/data1/maxw/astro-dra-artifacts/claim-binding-review-c2NyRr/turtle-candidate) · [安装版验证](/data1/maxw/astro-dra-artifacts/claim-binding-review-c2NyRr/candidate-consistent-installed.log)

### 2026-12-08 · 保留 Europe PMC 补件包中的 Excel

以两份公开研究的实际 Europe PMC 补件包复现了读取缺口。直接从 PMC 取单个表格会消耗调用额度，剩余两次请求时，现有流程改用 Europe PMC 的压缩包，但原解析器跳过了包内的 Excel。现复用原工作簿读取器，保留工作表边界和原件定位；两种入口返回相同表格时仅供一次，同包损坏的工作簿不影响后面的有效文件。沿用原下载时限、请求和字节限制。大工作簿只有一张表时沿用原段落筛选，跳过额外的选表调用。安装版 362 项通过，旧版在同一测试集通过 360 项，新增两项回归按预期失败。 [移动后的附件读取](/data1/maxw/astro-dra-artifacts/supplement-fallback-n8PCYp/candidate/local_deep_research/research_verify/evidence_fetch.py:968) · [候选安装版日志](/data1/maxw/astro-dra-artifacts/supplement-fallback-n8PCYp/candidate-consistent-installed.log)

固定两篇原文、刚取得的原始补件包、同一 DeepSeek 和两次请求的剩余额度，经安装版定向补读、写作和发布各跑两次。每臂每题实际只读一个补件包。两份木龟基线都缺失工作簿，候选两份均正确报告 186 条记录和三类标记 90、43、53。路旁树木基线两份无法给出工作表单元格，候选两份均取回第 5 行的 Mangifera 路侧组 Tamb 40 与 Tleaf 41.2，并区分逐行值和文章均值。候选仍有额外文字错误，一份木龟稿误写三类计数相加达不到 186，一份树木稿将第四组说成第二个字段块。逐格核查以保留的原始表格为准。 [木龟原刊](https://pmc.ncbi.nlm.nih.gov/articles/PMC11020976/) · [树木原刊](https://doi.org/10.1371/journal.pone.0227380) · [原表校验回执](/data1/maxw/astro-dra-artifacts/supplement-fallback-n8PCYp/archive-source-audit.json) · [实测报告目录](/data1/maxw/astro-dra-artifacts/supplement-fallback-n8PCYp)

冻结来源回放的木龟基线 5.699／3.135 秒、8,282／8,278 tokens，候选 4.303／4.566 秒、11,761／11,769 tokens。路旁树木基线 8.051／5.649 秒、13,769／13,760 tokens，候选 5.619／6.243 秒、38,138／38,185 tokens，多出的用量来自必要的工作表选段和对更多证据的写作。首次候选曾先做单张工作表选择，连同无效 JSON 的重试用了三次证据选择调用，跳过无意义的选表后为一次。这些时间从补件包已取得时起算。 [基线回执](/data1/maxw/astro-dra-artifacts/supplement-fallback-n8PCYp/baseline-rerun.log) · [候选回执](/data1/maxw/astro-dra-artifacts/supplement-fallback-n8PCYp/candidate-rerun.log) · [旧选择回执](/data1/maxw/astro-dra-artifacts/supplement-fallback-n8PCYp/roadside-candidate-initial/receipt.json)

Lawson 的 PMC 页面列出 Table S3 对应的正式附件链接。直接读取该链接时返回 403，Europe PMC 则明示这篇作者手稿不提供开放补件包。其 AWS 集合确实只有正文和元数据。之前单独核实的出版版补表仍可用于回归，当前补件包改动尚未使这张表自动进入 06。05 Miranda 原刊发布的附件已单独下取并核对结构，空间相关三份 CSV 记载标记物或差异基因统计，配套 XLSX 为指定结果图数据，未提供可直接核实「每组 25,000 个细胞」的分组汇总字段。该断言继续待修。 [PMC 作者手稿分发说明](https://pmc.ncbi.nlm.nih.gov/tools/cloud/) · [Lawson 页面及链接回执](/data1/maxw/astro-dra-artifacts/supplement-fallback-n8PCYp/configured-public-browser.jsonl) · [Miranda 官方补表包](https://pmc-oa-opendata.s3.amazonaws.com/PMC12367556.1/41586_2025_9233_MOESM4_ESM.zip) · [附件结构回执](/data1/maxw/astro-dra-artifacts/supplement-fallback-n8PCYp/miranda-data-shape.json)

另通过 5001 已配置的出口做真实下载。默认等待下曾取得木龟包的 483,355 字节，其余调用有超时。临时将单请求等待从 5 秒提到 12 秒，有一轮取得并解出木龟表，另一轮两份公开附件均未取得，失败读取也更慢。撤回延时试验，仅保留现有补件已到达时的解析修复。 [同出口默认回执](/data1/maxw/astro-dra-artifacts/supplement-fallback-n8PCYp/configured-baseline-default-live-supplements.json) · [延时试验回执](/data1/maxw/astro-dra-artifacts/supplement-fallback-n8PCYp/configured-candidate-timed-timed-live-supplements.json) · [延时复验](/data1/maxw/astro-dra-artifacts/supplement-fallback-n8PCYp/configured-candidate-confirmed-live-supplements.json)

### 2026-12-08 · 02 证据适用范围与 05 数量分母的改稿回放

02 历史报告的决策建议将 25 ng/μL 用成通用阈值。原刊研究范围是乳腺组织 FFPE 样本及作者评估的建库流程，相关限定已经进入审读材料，但被截在交给改稿模型的单句引文外。另一版 02 还把 Gosch 的唾液测序结果用来推断样本低峰的后续影响，并把 1KP 对植物从头组装的判断推广到一般转录组分析。两项外推都超出所引来源。05 的 25,000 个细胞误加了「每组」，原刊所写的「每组」修饰图 1a 中的 4 名参与者。客户反馈中缺少可定位书目或附件的一项仍待核实。 [02 原刊](https://doi.org/10.1186/s12920-022-01355-0) · [Gosch 原刊记录](https://pubmed.ncbi.nlm.nih.gov/37847308/) · [1KP 原刊](https://doi.org/10.1093/gigascience/giz126) · [05 原刊](https://doi.org/10.1038/s41586-025-09233-2)

固定四条真实审读请求的来源、DeepSeek V4.1 Flash 和 3,072 token 输出上限，逐段、段内列出句子和拆句三臂共 12 次调用。仅段内列句找回了 02 低峰推断的证据不足。两种候选都漏过植物研究范围及独立树荫报告的地点配对范围。树荫例的数字与引文正确，表 5 第 19 行跨两个广场，报告小标题把它归为同一地点的配对。独立家庭暴露题的两个时点均保留为支持。另对可取到的 45 份历史审读回复核对 243 处可唯一定位的支持项与附近引用，未见明确的引文编号错配。这个样本支持继续检查原文能否证明整句。 [三臂日志](/data1/maxw/astro-dra-artifacts/claim-scope-circuit-pfo8Lo/compare.log) · [引用定位统计](/data1/maxw/astro-dra-artifacts/claim-scope-circuit-pfo8Lo/literal-citation-audit.json) · [树荫论文表 5](https://doi.org/10.1007/s00484-018-1644-x) · [家庭暴露原文记录](https://pubmed.ncbi.nlm.nih.gov/36112539/)

以 02、05 的实际成稿和独立肺癌报告的原表格行重放作者改稿、独立确认及发布。固定来源、已经定位的审读意见和两次调用额度，每个配置用两个种子。普通推理下，整段改写、逐字定位局部改写、两种同段上下文取法，对 02、05 均未通过任何修改。即使限定样本范围的乳腺 FFPE 原句随引文实际送入，作者改稿仍重复了普适阈值。独立题的两次局部改写均保住目标单元格之外的原始文字和引用，并消除将 OpenAlex 的值当作已核实 JIF 门槛的说法。整行路径也发现指标证据缺口，但改写了相邻字段的引文。 [改稿与确认日志目录](/data1/maxw/astro-dra-artifacts/claim-scope-circuit-pfo8Lo) · [独立局部改稿发布稿](/data1/maxw/astro-dra-artifacts/claim-scope-circuit-pfo8Lo/repair-lung-candidate-41/report.md) · [OpenAlex 指标定义](https://help.openalex.org/data/common-attributes/)

为区分改稿和确认的失误，另给确认模型人工逐字对照原刊写出的局部修订。普通推理对两条原错句均判为支持，两种子合计接纳 0/4。有界推理接纳 05 的 2/2 和 02 的 1/2，也拒绝了对独立家庭暴露正确结果的 2/2 次错误调换。单次确认耗时分别为 05 的 0.84–2.25 秒与 5.95–10.76 秒，02 的 0.96–2.27 秒与 8.93–11.40 秒。此处直接给的是已人工对照的修订。 [普通确认日志](/data1/maxw/astro-dra-artifacts/claim-scope-circuit-pfo8Lo/confirmed-source-repairs.log) · [有界确认日志](/data1/maxw/astro-dra-artifacts/claim-scope-circuit-pfo8Lo/confirmed-source-think-repairs.log)

让模型自行改稿再确认，有界推理下的原实现将 05 的细胞分母改对两次。原句其余组织范围仍在，两轮分别耗 15.70、16.15 秒及 8,934、9,036 tokens。普通两轮分别耗 2.88、2.60 秒及 7,411、7,440 tokens，均未纠正。02 所有自动改稿臂均未完整保留乳腺样本范围。独立肺癌题在普通改稿下的两次有效修订，在有界推理下均未落地。采用原有审读请求直接开启有界推理，02 的低峰推断两次判为证据不足，1KP 和树荫地点范围仍漏过。审读家庭暴露题时，一轮将正确的中位数标为待核，原因是既存来源只取得摘要，审读材料缺少原刊表 2。两种改稿实现试验均撤回，有界推理未设为默认。这一轮以冻结来源和报告隔离核验审读、改稿、确认与发布，未重跑全网检索。 [有界改稿日志](/data1/maxw/astro-dra-artifacts/claim-scope-circuit-pfo8Lo/native-think-repairs.log) · [有界审读日志](/data1/maxw/astro-dra-artifacts/claim-scope-circuit-pfo8Lo/thinking-reviews.log) · [家庭暴露原刊表 2](https://stacks.cdc.gov/view/cdc/231309/cdc_231309_DS1.pdf#page=7)

另从 CDC 的公开存档取得同篇原刊 PDF。将第 7 页保留列名和两次随访行的表 2 原文直接补入同一个已冻结审读请求后，原有界配置两轮都判正确，耗时 14.02、15.55 秒。这一步单独控制证据交接，原有自动取文仍只有摘要。 [CDC 存档原刊](https://stacks.cdc.gov/view/cdc/231309/cdc_231309_DS1.pdf#page=7) · [表 2 原始文本](/data1/maxw/astro-dra-artifacts/claim-scope-circuit-pfo8Lo/household-table2.txt) · [补证据复验](/data1/maxw/astro-dra-artifacts/claim-scope-circuit-pfo8Lo/with-table-reviews.log)

进一步从旧报告的同一条 PubMed 记录在 5001 的现有出口实际取文。当前安装版取文入口两次均通过 NCBI E-utilities 在第一条请求读到包含表 2 的 71,516 字符正文，耗时 4.811、5.027 秒，正文哈希一致。将这份正文交给现有审读材料构造，44,000 字符的总预算下该来源只留下 4,317 字符，两个随访的中位数原表行均未出现。正文已取得，仍有独立的选段漏证。使用问题与待核句并列作检索词，将候选窗口从 6,000 放宽到 12,000 字符也未恢复表行。在此仅记录复现，保留现有选段配置。 [取文回执](/data1/maxw/astro-dra-artifacts/claim-scope-circuit-pfo8Lo/household-live-configured-1.json) · [实际材料对照](/data1/maxw/astro-dra-artifacts/claim-scope-circuit-pfo8Lo/household-review-material.json) · [窗口对照](/data1/maxw/astro-dra-artifacts/claim-scope-circuit-pfo8Lo/household-windows.json)

### 2026-12-08 · 按待核论断补齐原表与表头

家庭暴露试验的原刊表 2 同时列空气颗粒物、黑碳和一氧化碳。取文所得文本将三块表相邻排列，没有空行。旧选段可能把相邻表分成跨表片段，留下一部分数值却省掉指标、列名或另一轮随访。现让选段把每组 Markdown 表头视作新的原文边界，保留原字符与偏移。审读以当前论断及其原引用查找遗漏表段，只用相应来源的剩余材料额度，保留原来的摘要和选段。未增加模型调用。 [原刊表 2](https://stacks.cdc.gov/view/cdc/231309/cdc_231309_DS1.pdf#page=7) · [取文回执](/data1/maxw/astro-dra-artifacts/claim-scope-circuit-pfo8Lo/household-live-configured-1.json)

另用同篇真实研究核对实际测量人数，按原表写出待核段落。两臂使用相同报告、原文、DeepSeek V4.1 Flash、3,072 输出 token 和 44,000 字符材料预算，各跑两个种子。基线两轮只获得第一次随访的 1,187 和 1,226，第二次随访标为证据不足。候选两轮均提供所属指标、两组列名和两次随访的原表行，四个人数都逐字定位，第二次为 1,079 和 1,134。两臂均调用一次。耗时 4.96–6.07 秒与 8.60–8.89 秒，用量 5,569–5,698 与 9,000–9,038 tokens。另将原来正确的中位数人为换成平均数作对抗对照，两臂均两次修回中位数。 [候选审读回执](/data1/maxw/astro-dra-artifacts/review-window-budget-MXhtyo/household-denominators-table-preserving-denominators-41/receipt.json) · [基线审读回执](/data1/maxw/astro-dra-artifacts/review-window-budget-MXhtyo/household-denominators-baseline-denominators-41/receipt.json)

通过安装版原生审读、截断处理和发布，回放家庭暴露原段、客户 05 原段、06 改写涉及的 Space-map 及独立教育报告。四份前后发布文字逐字相同。家庭暴露原段从 4,793 到 6,294 tokens，耗时从 7.71 到 6.24 秒，原有正确的中位数维持受支持。05 和教育的首份审读请求逐字相同，教育在相同请求下出现过截断与待核数量的运行差异。05 的细胞分母和 Space-map 的平台与标本归属仍待修。教育论文有正式勘误，涉及图 2 的组名，未改此次核对的数值。此前直接换掉原选段的方案少确认了一处教育论断，已经撤回。安装版测试 375 项通过，旧版唯一失败为新增的连续表格边界回归。 [原生审读对照](/data1/maxw/astro-dra-artifacts/review-window-budget-MXhtyo/table-preserving-pipeline.log) · [基线对照](/data1/maxw/astro-dra-artifacts/review-window-budget-MXhtyo/baseline-pipeline.log) · [教育勘误](https://www.nature.com/articles/s41599-025-05569-2) · [安装测试](/data1/maxw/astro-dra-artifacts/review-window-budget-MXhtyo/candidate-consistent-installed.log)

### 2026-12-08 · 保留原刊的数据存档链接并复验 05 分母

Miranda 原刊图 1a 的每组 4 指参与者。论文 Data availability 中以 SCP3117 链接的 Broad 存档给出了空间数据集的明确分母，共 25,795 个细胞。安装版既有网页取文入口一次请求即可直接读取。原 JATS 取文保留了 SCP3117 字样，但丢失了作者附给该文字的链接。现从原刊明确标记的数据可用性小节保留标签与公开 URL，随实际取文和登记交给已有材料构造。原段落、字符偏移和书目信息保全。链接供按现有路径取证，注册阶段没有增加下载。 [原刊](https://doi.org/10.1038/s41586-025-09233-2) · [作者空间数据存档](https://singlecell.broadinstitute.org/single_cell/study/SCP3117/selective-remodelling-of-the-adipose-niche-in-obesity-and-weight-loss-single-nucleus) · [既有取文入口实测](/data1/maxw/astro-dra-artifacts/review-quantity-bindings-JPJHGe/author-spatial-source.json)

固定两篇原刊的 JATS、DeepSeek V4.1 Flash 和写作预算。询问作者链接的已处理 Xenium 数据，以及独立城市树冠温度论文所用 2017 纽约市土地覆盖栅格的原始链接。两题的基线均 0/2 提供正确完整 URL，候选均 2/2 返回原刊所链接的准确地址并引用本篇论文。两臂各一次模型调用，原刊正文哈希相同。空间数据题耗时 3.09–4.25 秒与 2.30–3.05 秒，用量 2,902–2,997 与 3,405–3,476 tokens。独立题耗时 3.82–4.74 秒与 3.56–4.57 秒，用量 3,290–3,334 与 3,470–3,537 tokens。安装版 376 项通过，基线唯一失败为新增的链接交接回归。 [独立城市树冠原刊](https://doi.org/10.1038/s41598-021-89972-0) · [实测报告目录](/data1/maxw/astro-dra-artifacts/review-quantity-bindings-JPJHGe) · [测试回执](/data1/maxw/astro-dra-artifacts/review-quantity-bindings-JPJHGe/candidate-consistent-installed.log)

05 真实旧稿含「每组约 25,000 个细胞」。四种审读表述配对回放，皆未稳定纠正，而且有候选将独立空气暴露试验的正确分组人数标成矛盾。冻结同一原稿并显式登记作者存档作为第二条证据后，普通审读仍将原句判为支持，两次在存档证据摘要写明「总计」却给了支持标签。有界审读的一对调用认出矛盾，另两次用相同请求和种子复验得到支持及证据不足。保留前两次真实矛盾回执、同一双来源和原稿，经有界作者改稿、独立确认、发布两轮均去掉错误的「每组」，保留相邻组织级结论。一份同时独立引用存档的 25,795 总数。此处回放的是先前已产生的矛盾意见，不能认定自动流程已稳定修复。候选审读提示与有界配置均未启用为默认。 [审读提示对照](/data1/maxw/astro-dra-artifacts/review-quantity-bindings-JPJHGe/bindings.log) · [普通审读对照](/data1/maxw/astro-dra-artifacts/review-quantity-bindings-JPJHGe/author-proof.log) · [局部修订发布稿](/data1/maxw/astro-dra-artifacts/review-quantity-bindings-JPJHGe/portfolio-author-record-replay-bounded-think-137/report.md)

另用此前的主分支 `69da2b2a` 与同一模型，独立联网运行 05 原题及改写各三轮，分别用 336.2 和 378.8 秒。记录到 119 和 116 次已结束模型响应，已记录用量 724,898 和 651,410 tokens。两份的来源池分别 24 和 23 条，均未登记 Miranda。重新取两条首轮 PubMed 查询的全部匹配记录，Miranda 不在集合中。与同一 PMID 相交时，方法词组的 Title/Abstract 条件为零条，原组织与日期条件为一条。这次漏收先发生在检索。此轮代码修复数据链接交接，联网发现和自动纠错仍需继续验收。 [原题实跑](/data1/maxw/astro-dra-artifacts/review-quantity-bindings-JPJHGe/live/original/output/report.md) · [改写实跑](/data1/maxw/astro-dra-artifacts/review-quantity-bindings-JPJHGe/live/paraphrase/output/report.md) · [原检索集合对照](/data1/maxw/astro-dra-artifacts/review-quantity-bindings-JPJHGe/live/full-first-query.json) · [查询子句对照](/data1/maxw/astro-dra-artifacts/review-quantity-bindings-JPJHGe/live/known-article-query-clauses.json)

### 2026-12-08 · 区分全文检索匹配与前八条召回

重放上一轮 05 原题与改写的 Europe PMC 首式，分别得到 3,126 和 3,122 条。限定同一 PMID 后两式均匹配 Miranda，但不限标识的两次查询前 100 条均未出现该文。另重放 37 条有实际工具回复的原生查询参数，沿用参数内的日期，省去工具编译时附加的外层日期，前八条均未出现该文。单独把全部方法同义词放进 Methods，原题／改写排到第 66／80。方法放在 Methods、研究对象放在 `TITLE_ABS`，且只检索一个已知平台词时，两条对照均排第 6。只使用具体平台词并把对象放在 `TITLE_ABS`，两题也均进入第 5。独立的纽约树冠论文从不分字段的第 13 位进到 Methods 和题名摘要组合的第 1 位。椴树仪器题的两式均排第 1，组合查询将返回量由 46 降至 5。对照以同一个 Europe PMC REST 接口实际请求，另用运行时的 `core` 响应与八条页长复核。分区查询的收益取决于词组和对照。 [Europe PMC 分区检索](https://pmc.ncbi.nlm.nih.gov/articles/PMC4359544/) · [原查询与区段复放](/data1/maxw/astro-dra-artifacts/section-search-recall-V0QJrJ/section-probe.json) · [原生查询与两个异题复放](/data1/maxw/astro-dra-artifacts/section-search-recall-V0QJrJ/focused-probe.json) · [实际八条 core 回执](/data1/maxw/astro-dra-artifacts/section-search-recall-V0QJrJ/core-window.json)

以 `ae335797` 和原 DeepSeek 后端重跑，05 原题基线在一次附有期刊范围的 Europe PMC 查询中发现 Miranda 和 Jalkanen，分别在 160 条命中的第 8 和第 3 位。用时 321.940 秒，记录到 109 次模型响应、635,690 tokens，发布 24 条书目。第 25 项正确定位 Jalkanen 论文及 Visium，并保留 `epiploic`。全稿未明确横结肠，也省略空间分组样本数和测量点，已登记的原刊部位句未进写作材料。第 26 项正确定位 Miranda 论文、腹部皮下及 Xenium，仍把约 25,000 个细胞放在每组 n=4 的句子中，口径易混。作者存档给出 25,795 个空间细胞总数，原刊图 1a 标明每组 4 人。存档网址进入写作和审读，补证围绕原刊及附档，未读取该存档。 [基线逐项核对](/data1/maxw/astro-dra-artifacts/section-search-recall-V0QJrJ/baseline-audit.md) · [基线终稿](/data1/maxw/astro-dra-artifacts/section-search-recall-V0QJrJ/live/baseline/original/output/report.md) · [作者存档](https://singlecell.broadinstitute.org/single_cell/study/SCP3117/selective-remodelling-of-the-adipose-niche-in-obesity-and-weight-loss-single-nucleus)

试验在 Europe PMC 工具说明中展示既有原生 Methods 查询。第一版只改备用描述，安装的默认配置覆盖了它，该次运行只作配置核查。改用生效的安装默认配置后，从真实模型请求保存了工具定义。原题候选 278.405 秒、88 次响应、523,059 tokens。基线与候选都引用两篇目标原刊，实际均未使用 Methods 字段。候选的 Jalkanen 原文已明确横结肠和脂肪垂，但成稿把脂肪垂错写成附睾。独立椴树仪器题基线／候选耗时 270.670／255.259 秒、43／108 次响应、279,105／580,636 tokens。两份都核对了椴树原刊的空气温度和热像用不同器件测量，分别用 CS215-L 和 FLIR E6 Pro 对照。基线另把葡萄园列为树冠研究。候选未登记葡萄园论文，这一差异不能归因于 Methods 查询。基线与有效候选安装级回归均 376 项通过。 [工具定义原件](/data1/maxw/astro-dra-artifacts/section-search-recall-V0QJrJ/live/section/original/europepmc-tool-schema.json) · [05 候选稿](/data1/maxw/astro-dra-artifacts/section-search-recall-V0QJrJ/live/section/original/output/report.md:14) · [独立基线](/data1/maxw/astro-dra-artifacts/section-search-recall-V0QJrJ/live/baseline/independent-methods/output/report.md) · [独立候选](/data1/maxw/astro-dra-artifacts/section-search-recall-V0QJrJ/live/section/independent-methods/output/report.md) · [葡萄园原刊](https://pmc.ncbi.nlm.nih.gov/articles/PMC13517316/)

使用上述 05 的真实首稿、审读意见及可见原文，重放改稿和独立确认。实际任务认出了附睾与原文的冲突，剩余一次调用，未进入改稿。给该条意见两次调用后，普通改稿与确认用 4.203 秒、14,928 tokens，批准了仍含「附睾」的错误改写。另显式补给已定位的完整原句，普通确认 37.213 秒拒绝了仍错误的改写。两次有界推理回放分别耗时 51.726 和 69.785 秒，用量 16,552 和 16,738 tokens，均将附睾修成肠脂垂并保留引文与表结构，仍省略横结肠的位置。原始资料表和 SAA 结果保留。该对照确定了额度与语义误判两处问题，单条隔离结果尚不足以更改默认额度或推理配置。 [一次剩余额度复现](/data1/maxw/astro-dra-artifacts/section-search-recall-V0QJrJ/repaired/recorded-budget/result.json) · [普通确认误批](/data1/maxw/astro-dra-artifacts/section-search-recall-V0QJrJ/repaired/writer-and-confirmation/result.json) · [补原句后有界局部稿](/data1/maxw/astro-dra-artifacts/section-search-recall-V0QJrJ/repaired/exact-quote-bounded/report.md)

05 改写用时 389.530／464.127 秒，88／127 次响应，481,654／763,851 tokens。两臂都未收进 Jalkanen。候选的综述工具回包有 Miranda 的 PMID，论文最终经定向取文登记，两个数据库的首八条回包均未含该文。终稿保留腹部皮下和每组 n=4，仍将具体平台列为待核。已取回的原刊有直接的 Xenium 方法，写作材料只保留了用 Xenium 后测脂肪细胞大小的段落。原题、改写及两个独立题的八次真实任务均未使用 Methods 查询。候选覆盖与数据准确性有涨有跌，撤回工具说明改动。 [改写基线](/data1/maxw/astro-dra-artifacts/section-search-recall-V0QJrJ/live/baseline/paraphrase/output/report.md) · [改写候选](/data1/maxw/astro-dra-artifacts/section-search-recall-V0QJrJ/live/section/paraphrase/output/report.md:29) · [八次任务逐阶段汇总](/data1/maxw/astro-dra-artifacts/section-search-recall-V0QJrJ/live/summary.json)

无指定仪器或影响因子的家庭空气暴露题用时 438.964／398.561 秒，120／45 次响应、844,598／394,531 tokens。两份终稿均正确交付原始 HAPIN 报告的干预组／对照组 23.9／70.7 μg/m³，并区分多份同试验文章。基线直接引用孟加拉试验，候选直接引用加纳和尼日利亚试验。后两篇可核验个人暴露测量，尼日利亚引用的具体成文是同一随机试验的胎儿生长分析。两臂来源和分支不同，用量变化不归因于检索说明。 [空气暴露基线](/data1/maxw/astro-dra-artifacts/section-search-recall-V0QJrJ/live/baseline/independent-open/output/report.md) · [空气暴露候选](/data1/maxw/astro-dra-artifacts/section-search-recall-V0QJrJ/live/section/independent-open/output/report.md) · [HAPIN 原刊](https://pmc.ncbi.nlm.nih.gov/articles/PMC9710426/) · [尼日利亚分析原刊](https://pmc.ncbi.nlm.nih.gov/articles/PMC8243629/)

### 2026-12-08 · 子任务原文交接与原刊小节边界

复核 05 历史改写的实际工具回包。子任务请求确认 PMID 40634602 的仪器、物种及脂肪库，先登记 105,773 字符原文，随后返回 `Subagent source collection scope expired`。合成快照已记录正文和 50 个节位置，缺少所选原文段。写作只获得样本和分组结果、一般取样说明、以及 Xenium 运行后做图像分割的段落，缺少直接说明平台与研究样本关系的方法正文。候选将已选原文在摘要调用前保存到同一条已登记来源，继续执行现有收集权限校验。安装版模拟摘要期间收集窗口关闭，基线留存正文，候选额外留存已选原文，两臂都拒绝窗口关闭后的登记。 [原任务与写作材料逐阶段核对](/data1/maxw/astro-dra-artifacts/method-evidence-handoff-Kwz2ga/trace-audit.md) · [原刊](https://pmc.ncbi.nlm.nih.gov/articles/PMC12367556/)

用相同原文和 DeepSeek 回放实际选段时，旧合并器把 Miranda 的 Xenium 小节标题留在前一窗口末尾，正文开头在下一窗，初稿所需的方法原句在两条问法均未保留。独立椴树论文也遗漏了叶温热像仪与独立 ESP32 的对应句。候选在合并短段时沿用正文解析器已登记的小节起点，保留标题和所属正文的边界。两条 05 问法以及独立椴树题均从未选到对应原句变为选到，调用次数仍为 4／4／3。总用量分别由 25,255、25,330、16,772 到 25,295、25,376、16,772 tokens。06 Space-map 原刊两臂各三次选段，均保留 30 张结肠息肉切片用于 Xenium、健康十二指肠和乙状结肠用于 CODEX 的同一原句。所有证据位置逐字回查原文。安装级 378 项通过，基线新增的两项回归按预期失败。 [原文分段对照](/data1/maxw/astro-dra-artifacts/method-evidence-handoff-Kwz2ga/frozen-sections) · [独立树冠原刊](https://pmc.ncbi.nlm.nih.gov/articles/PMC13226651/) · [06 原刊](https://doi.org/10.1038/s41592-026-03310-8) · [安装回归](/data1/maxw/astro-dra-artifacts/method-evidence-handoff-Kwz2ga/installed-combined.log)

用三个实际写作请求分别跑两臂并经发布。候选只在同篇资料块中增加一个由新分段选出的原文窗口。05 原题从平台未指明变为明确用 Xenium 做空间分析，并保留皮下样本及每组 4，同时省略 Jalkanen 的 36 份空间样本和 61,560 个点。改写基线将 Xenium 与空间分析并列且仍建议核实平台，候选写清对应且将后续核查限于研究结果，引用总数 26 到 25。独立树冠稿保留空气与叶温测量和校准数值，新增各热像仪与 ESP32 的对应，两臂仍把同一葡萄园列入树冠研究。原题用时 23.134／21.325 秒，改写 27.404／26.845 秒，树冠 18.398／19.929 秒。固定另一种子再跑，05 候选给出 Xenium 并保留 Jalkanen 两个计数，仍把脂肪垂误译成阑尾脂垂，也未纳入 Miranda；独立树冠候选再次保留热像仪和 ESP32 的明确关系。25、26 及 06 的整题验收仍开放。 [原题两稿](/data1/maxw/astro-dra-artifacts/method-evidence-handoff-Kwz2ga/writer/05-original) · [改写两稿](/data1/maxw/astro-dra-artifacts/method-evidence-handoff-Kwz2ga/writer/05-paraphrase) · [树冠两稿](/data1/maxw/astro-dra-artifacts/method-evidence-handoff-Kwz2ga/writer/independent-methods) · [第二种子回放](/data1/maxw/astro-dra-artifacts/method-evidence-handoff-Kwz2ga/writer-seed-71)

十份三轮联网快测均已生成报告。05 方面，原题基线 411.205 秒，将 Miranda 列为只有元数据，组合候选 275.195 秒，未登记两篇目标。改写基线、仅提前保存原文、加分段三臂分别用 291.669、289.139、179.038 秒，均未搜到两篇目标。独立树冠三臂分别用 376.059、297.846、212.925 秒，均正确保留空气温度与叶面热像的主要结果。组合稿随后在概述中把测气压的 BMP280 归入测气温链，前两臂保留了仪器与测量对象的正确对应。家庭空气暴露基线／组合候选 360.383／341.313 秒，均正确引出 HAPIN 的干预组和对照组 23.9／70.7 μg/m³。组合稿把两篇探索性分析笼统称作原试验报告，具体小节保留了探索性身份。各臂实际调用和来源不同，不能把速度差异归因于补丁。 [联网回执](/data1/maxw/astro-dra-artifacts/method-evidence-handoff-Kwz2ga/live/summary.json) · [树冠组合稿](/data1/maxw/astro-dra-artifacts/method-evidence-handoff-Kwz2ga/live/sections/independent-methods/output/report.md:18) · [家庭暴露对照](/data1/maxw/astro-dra-artifacts/method-evidence-handoff-Kwz2ga/live/sections/independent-open/output/report.md:13)

保留子任务在摘要前登记已选原文的修复，既有收集权限和引用编号继续由收集器校验。分段调整保留在隔离实验，后续验证需同时保全原本准确的样本数、测量点和仪器用途。采用的提交在安装路径通过 377 项测试，基线唯一失败为新增的时序回归。 [隔离补丁](/data1/maxw/astro-dra-artifacts/method-evidence-handoff-Kwz2ga/isolated-sections.patch) · [采用版本的安装级测试](/data1/maxw/astro-dra-artifacts/method-evidence-handoff-Kwz2ga/installed-merge.log)

### 2026-12-08 · 快测查询失效与同篇样本归属

用 `26203b18`、同一 DeepSeek V4.1 Flash、8 条检索结果、24 个登记来源上限和四次审读额度比较三轮与六轮。按实际快测路径限制领队工具并关闭子任务。05 原题耗时 304.139／326.740 秒，合计 32／45 次模型响应、225,426／283,712 tokens。改写耗时 255.879／391.468 秒，合计 29／69 次响应、191,568／379,272 tokens。独立家庭暴露题耗时 243.461／219.994 秒，合计 26／33 次响应、215,893／280,775 tokens。另有两份三轮实测用于捕获模型原始 token，原题及改写各 264.367／201.251 秒。八份报告和哈希均保存。来源池随真实检索变化，时间只描述这批任务。 [运行汇总](/data1/maxw/astro-dra-artifacts/quick-retrieval-decisions-l9crod99/live/summary.json) · [报告完整性](/data1/maxw/astro-dra-artifacts/quick-retrieval-decisions-l9crod99/live/integrity.json)

三轮 05 原题、改写的第二轮各有一次 Europe PMC 参数校验失败，失败调用没有请求数据库。同一相继生成的额外原题任务复现了同类错误。从实际 API 响应返回的 token 解码，模型已漏掉两个参数之间的结束和开始标记，解析后的同义词数组变成带下一字段片段的字符串。对照同一模型的真实第二轮请求和独立首轮请求，自动选择和强制工具选择共十二次均产出通过工具 JSON Schema 的调用，未再次稳定复现。强制选择的四个 05 回复均未携带新的结构化任务要求，且原题单轮最多由两条查询变成一条。保留目前的校验和默认解码。 [参数拒绝](/data1/maxw/astro-dra-artifacts/quick-retrieval-decisions-l9crod99/live/q3/original/invalid-arguments.jsonl) · [原始 token 解码](/data1/maxw/astro-dra-artifacts/quick-retrieval-decisions-l9crod99/live/q3raw/raw-decisions.json) · [固定请求及两种解码回执](/data1/maxw/astro-dra-artifacts/quick-retrieval-decisions-l9crod99/decoder-comparison) · [vLLM 工具格式说明](https://docs.vllm.ai/en/latest/features/tool_calling/)

客户 05 的第 26 项，六轮原题第六轮实际发现 Miranda，第二位，采集正文 105,773 字符。报告正确定位腹部皮下脂肪，也把约 25,000 个空间细胞与每组 n=4 分开书写，仍省略 Xenium，未说明 n 的单位为人。首写材料缺少平台与样本相连的原句。第 25 项 Jalkanen 未出现在这批四个三轮／六轮来源池。第 21 项 Jung 的正式题名、SLACS 与两组各两人保留，FFPE 仍遗漏。第 23 项 hEOS 未被译作内皮，空间分析所用队列仍未交代。 [六轮原稿](/data1/maxw/astro-dra-artifacts/quick-retrieval-decisions-l9crod99/live/q6/original/output/report.md:15) · [Miranda 原刊](https://doi.org/10.1038/s41586-025-09233-2) · [Jalkanen 原刊记录](https://pubmed.ncbi.nlm.nih.gov/41534526/) · [Jung 原刊记录](https://pubmed.ncbi.nlm.nih.gov/42014051/)

同一六轮原题将 Peng 的 Cell Reports 论文纳入脂肪空间转录组。定向取文未得到正文，资格阶段把同一摘要中介绍两种技术的句子与介绍脂肪观察的另一句拼成支持，首稿沿用。NCBI 实际批次返回该 PMID 的三个作者存档，另一个对照论文无链接。GEO 空间系列登记的四条样本记录都是十二指肠与结肠，脂肪属于单核分析。仅在同篇材料旁补入官方数据摘要、或同时补入逐条样本标签，三个候选各两次仍判该篇合格。样本标签候选另让一篇原本有完整引文的研究出现不可逐字定位的资格引文。保留回执，运行代码未采纳这些补证形式。 [错误纳入位置](/data1/maxw/astro-dra-artifacts/quick-retrieval-decisions-l9crod99/live/q6/original/output/report.md:42) · [实际 NCBI 链接查询](/data1/maxw/astro-dra-artifacts/quick-retrieval-decisions-l9crod99/elink-gds.json) · [三种补证输入与回答](/data1/maxw/astro-dra-artifacts/quick-retrieval-decisions-l9crod99/registry-comparison) · [作者登记的取材与技术关系](https://www.ncbi.nlm.nih.gov/bioproject/PRJNA1191436) · [其中一条作者样本记录](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSM8673673)

独立题两份都保留了 Poriborton 三次暴露测量和正确的四个后续组中位数，两份都漏掉 HAPIN 原始试验论文。六轮稿的开头又把两篇 GRAPHS 二次或横断面研究归为主要试验的个人 PM2.5 证据。正文正确说明所引研究报告的是 CO。另核对两篇首稿对 Poriborton 置信区间符号的转述。出版社 PDF 第 7 页和 NCBI XML 正文给出正的上限，摘要给出负的上限。两版写作都收到两种原文，均照抄正文而没有披露冲突。这个例子定位到原刊不同位置有冲突及写作选择，原始 XML 中的符号已保全。 [独立三轮稿](/data1/maxw/astro-dra-artifacts/quick-retrieval-decisions-l9crod99/live/q3/independent-open/output/report.md:7) · [独立六轮稿](/data1/maxw/astro-dra-artifacts/quick-retrieval-decisions-l9crod99/live/q6/independent-open/output/report.md:3) · [GRAPHS 原始试验](https://pubmed.ncbi.nlm.nih.gov/34452940/) · [Poriborton 出版社 PDF](https://gh.bmj.com/content/bmjgh/11/2/e020391.full.pdf) · [Poriborton 的 XML 原件](/data1/maxw/astro-dra-artifacts/quick-retrieval-decisions-l9crod99/poriborton-jats.xml)

### 2026-12-08 · 在成稿前读取作者 Word 补表

找到 Poriborton 原刊正文所指的补表 S3。出版社补表和同版本 PMC 的 Word 原件都写明后两访置信区间上限为 −0.072 和 −0.101，摘要也为负，发表正文漏掉负号。第二访对照组中位数也有差异，表为 59.6，正文为 60.3 μg/m³。两份实际报告及固定来源读文回放显示，仅要求读文保留冲突只找回一个访次的摘要区间，两份候选成稿仍用正文的正号。现有版本化补件路径原来跳过 Word。新增读取同一原刊版本明确列出的 `.docx`，保留分组表头、列位置和原单元格内容，经原有选段和来源编号交给写作。既有缺口计划明确选择单篇原刊时，已知的 Word 附件可在写作前读取。没有草稿引文或初筛标记的单个题录也可进入这条缺口路径。 [出版社补表第 3 页](https://gh.bmj.com/content/bmjgh/11/2/e020391/DC4/embed/inline-supplementary-material-4.pdf#page=3) · [PMC Word 原件](/data1/maxw/astro-dra-artifacts/paired-source-reading-iryqe8h5/poriborton-pmc-supplement.docx) · [源文和读文对照](/data1/maxw/astro-dra-artifacts/paired-source-reading-iryqe8h5/replays)

两篇论文各直接取原刊及补件再回放写作，模型、稿件来源和输出上限固定。Poriborton 旧臂两份沿用正文的正上限，补件臂两份都使用补表的负上限并保留两组中位数，后一份达到输出上限。单独审读同一原报告的三行，旧臂两次把原句全判为支持，补件臂两次发现数字冲突但四次调用内无修订通过确认。这一对照验证了读补表和写作，自动改稿仍未验收。独立 PLOS ONE 树冠任务的两份旧臂都复述正文的第 6 百分位，补件臂两份均查到第 50、60、70 百分位的 35.0166、47.0307、66.1137 m²，并将同一补表的阈值绑定到第 60 百分位。两篇的直接复读取段调用都维持每臂两次。 [八份固定对照终稿](/data1/maxw/astro-dra-artifacts/paired-source-reading-iryqe8h5/attachment-writing) · [自动改稿四次对照](/data1/maxw/astro-dra-artifacts/paired-source-reading-iryqe8h5/repair) · [PLOS ONE 原刊及 S1 Table](https://doi.org/10.1371/journal.pone.0326562.s001)

只在审读阶段取到补表时，一份自然树冠报告改对了开头，却在后面保留「未取到数据」和第 6 百分位的旧判断。用现有单篇缺口补读把 S1 原文提早送到首写后，改写的自然快测 93.527 秒，按原表给出三个百分位和阈值，并指出正文百分位文字与附表冲突。Poriborton 的自然定向题基线 166.399 秒，只转述正文，候选 171.593 秒，在首写前取得 S3，并列两组中位数、置信区间符号、第二访对照组 59.6／60.3 的差异。候选仍有一处把对数尺度称作原文表述，后文又将其列为推断。两题成稿识别了补表名称，引用仍绑定论文，未给出独立的补表直链。 [树冠原版](/data1/maxw/astro-dra-artifacts/paired-source-reading-iryqe8h5/live/baseline/urban-canopy/output/report.md) · [树冠自然候选](/data1/maxw/astro-dra-artifacts/paired-source-reading-iryqe8h5/live/focused/urban-rephrased-transport/output/report.md) · [Poriborton 基线](/data1/maxw/astro-dra-artifacts/paired-source-reading-iryqe8h5/live/baseline/poriborton-table/output/report.md) · [Poriborton 自然候选](/data1/maxw/astro-dra-artifacts/paired-source-reading-iryqe8h5/live/focused/poriborton-table/output/report.md)

传输回执另定位到一份服务器声明 70,872,534 字节的 PDF，原实现仍开始接收，耗尽 45 秒取证额度。现仅在响应未压缩且声明大小已超过下载限制时提前关闭，未知大小和压缩响应仍逐块执行原限制。Poriborton 的同配置定向取文从正文到补表用时由 31.921 降到 17.183 秒，两次均取到相同 Word 表。自然任务的检索、模型输出和上下游排队有差异。最终安装版 384 项通过。 [两次传输与选段回执](/data1/maxw/astro-dra-artifacts/paired-source-reading-iryqe8h5/acquisition) · [安装测试](/data1/maxw/astro-dra-artifacts/paired-source-reading-iryqe8h5/focused-consistent-installed.log)

03 原题的旧臂及首版候选用时 140.095／177.201 秒，两份均正确保留客户第 14 条的 Xenium 24 份独立组织标本、286,651 个细胞和 SeekSpace 7 男 3 女。自然改写用时 163.137／127.907 秒，候选正确写出另一篇肺癌研究在单细胞和空间部分各有 12 和 4 个研究对象，但仍遗漏 Shi 的 Xenium 分组。最终取表路径所用配置重跑 03 原题，检索未登记 Shi。上述自然任务都漏掉客户第 13 条对应的胰腺癌研究，且没有调用新增 Word 读取路径，不能用成稿波动判断 Word 路径对 03 的改善。 [03 原刊](https://doi.org/10.1126/sciadv.aeg7722) · [独立肺癌原刊](https://doi.org/10.1038/s41392-026-02677-6) · [全部快测及阶段来源](/data1/maxw/astro-dra-artifacts/paired-source-reading-iryqe8h5/live/summary.json)

按最终代码重新运行 Poriborton 定向题，136.706 秒完成，基线 166.399 秒。两次各 21 个模型响应，记录用量 139,828／161,135 tokens。最终稿标明了 S3 行的原数值和正文转录冲突，仍把均差称为对数尺度，所查原文只说分布为对数正态，因此这处归因待修。十七份快测报告均有完结回执和正文哈希。 [最终实跑](/data1/maxw/astro-dra-artifacts/paired-source-reading-iryqe8h5/live/final/poriborton-table/output/report.md) · [逐任务回执](/data1/maxw/astro-dra-artifacts/paired-source-reading-iryqe8h5/live/summary.json)

### 2026-12-08 第 03 题的检索窗口及写前取文

原刊及 NLM 题录确认第 13 项为 Hu 等发表于 Cell 的胰腺癌恶病质研究，DOI 10.1016/j.cell.2026.09.012。此前按作者 S1 的 227 行重数，非恶病质、前期、恶病质三组的 scRNA-seq 分别有 19／10／14 例，Xenium 分别有 30／7／29 例。此次五条实际 PubMed 查询重放均匹配该论文，默认排序范围为第 16–191，已超过八条返回窗口。相关性排序在一条较窄的改写查询中将该篇升至第 3，同时将第 14 项降至第 21。Europe PMC 的实际改写窄查询将该篇排在第 58，排除综述和预印本后第 55。同一旧子任务阳性查询这次排第 9，排除综述和预印本以后仍第 9。 [Cell 原刊](https://www.sciencedirect.com/science/article/pii/S0092867426010810) · [NLM 题录](https://pubmed.ncbi.nlm.nih.gov/42810340/) · [作者工作簿计数](/data1/maxw/astro-dra-artifacts/workbook-native-handoff-ab-qEQryz/published-item13-count-verification.json) · [现网查询与 PMID 排名](/data1/maxw/astro-dra-artifacts/requested-search-scope-ES6LZ847/provider-probe.json)

用同一 DeepSeek V4.1 Flash、三轮、每次八条、登记上限 24，实跑原始 03、改写、独立孕期试验题和主动要求综述的对照。第一次候选只调整后续查询指引，要求针对首轮漏掉的明确条件。两组 03 都未登记第 13 项。改写候选自报五篇合格，基线一篇。基线正确给出 Shi 的 SeekSpace 与 Xenium 两套数字，候选仍保留 SeekSpace，但遗漏 Xenium 24 份、286,651 个细胞。独立试验候选缺失基线正确引用的 HAPIN 出生体重主报告和 Ghana GRAPHS 的个人暴露原始分析。基线另把 HAPIN 研究设计论文计入实测合格篇数。主动找综述的候选正确把有妊娠结局内容的 Rahmadina 系统综述纳入，并把 Daba 的 15.5% 和分结局值写为合并患病率。基线将它们写成风险增幅。试验有得有失，提示已撤回。 [八份自然终稿及调用用量](/data1/maxw/astro-dra-artifacts/requested-search-scope-ES6LZ847/live/summary.json) · [Shi 原刊](https://pmc.ncbi.nlm.nih.gov/articles/PMC13614381/) · [HAPIN 研究设计](https://pubmed.ncbi.nlm.nih.gov/32347766/) · [Daba 原刊](https://doi.org/10.3389/fpubh.2024.1356830) · [Rahmadina NLM 题录](https://pubmed.ncbi.nlm.nih.gov/43068838/)

| 自然任务 | 基线耗时（秒）／调用／token | 后续查询指引耗时（秒）／调用／token |
| --- | ---: | ---: |
| 03 原题 | 110.173／15／116,778 | 121.142／18／121,630 |
| 03 改写 | 216.391／31／233,615 | 157.765／38／244,409 |
| 独立孕期试验 | 320.636／59／470,594 | 289.851／37／320,567 |
| 独立综述 | 286.952／37／241,447 | 318.204／33／255,608 |

历史 03 改写中，Storrs 原刊 PMID 41997105 已登记为源 12，登记阶段未选取文，写前缺口计划明确要求该源的平台和分组，实际补读却零传输并标为全文不可得。隔离候选复用审读阶段已有的首次按需取文条件，只对已明确选中的缺口开放。用原登记和实际缺口回放，110,004 字符原文在 5.213 秒进入定向选段。候选终稿正确交付乳腺 112 个检测、21 个病例及前列腺 207 个检测、30 个病例。基线只取得总数。候选同时把 CODEX 误列为转录组平台，写作资料主要给出原文的空间组学平台列表，少了 CODEX 测蛋白的原句。另将该逐字原句交给同模型重放写作，误归仍出现。独立城市题两臂都正确识别系统综述，候选从原文补出四种测温研究方式，及监测研究的 3.2 ± 2.4 °C。两项写作定点基线为 1.304／1.596 秒、1,959／1,947 tokens，候选为 6.383／6.379 秒、32,402／30,750 tokens。每份候选新增四次原有选段调用。安装版 386 项通过。 [Storrs 原刊正文](https://pmc.ncbi.nlm.nih.gov/articles/PMC13531001/) · [独立城市原刊](https://doi.org/10.1016/j.xinn.2024.100588) · [同登记重放和终稿](/data1/maxw/astro-dra-artifacts/requested-search-scope-ES6LZ847/reread-result) · [逐字方法补入试验](/data1/maxw/astro-dra-artifacts/requested-search-scope-ES6LZ847/storrs-bind-replay.json) · [回归日志](/data1/maxw/astro-dra-artifacts/requested-search-scope-ES6LZ847/reread-consistent-installed.log)

同轮原题的 Shen 论文实际取得 NLM 正文 24,445 字符。正文确认有原始队列和空间测量，却仅用总称，题录文类为 Letter。单独取得同版公开方法 DOCX 后核对第 63 行，FFPE 空间转录组使用 NATA，无法用来满足 03 平台条件。基线的排除结果有原刊依据，但把 Letter 类型直接等同于作品没有原始研究的理由错误。 [正式 DOI](https://doi.org/10.1002/imt2.70202) · [PMC 同版方法附件](https://pmc-oa-opendata.s3.amazonaws.com/PMC13839226.1/IMT2-9999-e70202-s002.docx) · [基线相应报告行](/data1/maxw/astro-dra-artifacts/requested-search-scope-ES6LZ847/live/baseline/03-original/output/report.md:9)

整份历史 03 改写另用逐字原文做写作回放，只在实际写作请求的原 Storrs 来源块增附两段正文，沿用相同来源编号和其余写作输入。基线／候选分别 16.767／20.254 秒，46,289／46,825 tokens。候选正确区分空间平台与单细胞测序待核，并按癌种交付检测数和病例数。与此同时，候选仍缺 Shi 原文的 Xenium 样本数，并据此将该文降到待核。自然试跑的两份 03 写前补读均未触发候选新增的首次传输，因此两份原题或改写的资格差异不能归因于这项改动。改写仍可读到并交付 Shi 的两套数字，原题仍漏 Shi。 [历史整稿回放](/data1/maxw/astro-dra-artifacts/requested-search-scope-ES6LZ847/frozen-publication) · [最新自然改写](/data1/maxw/astro-dra-artifacts/requested-search-scope-ES6LZ847/live/reread/03-paraphrase/output/report.md:85)

独立自然试跑的写前补读候选确有三篇发生首次采集，均在一条 NCBI 请求取得正文。试验题正确将 Ye 的 HAPIN 基线分析列为 medRxiv 横断面预印本，仍把已经给出原始暴露数据的两份 NEJM 主试验报告列为资格待核。综述题新增确认 Enyew，正确交付三项研究的生物质燃料与低出生体重合并 OR 2.10（95% CI 1.33–3.31），并保留范围综述的文类。候选四题耗时依次为 287.673、264.262、216.312、200.673 秒，分别 25、25、45、39 次模型回复和 176,371、217,820、414,001、270,070 tokens。各臂自然搜索获得的来源不同。定点和固定对照有恢复，也有平台术语和资格误判，撤回写前取文候选，保留回执。第 13 项尚无稳定自然召回，第 14 项仅改写端到端复现了两套正确计数。 [四组候选全文与用量](/data1/maxw/astro-dra-artifacts/requested-search-scope-ES6LZ847/live/summary.json) · [独立试验终稿](/data1/maxw/astro-dra-artifacts/requested-search-scope-ES6LZ847/live/reread/independent-trials/output/report.md:15) · [独立综述终稿](/data1/maxw/astro-dra-artifacts/requested-search-scope-ES6LZ847/live/reread/review-seeking/output/report.md:17) · [Enyew 原刊](https://doi.org/10.1371/journal.pone.0288240) · [HAPIN 出生体重原刊](https://doi.org/10.1056/NEJMoa2206734)

### 2026-12-08 · 同篇笔记位置与段内引文归属

05 改写的历史错引已在实际写作录得。读文第 20 号正确保留 Jalkanen 的五个脂肪库、8 名供者及 SAA1/SAA2，镜像中的第 30 号绑定 Miranda。日期、全文片段、阅读笔记和编号与原来源一致。首次混淆出现于写作模型把第 20 号的结果复制到 Miranda 行。原刊分别证实两组科学主张。Jalkanen 的五库是腹部皮下、大网膜、肠系膜、结肠系膜和横结肠脂肪垂。Miranda 的空间研究对象为腹部皮下脂肪，图 1a 的每组四人和单核图谱人数分属不同口径。 [原始阶段核对](/data1/maxw/astro-dra-artifacts/bibliographic-locator-vSvDdygm/cross-paper/forensics.md) · [Jalkanen 原刊](https://pmc.ncbi.nlm.nih.gov/articles/PMC12989110/#sec2) · [Miranda 原刊](https://pmc.ncbi.nlm.nih.gov/articles/PMC12367556/#Fig1)

隔离试验把既有读文笔记移到各自来源的原文边界之外。保留旧写作请求的原文、原编号、每份笔记、模型和输出上限。05 原题、改写、06 改写和独立城市各两个固定种子，完成 16 份写作至发布回放。05 改写的两臂都未复现历史最严重的跨论文归属。在第二种子中，移位稿把 Jalkanen 的横结肠脂肪垂错写成阑尾脂垂，也漏掉基线引用的 Miranda。其他两份 05 改写即便保留主要数据，同样未准确交付横结肠限定。06 四份都保留 IBD 论文的 16 个 FFPE 块、32 份黏膜活检和 377 基因同一比较，未恢复目标 Space-map。独立城市四份保留 Madison 自行车测温及 Camden 固定监测的分别归属。05 两问法基线 20.711–49.820 秒，移位 21.599–32.165 秒；独立城市分别 28.633–35.388 与 26.628–39.480 秒。各臂均只写作一次，一份原题基线到输出上限。移位仍为隔离试验。 [16 份回放与费用回执](/data1/maxw/astro-dra-artifacts/local-claim-citation-e3sCuqeA/writer-summary.json) · [IBD 原刊同一比较](https://www.nature.com/articles/s41467-026-72482-w) · [Madison 原刊](https://pmc.ncbi.nlm.nih.gov/articles/PMC6462107/#s2title) · [Camden 原刊](https://pmc.ncbi.nlm.nih.gov/articles/PMC8318120/)

另用安装版审读解析器重放归档回执。1,026 份可解析回执中，限于逐字找到的断言、同段不同句有各自引用、已成功定位原文的支持记录，共见 151 个可比较的局部引用。149 个编号吻合。两处不同编号分别是 06 的整个集合摘要范围与 HAPIN 不同论文的测量方法。前者并列一条预印本说明，后者两个引文属于同一试验且各自提供不同层次的方法。它们证明整段来源号不足以验证局部出处，不能直接当成两个已确认科学错误。另有 35 个早期归档单元同时带有局部支持和矛盾或未定位的状态。未据此改变整段引用作用域或增加自动删改。 [逐字定位扫描](/data1/maxw/astro-dra-artifacts/local-claim-citation-e3sCuqeA/scan.json) · [混合状态回执](/data1/maxw/astro-dra-artifacts/local-claim-citation-e3sCuqeA/mixed.json) · [HAPIN 原始暴露方法](https://pmc.ncbi.nlm.nih.gov/articles/PMC10186177/) · [ALCE 实现](https://github.com/princeton-nlp/ALCE/blob/main/eval.py)

窗格 1.1 核对了原始 06 第 145 行与审读回执。正式综述把 MERFISH、seqFISH+、Xenium 归入原位平台，正文明确该上位类别覆盖原位杂交和原位测序。报告把上位类别收窄成「基于原位杂交」，旧审读对包含该措辞的整段仍判支持。另确认两类比对容易误伤。第 103 行的 11 种方法、15 个数据集、5 种技术由原研究支持，只有下游效应验证的样本范围需要单独说明。另一份报告的多个摘要级来源可共同支持集合说明，分号后的预印本文类只对应自己的引文。 [独立审计与原始报告行](/data1/maxw/astro-dra-artifacts/local-claim-citation-e3sCuqeA/06-subagent.md) · [综述正式正文](https://www.mdpi.com/1422-0067/27/14/6149) · [分割基准正式原文](https://pmc.ncbi.nlm.nih.gov/articles/PMC13736688/)

新的 05 原题自然快测复现了另一篇同类误纳。写作前的资格回执把 PMID 42995813 的摘要中血管周围脂肪和 Visium HD 分列的两个短语拼成「在脂肪样本上做空间转录组」，成稿把它计为两个直接匹配之一。作者图 4 和补图 S7 明确空间测量在主动脉瘤横切片；这些切片含有血管周围及壁内脂肪细胞。原题所要的直接脂肪组织样本与含脂肪区域的复合标本应分清。隔离候选改用现有资格调用，要求证据连接方法与实际处理对象。同一批摘要的基线将该篇判确认，候选保留待核。已明确对网膜内脏脂肪做 Visium HD 的对照保持确认，历史 05 改写的 Miranda、Jalkanen 和独立城市的 Madison、Camden 均保留原判。基线和候选各四次调用，耗时分别 39.660 和 41.804 秒。固定原写作请求，只换这篇的资格状态作补充回放，两臂均将主动脉瘤定位为部分相关且保留原引文。该次成稿未证明候选独有改善。 [实际原题报告](/data1/maxw/astro-dra-artifacts/local-claim-citation-e3sCuqeA/live/baseline/05-original/output/report.md:3) · [作者原文图 4 与 S7](https://www.biorxiv.org/content/10.64898/2026.10.13.758932v1.full) · [同证据资格回执](/data1/maxw/astro-dra-artifacts/local-claim-citation-e3sCuqeA/eligibility) · [写作至发布回放](/data1/maxw/astro-dra-artifacts/local-claim-citation-e3sCuqeA/eligibility-published)

06 原位平台的误述在同一审读调用中复现。分别给审读器摘要和同一综述的正文分类句，原来的「基于原位杂交」两次均被判支持，未提出修改。措辞改为「原位平台」的对照也正确通过。这说明本例取得作者的分类原句后，语义判断仍会把上位类别误当作同义词。06 第 145 行仍待自动修复。 [三次审读回执](/data1/maxw/astro-dra-artifacts/local-claim-citation-e3sCuqeA/platform-label) · [原报告第 145 行](/data1/maxw/astro-dra-artifacts/evaluation-archive-20261118/frontier/all-feedback-original-prompts-20261115T071629Z/06-xenium-task-6e8e8d113e76/results/report.md:145) · [综述第 2.1 节与表 1](https://www.mdpi.com/1422-0067/27/14/6149)

05 原题、改写和独立城市题各跑基线和候选，均用相同的 DeepSeek-V4.1-Flash-1017、三轮预算、24 篇来源上限和原生事实审读。运行耗时为成稿完成的墙钟时间，调用次数按正常返回的模型回复计数。

| 任务 | 基线 秒／回复／tokens／参考文献 | 候选 秒／回复／tokens／参考文献 |
|---|---:|---:|
| 05 原题 | 209.780／26／183,927／6 | 260.617／29／185,900／11 |
| 05 改写 | 273.094／52／290,486／17 | 128.550／17／77,442／2 |
| 独立城市题 | 235.525／23／183,741／4 | 266.452／33／254,322／4 |

05 原题候选把主动脉瘤稿留在相关但未确认处，保留网膜脂肪预印本，并新检到并报告 Jung 的 SLACS 人内脏脂肪原始研究。改写两臂都未把主动脉瘤稿计入确认项，候选也漏检了原刊确认的 ITIH5 小鼠脂肪 Visium 研究。独立题中，两臂都正确保留 Ziter 的自行车测温和 Rahman 的地面至冠层观测。候选把实际直接测量路边空气温度的 Ettinger 列为待定，删去了基线所报告的 2.57 °C 测区平均温差与超温概率比较。候选资格记录曾把 Ettinger 判为符合，因此交付差异至少涉及资格到成稿的判断。原题新增和改写漏召回均发生在资格审读之前，不能归因于只改资格指令的补丁。 [六份终稿和用量回执](/data1/maxw/astro-dra-artifacts/local-claim-citation-e3sCuqeA/live/summary.json) · [Jung 原刊](https://doi.org/10.4093/dmj.2025.1028) · [ITIH5 原刊方法](https://pmc.ncbi.nlm.nih.gov/articles/PMC13156600/) · [Ettinger 原刊](https://www.nature.com/articles/s41598-024-51921-y)

撤回资格指令候选。固定回放的资格判断有改善，最终稿在原证据下两臂都能正确保守处理该篇，而自然试跑也出现有证据的内容丢失。该候选还替换了既有联合研究关系表述，触发两个依赖该指令的回归测试。恢复主线实现后，安装版 384 项通过。此次仅记录证据，05 跨论文错引及 06 分类误述均保留为待修。 [资格试验补丁](/data1/maxw/astro-dra-artifacts/local-claim-citation-e3sCuqeA/eligibility-link-experiment.patch) · [安装版回归结果](/data1/maxw/astro-dra-artifacts/local-claim-citation-e3sCuqeA/main-restored-installed.log)

### 2026-12-08 · 术语误译与跨研究总结的审读复验

用同一 DeepSeek、固定证据和两个种子，试验在当前事实审读里明确要求原文支持整条断言、保留作者分类和范围。包含 06 原错段、改正后的对照段、05 原题片段及独立城市的 16 次请求中，12 次触到同一 4,096 token 输出限额。06 缩为含目标段的三个论断后，八次均有效返回。原错段的四次检查仍将「基于原位杂交」标为受支持，尽管同一段的总体状态因其他证据而待核，且作者第 2.1 节的分类定义已提供。原错段、正确对照、独立城市均无可核实的修订收益，已撤回新增审读指令。 [整组与分组回放](/data1/maxw/astro-dra-artifacts/scope-verdict-OwHJkIFB/replay.log) · [分组细项回执](/data1/maxw/astro-dra-artifacts/scope-verdict-OwHJkIFB/split-replays) · [原刊分类](https://www.mdpi.com/1422-0067/27/14/6149)

05 客户第 23 项原报告第 4 页的表格把 hEOS 写作有「内皮特征」，同份报告正文另一处却用正式定义，且两处给同篇论文不同编号。原刊标题与摘要支持「高末端轨迹特征」，正文对这群细胞的正确描述应保留。固定原表结果单元格及原摘要走当前审读、改稿和确认，普通推理修正 2/2，两次各三次调用、4,696／4,694 tokens、4.340／4.349 秒。限额为 1,024 思考 tokens 的对照修正 1/2，耗时 29.231／12.142 秒。四次对正确术语均无修改。已有真实长任务在成功召回时用完整正式题名和正确期刊报告 hEOS，比较基线未收录这篇。定点证据足以改正词义，自然召回与跨问法交付尚未稳定。 [原稿第 4 页摘录](/data1/maxw/astro-dra-artifacts/scope-verdict-OwHJkIFB/primary/05-client-page4.txt:33) · [作者正式摘要](https://www.sciencedirect.com/science/article/pii/S1043661826001556) · [真实长稿](/data1/maxw/astro-dra-artifacts/live-adipose-repartition-aRfxlj/64a74527/output/report.md:8) · [定点回执](/data1/maxw/astro-dra-artifacts/scope-verdict-OwHJkIFB/targeted)

相同定点审读下，06 原位平台误译在普通和有界思考各两次都被判支持。一份思考臂对照还把正确分类的支持引语写成无法定位的文本。尚无可靠改稿方案。另就客户第 29 项核对原版 Cancer Biomarkers 原文、表 2、实验区域明细。该研究是多癌种和骨髓样本的平台验证，结直肠癌确实同时进入两项技术的验证，文中也按病种列出一致性结果。原报告把全篇描述成一项结直肠癌异质性研究，范围失真。修正应保留结直肠癌样本及其证据，同时说明它属于多癌种验证。该用法见已归档的定向真实终稿，其结论仍与原始问法的检索覆盖分开判断。 [作者发布版](https://pmc.ncbi.nlm.nih.gov/articles/PMC12288386/pdf/#page=5) · [同版 XML](/data1/maxw/astro-dra-artifacts/scope-verdict-OwHJkIFB/primary/cancer-biomarkers.xml) · [定向真实终稿](/data1/maxw/astro-dra-artifacts/registered-journal-issue-dwcmaEKy/7cdfada3/output/report.md:10)

窗格 1.1 新核实独立的积雪遥感真实问题。原稿逐篇正确说明 Gao 将气象站记录 70/30 随机分组，横向总结却把同篇归为按时间划分。另两项研究确有时间切分证据。错误首先出现在成稿，旧任务规划 17 个审读组且配置两次审读，横向总结未送审。以当时三篇原文和审读前原编号重放这个句子，普通推理两次都识别错误，一次通过改稿和确认。固定同一段与三篇原文的有界思考两次都通过修订，保留 70/30、第二项研究的 2014–2016／2017–2018 和第三项研究的 1996 年分割点。普通两次耗时 12.810／12.246 秒，消耗 36,766／36,806 tokens，有界两次耗时 45.062／39.359 秒，消耗 40,869／40,631 tokens，均使用审读、改稿、确认三次调用。原稿正确的单篇说明四次都保留。该试验展示原证据下可修与实际未送审的区别，未验证现行运行调整预算后的整份报告，也未改变默认思考和预算。 [原报告第 70 行](/data1/maxw/astro-dra-artifacts/relative-date-quote-check-tmHQUdj4/live/snow-base/output/report.md:70) · [独立审计与三篇证据回执](/data1/maxw/astro-dra-artifacts/scope-verdict-OwHJkIFB/independent-audit.md) · [独立局部回放](/data1/maxw/astro-dra-artifacts/scope-verdict-OwHJkIFB/independent-review.log) · [Gao 原刊](https://www.sciencedirect.com/science/article/abs/pii/S0034425723002638)

### 2026-12-08 · 原生审读输出上限与有效覆盖

读取归档的 374 份分组计划，350 份的 trace 有最终回执。225 份至少有一组未发出原生审读请求。其中 47 份是该合成 trace 的首个计划，记录的总调用上限不小于分组数，仍有未送组。47 份中 45 份出现明确的模型长度停止。归档计数按计划记录，包含同一任务的不同尝试。实际发送、收到有效结果、得到逐字可定位的支持，以及生效的改稿分别记账。引用覆盖及跨句归纳应分别核对。 [分组清单和实际调用](/data1/maxw/astro-dra-artifacts/review-coverage-l0fHY0yL/coverage-archive.json) · [ALCE](https://aclanthology.org/2023.emnlp-main.398/) · [跨句归纳的事实一致性研究](https://aclanthology.org/2024.findings-acl.160/)

在安装版试验两种修改。第一种只缩短模型回包，保留每条断言及其实际引用号、原文和状态，省去已支持条目中对同一事实和引句的重复字段。第二种让长度截断后的拆组重试使用剩余组初次审读之外的调用额度。两种各有一个定位回归，安装测试均为 385 项通过。冻结真实初稿、来源、同一 DeepSeek 与每组对照的输出及调用上限，沿用原生审读、局部修订确认及引用发布。补读禁用以固定证据来源，真实网络检索及写作阶段沿用归档结果。 [八组对照与完整报告](/data1/maxw/astro-dra-artifacts/review-coverage-l0fHY0yL/comparison.json) · [安装结果](/data1/maxw/astro-dra-artifacts/review-coverage-l0fHY0yL/installed-comparisons.log)

八组精简回包对照中，输出 tokens 从 81,573 降到 42,846，输入和输出合计从 565,828 降到 471,590，模型调用 33／30 次，长度停止 6／0 次，可定位支持记录 61／92 条。05 原题各用四次调用，送审组 2／4 个，原文可定位的支持记录 15／24 条。仅限制拆组的候选同样送出四组，得到 17 条，仍出现一次长度停止。06 原题原证据下，精简回包把送审组 1／3 个、原文可定位的支持记录 6／15 条。同样的处理在独立夜间灯光题上从 7 条降到 6 条。两臂报告都保留地面观测与卫星辐亮度的对象、时间范围和各自速率，均说明不能据此计算照明用电量。积雪题的两次原生审读仍只能覆盖前两组。各对照臂的已发布报告逐字一致，两个候选撤回，仅保留补丁和回执。 [VIIRS 原刊存档](https://repository.library.noaa.gov/view/noaa/24734) · [Globe at Night 原刊](https://doi.org/10.1126/science.abq7781) · [精简试验补丁](/data1/maxw/astro-dra-artifacts/review-coverage-l0fHY0yL/compact-review-experiment.patch) · [拆组预算试验补丁](/data1/maxw/astro-dra-artifacts/review-coverage-l0fHY0yL/reserve-split-experiment.patch)

窗格 1.1 确认旧 06 成稿把 Space-map 两项技术和两类标本并列，旧任务确实送审了这句。完整的目标条目虽在截断前输出，仍只用摘要支持了两组数量，没核对平台和标本一一对应。另一个真实 06 运行把这项结果挂到 SFUMATO，原生审读当时关闭。固定第一份完整报告补入作者明确写配对的原句。精简对照实际将该句放进第 2 组，并判原报告行支持，仍未交付每个平台对应的标本。该试验证明更完整的审读覆盖没有自动补足此处语义。05 原题另见成稿开头称三篇、随后同一张原始研究表列四篇。两臂均留存此矛盾，结论条目的回执为证据不足。 [客户覆盖核查](/data1/maxw/astro-dra-artifacts/review-coverage-l0fHY0yL/client-coverage-audit.md) · [Space-map 作者原文](https://www.nature.com/articles/s41592-026-03310-8) · [补入原文后的报告](/data1/maxw/astro-dra-artifacts/review-coverage-l0fHY0yL/results/06-original-methods/candidate/report.md:12) · [05 成稿数量](/data1/maxw/astro-dra-artifacts/review-coverage-l0fHY0yL/results/05-original/candidate/report.md:3)

### 2026-12-08 · 草稿引用号与正式登记错配

对 767 对可读取且按内容哈希去重的发布前后回执核查稳定标识。7,656 条发布映射中，按现有 DOI／PMID／PMCID 路径解析未找到登记的稳定标识与该映射 URL 相冲突的实例。现有格式可识别的书目编号字段仅有 16 条，其中两条同源差异指向同一论文的真实补表，属于有效附件。正文显式标识逐段复核仍发现实际错引。印刷 DOI 跨句分割和提到有勘误的另一篇论文也会触发比较差异，未计作错引。 [可复核的扫描及候选对照](/data1/maxw/astro-dra-artifacts/publication-binding-FWagUKgM/archive-audit.json)

06 一份实际原题成稿中，胰腺癌论文 PMID 42810340 的编号在初始草稿已写为 [24]，登记表与写作材料 [24] 却是肾炎论文 PMID 42756960。阿尔茨海默病论文 PMID 42161970 与登记的分割基准论文 [20]、癫痫论文 PMID 39272194 与登记的肿瘤亚克隆论文 [32] 也如此。三篇目标均未进入该次登记。写作模型复述了原句和错误的编号，并在随后说明错引。发布器按登记原样映射与重排。另有 Space-map 挂到 SFUMATO 的实错，草稿条目只用简称，缺少能走入本次 PMID 检测的显式标识。 [原稿对应段](/data1/maxw/astro-dra-artifacts/published-pdf-resume-P2E4Di18/natural-original06-candidate/output/report.md:125) · [胰腺癌原始记录](https://pubmed.ncbi.nlm.nih.gov/42810340/) · [实际链接的肾脏研究](https://pubmed.ncbi.nlm.nih.gov/42756960/) · [官方 EFetch 返回的三篇目标记录](/data1/maxw/astro-dra-artifacts/publication-binding-FWagUKgM/matched-pubmed.xml)

冻结写作所见原稿及来源，只在草稿交给写作模型前，试验解除同一条目内已被正式 PMID 证据反驳的数字引用绑定，保留原文措辞。排除另外一篇论文的引文线索、仍有根据的引用和复合编号。最初用文字标记冲突，部分草稿诊断被作者复制进正文。去掉用户可见文字标记后，在同一 6,144 token 输出上限下，06 原题两份基线都重现三条错引，两份候选的对应三条均无错误链接。作者仍写入了某些无源草稿内容；一个种子省略有原文支持的宫颈癌前病变论文（PMID 43126053）。原题两臂分别耗时 43.402／48.662 与 60.763／61.902 秒。06 改写、05 原题及独立水稻小 RNA 的作者输入未触发改动，两种子均用相同原文和来源预算，个别输出仍有自然波动。安装层用例 401 项通过，覆盖只解除与已核实 PMID 冲突的草稿引用。 [完整成稿对照](/data1/maxw/astro-dra-artifacts/publication-binding-FWagUKgM/writer-unlinked) · [安装级检查](/data1/maxw/astro-dra-artifacts/publication-binding-FWagUKgM/installed-final.log)

窗格 1.1 对照 04 客户第 18 项 PDF 正文、链接注释和书目。正文准确写出 2024 年基层糖尿病神经病变指南的卷期，但同号书目和点击链接指向 2026 年老年 2 型糖尿病指南。该原稿缺同一次登记和写作回执，生成起点无法独立定位。另在真实 04 运行中发现上下篇范围误读。正文所引确实是上篇，摘要所称 46 条覆盖整份指南，上篇为 1–25 条，报告将 46 条及下篇内容一并归给上篇。这次错误首先出现于作者成稿，发布前后的书目身份一致。 [04 核对与原刊](/data1/maxw/astro-dra-artifacts/publication-binding-FWagUKgM/guideline-audit.md) · [2024 年指南出版页](https://cs.medjournals.cn/article/en/doi/full/10.3760/cma.j.cn115791-20240408-00160) · [2026 年指南题录](https://pubmed.ncbi.nlm.nih.gov/41834616/)

另外从 NCBI 一次按三个唯一 PMID 取得官方记录，复用安装版 PubMed 解析和来源登记，为两轮候选补足三篇论文的摘要，保留既有来源内容及各自编号。第一轮将三条错引全部换为正确论文，并保留膀胱癌、宫颈癌前病变、肺腺癌和中枢神经系统肿瘤四项已有研究的正文结果。第二轮正确引用两篇，漏掉胰腺癌论文，另三项已有研究只在阅读范围说明中出现，正文结果未保留。有补取的两轮耗时 44.282／45.450 秒，使用 63,700／63,859 tokens，由一次作者调用生成，耗时从官方记录就绪起计。对照基线 60,385／61,642 tokens。该对照从写作入口到发布，补件由取回的正式记录固定加入，未改变运行时检索及登记策略。候选存在有效内容遗漏，不并入工作流。 [补证后第一份真链接](/data1/maxw/astro-dra-artifacts/publication-binding-FWagUKgM/writer-unlinked/06-original/recovered-41/report.md:3) · [补证后第二份终稿](/data1/maxw/astro-dra-artifacts/publication-binding-FWagUKgM/writer-unlinked/06-original/recovered-137/report.md) · [草稿交接试验补丁](/data1/maxw/astro-dra-artifacts/publication-binding-FWagUKgM/draft-reference-experiment.patch)

### 2026-12-08 · 写作前绑定正式题录，分批交接资格原文

在进入写作前检查独立研究条目中明确声明的 PMID 和其单一引用号。有权威题录证明两者错配时，沿用安装版 PubMed 精确查询和来源登记。只有正式题录的 PMID 与条目一致，且题名或期刊互相印证、原引用题录不符合条目时，才校正同条目内相应的单一引用号。保留原文措辞和复合引文。采用 5001 现有检索出口，真实走一次同一条合成入口，三份正式摘要及题录在 5.998 秒内登记为 [39]、[40]、[41]，完成原 [32]、[20]、[24] 的重新绑定。这一步无新增模型调用。 [真实入口回执](/data1/maxw/astro-dra-artifacts/draft-id-resolution-q05qFJZu/live-handoff.json) · [原始 PubMed XML](/data1/maxw/astro-dra-artifacts/draft-id-resolution-q05qFJZu/matched-pubmed.xml)

首次整篇对照中两个版本都在 33 次模型调用后中断。第二批的资格回执包含上一批已核实的论文 [19]，而它不在第二批写作资料中。资格原文的回填现在只生成当前资料块能接收的回执，研究任务的累计资格记录仍保留。两版共用这项修正后，原题实际通过两个写作批次和引用发布。安装版对照 400／402 项通过。 [首次中断](/data1/maxw/astro-dra-artifacts/draft-id-resolution-q05qFJZu/results/06-original/baseline/run.log) · [安装验证](/data1/maxw/astro-dra-artifacts/draft-id-resolution-q05qFJZu/scoped-installed-host.log)

固定已取得的来源、原始草稿、DeepSeek V4.1 Flash 和相同预算，重放原题从合成到发布。基线仍将 42161970 引到分割基准研究，将 39272194 引到肿瘤亚克隆论文，并遗漏 42810340。候选正文三条均回到正确题录，保留膀胱癌、宫颈癌前病变、肺腺癌和中枢神经系统肿瘤四篇有据研究。两版 259.683／259.701 秒、各 34 次模型调用，总量 435,697／436,892 tokens，两个版本的第一批写作均触及 6,144 输出 token 上限并标记为未完整成稿。这次重放冻结前期发现及补读，新 PMID 查询使用归档权威 XML，原任务的写后事实审读为关闭。 [基线](/data1/maxw/astro-dra-artifacts/draft-id-resolution-q05qFJZu/results-scoped/06-original/baseline/report.md:120) · [候选](/data1/maxw/astro-dra-artifacts/draft-id-resolution-q05qFJZu/results-scoped/06-original/candidate/report.md:56) · [逐臂调用和正文定位](/data1/maxw/astro-dra-artifacts/draft-id-resolution-q05qFJZu/scoped-comparison.json)

同一原题的两次固定写作重放均正确引用三篇，并保留四篇有据研究。逐条核实后，两轮正文仍含药名误译、部分方法省略或验证范围过宽。整篇候选在第 88、197 行对同一化合物给出两个译名，Space-map 第 171 行仍链接到 SFUMATO，第 173 行承认缺原文。继续作为独立问题追踪。06 改写两版均完成，未触发新的 PMID 查找，各 18 次调用。独立水稻数据任务各五次调用、各 74,493 tokens，保留原论文支持的比较用途及外部系列支持的取材数据，正文差别仅为首段对研究材料的措辞。 [两轮逐条核查](/data1/maxw/astro-dra-artifacts/draft-id-resolution-q05qFJZu/rebound-audit.md) · [残留错引](/data1/maxw/astro-dra-artifacts/draft-id-resolution-q05qFJZu/results-scoped/06-original/candidate/report.md:171) · [独立水稻报告](/data1/maxw/astro-dra-artifacts/draft-id-resolution-q05qFJZu/results-scoped/rice/candidate/report.md:51) · [外部数据原文核对](/data1/maxw/astro-dra-artifacts/draft-id-resolution-q05qFJZu/independent-audit.md:31)

### 2026-12-08 · 隔离草稿空编号，并验证缺失题录的补查路径

06 的真实草稿把 PMID 42049732 的炎症性肠病图谱标为 [39]，进入合成时来源表只有 [1] 至 [38]。后续按明确 PMID 补查时，真正的癫痫论文 PMID 39272194 获得 [39]。旧写作请求因此同时出现炎症性肠病条目 [39] 和编号相同的癫痫证据。在补查登记新来源前核对现有来源编号，去掉无对应来源的裸引文标签，保留陈述、显式链接以及复合引文内存在对应来源的编号。原编号写入诊断回执。复用已有 Markdown 引文定位，没有增加模型调用。 [旧版写作输入](/data1/maxw/astro-dra-artifacts/draft-bibliographic-lead-65mgH3a4/results/06-original/baseline/14-writer.prompt.txt:171) · [修复后的写作输入](/data1/maxw/astro-dra-artifacts/draft-bibliographic-lead-65mgH3a4/collision-results/06-original/candidate/14-writer.prompt.txt:171) · [官方题录 XML](/data1/maxw/astro-dra-artifacts/draft-bibliographic-lead-65mgH3a4/remaining-records.xml)

固定归档草稿、起始来源、同一 DeepSeek 与输出预算。旧补查和修复方案均将 [39] 分配给癫痫论文，但修复后唯有已核实的对应草稿条目使用该编号。安装版 402 项通过。原题从合成至发布的基线 261.906 秒、34 次调用、436,536 tokens，修复 206.890 秒、33 次、434,260 tokens；修复臂首批达到输出上限，报告标记为写作不完整。修复臂保留三篇已检索目标及四篇原有支持研究。两版成稿都省略了炎症性肠病图谱的比较结论，它的正确来源仍需进入实际写作材料。独立水稻任务修复用时 25.287 秒、五次调用、74,515 tokens，保留实际跨论文引用和外部数据来源。 [逐臂报告和回执](/data1/maxw/astro-dra-artifacts/draft-bibliographic-lead-65mgH3a4/round-comparison.json) · [独立任务正文](/data1/maxw/astro-dra-artifacts/draft-bibliographic-lead-65mgH3a4/collision-results/rice/candidate/report.md:52) · [安装回归](/data1/maxw/astro-dra-artifacts/draft-bibliographic-lead-65mgH3a4/collision-installed-final.log)

Space-map 在原草稿已误引用 SFUMATO，正确文章未登记。PubMed 用题名词、期刊、年份查得同刊同年的原研究和研究简讯，逐条比较正式题名才能区分。按同一模型、写作快照与输出上限做三臂双种子回放。只补正确论文摘要的两份都生成正确引文，既有 SFUMATO 研究仍独立引用。再往草稿条目旁加引用号的两份也引用正确文章，但出现重复条目。现有附加摘要支持所列细胞总数，未解决平台与标本的一一对应。 [原研究](https://pubmed.ncbi.nlm.nih.gov/43058204/) · [研究简讯](https://pubmed.ncbi.nlm.nih.gov/43058208/) · [三臂原始报告](/data1/maxw/astro-dra-artifacts/draft-bibliographic-lead-65mgH3a4/writer)

试验性地识别带括号期刊年份的粗体标题，真实走现有出口为原题取回正确题录。固定来源整篇回放也将该段正确链接到 Space-map。扫描 936 份归档草稿，这一识别格式只匹配目标稿，已撤回候选实现并保留原始回执。改用现有通用缺口规划提示产生的两份决策都漏掉 Space-map。只给带编号的正式书目元数据及原草稿的紧凑版本，两份都逐字定位该错引，耗时 4.701／6.503 秒。06 改写、水稻、积雪各两份均未产生题名补查。同批回执还指出若干明确 PMID 与旧编号错配，原文题录核对后确认这些 PMID 对应真实研究。紧凑决策仍需验证接入补查和写作后能否通用地修复引文。 [冻结整篇候选](/data1/maxw/astro-dra-artifacts/draft-bibliographic-lead-65mgH3a4/results/06-original/candidate/report.md:161) · [候选补丁](/data1/maxw/astro-dra-artifacts/draft-bibliographic-lead-65mgH3a4/named-pattern-candidate.patch) · [通用决策试验](/data1/maxw/astro-dra-artifacts/draft-bibliographic-lead-65mgH3a4/compact-planner)

### 2026-12-08 · 通用书目补查从草稿送到正式引文

上一轮验证了 06 草稿的真实错引和缺失来源。将紧凑书目核对接入既有写前补查阶段，提供原草稿与相关来源的正式书目，模型只提议能逐字在草稿找到的论文名称、期刊、年份和明确写出的 PMID。PubMed 按 PMID 批量查找，无 PMID 时按题名词、期刊和年份查找，再用正式题名与年份消歧。补充摘要随对应草稿片段进写作资料，模型据此编写和引用；原稿中的主张与已登记引文保持可见。实际使用 5001 出口重放候选的书目提议，成功取回六篇正式题录，原有三篇精确 PMID 补查和本轮新增的六篇合计用时 12.997 秒。候选安装版 403 项通过。 [真实传输回执](/data1/maxw/astro-dra-artifacts/general-bibliography-M0KnA1hF/live-handoff.json) · [安装日志](/data1/maxw/astro-dra-artifacts/general-bibliography-M0KnA1hF/installed-push.log)

固定先期取得的来源、原始草稿、模型与写作预算，从合成回放到发布，两臂的有效 PMID 校验经过相同的封存官方记录。06 基线将炎症性肠病的 CosMx 比较标为无来源文本，且未纳入 Space-map。候选把同一比较限定为原文支持的检测效率趋势，并引向 PMID 42049732；Space-map 的连续切片与两个平台数据量引向 PMID 43058204。整篇报告由 28 项引文变为 32 项，正文有六项新增核实来源。原有的四项有据研究及上一轮修复的三篇 PMID 仍在。候选没有写出基线的 Xenium 与 MACSima 联合方案、急性结肠炎动物研究，后者仍出现在首批写作材料，前者未进入第二批。Space-map 的平台与标本一一对应仍未在成稿明确，41006245 的草稿缩写题名也尚待核实匹配。基线 273.845 秒、34 次响应、434,391 tokens，候选 296.062 秒、35 次响应、443,048 tokens；书目决策占 7.012 秒和 5,372 tokens。基线首批写作触及输出上限，候选两次写作自然结束。 [基线正文](/data1/maxw/astro-dra-artifacts/general-bibliography-M0KnA1hF/results/06-original/baseline/report.md:41) · [炎症性肠病对照](/data1/maxw/astro-dra-artifacts/general-bibliography-M0KnA1hF/results/06-original/candidate/report.md:36) · [Space-map 对照](/data1/maxw/astro-dra-artifacts/general-bibliography-M0KnA1hF/results/06-original/candidate/report.md:159) · [正式题录](https://pubmed.ncbi.nlm.nih.gov/42049732/)

夜间照明、城市树荫、积雪遥感三份原样独立任务的候选均未提出补查，保留了原草稿及写作者可见的源文，模型读文笔记与成稿仍有采样差异。夜间照明两臂保留同一组三篇书目，树荫两臂保留六篇以及核心实测温差。积雪两臂均触及输出上限，引用由 15 项变为 12 项，仍保留 2014–2016 训练与 2017–2018 独立验证的区别。另用夜间照明实际题目构造故障回放，移出 VIIRS 原论文并复用另一篇论文编号。基线把卫星的三项年率引给地面目测论文，候选自动找回 PMID 29181445，分别正确引用两项研究，仍将结论限定在观测量。此故障对照为固定归档输入，基线 33.221 秒／4 次，候选 40.326 秒／5 次。 [原样独立任务来源核对](/data1/maxw/astro-dra-artifacts/general-bibliography-M0KnA1hF/independent-control.md) · [错引基线](/data1/maxw/astro-dra-artifacts/general-bibliography-M0KnA1hF/results/skyglow-absent/baseline/report.md:14) · [修复后卫星引文](/data1/maxw/astro-dra-artifacts/general-bibliography-M0KnA1hF/results/skyglow-absent/candidate/report.md:14) · [逐臂成本及发表来源清单](/data1/maxw/astro-dra-artifacts/general-bibliography-M0KnA1hF/round-comparison.json)

### 2026-12-08 · 复用已呈现的原文片段，保住写作来源覆盖

上轮 06 的 Xenium 与 MACSima 方案在第二批已被来源筛选选中，随后因字符预算未进入写作材料。动物结肠炎研究已进入首批材料，但原题成稿未采用，第二批也没有再次入选。两者属于不同阶段的遗漏。第二批的原文资料约有 3,100 个可省去的重复字符，主要来自定位短句已经完整包含在同一原刊的较长片段中，渲染时却再次复制。写作资料现在对照原件 URL、区间和原文，只在先前片段已显示完全相同的文本时沿用既有的「原文已在上方」标记。独立附件、段落定位、引文源编号和保留的原句仍然可核对。安装回归 404 项通过。 [装箱测量](/data1/maxw/astro-dra-artifacts/writer-coverage-room-M5e2iY7A/packing-measurement.json) · [安装回归](/data1/maxw/astro-dra-artifacts/writer-coverage-room-M5e2iY7A/installed.log)

冻结来源筛选的原有决策，仅重放装箱，06 原题的两批各多保留两个已筛中的来源，改写题多一个，独立水稻题保持同一批来源，原文体积减少约 978 字符。逐块对照，仍入选来源中原本可见的完整引文片段均可在候选资料中找到。再以固定先期来源、原始草稿、模型及预算完整重放合成至发布，06 原题由 32 项引用变为 33 项，新增结肠炎动物研究，正文在未决问题处明确写出摘要所证实的用途。06 改写由 15 项变为 17 项，新增的正式方法论文为 Xenium 与 MACSima 联合方案，另一篇在预印本区单列。两份报告保留各自基线的全部已发表引用记录，引用增加不等于所有细项均写出。原题两臂 291.012／309.009 秒、各 35 次响应，改写两臂 87.948／115.186 秒、各 18 次响应。独立水稻两臂各五次响应与七项引文，两套自产存档和外部比较数据的引用归属保留。 [冻结装箱基线](/data1/maxw/astro-dra-artifacts/writer-coverage-room-M5e2iY7A/packing-baseline.json) · [冻结装箱候选](/data1/maxw/astro-dra-artifacts/writer-coverage-room-M5e2iY7A/packing-candidate.json) · [结肠炎研究原题位置](/data1/maxw/astro-dra-artifacts/writer-coverage-room-M5e2iY7A/results/06-original/candidate/report.md:142) · [联合成像方案改写位置](/data1/maxw/astro-dra-artifacts/writer-coverage-room-M5e2iY7A/results/06-paraphrase/candidate/report.md:54) · [逐臂成本及发表论文清单](/data1/maxw/astro-dra-artifacts/writer-coverage-room-M5e2iY7A/round-comparison.json)

Space-map 在固定源成稿中仍只有摘要支撑，两平台与标本的对应仍不明确。用同一实际写作请求测试直接补入原刊的一句联合说明，两份均写清 Xenium 来自结肠息肉的 30 张采集切片，CODEX 来自健康十二指肠和乙状结肠；两份无新增原文的报告都仍只并列平台和样本。改用两个分开的结果开头，平台归属不稳定，且把采集的 30 张写成建模用的切片。原刊最终息肉模型只用第 3–22 张共 20 张；健康组织两个部位重建细胞分别约 310 万和 170 万。另在已取得的正式全文上重放现有段落选择，原问题及原问题加草稿相关句均取到联合说明并保留在写作视图，单独加入宽泛的方法归属问句反而没有选中该句。证据表明需要在书目补回后让相关原刊证据到达写作者，本轮运行代码只调整重复原文的装箱。 [逐项原刊核查](/data1/maxw/astro-dra-artifacts/writer-coverage-room-M5e2iY7A/source-audit.md) · [两份联合原句写作回放](/data1/maxw/astro-dra-artifacts/writer-coverage-room-M5e2iY7A/method-scope) · [现有段落选择试验](/data1/maxw/astro-dra-artifacts/writer-coverage-room-M5e2iY7A/existing-reread.json) · [Space-map 原刊](https://www.nature.com/articles/s41592-026-03310-8)


### 2026-12-08 · 发布时绑定 Markdown 表头引用

夜间光污染题的实际写作稿将裸眼观测论文和 VIIRS 卫星论文写在并列表头。正文发布后两篇显示为 [1] 和 [2]，表头仍显示原编号 [2] 和 [3]，其中原 [2] 在成稿书目中指向卫星论文。经移除 VIIRS 原登记再按正式题录补回的独立对照同样复现，表头还留下无书目对应的旧编号 [5]。定位到发布引用扫描跳过了 Markdown 表头。现让 Quick 与版本化发布用同一套引用坐标处理表头和正文。新版本保存为 2.10，旧版本按原发布算法校验。 [错引实稿](/data1/maxw/astro-dra-artifacts/recovered-fulltext-DWafN5x8/results/skyglow/baseline/report.md:9) · [修正后同稿](/data1/maxw/astro-dra-artifacts/publish-table-headings-EVtIAAMf/republished/skyglow/baseline/report.md:9)

用十份实际报告重放原生与 Quick 两个发布入口。两份原始光污染稿和两份故障注入稿的表头均恢复正确目标，正文的 7–10% 天空亮度与 1.8% 卫星辐亮度仍各自对应原研究。06 原题、改写和水稻共六份报告的表头保持一致，十份去除引用标记后的正文哈希一致，十份 2.9 合同都能通过新版校验。此轮重发无需模型调用。安装对照在显式启用旧辅助审读的相同配置下，基线 465 项通过、候选 466 项通过，两边相同九项既有测试失败。新增回归同时覆盖只出现在表头的有效来源、未解析号码的保留和代码中的数字。 [逐份回执及两种出版映射](/data1/maxw/astro-dra-artifacts/publish-table-headings-EVtIAAMf/replay-receipts.json) · [配对安装测试](/data1/maxw/astro-dra-artifacts/publish-table-headings-EVtIAAMf/installed-advisory-on.log)


### 2026-12-08 · 补回题录后的全文与写作对照

06 的 Space-map 是在常规全文获取结束后才补回的正式题录。先试用现有缺口模型挑选取文，模型用了 24.865 秒挑出两篇额外性能比较，未选择含待核平台归属的论文。将已补回且没有正文的来源交给八秒共享额度内的归档读取，使用 5001 同出口实际取到六篇原文，包含书目查取的整个交接用时 19.093 秒。复用既有确切原文选段，未引入额外模型决策。 [发现及取文回执](/data1/maxw/astro-dra-artifacts/recovered-fulltext-DWafN5x8/live-handoff.json) · [归档原件哈希](/data1/maxw/astro-dra-artifacts/recovered-fulltext-DWafN5x8/archival-source-audit.json)

冻结草稿、原始来源、模型和各题输出上限后，06 原题基线和补读臂分别为 952.208／1064.919 秒、35／60 次模型调用、445,470／724,749 tokens，均保存部分稿。候选写作材料含作者原句，能明确核对 Xenium 源于结肠息肉的 30 张采集切片、CODEX 源于健康十二指肠和乙状结肠，以及息肉最终建模使用 20 张。终稿新增 30 张与每张约 93,000 个细胞，仍将两种平台与两类组织并列，遗漏最终的 20 张。读文笔记保留了摘要的合并表述、算法表现和 30 张采集数，没有带出平台对应和最终模型分母。06 改写和独立水稻的主要证据在两臂保留。独立夜光的故障注入补读恢复了原文支持的观测波段和每年十月数据。原题从两批变三批且目标仍未解决，广泛补读候选已撤回。简单缩小证据预算也丢失了必要原句。 [配对模型及用时](/data1/maxw/astro-dra-artifacts/recovered-fulltext-DWafN5x8/paired-cost-and-evidence.json) · [写作实际输入](/data1/maxw/astro-dra-artifacts/recovered-fulltext-DWafN5x8/results/06-original/candidate/60-writer.prompt.txt:648) · [候选终稿](/data1/maxw/astro-dra-artifacts/recovered-fulltext-DWafN5x8/results/06-original/candidate/report.md:242) · [独立案例及撤回依据](/data1/maxw/astro-dra-artifacts/recovered-fulltext-DWafN5x8/audit.md)


随后冻结原题候选第三批写作请求做三臂双种子复测。原请求两次都沿用平台合并表述。仅在草稿中保留论文名与旧引用号的两份均未恢复对应关系，并把原有十个二级章节压缩成一个。保留草稿、只在读文笔记重复模型已收到的两条准确原文，两个种子都恢复最终模型的 20 张。种子 41 同时恢复平台对应，却在另一节错误地说 Xenium 与 CODEX 联合构建健康肠道模型；种子 137 仍未写明平台和样本的一一对应。两种改稿实验都未通过整段验收，未修改运行时的提示或证据预算。 [六份写作输入、报告与模型回执](/data1/maxw/astro-dra-artifacts/recovered-fulltext-DWafN5x8/writer-boundary) · [种子 41 正确段](/data1/maxw/astro-dra-artifacts/recovered-fulltext-DWafN5x8/writer-boundary/original_reading_notes-41/report.md:33) · [同稿后段错误](/data1/maxw/astro-dra-artifacts/recovered-fulltext-DWafN5x8/writer-boundary/original_reading_notes-41/report.md:105)


### 2026-12-08 · 修订确认分别核对改稿与争议原句

固定上一轮实际成稿、所引用的 PMC 原文和 DeepSeek V4.1 Flash。06 成稿后段将两套平台写成共同构建健康肠道模型。原刊分别记录息肉的 Xenium 和健康十二指肠、乙状结肠的 CODEX。按原审读组回放，两版的审读模型都把错误关系标为有据，之后因所给引文含省略号等定位失败而待核。将同一段隔离审读时，两份基线都识别出争议，其中一份标为内部不一致，另一份给了局部改稿却在确认时把错句误判为有据。手动补入同一报告的其他段落不能稳定纠错，直接在通用审读加关系说明也未修好 06，且独立积雪的一轮失去原有改稿。相关研究提示跨句上下文可辅助解释，但本次测试未复现其在此流程中的收益。 [原审读和上下文对照](/data1/maxw/astro-dra-artifacts/peer-claim-review-szIG8S0i/comparison.json) · [原刊证据](/data1/maxw/astro-dra-artifacts/writer-coverage-room-M5e2iY7A/source-audit.md) · [ContextCheck](https://aclanthology.org/2026.findings-acl.658/)

确认阶段复用已定位的断言证据。只有审读指出原句中的确切文字、引用属于该原句、相应引语能在该来源视图定位，才将原句片段送入独立确认。只强调原句的候选错误接受了用全部 30 张采集切片完成最终模型的两份反例，因此撤回该单边方式。现行候选在提供争议片段时先逐项核对替换文字，再独立核对原文。继续使用原有审批字段和同一模型调用。 [否决逻辑与真实控制](/data1/maxw/astro-dra-artifacts/peer-claim-review-szIG8S0i/installed-confirm-balanced-invalid-final) · [初次失败的确认回执](/data1/maxw/astro-dra-artifacts/peer-claim-review-szIG8S0i/installed-confirm-invalid-candidate)

安装版冻结同一真实审读答复和改稿。原确认 0／2 接纳这条平台改稿，新确认 2／2，两份各增加 105 tokens，运行各一次确认。新稿将两套平台分别归到正确组织，保留正确段落中 30 张用于采集、最终模型使用 20 张的说明。改稿后段仍以括号写 30 张，可能让读者将采集范围理解为建模范围。改用另一次真实生成的短改稿后，新旧确认均接受，明确写错最终用足 30 张的反例在最终候选 2／2 拒绝。独立积雪中，三项观测方法和各自时期保留，树荫实测正确段在两次带争议原句的对照中均拒绝错误修订。对照校验生效改稿之外的正文逐字一致。定向安装测试主线 404 项、候选 405 项通过。整组审读的归属判断仍待解决。 [确认及发布对照](/data1/maxw/astro-dra-artifacts/peer-claim-review-szIG8S0i/installed-confirm-balanced-final/platform-baseline-41/report.md:105) · [明示范围的改稿](/data1/maxw/astro-dra-artifacts/peer-claim-review-szIG8S0i/installed-confirm-balanced-safe-final/platform-baseline-41/report.md:105) · [独立对照、用时及 tokens](/data1/maxw/astro-dra-artifacts/peer-claim-review-szIG8S0i/comparison.json) · [安装测试](/data1/maxw/astro-dra-artifacts/peer-claim-review-szIG8S0i/installed-final.log)

### 2026-12-08 · 证据位置与首次审读的推理额度

在安装版审读和发布入口，冻结 06 与 05 的真实稿件、原始证据、同一 DeepSeek V4.1 Flash、两个种子和四次审读额度，另跑真实积雪和树荫报告。将单一来源的待核句移到对应论文旁边，06 两次仍误判为有据，经逐字定位后继续待核。05 两次只返回八条待核句中的最后一条，漏审目标错引。两次基线均有该条判定，其中一次识别错引。积雪的布局实际未变，出现的改稿率波动不能归因于位置。该版排布留在隔离回放。 [原刊证据定位](/data1/maxw/astro-dra-artifacts/writer-coverage-room-M5e2iY7A/source-audit.md) · [十六份原始请求、输出和发布稿](/data1/maxw/astro-dra-artifacts/cited-review-layout-sBnhB8vq/runs)

再用原提示逐字配对，只在首次审读启用 1,024 个推理 tokens。06 各臂均用一次模型调用，均未纠错，基线 33.53–34.35 秒和 15,841–15,852 tokens，推理臂 47.67–49.02 秒和 17,018–17,150 tokens。05 基线两次都识别错引，一次修订成功。推理臂两次都误判支持，校验后转待核。独立积雪的正确修订由一轮增到两轮，树荫报告在各臂均未改动。推理额度不进入默认配置。 [配对成本、审读原判定及正文差异](/data1/maxw/astro-dra-artifacts/cited-review-layout-sBnhB8vq/comparison.json) · [vLLM 推理输出文档](https://docs.vllm.ai/en/stable/features/reasoning_outputs/)

### 2026-12-08 · 局部改稿只接收可据其完成的建议

05 一次真实审读识别了错篇引文。审读既拿到了小鼠膝关节实验的原文，也看到了另一篇血管论文的原句，给出的改稿建议继续讨论另一篇，并携带其引用号。局部改稿的证据只包含原段所引论文，模型照抄了建议里的额外编号，被原有引用验证拒绝。新版仅在建议包含没有已定位证据的编号时省去这段建议。改稿仍收到原句、核查意见和有出处的原文，引用验证及独立确认继续执行。 [Collins 原文及方法](https://pmc.ncbi.nlm.nih.gov/articles/PMC12024688/) · [触发问题的旧改稿答复](/data1/maxw/astro-dra-artifacts/cited-review-layout-sBnhB8vq/reasoning-runs/wrong-paper-baseline-41/02-writer_revision.reply.txt)

冻结真实审读答复后，05 的两次新版局部回放经现有确认发布，基线两次都留下原错引。候选两份均保留小鼠膝关节实验，并留下原段之外正确引用血管研究的文字。新增的脂肪与关节可能经可溶性介质相互作用可定位到同一篇原刊的摘要。两次由一次失败改稿变为一次改稿加一次确认，从 1.97 秒到 2.97–3.08 秒。独立树荫的故障注入对照两臂均去掉错归给自行车实测的卫星地表温度，真实树荫报告保持原文，真实积雪的随机和时间切分归属均修正且正文逐字相同。安装版基线 405 项通过，候选 408 项通过。 [05 基线](/data1/maxw/astro-dra-artifacts/cited-review-layout-sBnhB8vq/revision-baseline/wrong-paper-replay-41/report.md:38) · [05 新版](/data1/maxw/astro-dra-artifacts/cited-review-layout-sBnhB8vq/revision-test/wrong-paper-replay-41/report.md:38) · [独立树荫对照](/data1/maxw/astro-dra-artifacts/cited-review-layout-sBnhB8vq/revision-test/air-misattribution-replay-41/report.md) · [安装测试](/data1/maxw/astro-dra-artifacts/cited-review-layout-sBnhB8vq/revision-candidate-consistent-installed.log)

05 改写题用冻结真实全稿及来源，从首次审读走到发布，启用相同的六次调用上限。基线 1／2 修正，新版 2／2，两份各只修改错误的一行，并保留原稿中有据的实验描述和正确的血管论文引用。基线耗时 202.03–206.67 秒、五至六次调用、77,966–79,355 tokens。新版耗时 189.28–192.99 秒、各六次调用、77,112–77,238 tokens。有一次基线在首次判定未识别矛盾，固定答复回放才能单独核实改稿交接的作用。墙钟用时受共享后端并发影响。 [基线未修正稿](/data1/maxw/astro-dra-artifacts/cited-review-layout-sBnhB8vq/full-revision-baseline/wrong-paper-full-137/report.md:38) · [同种子新版](/data1/maxw/astro-dra-artifacts/cited-review-layout-sBnhB8vq/full-revision-test/wrong-paper-full-137/report.md:38) · [现有正确的血管论文引用](/data1/maxw/astro-dra-artifacts/cited-review-layout-sBnhB8vq/full-revision-test/wrong-paper-full-137/report.md:43)

05 原题同样从审读回放到发布，两对终稿逐字一致，保留 SLACS 及 Visium FFPE 的原研究。基线耗时 169.76–177.98 秒、70,473–71,223 tokens，新版耗时 177.61–179.10 秒、71,158–71,247 tokens，各次均用六次调用。两臂均把正确的关节制样描述判为矛盾。已取得的 66,782 字符 Collins 正文含膝关节制片和空间检测原句，但审读请求的该来源只显示摘要和其他选段，漏掉能判定样本的 Methods 原句。触发改稿时只剩一次调用，尚未发生误改。关节原文选段交接与导语的篇数仍需处理。 [05 原题发布稿](/data1/maxw/astro-dra-artifacts/cited-review-layout-sBnhB8vq/full-revision-test/original-full-41/report.md) · [缺少方法原文的审读请求](/data1/maxw/astro-dra-artifacts/cited-review-layout-sBnhB8vq/full-revision-test/original-full-41/05-native_check.prompt.txt) · [全部报告和用时对照](/data1/maxw/astro-dra-artifacts/cited-review-layout-sBnhB8vq/comparison.json)

### 2026-12-08 · 从已取得正文补回缺失的方法证据

05 原题的关节制片原句在 Collins 归档正文第 60,784 个字符附近，属于同一版本的 Methods 子节。用现有的按篇查询只改变词的来源，仍取不到该段。保留作者 JATS 章节在实际正文中的偏移，在紧缩的审读资料中用本篇摘要的词和待核句查找对应方法段。摘要和既有选段继续保留，沿用每篇审读材料的剩余额度。论文原文的章节元数据与模型收到的正文逐字对齐后才使用。无需新增检索或模型调用。 [原刊](https://doi.org/10.1126/sciadv.adt5915) · [JATS 章节结构](https://jats.nlm.nih.gov/archiving/tag-library/1.4/element/sec.html) · [选段定位回执](/data1/maxw/astro-dra-artifacts/method-review-context-Yn2X2aWm/inspected-baseline/original-20.json)

在能够进入改稿与确认的同一原题审读组，基线两次都错误删去关节制片描述，理由是看见了摘要的脂肪垫实验却没看见空间检测的方法。新版两次都读到原句并保留正确正文。一轮审读识别为支持，但输出的省略引文未逐字定位，回执待核。另一轮确认识别原句有据，拒绝了替换。基线 32.58–34.11 秒、各三次调用和 22,372–22,433 tokens，新版 34.71–39.19 秒、一次和三次调用及 18,234 和 25,517 tokens。 [误改报告](/data1/maxw/astro-dra-artifacts/method-review-context-Yn2X2aWm/baseline-runs/original-full-41/report.md:53) · [保留原文的新版](/data1/maxw/astro-dra-artifacts/method-review-context-Yn2X2aWm/methods-runs/original-full-41/report.md:53) · [输入与改稿差异](/data1/maxw/astro-dra-artifacts/method-review-context-Yn2X2aWm/comparison.json)

独立树荫题在同一组真实论断中，两次补回传感器高度和按小时测量的原文，两次均有出处支持，发布稿逐字相同。一次审读的基线 53.48–55.72 秒、11,161–11,288 tokens，新版 58.58–60.27 秒、13,807–13,837 tokens。积雪和 06 目标组的资料逐字相同，积雪修订率的波动无法归因于候选。改写题目标组在诊断回放也没有资料差异。06 的平台归属仍误判。安装版 409 项通过。 [树荫原刊](https://doi.org/10.1038/s41598-024-51921-y) · [独立审读回执](/data1/maxw/astro-dra-artifacts/method-review-context-Yn2X2aWm/methods-runs/air-full-41/summary.json) · [安装测试](/data1/maxw/astro-dra-artifacts/method-review-context-Yn2X2aWm/methods-candidate-consistent-installed.log)

以客户原题的真实全稿复走审读至发布，固定已取得的来源、同一模型及六次调用。两对终稿逐字一致，保留原稿的直接脂肪样本研究和关节制片说明。候选每次都补回 Methods，首次矛盾判定由两轮降为一轮，另一轮引文未完整定位。两臂在关节条目处都只剩一次调用。基线 163.87–176.69 秒和 70,178–71,369 tokens，新版 178.74–185.43 秒和 73,845–74,431 tokens。配对中的每个审读包都保留原有来源和源文。 [原题审读与发布对照](/data1/maxw/astro-dra-artifacts/method-review-context-Yn2X2aWm/comparison.json)

改写题全稿的旧错引基线修对 2／2，候选修对 1／2。错引判定所在的四份请求逐字相同。冻结同一真实审读答复复走改稿和确认后，两臂均修对 2／2，并保留另一段正确引用的血管研究。改稿输入逐字相同，确认请求有一对仅因模型生成的措辞不同而变化。全稿基线 166.84–178.50 秒、均六次调用和 77,124–78,044 tokens，候选 169.77–177.94 秒、五至六次调用和 78,631–79,428 tokens。此轮报告对比始于封存初稿及已到达的来源，覆盖审读、改稿、确认和发布。 [四份同字节审读及实测用量](/data1/maxw/astro-dra-artifacts/method-review-context-Yn2X2aWm/comparison.json) · [复跑的新版发布稿](/data1/maxw/astro-dra-artifacts/method-review-context-Yn2X2aWm/frozen-methods/wrong-paper-full-137/report.md:38)

### 2026-12-08 · 06 平台归属的原刊结果与审读判定

逐段比对同一版 Space-map 原文、真实写作输入和当前审读包。材料已经保留两项技术的原刊概述及 Xenium 最终使用 20 张切片的 Methods。单独叙述健康十二指肠、乙状结肠 CODEX 重建的 Results 第 17,720–20,793 字符段未进入两份材料。现有按引用缩小查询也没有选中该段。该段给出两个健康组织的采集和建模口径，足以核对这部分的研究归属。 [原刊](https://doi.org/10.1038/s41592-026-03310-8) · [归档正文与章节坐标](/data1/maxw/astro-dra-artifacts/source-verdict-precedence-uZayQ31n/space-map-archive-material.json) · [选段核对](/data1/maxw/astro-dra-artifacts/source-verdict-precedence-uZayQ31n/selection-probe.log)

固定原审读组、来源、DeepSeek V4.1 Flash 与六次调用上限。要求区分有原文反证的事实和报告内部矛盾，或让审读先把片段里的省略主语和关系补成完整命题，两种候选在整组都继续误判为支持。基线和两候选的整组目标均 0／2 修正，每轮一次调用。后一候选使独立积雪题对三个训练／验证归属的修复从 2／2 降为 0／2，前一候选保住积雪修复，但 05 错引从 1／2 降为 0／2。两种提示保持在隔离工作树。另用现有来源只核目标句，两个简化提示的四次对照都将两平台合用标为证据不足，也都识别出「全部 30 张用于最终模型」反例与原文 20 张相冲突。简化提示的四次独立积雪对照均误把范围写宽的断言判为支持。 [审读、独立对照与用量](/data1/maxw/astro-dra-artifacts/source-verdict-precedence-uZayQ31n/round-comparison.json)

只补所遗漏的同篇 Results 原文。完整审读组仍 0／2，聚焦同一句时由 0／2 提升为 1／2，成功稿明确息肉与健康组织分别建模，保留原文引用。补证后的整组用 29.28–29.49 秒、16,286–16,315 tokens，各一次调用。把同一段提前给写作者仍没有得到完整的对应关系。固定真实写作请求的两对报告都保留原刊链接和最终 20 张，新版两份均沿用两技术与两类标本并列的概括，章节由 10／11 节减为各 9 节。写作基线 45.67–48.44 秒、62,238–62,556 tokens，补证臂 33.50–35.16 秒、61,542–61,944 tokens，各一次调用。保留真实修订稿与对照，运行时继续用现行流程。 [成功的局部修订](/data1/maxw/astro-dra-artifacts/source-verdict-precedence-uZayQ31n/author-results-runs/platform-single-full-137/report.md:105) · [另一 seed 的待核稿](/data1/maxw/astro-dra-artifacts/source-verdict-precedence-uZayQ31n/author-results-runs/platform-single-full-41/report.md:105) · [固定材料写作对照](/data1/maxw/astro-dra-artifacts/source-verdict-precedence-uZayQ31n/writer-results)

### 2026-12-08 · 修正仓储正文入口与 PDF 字符边界

第 32 项的 Sibai 原刊第 3 页里，Visium 后的 23 是论文内部参考文献号。已取得同一 DOI 的大学仓储原刊。当前主线在冻结取文回放把 584 字符的 DSpace 题录页当作正文，直接提取真实 PDF 时又把 Visium 和上标拼成 `VISIUM23`。候选将匹配 DOI 的仓储题录页交给其声明的同站文件路线，继续由 PDF 首页的 DOI 和标题确认论文身份。正文读取沿用原字序，仅在内部书目目标、链接覆盖的数字字框与页内唯一文本都吻合时分隔引文边界。 [官方书目](https://pubmed.ncbi.nlm.nih.gov/39864059/) · [出版商原刊](https://www.sciencedirect.com/science/article/pii/S2211124724015808) · [原刊 PDF](/data1/maxw/astro-dra-artifacts/xenium-publisher-supplement-kJbTi4/upf-published.complete.pdf)

安装版用同一批仓储响应复走正常取文。候选用 4.97 秒取得 107,329 字符正文并把原句和引用交给写作，同一地址替换为该文补图时仍拒绝。四份原始 PDF 对照仅在 Sibai 和独立的城市树木研究恢复一处和十一处内引，去掉新增标记后与原提取逐字一致。对照的动物体型论文和补图没有正文差异。原刊解析用时 3.26 和 4.36 秒。安装回归候选 415 项通过，新加六项测试在旧版四项失败，候选全过。 [取文回放与指纹](/data1/maxw/astro-dra-artifacts/article-pdf-evidence-8jLVMPlI/revised-repository-bounded-replay.json) · [独立树木原刊](https://www.nature.com/articles/s41467-021-26768-w) · [回归结果](/data1/maxw/astro-dra-artifacts/article-pdf-evidence-8jLVMPlI/paired-tests.log)

使用同一 DeepSeek 和两种子，从历史真实错写的同输入隔离上标。两份基线都输出了 `VISIUM23`，两份候选都正确写 Visium，保留 63 例、10 类和独立的 Xenium 377 基因验证。基线写作至出稿 3.02–3.50 秒和 3,347–3,373 tokens，候选 4.43–4.58 秒和 3,464–3,486 tokens。原题的同一单来源对照中，给到正文的两份都恢复 Xenium 验证与主平台的区分，一份仍省略主队列人数。独立树木报告两臂保留 0–4 K、8–12 K 与卫星地表温度，正式引文继续指向各自原刊。 [错写的基线报告](/data1/maxw/astro-dra-artifacts/article-pdf-evidence-8jLVMPlI/writer/marker-only-baseline-137/report.md) · [修订报告](/data1/maxw/astro-dra-artifacts/article-pdf-evidence-8jLVMPlI/writer/marker-only-candidate-137/report.md) · [原题、独立题及耗时](/data1/maxw/astro-dra-artifacts/article-pdf-evidence-8jLVMPlI/comparison.json)

本轮实时查同一 DOI 时索引没有返回历史仓储入口，12.33 秒后只能取得摘要。给定已核对的仓储入口再实测，程序读到题录页并请求声明的同一 PDF，文件传输报连接错误，48.74 秒未取得正文。从冻结入口到已核实 PDF，再到正式成稿的改善已验证。实时自动获得材料及第 32 项完整终稿仍待验收。 [当前 DOI 实时回执](/data1/maxw/astro-dra-artifacts/article-pdf-evidence-8jLVMPlI/live-acquisition.json) · [给定仓储入口的实时回执](/data1/maxw/astro-dra-artifacts/article-pdf-evidence-8jLVMPlI/live-known-acquisition.json)

### 2026-12-08 · 恢复索引中使用旧 HTTP 地址的公开仓储记录

按第 32 项原刊 DOI 即时重查 OpenAlex，出版版仓储位置仍存在，但登记为 `http://hdl.handle.net/10230/69655`，原取文器的 HTTPS 筛选把它丢掉。现仅把 CNRI 自己的 Handle 解析地址转换为同标识的 HTTPS 地址。保持原有开放版本筛选与 PDF 身份检查。固定这次收到的真实索引及已核对的仓储原件，旧版未取得正文，新版在 4.843 秒内解析 107,329 字符并交给写作；换入同篇补图仍拒绝。写作材料哈希与上一轮通过原文核对的材料相同。 [CNRI 解析文档](https://www.hdl.net/proxy_servlet.html) · [实时索引快照](/data1/maxw/astro-dra-artifacts/pdf-transfer-comparison-VIEalRzM/current-openalex-locations.json) · [旧版回放](/data1/maxw/astro-dra-artifacts/pdf-transfer-comparison-VIEalRzM/old-current-index-replay.json) · [新版回放](/data1/maxw/astro-dra-artifacts/pdf-transfer-comparison-VIEalRzM/candidate-current-index-replay.json)

使用实际索引和网络的取文到达大学仓储正式题录并请求声明的 PDF，51.588 秒后仍未取得正文。分三段并发探测，在 25.716 秒内共收到 6,286,678／9,586,688 字节，只有一段完整通过范围核对。另一所大学仓储公开下载在当前出口返回 403。独立的气候公民议会研究两臂均未取到全文；新版额外解析了原先遗漏的 Handle。独立的巴尔的摩树冠与房价研究，旧版 13.205 秒内未发现仓储入口，新版解析同样的 HTTP 位置并请求正式 PDF，但 51.979 秒仍未取完整。安装版基线 415 项、候选 416 项通过；单独用同一新增用例复跑旧版时按预期失败。第 32 项的实时报告仍需验证。 [本案即时取文回执](/data1/maxw/astro-dra-artifacts/pdf-transfer-comparison-VIEalRzM/main-handle/live-acquisition.json) · [分段回执](/data1/maxw/astro-dra-artifacts/pdf-transfer-comparison-VIEalRzM/parallel-results.json) · [独立取文回执](/data1/maxw/astro-dra-artifacts/pdf-transfer-comparison-VIEalRzM/policy-new/live-acquisition.json) · [树冠研究旧版实测](/data1/maxw/astro-dra-artifacts/pdf-transfer-comparison-VIEalRzM/urban-property-old/live-acquisition.json) · [树冠研究新版实测](/data1/maxw/astro-dra-artifacts/pdf-transfer-comparison-VIEalRzM/urban-property-new/live-acquisition.json) · [安装测试](/data1/maxw/astro-dra-artifacts/pdf-transfer-comparison-VIEalRzM/tests.log)

巴尔的摩研究的官方接受稿可经同一仓储链接独立下载，766,750 字节，用时 13.610 秒。将真实题录和原件固定重放，新版跟到 PDF 后仍由既有身份检查拒绝，因为 PDF 首页有题名却无该 DOI。此例将网络超时与接受稿身份绑定缺口区分开，两个版本均未把该 PDF 交给写作。 [出版商题录](https://www.sciencedirect.com/science/article/pii/S1618866722003727) · [仓储原件](/data1/maxw/astro-dra-artifacts/pdf-transfer-comparison-VIEalRzM/urban-declared.pdf) · [独立固定回放](/data1/maxw/astro-dra-artifacts/pdf-transfer-comparison-VIEalRzM/candidate-urban-frozen-replay.json)

### 2026-12-08 · 在原有请求上限内给全文入口留出额度

沿已确认 DOI 定向取 Sibai 论文时，现有五次额度可被三次 PMC 标识查询、一次 OpenAlex 和一次出版商 DOI 跳转耗尽，仓储页和正式 PDF 都没有机会发出请求。现对已有 DOI 的记录，在统一的五次额度内为 OpenAlex、仓储页和原文件留三次，同为出版版时先尝试索引提供的具体位置，再走 DOI 跳转。没有加长原既有时限，也未改证据身份核验。固定时序回归在旧版失败，候选通过；相关安装测试 416／417 项。独立的 Schwaab 城市树冠论文仍经 PubMed 档案链取得 50,796 字符，两臂正文的 SHA-256 相同，分别耗时 6.757／9.291 秒。 [真实基线取文](/data1/maxw/astro-dra-artifacts/repository-public-text-zJiYCOoZ/live-proxy-45/live-acquisition.json) · [安装测试](/data1/maxw/astro-dra-artifacts/repository-public-text-zJiYCOoZ/tests.log) · [独立论文原文](https://pmc.ncbi.nlm.nih.gov/articles/PMC8611034/)

候选的两次真实定向取文都请求到仓储声明的 PDF。一次 45.120 秒用尽时间未取全，另一次 47.793 秒含正文解析，返回 107,329 字符，正文哈希与已核实原刊一致。通过实验同一出口直取完整公开 PDF 耗时 25.990 秒，9,586,688 字节与已验证原件逐字一致。DSpace 的 100,485 字节官方纯文本仅用 2.605 秒下载，但仍将 Visium 的上标引用合成 `VISIUM23`，因此仅留作反例。对原 PDF 的本地读范围测量发现，64 KiB 块方案读取完整文章仍需要约 8.3 MB，未引入新传输分支。 [候选两次取文](/data1/maxw/astro-dra-artifacts/repository-public-text-zJiYCOoZ/candidate-proxy-45/live-acquisition.json) · [成功取文回执](/data1/maxw/astro-dra-artifacts/repository-public-text-zJiYCOoZ/candidate-proxy-45-repeat/live-acquisition.json) · [仓储文本反例](/data1/maxw/astro-dra-artifacts/repository-public-text-zJiYCOoZ/sibai/TEXT-0.txt:279) · [DSpace REST 文档](https://github.com/DSpace/RestContract/blob/main/bundles.md)

用实际成功下载的正文回放 06 原题和改写各两个种子。固定模型和发布器，使用正文的四份报告都把 63 例 Visium 主队列和三类肿瘤的 Xenium 验证区分开，均保留 377 基因面板；摘要对照四份均缺少该面板。正文臂从模型开始到返回用时 5.125–10.938 秒，26,998–27,195 tokens，摘要臂 3.955–5.795 秒、700–799 tokens。单论文回放只检验获取全文后对其结论的转述。 [原题新稿](/data1/maxw/astro-dra-artifacts/repository-public-text-zJiYCOoZ/writer/original-candidate-41/report.md) · [改写新稿](/data1/maxw/astro-dra-artifacts/repository-public-text-zJiYCOoZ/writer/paraphrase-candidate-41/report.md) · [写作耗时](/data1/maxw/astro-dra-artifacts/repository-public-text-zJiYCOoZ/write-current.log)

已发布的两个主线版本又用三轮相同设置运行 06 原题，分别耗时 331.529／241.146 秒，36／27 次模型响应，278,931／195,169 tokens。搜索返回与最终来源池均没有 Sibai，因而自由检索的漏项仍在取文之前。新版报告另将 iScience 论文的 23 份样本并列描述为单核与空间分析，写作实际只看到摘要。原文结果把 23 绑定到通过单核质控的样本，另列 Visium 12 和 Xenium 4；摘要本身将两类实验合写。原刊 Methods 报告提交给 Visium 的数字为 10，与 Results 的 12 存在表述差异，应按各段原义核查。另有皮肤瘢痕疙瘩被放在乳腺癌小节，原刊研究的是皮肤纤维化。上述两处已定位，仍待实证修订。 [较早主线报告](/data1/maxw/astro-dra-artifacts/repository-public-text-zJiYCOoZ/natural-r3-prior/output/report.md) · [较新主线报告](/data1/maxw/astro-dra-artifacts/repository-public-text-zJiYCOoZ/natural-r3-baseline/output/report.md:28) · [脑转移原文](https://pmc.ncbi.nlm.nih.gov/articles/PMC13523839/) · [皮肤研究原文](https://pmc.ncbi.nlm.nih.gov/articles/PMC13570645/)

### 2026-12-08 · 样本数误归分析的全文交接对照

从 06 实跑的报告第 28 行逆查。脑转移论文已由 Europe PMC 返回并登记为内部来源 19，也已有 PMCID。登记选文在 [19–24] 中选择了 [20、22、24]，因此没有请求第 19 篇正文。研究草稿已将摘要中概述的 23 份样本用于并列描述单核和空间分析，写作仍只看到摘要并保留原句。该次写后审读的三次请求均处理第 1 组，未覆盖这篇论文的论断。直接走现有 PMC EFetch，4.444 秒取得 54,767 字符。原文 Results 将 23 绑定到单核测序质控，并区分 Visium 的 12 次样本分析（10 个独立患者样本，含两份重复分析）和 Xenium 的 4 份标本，后者有 3 份未用于此前的单核或 Visium 分析。 [登记决定](/data1/maxw/astro-dra-artifacts/repository-public-text-zJiYCOoZ/natural-r3-baseline/output/traces/dra-repository-text-r3-zjiycooz-baseline/registration_access-3f0865a073d046a690c38d91b3353443/0002-registration_fulltext_selection.json.gz) · [取文回执](/data1/maxw/astro-dra-artifacts/registration-evidence-comparison-uuo172bH/brain-acquisition.json) · [研究原文](https://pmc.ncbi.nlm.nih.gov/articles/PMC13523839/)

将同一真实草稿和来源交给当前主线安装版，固定同一 DeepSeek 和四次审读调用上限，只替换第 19 篇材料。全稿两臂均 8 次模型响应，166.067／166.096 秒，146,399／115,785 tokens。加入正文后，写作收到准确原表述，终稿补上 Visium 12、Xenium 4，却仍将 23 写在两类分析前面，属于部分改善。隔离真实原句并保留同一原题，全文臂将 23 明确绑定到单核质控，也保留 12／4、四份 Xenium 标本的亚型和相关生存观察。两臂分别 70.097／64.237 秒、6／7 次调用、23,084／57,770 tokens。此对照验证了局部转述，完整报告仍待验证。 [完整摘要臂](/data1/maxw/astro-dra-artifacts/registration-evidence-comparison-uuo172bH/full-replay/brain/abstract/report.md) · [完整正文臂](/data1/maxw/astro-dra-artifacts/registration-evidence-comparison-uuo172bH/full-replay/brain/body/report.md:28) · [聚焦正文臂](/data1/maxw/astro-dra-artifacts/registration-evidence-comparison-uuo172bH/full-replay/brain-local/body/report.md)

独立孕期空气暴露题的历史报告曾把秘鲁 Puno 队列归给 Ghana 的 GRAPHS，原刊 Methods 绑定到 HAPIN。两臂固定同一历史草稿，重放时已都写对队列，故不能归功于补正文。实际取得原文用时 5.265 秒，全文臂额外正确报告随机后孕期个人 PM2.5 的几何均值 18.4／39 μg/m³，清楚写明这是后续生长研究，不把它算成原试验报告；对照分别为 201.689／213.249 秒、10／12 次调用、142,339／187,617 tokens。 [原刊第 3 页](https://pmc.ncbi.nlm.nih.gov/articles/PMC12873588/pdf/#page=3) · [历史错归](/data1/maxw/astro-dra-artifacts/quick-retrieval-decisions-l9crod99/live/q3/independent-open/output/report.md:41) · [补正文回放](/data1/maxw/astro-dra-artifacts/registration-evidence-comparison-uuo172bH/full-replay/puno/body/report.md)

两次尝试调整登记选择说明，目标论文在每版的两个种子中都没有入选；同批反而多选一篇。将显式要求交给现有证据补读计划，分别测试全来源和仅含未读的 PMC 来源，也均没有选择该论文。再要求优先查草稿的关键归属，06 两次均未提出任何补读。已撤回登记提示试验，保留模型应答、选取回执和报告。 [登记选择回放](/data1/maxw/astro-dra-artifacts/registration-evidence-comparison-uuo172bH/registration) · [补读选择回放](/data1/maxw/astro-dra-artifacts/registration-evidence-comparison-uuo172bH/gap-selection) · [按草稿聚焦的选择](/data1/maxw/astro-dra-artifacts/registration-evidence-comparison-uuo172bH/gap-selection-focused)

### 2026-12-08 · 截断审读保留可独立核对的条目

06 的实际审读日志显示，3,072 tokens 的第一次响应在 JSON 列表中途截断，前 6 条判定对象已经完整；独立 Puno 报告的第一份短审读也有 4 条完整。原运行丢掉整份应答，较早的组反复拆分，两份报告后面的真实错句均未得到处理。候选仅在后端明确给出长度终止时，从开头的 `issues` 数组逐项取能完整解析的对象，再走原有论断编号与引文逐字定位校验。缺少完整判定的论断仍是待核；未找到任何完整项时，沿用原来的拆组重试。 [截断回执及完整项](/data1/maxw/astro-dra-artifacts/review-response-budget-RidK4kAt/captured-native-prefixes.json) · [Chat Completions 终止原因](https://developers.openai.com/api/reference/resources/chat/subresources/completions/methods/create) · [逐项核实事实的评估论文](https://aclanthology.org/2023.emnlp-main.741/)

固定真实写作原稿、来源和同一 DeepSeek，保留 3,072 输出 token 和四次原有审读调用额度，重放 06 和独立 Puno。06 有原文定位的判定从 7 增到 9，80.297／81.003 秒，总调用 4／6（候选另用两次既有段落选择），46,902／59,412 tokens。Puno 从 5 增到 20，92.145／89.796 秒，总调用 6／4，77,379／54,044 tokens。两题发布正文分别逐字一致。06 候选另外标出了皮肤瘢痕疙瘩被归入乳腺癌小节的错误，保留原文引文；现有处置只记录结构问题，本轮未应用修订。05 的真实错引稿在未发生截断时两版正文也逐字一致；两次均四次调用，137.063／143.449 秒。 [06 对照](/data1/maxw/astro-dra-artifacts/review-response-budget-RidK4kAt/prefix/xenium/4/result.json) · [独立题对照](/data1/maxw/astro-dra-artifacts/review-response-budget-RidK4kAt/prefix/puno/4/result.json) · [05 回放](/data1/maxw/astro-dra-artifacts/review-response-budget-RidK4kAt/prefix/05-full/summary.json) · [瘢痕研究原文](https://pmc.ncbi.nlm.nih.gov/articles/PMC13570645/)

另测了先留后组预算和压缩回复文字。前者虽然让 06 启动更多组，有原文定位的判定却从 7 降到 1；后者在 06 增到 14，在 Puno 增到 8，两题都没有改正目标错句。保留完整对象的候选直接使用已经返回并经校验的数据，不需再让模型重述这些判定。安装版 418 项通过，新增回归覆盖已完整定位的首条判定、截断中的下一条仍待核以及下一组继续审读。 [三臂运行回执](/data1/maxw/astro-dra-artifacts/review-response-budget-RidK4kAt/replay.log) · [安装测试](/data1/maxw/astro-dra-artifacts/review-response-budget-RidK4kAt/merged-prefix-tests.log)

06 供给同篇正文后，再用相同六次审读额度比较原版与压缩回复加保留完整对象。带原文定位的判定 7／15，实际总调用 12／6，126.563／101.058 秒，115,257／84,666 tokens。两个版本都未应用修订。截断恢复及紧凑提示只留在隔离候选，当前主线代码保留原审读方式。 [六次额度基线](/data1/maxw/astro-dra-artifacts/review-response-budget-RidK4kAt/baseline/xenium-body/6/result.json) · [组合试验](/data1/maxw/astro-dra-artifacts/review-response-budget-RidK4kAt/compact-prefix/xenium-body/6/result.json)

### 2026-12-08 · DiscoveryRSI-27B 局部改稿对照

通过仅绑定本机环回的 SSH 隧道，调用 gpu30 三张 RTX 3090 上已运行的 DiscoveryRSI-27B。当前服务的最大上下文为 8,192 tokens。用该服务的真实 tokenizer 测得 06 写作输入 37,211 tokens，06 审读 11,824 tokens，05 三个整篇改稿输入 15,777–16,627 tokens。将实际 05 批量改稿请求提交给服务得到 HTTP 400。五条局部改稿均可放入上下文，继续通过现有 DRA 改稿提示、证据标记校验以及同一 DeepSeek 修订确认器。 [上下文实测](/data1/maxw/astro-dra-artifacts/discoveryrsi-dra-comparison-W2jtpGs0/context-measurements.json) · [实际 API 拒绝](/data1/maxw/astro-dra-artifacts/discoveryrsi-dra-comparison-W2jtpGs0/batch-context-rejection.json) · [模型卡](https://huggingface.co/Gen-Verse/DiscoveryRSI-27B)

五段固定对照有四条已知错引或错误归属，另含正确的空气温度对照。Discovery 用现有 DRA 改稿调用的默认思考方式，五条均触及 120 秒客户端超时；关闭思考、同样用温度 0、最多 768 输出 tokens 后，两次均返回五份可校验候选并通过确认改正四条错误中的两条。两轮改稿时延中位数 5.846／4.853 秒。Qwen 3.8 当前方式返回三份候选、改正同样两条；同样关闭思考后五条均返回，改正两条，中位数 7.976 秒。DeepSeek V4.1 Flash 改正一条，中位数 14.999 秒。三者均保留了正确对照。数字表示不同硬件和服务的实测时延，不能视为同机吞吐对照。 [逐样本对照](/data1/maxw/astro-dra-artifacts/discoveryrsi-dra-comparison-W2jtpGs0/model-comparison.md) · [调用、改稿和确认回执](/data1/maxw/astro-dra-artifacts/discoveryrsi-dra-comparison-W2jtpGs0/summary.json)

Discovery 两次都用原文分开了 06 的 23 份单核质控、12 份 Visium 和 4 份 Xenium。确认器仍把旧稿笼统的 23 判为受支持，未应用候选。所有对照均未修正 Puno 标题的 GRAPHS 错归。该试验支持将关闭思考的 Discovery 作为局部改稿候选，尚未显示它能比现有 Qwen 消除更多报告错误。测试使用隔离配置，5001 和 gpu30 服务均未变更。 [06 确认回执](/data1/maxw/astro-dra-artifacts/discoveryrsi-dra-comparison-W2jtpGs0/localized/discovery-fast/06-client-cohort-scope/confirmation-trace.jsonl) · [原刊](https://pmc.ncbi.nlm.nih.gov/articles/PMC13523839/)

### 2026-12-08 · DiscoveryRSI 与 Qwen 复走局部改稿和发布

确认 5001 当前使用 Qwen 3.8 独立改稿，gpu30 的 DiscoveryRSI 服务可通过仅绑定环回的隧道调用。冻结 06 和独立 Puno 的真实原稿、原文证据和发布器。每组比较两个模型和两个种子，改稿均关闭思考，输出上限为 768 tokens，统一由 DeepSeek 确认。第一组给相同原文，第二组再给同样的人工核实逐项检查，不提供替换稿。这是隔离的改稿和发布回放。 [两组原稿、模型回复及整篇成稿](/data1/maxw/astro-dra-artifacts/discoveryrsi-paired-review-Tv6QiqtX) · [实际模型卡](https://huggingface.co/Gen-Verse/DiscoveryRSI-27B)

06 第一组 Discovery 两稿均将 23 绑定到单核质控、分别列出 Visium 12 和 Xenium 4，确认后落地一次。Qwen 两稿均仍把 23 写在两类分析前面，只补上 Xenium 4，其中一次也通过了确认。带已核查的逐项信息后，两模型的四份候选都通过确认。Discovery 两份都保留了单核通过质控、Xenium 两种乳腺癌亚型及生存关联。Qwen 两份没有保留单核质控限定和 Xenium 的亚型分组。两者均未说明 Visium 12 份分析中有两份重复，且 Xenium 4 份中有 3 份未用于此前两种分析。发布稿均保留 24 条参考文献。 [原刊](https://pmc.ncbi.nlm.nih.gov/articles/PMC13523839/) · [Discovery 发布稿](/data1/maxw/astro-dra-artifacts/discoveryrsi-paired-review-Tv6QiqtX/checked/xenium/discovery/137/report.md:28) · [Qwen 发布稿](/data1/maxw/astro-dra-artifacts/discoveryrsi-paired-review-Tv6QiqtX/checked/xenium/qwen/137/report.md:28)

Puno 在只给原句时，两模型都读出了孕期 24 小时个体 PM2.5 的 39／18.4 μg/m³（对照／干预），仍将该研究归为 GRAPHS，均未发布改稿。加上逐项指出试验名称错误及表 2 原文后，Discovery 两次都在表格改成 HAPIN、保留测量次数并补上浓度，一次获确认。Qwen 两次保留首列表项的 GRAPHS、同时将第二列改成 HAPIN，一次获确认。两模型都保留错误标题；此次局部回放未修改同稿导语里的归属。 [Discovery 表格](/data1/maxw/astro-dra-artifacts/discoveryrsi-paired-review-Tv6QiqtX/checked/puno/discovery/137/report.md:62) · [Qwen 表格](/data1/maxw/astro-dra-artifacts/discoveryrsi-paired-review-Tv6QiqtX/checked/puno/qwen/41/report.md:62) · [Puno 原刊](https://pmc.ncbi.nlm.nih.gov/articles/PMC12873588/)

这两组每模型各有 12 次局部改稿和 8 次确认。只给原文时局部改稿中位数为 Discovery 8.809 秒、Qwen 3.045 秒，带逐项信息时为 8.928／3.537 秒。含确认和发布的每稿中位数分别为 35.331／28.337 秒和 34.901／26.099 秒。两模型此前在较短的五段对照中都改对 4 处错误中的 2 处，Discovery 在那组更快。当前结果不足以支持替换现有改稿模型。 [本轮日志](/data1/maxw/astro-dra-artifacts/discoveryrsi-paired-review-Tv6QiqtX/paired.log) · [逐项检查组日志](/data1/maxw/astro-dra-artifacts/discoveryrsi-paired-review-Tv6QiqtX/checked.log)

另将同一条已有 06 改稿交给确认器。开启现有逐属性确认并在提示中要求将方法和样本数作为完整关系核对，正确区分三组样本的原候选由原流程 0／2、开关对照 1／2 提升到 3／3。固定错误的 Qwen 候选则存在同一提示、种子复跑仍有一次通过一次拒绝的情况。另一次从完整原稿开始仅有四次审读额度时，虽已提供正文，87.985 秒内仍未改正 06 错句。更精确地标出样本重叠关系后，手工核实的候选可通过确认，自动流程仍未稳定产出这一表述。提示试验留在隔离工作树，主线仅记录对照。 [精确候选的发布稿](/data1/maxw/astro-dra-artifacts/repair-scope-confirmation-rAODKjck/published-precise-overlap/xenium/relationships/137/report.md:28) · [相同确认请求的首次结果](/data1/maxw/astro-dra-artifacts/discoveryrsi-paired-review-Tv6QiqtX/paired/xenium/qwen/137/result.json) · [同种子复跑](/data1/maxw/astro-dra-artifacts/discoveryrsi-paired-review-Tv6QiqtX/qwen-frozen-confirm/xenium/relationships/137/result.json) · [完整审读回放](/data1/maxw/astro-dra-artifacts/repair-scope-confirmation-rAODKjck/bounded-profile/xenium-body/4/result.json)

窗格 1.1 独立复核 16 份回放。Puno 的 Methods 明确区分孕期随身实测和婴儿期三次间接暴露估计，两个模型通过的表格均让读者可能把后者理解为直接实测。Puno 导语也保留了原稿的错误归属。06 的一份通过回执在逐项字段中已标出替换表述的样本归属矛盾，总体支持判定仍为真。这些回执证明，应用次数不能代替逐条事实核对。 [独立审计](/data1/maxw/astro-dra-artifacts/discoveryrsi-paired-review-Tv6QiqtX/independent-audit.md) · [Puno 原文](/data1/maxw/astro-dra-artifacts/registration-evidence-comparison-uuo172bH/6-article.json) · [06 确认回执](/data1/maxw/astro-dra-artifacts/discoveryrsi-paired-review-Tv6QiqtX/paired/xenium/qwen/137/02-repair_validation.reply.txt)

### 2026-12-08 · 确认回执内的矛盾不能授权改稿

06 的真实确认回执在逐项字段明确否定「23 份样本同时用于单核与空间分析」，汇总仍批准了这条改稿。程序只读了汇总字段。改为沿用现有内部一致性检查，对没有一致批准的候选保留原稿和待核回执，同批有一致批准的其他候选照常处理。默认调用数和确认提示保持原样。安装版新增回归先在原代码复现错误，再在候选通过。相关测试由 417 项通过增至 418 项通过。 [错误回执](/data1/maxw/astro-dra-artifacts/discoveryrsi-paired-review-Tv6QiqtX/paired/xenium/qwen/137/02-repair_validation.reply.txt) · [失败回执](/data1/maxw/astro-dra-artifacts/confirmation-protocol-nmfk4Gj5/before-patch-regression-detail.log) · [安装测试](/data1/maxw/astro-dra-artifacts/confirmation-protocol-nmfk4Gj5/installed-tests.log)

固定相同稿件、证据、确认请求和原始确认回包，走安装版确认及发布。06 的矛盾候选从应用一次变为待核；单核 23、Visium 12 份分析、Xenium 4 份与重叠范围均独立核实的候选仍应用，24 条书目完整。05 将血管原句归错研究的修订及独立积雪题区分随机与时间切分的修订在两臂均成功，发布稿分别逐字相同。Puno 同批的 HAPIN 正确标题继续生效，仍声称没有浓度的整行替换待核，旧表格需继续纠正。另一份 Puno 的汇总和逐项结论一致错误，本改动无法识别。 [六组差异与回执](/data1/maxw/astro-dra-artifacts/confirmation-protocol-nmfk4Gj5/paired-summary.json) · [06 精确终稿](/data1/maxw/astro-dra-artifacts/confirmation-protocol-nmfk4Gj5/recorded/candidate/xenium-correct-repair/report.md:28) · [Puno 标题与表格](/data1/maxw/astro-dra-artifacts/confirmation-protocol-nmfk4Gj5/recorded/candidate/puno-conflicting-batch/report.md:41) · [脑转移研究原文](https://pmc.ncbi.nlm.nih.gov/articles/PMC13523839/)

另外用同一 DeepSeek 运行五个新确认请求。五份新回包各由两版处理一次，两版发布结果均逐字相同。真实确认用时 0.764–26.703 秒，3,966–29,651 tokens，每题一次。对 428 份可解析的历史确认归档复查，找到 5 份逐项与汇总矛盾的回执，涉及 06 和独立 Puno。另有 21 份无法解析或读取，此档案扫描不能估算在线发生率。 [实时确认和配对回放](/data1/maxw/astro-dra-artifacts/confirmation-protocol-nmfk4Gj5/paired-summary.json) · [归档核查](/data1/maxw/astro-dra-artifacts/confirmation-protocol-nmfk4Gj5/archive-audit.json)

Puno 进一步逆查到，规划阶段已经认出论文属于 HAPIN 并请求核对测量方法，登记阶段没选中正文，写作前补读返回全文不可用。资格核查以摘要判定符合所需方法，实际写作者也只见摘要，首次写作就出现 GRAPHS 错归和婴儿期估计被当成实测。原刊同一 Methods 段提供两项关键证据。现有规则只允许写后审读首次补取登记时跳过的正文。已保留记录以便独立验证写作前的取文交接。 [独立交接审计](/data1/maxw/astro-dra-artifacts/confirmation-protocol-nmfk4Gj5/puno-handoff-audit.md) · [Puno 原文 Methods](https://pmc.ncbi.nlm.nih.gov/articles/PMC12873588/)

### 2026-12-08 · 写作前定向补读的对照试验

隔离候选让已经选中的写作前补读目标，在登记阶段被跳过且未尝试取正文时沿用原有的首次补取路径。没有扩大八篇补读目标的上限。Puno 固定原任务的目标重放真实网络取文，基线未向这七个被跳过的目标发请求。候选在 19.815 秒取得七篇正文，Puno 经 NCBI EFetch 取回 109,283 字节。该对照只测取文和确定性摘录。取得正文的目标可交还既有选段、阅读和资格核查。 [取文基线](/data1/maxw/astro-dra-artifacts/prewrite-registered-gap-7gZL9ty6/live-acquisition/puno/baseline/acquisition.json) · [取文候选](/data1/maxw/astro-dra-artifacts/prewrite-registered-gap-7gZL9ty6/live-acquisition/puno/candidate/acquisition.json)

固定来源的完整写作对照只提供已归档的同一篇 Puno 正文，保留原任务八个补读目标并冻结规划回包，两版使用同一 DeepSeek 和写作预算。候选的写作请求看到原刊 Methods 和表 2。候选明示 HAPIN 儿童随访的归属，补对随机化后孕期个体 PM2.5 几何均值及区间，也在限制段写出婴儿期为间接估计。一条方法句仍让读者把母体的随身仪器用于婴儿期，且两个聚焦审读都未修订该句。基线／候选分别 74.866／87.604 秒，8／12 次实时模型调用，93,222／137,582 tokens，各有 9 条参考文献。 [Puno 基线](/data1/maxw/astro-dra-artifacts/prewrite-registered-gap-7gZL9ty6/runs/puno/baseline/report.md:17) · [Puno 补读候选](/data1/maxw/astro-dra-artifacts/prewrite-registered-gap-7gZL9ty6/runs/puno/candidate/report.md:22) · [方法审读](/data1/maxw/astro-dra-artifacts/prewrite-registered-gap-7gZL9ty6/puno-method-review) · [安装试验](/data1/maxw/astro-dra-artifacts/prewrite-registered-gap-7gZL9ty6/prewrite-installed-tests.log)

05 另用真实原题中 Jalkanen 的同一段候选和来源做单篇回放。源文来自 NCBI。当两臂只提供这一条文献时，基线只能据摘要写平台、样本量待核，候选准确补上 Visium、36 份空间样本和 61,560 个 spot、34 份单核样本和 255,273 个细胞核，保留相同引用和已有的脂肪库结论。基线／候选用时 38.046／71.518 秒，3／6 次实时模型调用，20,225／76,236 tokens。05 整篇对照在这一记录提交时仍运行，初始分批为 7／9 个。现有结果支持局部证据交接，尚未证明整篇事实错误减少及成本可接受，补读代码暂留隔离候选。 [05 原刊方法](https://pmc.ncbi.nlm.nih.gov/articles/PMC12989110/pdf/#page=11) · [05 单篇基线](/data1/maxw/astro-dra-artifacts/prewrite-registered-gap-7gZL9ty6/focused/adipose/baseline/report.md:17) · [05 单篇候选](/data1/maxw/astro-dra-artifacts/prewrite-registered-gap-7gZL9ty6/focused/adipose/candidate/report.md:21) · [整篇运行基线](/data1/maxw/astro-dra-artifacts/prewrite-registered-gap-7gZL9ty6/05-baseline.log) · [整篇运行候选](/data1/maxw/astro-dra-artifacts/prewrite-registered-gap-7gZL9ty6/05-candidate.log)

### 2026-12-08 · 写作笔记沿用未用完的原文摘录额度

Puno 回放的读文模型已经选中作者描述婴儿期用微环境与活动时间间接估计的 399 字符原句。组内已接受 1,971 字符，原额度为 2,210，导致该原句离开写作笔记；全部组共用 11,303／24,000 字符，尚有较大余量。原正文虽在写作资料中，笔记却只保留了并列孕期与婴儿期测量的句子和其他限定。每组仍先保留按原额度接纳的内容，再用前面组未用额度接回同一次回复里可逐字定位的原句。各组请求额度和全篇摘录上限保持原样。 [选择与拒绝回执](/data1/maxw/astro-dra-artifacts/review-relation-scope-DSYsJEPy/note-reuse-final/puno/pair.json) · [补回的原文及位置](/data1/maxw/astro-dra-artifacts/review-relation-scope-DSYsJEPy/note-reuse-final/puno/added.json) · [原文 Methods](https://pmc.ncbi.nlm.nih.gov/articles/PMC12873588/)

用相同 DeepSeek V4.1 Flash、来源、输出预算和两个种子，固定读文回包后只比较写作可见笔记。标准模型基线两次均把孕期和婴儿期合写成三次个人测量。补回原句后，一份明确区分孕妇随身测量与婴儿期的间接估计，另一份仅报告用户问到的孕期测量。两对均保留 HAPIN 随访归属、孕期 18.4／39 μg/m³ 和原有九条引用。补读版新增的「每个地点 800 人」混用了地点与国家口径；原试验按四个国家研究中心各招募约 800 名孕妇，各国家可有多个站点。单次写作基线 24.192–26.385 秒，候选 20.010–28.011 秒。 [基线混合方法](/data1/maxw/astro-dra-artifacts/review-relation-scope-DSYsJEPy/note-reuse-standard/puno/before/41/report.md:64) · [明确区分的方法](/data1/maxw/astro-dra-artifacts/review-relation-scope-DSYsJEPy/note-reuse-standard/puno/after/41/report.md:21) · [只报告孕期的候选](/data1/maxw/astro-dra-artifacts/review-relation-scope-DSYsJEPy/note-reuse-standard/puno/after/137/report.md:61) · [试验注册](https://clinicaltrials.gov/study/NCT02944682)

06 改写题固定第一批读文回包和原有写作材料，保留全部已接纳原句，并补回 8 条已定位原文，包括 IBD 多平台比较的适用限制和同片空间代谢方法学的小样本限制。两对发布保留同一组 17 条书目，方法学条目仍保留小鼠脑和人胶质瘤样本的区别。新增摘录没有让写作者稳定转述每条限制。两臂写作分别用 26.645–27.054 和 17.134–25.006 秒，以及 58,816–58,868 和 59,360–59,385 tokens。05 单篇及 06 另一组控制没有新增笔记，重建的写作笔记保持原样。安装版通过 419 项测试，新回归覆盖长原句不能挤掉本组原先通过的短原句。 [06 读文补回](/data1/maxw/astro-dra-artifacts/review-relation-scope-DSYsJEPy/note-reuse-archived/xenium-paraphrase/added.json) · [06 候选](/data1/maxw/astro-dra-artifacts/review-relation-scope-DSYsJEPy/note-reuse-archived/xenium-paraphrase/after/41/report.md:25) · [固定输入验证](/data1/maxw/astro-dra-artifacts/review-relation-scope-DSYsJEPy/notes-verify-final.log) · [安装测试](/data1/maxw/astro-dra-artifacts/review-relation-scope-DSYsJEPy/tests-final.log)

另一组仅替换审读中独立核对数字和范围的说明。两版在 Puno、06 两种子和独立积雪题仍将错误绑定判为支持，候选还漏掉了基线识别的 05 错引。该提示实验已放弃。 [同输入审读回执](/data1/maxw/astro-dra-artifacts/review-relation-scope-DSYsJEPy/compare.log) · [关系事实判定研究](https://aclanthology.org/2026.emnlp-main.289/)

### 2026-12-08 · 05 整篇补读试验结束

同题、相同源记录快照、规划回包、DeepSeek 与输出上限。候选取回两个归档正文，基线不补取。七批基线耗时 1,120.033 秒、141 次实时模型调用、1,971,600 tokens，参考文献 47 条。九批候选耗时 1,373.386 秒、191 次实时模型调用、2,588,410 tokens，参考文献 48 条。两份均有写作截断，基线／候选的资格回包截断 34／39 次。候选增加 253.353 秒、50 次模型调用与 616,810 tokens。该对照以归档正文替代网络取文，所计时长不含真实网络下载。 [基线回执](/data1/maxw/astro-dra-artifacts/prewrite-registered-gap-7gZL9ty6/runs/adipose/baseline/result.json) · [候选回执](/data1/maxw/astro-dra-artifacts/prewrite-registered-gap-7gZL9ty6/runs/adipose/candidate/result.json)

逐句核查确认，候选第 121 与 316 行补对了 Jalkanen 的 Visium、36 份空间样本与 61,560 个 spot。第 451 行又称该来源的具体平台尚未取得。最后一批的实际写作请求已经包含作者的 Visium 方法原句，所以后段错误发生在转述，继续取文无法补齐这个缺口。第 11 行将论文计入时间窗，随即又说明该文发表早于窗口。第 15 行引入 IF ≥20 分组，原题只有越高越好。回查原任务计划发现，两个带 IF>20 的自由文本 eligibility 条目仅绑定了用户关于脂肪样本的原话。引文逐字存在校验没有验证阈值是否来自引文。结构化取数设定没有最低分。同时，候选也保留了对结直肠癌研究证据范围的限定，脂肪是多区室之一。鉴于整篇仍有矛盾且成本提高，撤回隔离补读取文的代码与测试并保存补丁。 [正确方法段](/data1/maxw/astro-dra-artifacts/prewrite-registered-gap-7gZL9ty6/runs/adipose/candidate/report.md:121) · [报告末段](/data1/maxw/astro-dra-artifacts/prewrite-registered-gap-7gZL9ty6/runs/adipose/candidate/report.md:451) · [末批实际写作请求](/data1/maxw/astro-dra-artifacts/prewrite-registered-gap-7gZL9ty6/runs/adipose/candidate/192-writer.prompt.txt) · [原刊方法](https://pmc.ncbi.nlm.nih.gov/articles/PMC12989110/pdf/#page=11) · [时间窗条目的正式题录](https://pubmed.ncbi.nlm.nih.gov/36922516/) · [归档补丁](/data1/maxw/astro-dra-artifacts/prewrite-registered-gap-7gZL9ty6/prewrite-gap-experiment.patch)

### 2026-12-08 · 排序偏好被误写成影响因子门槛

05 原题只要求影响因子越高越好。真实规划将两条 IF>20 条件绑定到只描述主题的用户引文，旧草稿又用 IF ≥20 为候选分组。校验资格条件时，有新添期刊指标数字的表述回落为对应的用户原话。若结构化请求只有排名或展示，写作前将以该指标门槛开头的草稿列表项作为来源线索，保留原引用编号和回执。检索结果、原文、日期窗和结构化硬门槛仍通过原有流程，无新增模型调用。较宽的数字校验在对照中弱化了日期范围，单改写作提示也无法稳定阻止门槛回流，这两种方案均撤回。 [原始写作输入](/data1/maxw/astro-dra-artifacts/metric-intent-PJKLuMJ0/installed-pairs/05/baseline/10-writer.prompt.txt:137) · [候选写作输入](/data1/maxw/astro-dra-artifacts/metric-intent-PJKLuMJ0/installed-pairs/05/candidate/10-writer.prompt.txt:137)

固定实际首批请求、来源、DeepSeek 和两个种子，仅更换资格条目与草稿来源线索。两份基线均复述 IF≥20，两份候选均没有该门槛，继续按影响因子降序并保留精确日期窗。Jalkanen 的 Visium、36 份空间样本和 61,560 个 spot 仍在两个候选里。基线两份分别用 37.906、43.827 秒，各 62,952 tokens，参考文献 14、17 条。候选分别用 36.615、36.608 秒，各 62,793 tokens，参考文献均为 17 条。四份都是首批回放，且都触及 4,096-token 写作上限。 [基线](/data1/maxw/astro-dra-artifacts/metric-intent-PJKLuMJ0/reports/05-original/baseline) · [候选](/data1/maxw/astro-dra-artifacts/metric-intent-PJKLuMJ0/reports-draft-bound/05-original/candidate) · [Jalkanen 原刊](https://pmc.ncbi.nlm.nih.gov/articles/PMC12989110/pdf/#page=11)

另从安装版资格入口走到发布，冻结同一首批来源和草稿，保留真实读文、资格审查和写作。05 基线在补查建议复述 IF>20，候选无此数值门槛，主表含 IF 9.3 和 8.2 的期刊。两臂均 10 次调用和 17 条书目，分别 181.175／173.454 秒及 181,595／176,315 tokens。候选仍将 2023 年 3 月 15 日发表的 Massier 等列入始于 2023 年 11 月 30 日的核心表，且未在核心表列出 Jalkanen 的具体平台。日期纳入与论文方法交接仍待核。 [05 基线](/data1/maxw/astro-dra-artifacts/metric-intent-PJKLuMJ0/installed-pairs/05/baseline/report.md:71) · [05 候选](/data1/maxw/astro-dra-artifacts/metric-intent-PJKLuMJ0/installed-pairs/05/candidate/report.md:19) · [Massier 出版记录](https://www.nature.com/articles/s41467-023-36983-2)

同样回放明确要求「影响因子10分以上」的 03，冻结的资格参数为 IF≥10，两臂计划一致，两份报告均保留原门槛、17 条书目，各用 16 次调用，115.846／136.737 秒，219,447／220,021 tokens。独立重跑的读文与写作仍出现组学平台判定差异。候选报告知道 Shen 等采用 Xenium，仍自行要求指定平台必须是主平台，并排除了该研究。原刊 Methods 确认该研究同时做了该题认可的 Xenium，仍需要单独修复平台资格。冻结原规划的 05 改写题和未提指标的独立 Puno 题在改动前后没有输入差异。另用真实指标回执确认，排名和展示保留同一组论文、排序有差异，明确门槛排除低于阈值的记录，无指标请求没有指标回执。安装版 423 项测试通过。 [03 两份报告](/data1/maxw/astro-dra-artifacts/metric-intent-PJKLuMJ0/installed-pairs/03) · [Shen 原文](https://pmc.ncbi.nlm.nih.gov/articles/PMC13710381/) · [真实回执核对](/data1/maxw/astro-dra-artifacts/metric-intent-PJKLuMJ0/metric-ledger.json) · [安装测试](/data1/maxw/astro-dra-artifacts/metric-intent-PJKLuMJ0/tests-final.log)

后续逆查把两个剩余错误定位到不同阶段。05 的原始计划把「最近3年的」记为 2023–2026 四个日历年，来源 [34] 有完整的 2023 Mar 15，资格只比较年份并把它保留为待核。写作者随后又把它算入更窄的日期窗。03 的来源 [28] 在两臂最终资格回执中都已确认，Xenium 的 7 份样本原句也进入了写作输入。其中一份成稿仍加上「必须是主平台」并排除该论文。 [05 资格回执](/data1/maxw/astro-dra-artifacts/metric-intent-PJKLuMJ0/installed-pairs/05/candidate/trace.jsonl) · [03 写作所见原句](/data1/maxw/astro-dra-artifacts/metric-intent-PJKLuMJ0/installed-pairs/03/candidate/16-writer.prompt.txt:1134) · [03 排除段](/data1/maxw/astro-dra-artifacts/metric-intent-PJKLuMJ0/installed-pairs/03/candidate/report.md:75)

### 2026-12-08 · 独立任务核对 DiscoveryRSI 的局部改稿

窗格 1.1 从原文复核城市温度题。在同一证据和相同输出额度下，关闭 thinking 的 DiscoveryRSI 和 Qwen 都正确移除「自行车论文使用了 293 城市卫星地表温度」的错引，保留自行车测得空气温度及原引用。两者也都保留了对照中原本正确的 Tacoma 结果。自行车句的局部改稿尚欠原题要求的定量结果。到本轮为止，城市样本的快慢随片段变化，06／Puno 的八组配对总时长均以 Qwen 较短。 [窗格独立核对](/data1/maxw/astro-dra-artifacts/discoveryrsi-paired-review-Tv6QiqtX/pane-verdict.md)

独立积雪遥感题固定同一份实际稿件与 1,584-token 局部请求，每个模型跑种子 41 和 137，关闭 thinking、预算 768 输出 tokens，统一由 DeepSeek 确认。四份改稿提议都正确区分了 70／30 随机划分、2014–2016／2017–2018 时间验证及 1996 年时间分割点。Discovery 两次生效，Qwen 一次生效。另一次 Qwen 的确认承认改稿有依据，但把原句也判为有依据并保留原句。四份发布稿均有 12 条参考文献。Discovery 改稿 9.527–9.540 秒，Qwen 3.890–5.113 秒，确认均约 4 秒。这个差异涉及确认阶段，同组的改稿提议均纠正了同一处事实错误。 [对比回执](/data1/maxw/astro-dra-artifacts/discoveryrsi-snow-8UxtgY8V/summary.json) · [随机划分原刊](https://www.sciencedirect.com/science/article/abs/pii/S0034425723002638) · [按年验证原刊](https://www.nature.com/articles/s41598-025-22347-x) · [固定时间分割原刊](https://pmc.ncbi.nlm.nih.gov/articles/PMC12944591/)

### 2026-12-08 · 窗口判定与写作中的论文纳入

窗格 1.1 逆查 05 的旧自然任务。首轮 PubMed 与 Europe PMC 已将「最近三年」放宽到 2023 年初，Massier 随后从沿用整年查询的子任务进入来源池。登记和写作均有原刊日期 2023-03-15。晚期有一次 Europe PMC 发送了正确的日级查询，归档缺主代理原始工具参数，无法确定其余回合如何表达相对日期。较新的真实 05 原题与改写采用同一精确日期窗，PubMed 和 Europe PMC 请求均带同一组日级边界，19 条和 7 条写作来源均未含 Massier。 [窗格审计](/data1/maxw/astro-dra-artifacts/metric-intent-PJKLuMJ0/05-date-pane-audit.md) · [Massier 原刊](https://www.nature.com/articles/s41467-023-36983-2) · [较新的两份完整运行](/data1/maxw/astro-dra-artifacts/quick-retrieval-decisions-l9crod99/live/q6)

冻结旧 05 真实来源，输入已验证的日级日期窗。资格正确排除 3 篇窗外文献，原写作回放仍把其中一篇计入主表。单独把日期判定交给写作者，固定两种子都保留这三篇作为背景。独立城市气温题的两份候选也把窗外记录单列，保留关键温差和出处。安装版晚置日期回放的主表却缩成 1 篇，两次同输入复验重复该现象，还把可核实 JIF 变成硬条件。旧计划共有 33 条资格条件，其中包含探索用的子主题，三批资格回包均截断。压缩为原话的单次回放取消了截断、保留了日期，但仍误将 JIF 可得性写作纳入条件，03 也仍误排除 Shen。日期提示及资格重组均保留为隔离试验。 [日期交接反例与复验](/data1/maxw/astro-dra-artifacts/confirmed-eligibility-writer-RmeinnkH/reports/05-final-input) · [独立城市报告](/data1/maxw/astro-dra-artifacts/confirmed-eligibility-writer-RmeinnkH/reports/urban-date/dated-final) · [资格重组回执](/data1/maxw/astro-dra-artifacts/confirmed-eligibility-writer-RmeinnkH/installed-pairs/05/grouped-user-quote) · [隔离补丁](/data1/maxw/astro-dra-artifacts/confirmed-eligibility-writer-RmeinnkH/date-handoff.patch)

03 的真实写作输入中，Shen 已通过资格核查，也含 7 份 Xenium 标本的原文。基线两次均误排除。四种隔离的写作改法均仅有一次将其纳入，其中一稿把 8 份耐药和 5 份配对初治误写成包含关系。拿掉其他候选并保留同一论文后，两次都正确纳入，并保留两组单细胞样本及 7 份 Xenium 的分组。全材料回放均为单次写作，20.333–36.429 秒、58,570–60,652 tokens。隔离试验同时改变了材料规模及待判断的论文数，当前只支持将错误定位为写作阶段。 [03 复验](/data1/maxw/astro-dra-artifacts/confirmed-eligibility-writer-RmeinnkH/audit.md) · [Shen 原刊](https://pmc.ncbi.nlm.nih.gov/articles/PMC13710381/)

### 2026-12-08 · PMC 原文时间戳保留发表日期

05 改写题的 Stansbury 等通过 PMC 全文路线取得原文，但书目没有日期。原刊 JATS 的电子发表属性为 `2023-10-09T12:00:00-0400`。已有识别器接受纯日期、月和年，把带时间的完整字段丢掉。用标准 ISO 解析保留出版方日历上的日期，后续仍用现有原刊身份绑定和日期边界判断。安装版复验用同一批真实 XML，无新增模型调用。Stansbury 从待核变为窗外。独立近视试验从四月待核细化到 2023-04-26，进入指定的四月末窗口。另一本刊的完整电子日期 2026-09-01 同样恢复，资格按测试窗正确排除。431 项测试通过，覆盖显式取文和登记取文、原记录日期优先、身份不一致及跨 UTC 午夜的时间偏移。 [JATS 属性规范](https://jats.nlm.nih.gov/publishing/tag-library/1.2/attribute/iso-8601-date.html) · [Stansbury 原刊](https://doi.org/10.1172/jci.insight.171701) · [独立近视原刊](https://jamanetwork.com/journals/jamanetworkopen/fullarticle/2804215) · [真实 XML 两臂回执](/data1/maxw/astro-dra-artifacts/confirmed-eligibility-writer-RmeinnkH/pmc-timestamps-candidate.json) · [安装回归](/data1/maxw/astro-dra-artifacts/metric-intent-PJKLuMJ0/candidate-consistent-installed.log)

固定 05 改写首批的研究问题、13 条原始来源、作者正文、模型及预算，再走安装版取文、资格、写作及发布。基线把 Stansbury 作为待定论文，候选以正确日期判为窗外，参考文献只减少该篇，其他 12 个引用均保留。分别用 67.145／69.688 秒，9／9 次模型调用，124,079／122,722 tokens。候选仍对预印本及缺失 JIF 的处理有所摇摆，这部分需要继续核查。 [基线报告](/data1/maxw/astro-dra-artifacts/confirmed-eligibility-writer-RmeinnkH/installed-pairs/05-stansbury/baseline/report.md:35) · [候选报告](/data1/maxw/astro-dra-artifacts/confirmed-eligibility-writer-RmeinnkH/installed-pairs/05-stansbury/candidate/report.md) · [两臂回执](/data1/maxw/astro-dra-artifacts/confirmed-eligibility-writer-RmeinnkH/installed-pairs/05-stansbury)

### 2026-12-08 · 审读判为内部不一致时保留已定位的原文反证

06 的 Space-map 报告将 Xenium 与 CODEX 写成联用构建健康肠道模型。论文的 Xenium 数据来自人结肠息肉，CODEX 数据来自健康十二指肠和乙状结肠。两次定点审读均指出了错误并逐字摘录反证，整体标签却是「内部不一致」，原流程因此未启动改稿。试过按章节补给审读更多可见正文，整组错误仍未发现，定点审读也将错句判为有支持。该取段试验撤回。 [作者原文](https://www.nature.com/articles/s41592-026-03310-8.pdf#page=2) · [较多来源正文的试验](/data1/maxw/astro-dra-artifacts/retained-review-context-25BqOeKs/review-candidate)

复用已有的局部改稿和确认。若审读明确建议修改，且指出的事实位于该条报告正文、反证能逐字定位到同一条主张引用的原文正文，才把该项交给改稿。标题、报告结构、未绑定引文和仅在书目元数据中出现的提示不能触发。扫描 141 条可解析的历史内部不一致回执，有 10 条重复的 Space-map 试验触发，另外 131 条保持原有处理，其中两条仅引用影响因子元数据。 [归档核对](/data1/maxw/astro-dra-artifacts/retained-review-context-25BqOeKs/internal-scan-final-candidate.json)

固定 06 的实际草稿、原刊证据、DeepSeek 及两份首轮审读回执。基线均保留误述，候选均通过改稿确认，发布稿各只改一行，保留同一篇引用、原 3.7 节及 30 张取样、20 张建模的说明。回放耗时由 1.46–1.50 秒变为 5.61–6.01 秒，首轮审读均从归档读出。候选新增现有改稿和确认各一次，合计每份 10,927–11,097 tokens。完整组的实时审读仍可能直接判错句为有支持，这轮验证的是已发现冲突之后的交接。 [基线发布稿](/data1/maxw/astro-dra-artifacts/retained-review-context-25BqOeKs/repair-baseline/platform-single-full-137/report.md:105) · [修复发布稿](/data1/maxw/astro-dra-artifacts/retained-review-context-25BqOeKs/publication-pair-after/platform-single-full-137/report.md:105)

独立积雪题保留同一份真实报告与论文证据，将捕获的原始审读回执有控制地改成同类标签，把已发现的训练与验证事实绑定到报告中的原句。两种子基线均保留将 70/30 随机切分写成时间分离的错误，候选均修复，且保留另外两篇的正确年份和三篇出处。积雪原始分组审读在两臂均能通过原路径改正。城市气温的正确报告在两臂发布时逐字一致。安装版 439 项测试通过。 [积雪对照](/data1/maxw/astro-dra-artifacts/retained-review-context-25BqOeKs/publication-pair-before/snow-full-137/report.md:70) · [积雪修复](/data1/maxw/astro-dra-artifacts/retained-review-context-25BqOeKs/publication-pair-after/snow-full-137/report.md:70) · [随机切分原文](https://www.sciencedirect.com/science/article/abs/pii/S0034425723002638) · [城市气温及自然分组对照](/data1/maxw/astro-dra-artifacts/retained-review-context-25BqOeKs/repair-baseline) · [安装测试](/data1/maxw/astro-dra-artifacts/retained-review-context-25BqOeKs/repair-candidate-consistent-installed.log)

### 2026-12-08 · 论文纳入条件从搜索计划传到成稿

窗格复核了 05 原题、改写及独立孕期试验的两轮原始工具参数。旧报告复放的 33 条条件含重复日期、平台许可、影响因子排序和探索分支。近期改写的第二次有效搜索仍用同一段用户引文新增「原始研究」条件。进一步检查同版本的真实请求，也出现把优先介绍高影响因子期刊解读成同行评审硬门槛的案例。11 月 30 日缺主代理的完整原始参数，无法逐条定位旧报告的规划写入。 [窗格溯源](/data1/maxw/astro-dra-artifacts/confirmed-eligibility-writer-RmeinnkH/audit-05-criterion-pane.md) · [原始工具参数和最小复现](/data1/maxw/astro-dra-artifacts/eligibility-evidence-H5DPFWig/planner-pane.md)

固定来源、DeepSeek 与两种子，增加「用作者实际执行的方法和样本支持资格」的说明。旧 05 两份基线均将 Keesling 等综述判为做过实验，新增说明后两份仍误判，且直接拿作者自称提供综述的句子作正面证据。近期原题、改写和独立试验回放也没有显示这个提示能稳定区分作者实际做过的实验与间接报道。20 次均正常结束，单次 4.687–13.774 秒、10,248–11,518 tokens。撤回该提示。 [回执](/data1/maxw/astro-dra-artifacts/eligibility-evidence-H5DPFWig/eligibility-pairs) · [综述全文](https://pmc.ncbi.nlm.nih.gov/articles/PMC12583788/)

把实际准入条件从首轮传给下一轮搜索的隔离回放中，原题一对由新增两条重复改写变为零，另一对均无新增。03 两对均由 5→9 变为 5→5，保留单细胞与空间转录组的联合要求、2026 年窗口和 IF 门槛。改写及独立孕期 PM₂.₅ 两题各两对均无条件增长，两臂仍返回搜索调用。8 对的中位数为 4.538／5.161 秒，总 tokens 为 49,857／53,130。原题、改写沿用真实 provider 请求，03 与独立题用真实消息和相同的归档工具定义重组。工具决策结果只支持减少重复登记，尚无自然运行的质量结论。 [固定两轮对照](/data1/maxw/astro-dra-artifacts/eligibility-evidence-H5DPFWig/state-pairs) · [初始与后续提示对照](/data1/maxw/astro-dra-artifacts/eligibility-evidence-H5DPFWig/planning-receipts.json)

另冻结旧 05 的原问题、17 条来源、原刊证据、日期窗、模型及预算。用近期 05 实际生成的联合科学条件替换四条原话分组条件，进入安装版读文、资格核查、写作和发布。两份基线都将同一综述纳入确认清单及合格数量；两份联合条件候选均将其留在背景，保留 Miranda 的腹部皮下 Xenium、Jalkanen 的五脂肪库 Visium 及 36 份、61,560 spots，并多纳入真正实施了指定分析的 Peters 和 Kohda。候选 137 又将 2023-03-15 的 Massier 算进核心表，虽然四份账本都正确排除了它。基线各 9 次调用，108.775–114.806 秒、146,372–147,847 tokens。候选也各 9 次，99.894–115.098 秒、144,300–147,256 tokens。本轮联合条件输入用于定位问题。 [四份报告及回执](/data1/maxw/astro-dra-artifacts/eligibility-evidence-H5DPFWig/report-pairs/05) · [Peters 作者数据](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE253199) · [Kohda 原刊](https://pmc.ncbi.nlm.nih.gov/articles/PMC12185969/) · [Massier 原刊](https://www.nature.com/articles/s41467-023-36983-2)

将已有的窗外日期判定放到各来源的日期旁，再回放相同写作请求。05 这次两份都把 Massier 留作背景。独立城市气温题中，一份仍把 2015 年 Assen 当成 2018–2024 年间唯一的配对气温研究，另一份在合格栏目内列入该研究，正文又注明其在窗外。四次均完成，20.400–36.415 秒、48,250–58,942 tokens。源内日期标注保留为隔离试验。试验发现的另一处纳入错误是把「影响因子排序」写成「必须有可核实影响因子」，该错误仍待核。 [日期对照](/data1/maxw/astro-dra-artifacts/eligibility-evidence-H5DPFWig/reports) · [Assen 出版记录](https://link.springer.com/article/10.1007/s10661-015-4943-2)

窗格逐条复核四份成稿。可确认的新增覆盖是五篇窗内正式原始论文及两篇已标明状态的预印本。候选 41 保留这七条。候选 137 除把 Massier 计入外，还漏了一篇已确认的预印本。Peters 的原刊与 GEO 共同确认 12 份髌下脂肪垫经 Visium CytAssist，成稿表中使用的 21 例和 82,924 个核属于单核队列，两个分母仍需明确区分。四稿将 SAA1/SAA2 富集归到 Jalkanen，原文还可进一步定位到横结肠脂肪垂。 [窗格逐篇核对](/data1/maxw/astro-dra-artifacts/eligibility-evidence-H5DPFWig/05-report-audit-pane.md) · [Peters 原刊](https://ard.bmj.com/content/early/2024/10/07/ard-2024-225928?versioned=true) · [Jalkanen 原刊](https://pmc.ncbi.nlm.nih.gov/articles/PMC12989110/)

### 2026-12-08 · 已登记条件回传的完整任务对照

基线和回传候选各跑 05 原题、05 改写、03 原题及独立孕期个人 PM₂.₅，共八份完成报告。两臂均使用 DeepSeek V4.1 Flash、三轮搜索、24 条来源登记上限及事实核对。每题的两臂首轮请求哈希一致，候选的两次后续请求均携带已登记条件。八份正文共 408 处链接与各自保存的书目编号、URL 一致，语义归属另逐句核对。 [实跑耗时、来源、调用与链接映射](/data1/maxw/astro-dra-artifacts/registered-plan-live-8TXSBhMi/live/natural-audit.json)

05 原题的资格条数为 3／2。候选在结论中把实际用主动脉瘤切片做 Visium HD 的研究移出核心列表，引用仍可用于相邻主题，资格回执却仍判该篇符合，并误确认三篇综述。两份改写均只有一条资格条件，也都把主动脉瘤研究计作直接使用脂肪样本的研究。八份实跑中，05 四份均未取得已知的 Miranda 和 Jalkanen 论文。03 的资格条数 12／4，候选保留联合组学、四类许可平台及原 IF 门槛，成稿纳入数量却由 2 降至 1。独立题两臂保住 Poriborton 三次直接暴露读数，但候选丢失 Puno 已支持的孕期数据，且两臂实际读到的全文不同。候选 440 项安装回归通过，规划回传保留在隔离版本。 [05 原题基线](/data1/maxw/astro-dra-artifacts/registered-plan-live-8TXSBhMi/live/baseline/original/output/report.md:21) · [05 原题候选](/data1/maxw/astro-dra-artifacts/registered-plan-live-8TXSBhMi/live/candidate/original/output/report.md:30) · [作者的主动脉瘤切片证据](https://www.biorxiv.org/content/10.64898/2026.10.13.758932v1.full) · [窗格独立题复核](/data1/maxw/astro-dra-artifacts/registered-plan-live-8TXSBhMi/independent-targets-pane.md)

### 2026-12-08 · PMC 预印本的取文范围保留为摘要

05 原题自然运行中，Dileepan 的 EFetch 正确返回摘要，PMC HTML 也明确标注其许可不提供存档全文。HTML 的通用正文判定却把长作者名单、摘要和许可说明拼成 2,707 字符的正文，取文提前报成功。识别 PMC 主文章区域内只有摘要和官方许可说明的记录，保留原摘要并让现有的其它合法全文路线继续工作。PMC 的预印本收录流程本身区分题录及全文。 [实际取文回执](/data1/maxw/astro-dra-artifacts/registered-plan-live-8TXSBhMi/live/candidate/original/output/traces) · [PMC 页面](https://pmc.ncbi.nlm.nih.gov/articles/PMC13778972/) · [NIH 预印本收录说明](https://pmc.ncbi.nlm.nih.gov/about/nihpreprints/)

冻结九张真实 PMC HTML，走同一个安装版取文入口。Dileepan 及独立的脑影像、慢性肾病队列、儿科分类研究由误报正文改为保留摘要。三张已有正确摘要判定的页面保持原摘要，两篇真实全文的解析哈希逐字一致。安装版 442 项回归通过，覆盖长作者名单引发误判、同页有 Methods 时完整保留以及普通出版社页。 [基线取文回执](/data1/maxw/astro-dra-artifacts/registered-plan-live-8TXSBhMi/archive-baseline.json) · [修复后取文回执](/data1/maxw/astro-dra-artifacts/registered-plan-live-8TXSBhMi/archive-candidate.json) · [安装回归](/data1/maxw/astro-dra-artifacts/registered-plan-live-8TXSBhMi/archive-candidate-consistent-installed.log)

对真实 05 原题和改写各用两个种子重放写作，固定问题、其余来源和快照，只用安装版重建该预印本的摘要视图。基线两份将该来源描述为较完整文本或全文节选，候选四份均没有这两种误述，其中两份明确标为摘要。四份候选均保留人网膜内脏脂肪、Visium HD 及正确引文。原题一个种子在开头声称无原始研究，后文仍保留此预印本及其确实做过的实验，因此纳入计数仍需修正。每臂四次写作，基线 16.183–25.076 秒、28,928–40,185 tokens，候选 12.122–22.672 秒、28,153–39,349 tokens。 [真实 05 写作回放及发布结果](/data1/maxw/astro-dra-artifacts/registered-plan-live-8TXSBhMi/archive-report-pairs)

独立证据题使用三篇有 PMC 明示预印本标注的真实记录，比较各自设计、队列、结果与读文范围。两臂两种子均保留三篇引用、脑影像的 645 对 645、CKD 队列的 3,588 人及儿科外部验证结果。基线写作者能从许可说明自行判断三篇仅摘要，修复后直接收到正确范围。两次独立基线为 10.682／11.960 秒、5,350／5,491 tokens，候选为 10.352／10.032 秒、4,587／4,552 tokens。 [四份独立报告](/data1/maxw/astro-dra-artifacts/registered-plan-live-8TXSBhMi/archive-independent-typed-pairs) · [脑影像原记录](https://pmc.ncbi.nlm.nih.gov/articles/PMC13086121/) · [肾病队列原记录](https://pmc.ncbi.nlm.nih.gov/articles/PMC11875325/) · [儿科分类原记录](https://pmc.ncbi.nlm.nih.gov/articles/PMC8845429/)

### 2026-12-08 · 原文已送审仍误读测量方式与分组数量

独立的 Puno 报告将孕妇佩戴监测设备和婴儿期三次暴露估计写进同一段，随后列出婴儿期的 18.3／28.5 μg/m³ 时也省略间接估算。引文指向正确的随访论文，作者方法分别交代孕妇随身监测、婴儿期根据多处微环境和母亲暴露估算，以及 2–3 岁子样本的直接监测。方法原句已进写作者材料。实跑计划含七组，四次审读均用于第一组。安装版用同一草稿、来源、DeepSeek、3,072 输出 tokens 和四次调用重放两次，固定已获取证据并关闭新增补读。两次都把第二组送审，但两次均在该组截断，终稿均未改正。耗时 90.461／91.305 秒，消耗 51,009／51,118 tokens。 [测试前实际终稿](/data1/maxw/astro-dra-artifacts/registered-plan-live-8TXSBhMi/live/baseline/independent-open/output/report.md:23) · [论文方法与结果](/data1/maxw/astro-dra-artifacts/registration-evidence-comparison-uuo172bH/6-article.json) · [正式题录](https://pubmed.ncbi.nlm.nih.gov/41657493/) · [完整报告审读回放](/data1/maxw/astro-dra-artifacts/relation-audit-nvhjEUzX/baseline-results/comparison.json)

用同一安装版单独审读该段和 05 Miranda 的「每组约 25,000 个细胞」。完整来源与人工仅保留有关原文段落各两种子。Puno 原文同段先概述三个暴露评估时间点，后明确婴儿为间接估算。模型引用了前者，却没把后者用于判定。Miranda 原刊将约 25,000 个细胞与每组 4 名参与者放在同一句，图 1a 明确每组计数的是人。两种证据布局、两种种子下，两项错误八次均被判支持，未进入改稿。Puno 用原文片段时消耗 8,324–8,402 tokens，用完整来源时消耗 16,495–16,655。05 两种布局分别消耗 5,163–5,188 和 6,561 tokens。两项各用一次调用，Puno 用时 11.543–13.161 秒，05 用时 4.859–5.635 秒。另用成稿中正确的孕期两臂暴露值和积雪气象站的 70/30 随机划分作对照，八次均判为支持并保留。积雪对照所需的一段原文已在可用材料中，没有依赖人工裁切。 [逐字引句、完整报告及开销](/data1/maxw/astro-dra-artifacts/relation-audit-nvhjEUzX/scope-results/comparison.json) · [两项正确对照](/data1/maxw/astro-dra-artifacts/relation-audit-nvhjEUzX/scope-controls/comparison.json) · [Miranda 原刊图 1a 与结果](https://pmc.ncbi.nlm.nih.gov/articles/PMC12367556/#Fig1)

候选只把审读 JSON 示例的总体状态从逐项证据前移到证据后，沿用同一模型、输入和输出限额。Puno、05 错误仍各两次判支持。积雪原稿的跨论文归纳错误可以修，基线两次都通过改稿和确认，候选两次中仅一次通过；基线用 38,234／38,478 tokens、13.363／15.506 秒，候选用 45,085／45,105 tokens、16.348／16.689 秒，均为三次调用。两项正确对照的候选四次保留。已撤回候选。现有证据将缺少审读机会与看见原文后误判分开，两处报告错误仍需解决。 [候选回放](/data1/maxw/astro-dra-artifacts/relation-audit-nvhjEUzX/ordered-status/comparison.json) · [积雪两份基线终稿](/data1/maxw/astro-dra-artifacts/relation-audit-nvhjEUzX/snow-complete-control) · [已撤回的补丁](/data1/maxw/astro-dra-artifacts/relation-audit-nvhjEUzX/rejected-status-order.patch)

### 2026-12-08 · 同篇工作簿与 Word 方法附件的定向审读

窗格 1.1 对 03 的两份自然成稿、审读回执及作者附件做了独立复核。两份报告以 Letter 标签否定 iMeta 这篇研究的性质。主文和作者方法确认作者实际做了单细胞与空间转录组，空间转录组使用 NATA Omni FFPE。因此原题排除结果正确，依据应是平台。另一篇 Cancer Discovery 的单细胞四类样本数 6／6／6／5 以及 Stereo-seq 的 10 名患者、10 份肝转移及 3 份原发肿瘤，都有各自的 Results／Methods 支持。 [逐项复核](/data1/maxw/astro-dra-artifacts/relation-audit-nvhjEUzX/03-letter-pane.md) · [iMeta 作者补充方法](https://pmc-oa-opendata.s3.amazonaws.com/PMC13839226.1/IMT2-9999-e70202-s002.docx) · [Cancer Discovery 原刊](https://aacrjournals.org/cancerdiscovery/article/doi/10.1158/2159-8290.CD-25-0820/787585/Senescent-Like-Neutrophils-Shape-Angiogenic)

这次 03 的实际定向补读已取得并保留同版 XLSX，Europe PMC 附件包请求超时。旧代码遇到混合附件时跳过 Word，Word 解析本身也要求有表格。试验让现有定向审读优先保留第一份工作簿，并允许伴随的 Word 临床或实验方法进入同一补读，沿用两份附件上限、网络预算和原文定位。原题固定同一实际初稿、来源和模型的两次局部审读，基线 0/2，候选 2/2 把有原文支持的 NATA 改入对应表格。表格仍有错误的 Letter 判断。另一组由同一完整写作请求补入同编号的作者附录做对照，也只有候选两份写出 NATA。使用冻结官方文件的组合回放，基线 24.487／29.152 秒、4 次调用、74,107／74,350 tokens；候选 29.359／28.347 秒、7 次调用、121,790／121,705 tokens，增加的三次为附件选段、局部改稿和确认。真实 2.80 MB 的 iMeta DOCX 下载在安装版 45 秒总预算内有一次超时，不能据此保证自然任务抓到它。 [原实跑的补读回执](/data1/maxw/astro-dra-artifacts/registered-plan-live-8TXSBhMi/live/candidate/03-original/output/traces/dra-retrieval-8txsbhmi-candidate-03-original/synthesis-a7e3bb9dfe884f2db662976a44d933f8/0071-review_targeted_reread.json.gz) · [原题真实模型回放](/data1/maxw/astro-dra-artifacts/relation-audit-nvhjEUzX/candidate-supplement-final) · [实时原件传输](/data1/maxw/astro-dra-artifacts/relation-audit-nvhjEUzX/network-supplement-imeta-candidate.json)

波士顿独立研究的同版 Word 方法说明确有 ArcGIS 处理、PCA 保留标准和两时点复用 2011 权重。写前直接扩用纯文字方法的候选补齐多项方法，却在报告的一处将 13 个指标全归为 ACS，原文另有两个 NLCD 指标。这一扩大改动已收回到定向事实审读。收窄后两份写前原始输入与基线逐字相同，单次调用，基线 6.299／6.413 秒、3,578／3,593 tokens，候选 7.401／7.653 秒、3,588／3,610 tokens。在同一波士顿实际稿的局部事实审读中，两臂各两次均保留原有内容。候选单次约 10.203／10.449 秒，基线约 9.782／9.783 秒。原刊同版的两份 Boston 附件用安装版正式传输在 10.934 秒内取回，含 109,860 字节的 S1 Methods。现有安装测试 443 项通过。 [窗格独立复核](/data1/maxw/astro-dra-artifacts/relation-audit-nvhjEUzX/boston-supplement-pane.md) · [收窄后的写作对照](/data1/maxw/astro-dra-artifacts/relation-audit-nvhjEUzX/candidate-boston-narrowed-writer) · [收窄后的审读对照](/data1/maxw/astro-dra-artifacts/relation-audit-nvhjEUzX/candidate-boston-review) · [官方附件传输](/data1/maxw/astro-dra-artifacts/relation-audit-nvhjEUzX/network-supplement-boston-candidate.json) · [安装测试](/data1/maxw/astro-dra-artifacts/relation-audit-nvhjEUzX/candidate-consistent-installed.log)

最终复验，收窄候选的两次原题审读请求与前一组候选逐字一致，SHA-256 均为 `76c692e74c9255684f2ddf31dee6554d72c23a5dd4c8a102dea2a7d7974ac80f`。两次却都判原句支持，已应用的 NATA 修订从 2/2 变为 0/2。03 改写两次候选都把 NATA 送入原生审读，但判为证据不足，未修成原句。把同一附件夹入完整冻结写作请求，可使改写两份报告写出 NATA，属于证据交接有效的定点观察。作者方法有时能改善平台归属，修订结果仍不稳定，Letter 与研究性质的误判仍开放。已撤回运行候选，只保留试验补丁、实际提示、来源和完整报告。 [原问法复验](/data1/maxw/astro-dra-artifacts/relation-audit-nvhjEUzX/candidate-imeta-narrowed) · [改写基线](/data1/maxw/astro-dra-artifacts/relation-audit-nvhjEUzX/baseline-imeta-narrowed) · [试验补丁](/data1/maxw/astro-dra-artifacts/relation-audit-nvhjEUzX/rejected-companion-methods.patch)

### 2026-12-08 · 资格判断须核对实际研究与方法测量对象

冻结真实 03 的问题、初稿、来源、模型和四次原生审读预算，从当前 `63beb3ed` 安装版重走材料选择、读文、资格、写作、审读和发布。Shen 等（PMID 42748914）的资格第 3、8 项都以常规 Visium 原句判不符。该资格请求实际已收到同篇 Xenium 7 份样本的 Methods 原句。成稿继承错判，排除段没进入四组原生审读。原刊 Figure 1C 与 STAR Methods 区分来自 8 人的 13 份单细胞样本（8 份耐药及 5 份初治），9 份 Visium 及另外 7 份 Xenium。原题允许指定平台之一或多个，作者确做一项允许的空间方法。此次错误最早见于资格判断。此前冻结报告的资格已通过、成稿另加主平台条件，证明也有发生在写作端的表现。 [当前完整合成](/data1/maxw/astro-dra-artifacts/writer-eligibility-binding-ZWhw6k4D/installed-pairs/03/main) · [所见资格请求](/data1/maxw/astro-dra-artifacts/writer-eligibility-binding-ZWhw6k4D/installed-pairs/03/main/14-task_eligibility.prompt.txt) · [作者原文及 Fig. 1C](https://pmc.ncbi.nlm.nih.gov/articles/PMC13710381/)

固定历史写作请求，把已有资格状态或资格原句贴到对应来源块，两种写法都只在两次中一次纳入 Shen。状态臂的一次漏掉整篇，证据臂的一次把 Shen 及已确认的 Shi 又写成待定。一稿同时破坏了用户所要求的 IF 顺序。所有原题回放均一次写作调用，58,751–61,595 tokens，16.700–29.212 秒。另用归档初稿经原生审读局部验证，将整项纳入决定当作单独断言检查。基线两次都未识别核心误排，候选两次识别，一次通过局部改稿确认，保留 8／5／7 三组口径。生效稿主文新增该篇，开头仍写四篇。两次改写输入的原生试验也未修正另一篇的 Letter 误判。两项隔离改动留在试验。 [原题及独立写作结果](/data1/maxw/astro-dra-artifacts/writer-eligibility-binding-ZWhw6k4D/reports) · [生效后摘要仍未同步的报告](/data1/maxw/astro-dra-artifacts/writer-eligibility-binding-ZWhw6k4D/review-decision-trial/original-single-full-137/report.md:3) · [四个原生回放](/data1/maxw/astro-dra-artifacts/writer-eligibility-binding-ZWhw6k4D/review-decision-trial)

窗格 1.1 独立追到布拉格实跑的反向错误。用户要求步行者携传感器测空气温度，并同篇用卫星资料。Květoňová 的步行者用手机录入主观热感觉评分，气温来自气象站，卫星产物是地表温度。资格拿步行及 GPS 原句作支持，成稿虽正确解释这些差别，仍把论文计为合格。同次任务正确排除自行车载仪器的 Ziter 作为对照。另一个独立孕期对照中，Poriborton 的主要结局是围产死亡率，个人 PM₂.₅ 是通过随身 MicroPEM 直接测量的次要结局，原报告和资格均正确保留。 [逐项核查、首错位置和原始资料](/data1/maxw/astro-dra-artifacts/writer-eligibility-binding-ZWhw6k4D/heldout-eligibility-pane.md) · [布拉格原刊](https://doi.org/10.1016/j.heliyon.2024.e36101) · [Poriborton 原刊](https://doi.org/10.1136/bmjgh-2025-020391) · [纳入与结局的区分](https://www.cochrane.org/authors/handbooks-and-manuals/handbook/current/chapter-03)

冻结同一次 03 资格请求，只在对应来源块复用已逐字核过的读文摘句。两份基线都以 Visium 排除，两份读文材料候选都引用 Xenium 原句支持平台条件。同一请求加一段关系核对指引时仅一份改正。独立布拉格两种阅读布局均复现错误，且复用读文摘句使两次都把 Puno 的出生后随访判为合格原试验，基线两次均将其与主试验区分。布拉格让模型写明实际测量后再给判断的一组回放，仅一次把错误的已确认改为待核。Poriborton 两臂始终保留其实际直接测量。 [同组资格回放](/data1/maxw/astro-dra-artifacts/writer-eligibility-binding-ZWhw6k4D/exact-screening-reader) · [独立逐篇资格与成稿](/data1/maxw/astro-dra-artifacts/writer-eligibility-binding-ZWhw6k4D/method-eligibility-reader) · [分开呈现事实与判断的反例](/data1/maxw/astro-dra-artifacts/writer-eligibility-binding-ZWhw6k4D/method-eligibility-basis)

完整 03 对照经当前安装入口运行，两臂输入哈希相同，均 20 次模型调用。基线 171.274 秒、294,084 tokens，读文材料候选 188.585 秒、290,804 tokens。候选的最终资格正确确认 Shen，终稿仍把该篇放在候选部分，这次理由变成了用户没有要求的癌种同质性。两臂都保留对应引文和候选中的样本数。四次原生审读都没有覆盖该篇的纳入结论。独立 Puno 的局部审读能发现原试验归类错误，基线和候选各两次都未通过局部修订。 [当前基线终稿](/data1/maxw/astro-dra-artifacts/writer-eligibility-binding-ZWhw6k4D/installed-pairs/03/main/report.md:102) · [完整候选终稿及用量](/data1/maxw/astro-dra-artifacts/writer-eligibility-binding-ZWhw6k4D/installed-pairs/03/reading-receipts) · [独立原生审读对照](/data1/maxw/astro-dra-artifacts/writer-eligibility-binding-ZWhw6k4D/heldout-native-candidate)

仅为现有资格调用启用同一 DeepSeek 的 1,024 思考 tokens，仍使用相同总输出限额。03 的一个完整回包正确保留 Shen，另一个触到长度上限。布拉格一个完整回包仍错误纳入，另一个截断后退为待核；同轮 Puno 有一次把正确的 Poriborton 降为待核。对照的两次无思考布拉格资格调用约 4.27 秒，有思考约 14.89／33.94 秒。此轮未证明资格修复可在完整报告和独立任务中同时成立，各候选保留为可复查的实验。 [有界思考的独立回放](/data1/maxw/astro-dra-artifacts/writer-eligibility-binding-ZWhw6k4D/method-eligibility-thinking) · [03 有界思考日志](/data1/maxw/astro-dra-artifacts/writer-eligibility-binding-ZWhw6k4D/exact-thinking.log)

### 2026-12-08 · 单一书目也保留实际引用的接收稿

SPRINT 真稿明确用接收稿表 2 核对两组人数 4,678／4,683、事件数 243／319 和年化发生率 1.65%／2.19%。发布前的来源有正式 DOI、非空接收稿正文和 PMC 取证地址。Quick 和详细报告原来只在多来源合并时保存接收稿的正文链接，单来源被直接跳过。两条入口现都沿用原有接收稿规则。固定同一稿件和来源重发，两个模式各 13 个正文引用从正式 DOI 恢复到取证的 PMC 地址，正式书目仍为一条，正文、数值与无链接视图逐字相同。该结果修复证据定位。 [原始报告](/data1/maxw/astro-dra-artifacts/jats-floating-tables-GrpdYF/9c03a632/output/report.md:12) · [PMC 接收稿](https://pmc.ncbi.nlm.nih.gov/articles/PMC4689591/) · [正式刊版](https://www.nejm.org/doi/full/10.1056/NEJMoa1511939) · [详细重发稿](/data1/maxw/astro-dra-artifacts/publication-alias-recheck-8HgzhnO8/candidate-publication-verified/sprint/detailed.md:12)

安装版固定回放共 15 个样本。其余 14 个样本逐文件一致，包括 06 原稿及改写、湿地研究的公开接收稿、会议摘要、索引镜像，以及保留独立 DOI 的预印本和重叠队列分析。SPRINT 详细发布和元数据验证约 0.038／0.040 秒，Quick 的有链接和无链接两次格式化合计约 0.010／0.010 秒。均无模型调用。扩大回归的基线 495 通过、10 失败，候选 496 通过、9 失败。两臂原有的九项失败相同，新测试仅在基线复现漏链。 [基线全部回放](/data1/maxw/astro-dra-artifacts/publication-alias-recheck-8HgzhnO8/baseline-publication-verified/comparison.json) · [候选全部回放](/data1/maxw/astro-dra-artifacts/publication-alias-recheck-8HgzhnO8/candidate-publication-verified/comparison.json) · [安装回归](/data1/maxw/astro-dra-artifacts/publication-alias-recheck-8HgzhnO8/installed-citation-qc-tests.log)

06 第 30 项原 [5] Springer 和 [6] ResearchGate 是同一刊文。ResearchGate 页面题录公开索引与 Springer、PubMed 一致。直接请求返回 403，以原完整落地页查询 OpenAlex 的 locations 也没有结果。保留同一组已核验书目回执重发，原 [5] 和 [6] 仍是两条。只补入原页明确给出的正式 DOI 和题名后，两个版本均合并这对，书目由 33 降到 32。实际改写题的 22 条书目保持稳定。自动取到 [6] 的同一发表记录证据仍待解决。窗格 1.1 独立确认了两个同一记录重复计数的案例，也核对了需要保留两条书目的预印本及期刊版、原试验及扩大分析。 [客户端证据复核](/data1/maxw/astro-dra-artifacts/researchgate-identity-88EZBRUP/audit.md) · [窗格审计](/data1/maxw/astro-dra-artifacts/publication-alias-recheck-8HgzhnO8/independent-alias-pane.md) · [Springer 原刊](https://link.springer.com/article/10.1186/s12859-025-06044-0) · [PubMed 正式题录](https://pubmed.ncbi.nlm.nih.gov/39833693/)

### 2026-12-08 · 把 Crossref 已登记的落地页交给写作

独立 EGU 任务的 DOI 入口和会议原页进入两个来源编号。原页自己列出正式题名和 DOI，Crossref 的登记项也给出同一落地地址。普通网页取得了正文与通用页面标题，写前 DOI 复核却没有保留 Crossref 返回的地址。现沿用该次复核，在落地地址精确匹配、当前来源没有稳定标识冲突、且题名或网页自身的引文能提供对应依据时，给该来源补全依据同一记录核实的题名和 DOI。既有来源编号、原文和位置均保留。该过程不发新请求。 [正式会议页](https://meetingorganizer.copernicus.org/EGU25/EGU25-1411.html) · [Crossref 登记回执](/data1/maxw/astro-dra-artifacts/conference-abstract-access-X8M45b5u/egu-abstract-crossref.json) · [字段语义](https://support.crossref.org/hc/en-us/articles/214002366-Adding-metadata-to-an-existing-record-resource-deposits)

六个真实来源回放中，EGU 两种发布入口的书目均由 3 条变 2 条。相同输入下两臂各重放一次登记请求，稿件正文逐字一致。另用同一 DeepSeek、预算和固定检索资料实际重写一次，两臂各一次写作调用，写到发布 15.376／14.824 秒，6,405／6,367 tokens。候选用一条书目引用 EGU 原页，保留 100 m VIIRS、9 km ERA5-Land、三种验证参照及原摘要未给结果的限定。部分句子仍显示相邻的同号引用。该轮冻结检索、选文和资格结论，因而测得的是取证交接及发布效果。 [基线重写稿](/data1/maxw/astro-dra-artifacts/verified-landing-identity-Gi5kfRsk/egu-baseline/report.md) · [候选重写稿](/data1/maxw/astro-dra-artifacts/verified-landing-identity-Gi5kfRsk/egu-candidate/report.md) · [用量与书目](/data1/maxw/astro-dra-artifacts/verified-landing-identity-Gi5kfRsk/egu-candidate/report-result.json)

其余五个回放的快报与详细成稿逐字一致。06 已获正式 PubMed 回执的 Janesick 双入口在当前基线已能合并，出版编号指向同一 DOI。客户原 PDF 的 ResearchGate 网址不在 Crossref 的正式落地地址中，该条仍待核。06 原题与改写各自两臂的实际写作请求逐字相同，改写两臂都用同一选文回退。独立任务保留不同 DOI 的预印本和期刊版，也保留样本重叠的两篇正式分析。安装回归候选 497 通过、9 失败，基线 496 通过、10 失败，新回归仅在基线失败，两臂原有九项失败相同。 [六例对照](/data1/maxw/astro-dra-artifacts/verified-landing-identity-Gi5kfRsk/final-results/comparison.json) · [安装回归](/data1/maxw/astro-dra-artifacts/verified-landing-identity-Gi5kfRsk/final-regressions.log)

### 2026-12-08 · 平台与样本关系的审读及确认回放

窗格 1.1 逐句定位了 06 Space-map 的错误。Xenium 在一个人结肠息肉中采集 30 张切片，取连续 20 张作最终模型。健康十二指肠和乙状结肠各自用 CODEX 建模。三项关系中的取样、实际建模分母和跨模态是否联用要分别核查。真实写作输入已经给出原篇配对句，同一稿前文也给出正确对应，后面的速查句才首次明确称联用。两个原生整组回包将这项联用子句判为支持，给出的原文却只确立了 CODEX 用于健康组织。独立积雪报告在单篇段落正确写 70／30 随机划分，在后面的综合句把它误归为时间切分。 [逐阶段核对](/data1/maxw/astro-dra-artifacts/clinical-clause-grounding-zGyds8pK/pane-clause-audit.md) · [Space-map 原刊](https://www.nature.com/articles/s41592-026-03310-8) · [独立积雪原稿](/data1/maxw/astro-dra-artifacts/relative-date-quote-check-tmHQUdj4/live/snow-base/output/report.md:70) · [随机划分的刊版](https://www.sciencedirect.com/science/article/pii/S0034425723002638)

冻结五组真实报告片段、原证据、DeepSeek 和种子，每臂十次组回放。让审读先选原句再判断整条关系，Space-map 明确联用错句两臂都为 0／2。积雪应用修订由 1／2 变为 2／2；05 膝关节论文的跨研究错引由 2／2 降到 0／2，原本正确的城市测点两个回包也从支持变为证据不足。提示撤回。只给现有审读调用 1,024 思考 tokens 的对照中，Space-map 两次整组仍无已确认修订，其中一次长回包截断并拆组，经过五次总调用、110.900 秒后仍被确认器拒绝。把同源两段逐字反证带给该确认器，两种子仍拒绝。保留普通与有界的原始回包、修订和终稿。 [普通对照](/data1/maxw/astro-dra-artifacts/clinical-clause-grounding-zGyds8pK/baseline-reviews) · [证据顺序试验](/data1/maxw/astro-dra-artifacts/clinical-clause-grounding-zGyds8pK/candidate-reviews) · [有界思考与拆分](/data1/maxw/astro-dra-artifacts/clinical-clause-grounding-zGyds8pK/bounded-reviews/platform-full-41/summary.json) · [分开引文的确认试验](/data1/maxw/astro-dra-artifacts/clinical-clause-grounding-zGyds8pK/confirmation-separated)

确认请求把同一主要来源的正文和元数据分别放在顶层与按来源列出的证据中。现只保留按来源列出的一份，原段、候选段、引文号、引用的其他论文及证据句原样保留。冻结首审和改稿回包，对 Space-map、05 和独立积雪做八组实际确认及发布。两臂五组应用、三组留待核验，每组报告逐字相同。确认输入合计从 83,168 到 61,316 tokens，减少 26.3%；实际确认耗时合计 12.47／13.29 秒。仍留存的 Space-map 联用误述需要继续处理。本轮安装回归候选 497 通过、9 失败，基线 496 通过、10 失败，两臂共有的九项失败相同。 [八组用量及报告对照](/data1/maxw/astro-dra-artifacts/clinical-clause-grounding-zGyds8pK/confirmation-comparison.json) · [安装回归](/data1/maxw/astro-dra-artifacts/clinical-clause-grounding-zGyds8pK/confirmation-regression.log)

### 2026-12-08 · 局部改稿保留同源的两段独立原文

06 的整组审读试过补入同一引文号的另一段报告正文，用已写对的实验范围提示核对作者原文。Space-map 联用句两臂都为 0／2。独立积雪的时序误写从 1／2 到 2／2，原本正确的随机划分段两臂都保留。05 膝关节错引从 2／2 到 1／2。把同样的报告上下文放到独立确认，八组应用结果一致。这一报告正文提示保留在隔离试验。 [对照汇总](/data1/maxw/astro-dra-artifacts/report-claim-consistency-OQoZNriw/comparison-summary.json) · [窗格独立核查](/data1/maxw/astro-dra-artifacts/report-claim-consistency-OQoZNriw/independent-peer-audit.md)

另一个实际断点发生在局部改稿。Space-map 的审读回包把两处作者文字用省略号写在一起，现有改稿器无法把它定位成连续原句，结果只收到关于息肉的较短摘录。现在沿用已经独立绑定的同源引文，只有在两段文字均可逐字定位、其中至少一段与已绑定摘录重叠且没有连续匹配时，才把两段作为独立摘录分配引用标记。保留来源 ID 与原始逐字文本，改稿与独立确认的次数相同。 [归档的原始审读与改稿](/data1/maxw/astro-dra-artifacts/clinical-clause-grounding-zGyds8pK/bounded-reviews/platform-full-41/summary.json) · [改动后的改稿证据](/data1/maxw/astro-dra-artifacts/report-claim-consistency-OQoZNriw/writer-runtime/platform-full-41/04-writer_revision.prompt.txt)

冻结真实审读回包，按同一 DeepSeek、原文和两个种子重放。从已有证据到发布，普通确认两臂都未通过 Space-map。确认限 1,024 思考 tokens 并留足 3,072 总输出时，基线 1／2 通过，生效句仅保留息肉；候选 2／2 通过，两个版本都逐项保留 Xenium 息肉、CODEX 健康十二指肠与乙状结肠、未测试跨模态对齐的限定。分别与原稿比对，仅第 105 行改变，原有 30 张采集与 20 张最终建模的正确段落不变，引用仍指向同篇。05 错引和独立积雪的有界确认均各两次通过。候选的确认调用实际耗时 9.973–10.177 秒，普通确认 0.897–0.955 秒。 [基线有界成稿](/data1/maxw/astro-dra-artifacts/report-claim-consistency-OQoZNriw/confirmation-thinking-base-3072/platform-full-41/report.md:105) · [修复版成稿](/data1/maxw/astro-dra-artifacts/report-claim-consistency-OQoZNriw/confirmation-thinking-3072/platform-full-41/report.md:105) · [Space-map 原刊](https://www.nature.com/articles/s41592-026-03310-8)

从真实整组审读开始的复测中，Space-map 仍为 0／2，当前主要断点仍是首次审读未稳定识别联用错句。阿姆斯特丹的同场地与跨场地比较也未通过修订，有界审读有一次指出了范围问题，PDF 断词使原句未定位。TTM2 原刊的随机 1,900 人、ITT 1,861 人、主要结局 1,850 人均在四份发布稿保留。运行时的思考配置保持原值。安装回归候选 498 通过、9 失败；基线 497 通过、10 失败，新回归仅在基线失败，共有九项失败相同。 [完整组回放](/data1/maxw/astro-dra-artifacts/report-claim-consistency-OQoZNriw/full-thinking) · [独立原刊与原句核查](/data1/maxw/astro-dra-artifacts/report-claim-consistency-OQoZNriw/independent-peer-audit.md) · [安装回归](/data1/maxw/astro-dra-artifacts/report-claim-consistency-OQoZNriw/installed-regression.log)

gpu30 上同一 DiscoveryRSI-27B 用原请求做局部改稿，关闭思考、与 DeepSeek 同为 1,024 输出 tokens。通过直接 SSH 请求测得六次改稿 8.449–13.769 秒，同请求的 DeepSeek 为 1.049–2.070 秒。交给同一普通 DeepSeek 确认，Discovery 应用 2／6、DeepSeek 3／6；改用同一有界确认则为 5／6、6／6。Discovery 两份 Space-map 建议均分清组织，一份 05 建议仍保留来自别篇的人血管主张。用 Discovery 独立确认 DeepSeek 的建议时，两次 Space-map 都判原句有支持，05 两次通过。本轮没有观察到替换后端带来的净改善。 [Discovery 直接调用及真实发布](/data1/maxw/astro-dra-artifacts/report-claim-consistency-OQoZNriw/discovery-direct) · [相同确认的对照稿](/data1/maxw/astro-dra-artifacts/report-claim-consistency-OQoZNriw/writer-discovery-direct-thinking) · [小鼠原刊](https://pmc.ncbi.nlm.nih.gov/articles/PMC12024688/)

### 2026-12-08 · 局部改稿恢复 PDF 行末断词

阿姆斯特丹原稿把 Klok 的比较概括成同一场地。作者方法记载同步测两个位置，表 5 第 19 行具体比较了 Thorbeckeplein 的树荫与 Rembrandtplein 的日照。首审回包把方法的三处原文用省略号放在一起，其中还原了 PDF 的行末断词。局部改稿原先未定位引句，因此没有收到反证。现沿用原文定位器，只在同一编号的 PDF 正文确定唯一连续位置、且原始字符全部在本次审读视图中时恢复。分开的引句各自绑定，数字、符号、来源编号和段落边界保留。 [作者 PDF](https://pure.hva.nl/ws/files/6282422/Klok2019_Article_AssessmentOfThermallyComfortab.pdf#page=8)

冻结真实首审回包，保留相同来源与 DeepSeek，重放局部改稿到发布。基线两次都因未定位而跳过改稿。普通确认候选两次都拒绝。确认试验给两臂相同的 1,024 思考 tokens 与 3,072 总输出上限，候选两次都补回了跨场地与测量时间的事实，原有 0.5、0.6、0.7、0.9 °C 数值均保留。小节标题和改后句开头仍残留同地点概括，整节只算部分改善。实际每轮用时约 12.07 秒，其中改稿约 1.02 秒、确认约 9.63 秒，均为现有预算内的调用。运行时思考配置维持原值。 [基线回放](/data1/maxw/astro-dra-artifacts/layout-bound-evidence-8FYBkkeq/pdf-baseline) · [候选成稿](/data1/maxw/astro-dra-artifacts/layout-bound-evidence-8FYBkkeq/pdf-layout/amsterdam-full-41/report.md:21) · [普通确认](/data1/maxw/astro-dra-artifacts/layout-bound-evidence-8FYBkkeq/pdf-ordinary)

窗格 1.1 找到独立 Naya 体重研究的真实引文。两臂均恢复原段并保留 27 种鸟、17 种哺乳动物；把 17 改成 71 的对照均被拒绝。独立 TTM2 回放使用真实原文和新发的原生审读请求，两种子发布稿逐字相同，保留随机 1,900、ITT 1,861、主要结局 1,850 三个分母。安装回归候选 514 通过、34 失败，基线 506 通过、42 失败，八个新用例在候选都通过，原有 34 项失败完全相同。 [窗格审计](/data1/maxw/astro-dra-artifacts/layout-bound-evidence-8FYBkkeq/independent-layout-audit.md) · [原句对照](/data1/maxw/astro-dra-artifacts/layout-bound-evidence-8FYBkkeq/ecology-quote-candidate.json) · [TTM2 成稿](/data1/maxw/astro-dra-artifacts/layout-bound-evidence-8FYBkkeq/ttm2-candidate/ttm2-full-41/report.md:18) · [回归日志](/data1/maxw/astro-dra-artifacts/layout-bound-evidence-8FYBkkeq/candidate-consistent-installed.log)

同一定位方法也曾试用于 05 的资格筛选。24 次归档资格检查覆盖原题和改写，75 条记录中仅 Jung 一项由待核变确认。使用同一批来源、DeepSeek、3,072 写作 tokens 输出预算做了两组成稿。基线两次均漏计 Jung，试验两次均纳入，并保留人内脏脂肪、两人加两人及 174 个 ROI。试验两次也把已排除的乳腺癌空间数据再分析计入合格表，并各漏掉一篇已确认论文，Jung 的日期字段仍有歧义。写作耗时基线 24.49、28.68 秒，试验 25.31、22.18 秒。资格改动撤出提交，保留对照报告和试验补丁。 [基线稿](/data1/maxw/astro-dra-artifacts/layout-bound-evidence-8FYBkkeq/jung-writer-baseline) · [试验稿](/data1/maxw/astro-dra-artifacts/layout-bound-evidence-8FYBkkeq/jung-writer-candidate) · [Jung 出版社方法](https://www.e-dmj.org/upload/pdf/dmj-2025-1028.pdf#page=3) · [被排除研究](https://pubmed.ncbi.nlm.nih.gov/43063791/) · [保留的补丁](/data1/maxw/astro-dra-artifacts/layout-bound-evidence-8FYBkkeq/eligibility-held-back.patch)

05 的后续隔离对照把已定位的反证和对应纳入条件也交给同一次写作调用。两份报告均纳入 Jung、保留原有八篇，并把乳腺癌再分析排除在合格清单外。每次多给 550 输入 tokens，写作 15.93 和 22.37 秒。一份仍把 7.5 的期刊排在 6.3 后，另一份在结论泄露重排前的来源编号，两份均保留 Jung 日期歧义。此提示只用于隔离试验，后续需核对独立任务。 [附资格反证的两份稿](/data1/maxw/astro-dra-artifacts/layout-bound-evidence-8FYBkkeq/jung-writer-criterion-receipts)

Klok 标题及正文是两条编号主张。此前冻结的首审组把标题作为上下文传入，编号只覆盖正文比较句；标题本身在前一个编号组。以相同证据重放标题所在的原分组，并另做标题与比较句同组的对照，两种设置中的四个标题判定均为 `supported`，原刊表 5 第 19 行都在提示里。让模型单独检查标题限定词，两次中一次识别冲突，但仅作为诊断；同一提示在独立 TTM2 报告的一次回放中删掉了表格里正确的 ITT 1,861。第二个试验让已证实的标题错误进入局部改稿，两个种子只有一次进入确认，确认器拒绝，两个标题都未修正，独立 TTM2 两份标题和正文均原样保留。两条提示均留在隔离对照。 [标题及正文逐项回执](/data1/maxw/astro-dra-artifacts/layout-bound-evidence-8FYBkkeq/heading-report-audit.json) · [表 5 原刊](https://pure.hva.nl/ws/files/6282422/Klok2019_Article_AssessmentOfThermallyComfortab.pdf#page=8)

### 2026-12-08 · 复测资格反证是否进入合格清单决定

重新使用当前 `main` 的资格写作指令，按同一份归档问题、原文、DeepSeek、3,072 输出 tokens 及两个种子重放 05 原题、05 改写、学校近视试验和城市实测题，从写作到发布共保存 26 份结束正常的报告。每题各臂原文哈希完全相同。基线、完整反证、紧凑反证三臂写作中位用时分别为 20.07、21.66、20.15 秒。这些时长只覆盖写作请求。另按 PaperQA2 的证据交接思路复用了资格核查已有的同源引句和判定，试验均沿用现有写作调用。 [PaperQA2 证据交接](https://arxiv.org/html/2409.13740v2#S2) · [26 份报告与调用回执](/data1/maxw/astro-dra-artifacts/eligibility-writer-receipts-20261208/writer-audit.json)

05 改写基线两稿都漏计 Jung，并把 Fu 的乳腺癌切片研究列为合格。核对期刊 PDF，Jung 对两名瘦者及两名肥胖合并糖尿病者的内脏脂肪 FFPE 样本做了 SLACS，共 174 个取样区域。PubMed 的 2026 年 4 月 22 日与作者 PDF 标作在线发表的 2026 年 10 月 27 日仍需区分。PDF 断词恢复单独试验的两稿都正确纳入 Jung，种子 41 的合格表保留九篇，种子 137 仍把乳腺癌切片和小鼠皮肤论文并入合格清单。资格回放 75 条记录仍只有 Jung 从待核改为确认，新增断词回归通过。 [作者 PDF 第三页](https://www.e-dmj.org/upload/pdf/dmj-2025-1028.pdf#page=3) · [PubMed 日期](https://pubmed.ncbi.nlm.nih.gov/42014051/) · [隔离成稿](/data1/maxw/astro-dra-artifacts/eligibility-writer-receipts-20261208/writing/pdf-only/05-paraphrase) · [资格回归](/data1/maxw/astro-dra-artifacts/eligibility-writer-receipts-20261208/trial-consistent-installed.log)

首个反证版本在近 200,000 字符的来源材料后只容纳两篇综述的核查引文，Fu 的反证未进入。紧凑格式去掉重复的条件文字，把原文所述的八张 ER 阳性乳腺癌组织切片送进两次写作，Fu 两次仍进入合格表。两份近视对照都能保留原报告的两组随机试验发病率，但首个反证版本分别省掉了 413 名受试者和 98 周随访的明确数字。城市题首个反证版本一次漏掉 1.9 °C 的原有估计。紧凑版本两题均保留这些值，05 的合格表仍有错。运行时代码保留在隔离树。 [Fu 原刊题录与图表](https://pubmed.ncbi.nlm.nih.gov/43063791/) · [小鼠皮肤实验原文](https://pmc.ncbi.nlm.nih.gov/articles/PMC11611235/) · [紧凑版实际交给写作者的反证](/data1/maxw/astro-dra-artifacts/eligibility-writer-receipts-20261208/writing/compact/05-paraphrase/41/input.json)

此前的原题资格账本已把 JOMES 综述判成确认，所附第一条证据本身写的是综述技术及应用，第二条描述其他研究用过的平台。用原批次实测一次，增加「只以本篇作者实施的实验或分析为据」的指令后仍误收该综述。05 改写的公开数据再分析正例在两臂均保留，独立近视却有试验方案从待核变成确认。故障先出现在资格模型读取书目与原始摘录的判断。已保留原始回包，试验指令未使用。 [JOMES 原刊](https://pmc.ncbi.nlm.nih.gov/articles/PMC12583788/) · [原题、改写与异题资格对照](/data1/maxw/astro-dra-artifacts/eligibility-writer-receipts-20261208/source-attribution) · [近视试验方案原刊](https://doi.org/10.1371/journal.pone.0312935)

### 2026-12-08 · 从论文内引文追查原始研究

窗格 1.1 核对了客户 01 第 05 项。原题历史运行的 Gong 预印本和最新改写的 Rönnberg 2023 正式论文都在 `task_evidence_gaps` 前拿到了局部引文 14 对应的 PMID 30344519。原题早期回包在子任务，改写回包已到领队。两次范围补查都只要求重读引用者，2018 年原刊没有独立登记。异题近视报告的 STORM 事后分析同样显式引用了主试验 PMID 35779695，档案中可见 DOI、PMID 和局部引文号，最终写作收到事后分析与综述，没有主试验。 [客户原题与改写的真实链路](/data1/maxw/astro-dra-artifacts/primary-reference-handoff-20261208/immune-peer-audit.md) · [近视链路回执](/data1/maxw/astro-dra-artifacts/eligibility-writer-receipts-20261208/independent-reference-flow.json)

沿 PaperQA2 的参考文献回溯思路做了三种选段回复对照。只给模型引用者段落，第一轮选了与所缺实验细节不相符的通用测序协议和 ROC 研究。要求找引用者实际采用的方法或研究设计后，01 定位到 Ravindran 原刊，近视仍选到 STORM 的设计与基线论文。依照现有选段及 JATS 引文标记批量查 PubMed，再展示被引论文的自身题名、摘要及引用者原句，两题均选到了目标原刊，01 同时多选一篇通用测序协议。此路径需验证候选预算与误取率后再进入运行时。 [PaperQA2 的文献回溯](https://arxiv.org/html/2409.13740v2#S8.SS1.SSS1) · [实际选段对照](/data1/maxw/astro-dra-artifacts/primary-reference-handoff-20261208/selection) · [作者原段与题录对照](/data1/maxw/astro-dra-artifacts/primary-reference-handoff-20261208/reference-cards)

另把两篇独立取回、已核 PMID 的原刊按新来源号交给现有写作与发布路径，保留其余来源和请求。共保存 26 份真模型回放。01 的 3,072 输出 tokens 对照中八份有六份触顶，改用两臂同为 6,144 后均正常结束。通过归档补查问题选段的两份 01 改写稿均交付了同篇的 CD45 阳性、CD117 高、FcεRI 阳性及 CD14 阴性条件，原题两份仍只交付了部分方法。改写两份又把三个供者各自分选群体的 RNA 测序与单细胞 cDNA 质量验证混写。近视用整题选段的两份稿都将 24.9%、20.6%、23.8% 的两年发病率分别绑到主试验对应组，改用局部补查问题选段后只有一份维持主试验归属。首段误将综述或事后分析列为原始试验，以及写作视图缺失组别分母的问题仍开放。两种试验均保留在隔离路径。 [逐稿引用、时长及用量](/data1/maxw/astro-dra-artifacts/primary-reference-handoff-20261208/report-audit.json) · [Ravindran 原刊 Fig. 2、Fig. 6 和 Table 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC6183502/) · [STORM 主试验 Table 1](https://www.aaojournal.org/article/S0161-6420%2822%2900483-3/fulltext)

限制每篇引用者只提一个候选的第二次试验，两组仍分别命中 PMID 30344519 和 35779695，未额外选择通用协议。带 3 条引文且只需核对本篇实测值的独立城市对照没有补取。额外选引文调用分别为 0.67、0.28、0.18 秒，输入为 9,579、2,821、1,215 tokens，未计 PubMed 请求和补取正文。成功说明作者原文、引文标记和题录联合能改进这两例的寻源，适用范围仍待真实端到端复测。 [限一个候选的两项结果](/data1/maxw/astro-dra-artifacts/primary-reference-handoff-20261208/reference-cards/lung-137/result.json) · [近视结果](/data1/maxw/astro-dra-artifacts/primary-reference-handoff-20261208/reference-cards/myopia-137/result.json) · [城市异题对照](/data1/maxw/astro-dra-artifacts/primary-reference-handoff-20261208/reference-cards/urban-own-137/result.json)

### 2026-12-08 · 原刊回溯接入补查后的报告对照

用真实归档任务的检索结果、补查问题和已读原文做四组配对。各组使用同一 DeepSeek、种子、检索快照和写作额度，经当前 DRA 资格核查、写作和发布，八份报告都正常结束。试验从待核问题对应的原文窗口读取带 PMID 的 JATS 引文，交叉核对引用位置，批量取得 PubMed 题录，再让一次有界调用选择值得独立登记的原刊。原刊和引用者各自保留来源号。初版的候选上限曾把原刊挤掉，改用问题和引句相关度选择后恢复。此次回放固定初次检索，使用归档 Quick 的写后审读关闭设置。 [八份报告和用量](/data1/maxw/astro-dra-artifacts/cited-primary-integration-20261208/reports) · [补查回执与题录快照](/data1/maxw/astro-dra-artifacts/cited-primary-integration-20261208/stage)

- 客户 01 原题及改写均自动登记 2018 年原刊 PMID 30344519。原题恢复 CD45 阳性、CD117 高表达、FcεRI 阳性及 CD14 阴性四项条件，却把三个供者各自分选群体的 RNA 测序写成单细胞 RNA 测序。原刊表 1 与图 6 的 cDNA 质控证据均已进入写作。更早的资格核查已用这两类摘录判定实施了单细胞测序。改写正文正确说明了群体测序和证据限度，但其门控列表遗漏 FcεRI。客户反馈第 05 项部分改善，仍有未决。 [原题发布稿](/data1/maxw/astro-dra-artifacts/cited-primary-integration-20261208/reports/01-original/candidate/41/report.md:54) · [改写发布稿](/data1/maxw/astro-dra-artifacts/cited-primary-integration-20261208/reports/01-paraphrase/candidate/41/report.md:81) · [原刊表 1 与图 6](https://www.frontiersin.org/journals/immunology/articles/10.3389/fimmu.2018.02193/full)
- 独立学校近视题自动登记 STORM 主试验和广州主试验。STORM 的两年发病率 24.9%、20.6%、23.8% 各自绑定正确组别。广州试验保留了 259/853 和 287/726。两臂首段都把 STORM 事后分析算作合格试验，候选正文则正确区分了事后分析和随机分组发病率。两臂都把电子眼保健提醒试验留待核。 [基线](/data1/maxw/astro-dra-artifacts/cited-primary-integration-20261208/reports/myopia/baseline/41/report.md) · [试验稿](/data1/maxw/astro-dra-artifacts/cited-primary-integration-20261208/reports/myopia/candidate/41/report.md) · [STORM 主试验](https://pubmed.ncbi.nlm.nih.gov/35779695/) · [事后分析](https://doi.org/10.1136/bjo-2025-327768)
- 城市实测题未新增论文，发布稿逐字相同。窗格 1.1 另以夜空亮度真实引文核对反例，卫星数据和裸眼观察数据应维持各自归属。后者仅做原刊核对。 [城市配对稿](/data1/maxw/astro-dra-artifacts/cited-primary-integration-20261208/reports/urban) · [窗格独立证据核对](/data1/maxw/astro-dra-artifacts/cited-primary-integration-20261208/independent-reference-control.md)

01 两稿各多两次调用与约 15,200、20,000 输入 tokens。近视多一次调用与约 29,100 输入 tokens，城市多一次选择调用与约 3,500 输入 tokens。两臂共用完全相同请求的缓存，计时可复查，不能用来估算从检索到发表的完整运行耗时。安装回归候选 517 通过、34 失败，基线 514 通过、37 失败。候选通过全部三个新用例，两臂原有 34 项失败相同。资格提示隔离试验仍误判两份 01 的原刊。因关键事实错误留存，运行时代码仅保存在试验补丁。 [候选回归](/data1/maxw/astro-dra-artifacts/cited-primary-integration-20261208/candidate-consistent-installed.log) · [基线回归](/data1/maxw/astro-dra-artifacts/cited-primary-integration-20261208/baseline-consistent-installed.log) · [资格回包](/data1/maxw/astro-dra-artifacts/cited-primary-integration-20261208/qualification-probe.log) · [补丁](/data1/maxw/astro-dra-artifacts/cited-primary-integration-20261208/runtime-trial.patch)

#### DiscoveryRSI 与 DeepSeek 的局部改稿

gpu30 的 DiscoveryRSI-27B 当前通过 vLLM 提供 8,192 tokens 上下文。取上述两份真实原稿中各一处争议句和紧邻的正确结论，两模型各跑两个种子。使用现有局部改稿与 DeepSeek 确认，输入文本、关闭思考的调用方式与 768 输出 tokens 上限配对。仅给范围更正和局部证据时，两个模型的四份建议各有 0 份获确认。增加事先从原刊核实的具体冲突，以及近视主试验本身的方法与结果后，各有 2／4 份获确认。两次 DiscoveryRSI 都把首段的 STORM 事后分析换成正确的上海主试验，保留三项试验。两次 DeepSeek 都移出了事后分析，但在该首段只保留另两项，上海主试验的正确结果仍在该句的对照正文。01 的四份建议均保留有误的「单细胞测序」标题。窗格 1.1 同时查出原稿的另一处过度表述，原刊表 1 的 GATA3 计数为 1、1、3，报告写成了不表达。 [相同局部证据](/data1/maxw/astro-dra-artifacts/cited-primary-integration-20261208/local-revision) · [增加具体冲突和主试验方法](/data1/maxw/astro-dra-artifacts/cited-primary-integration-20261208/targeted-revision) · [窗格独立复核](/data1/maxw/astro-dra-artifacts/cited-primary-integration-20261208/tmux-independent-scope.md)

定向改稿的实际调用中位数，DiscoveryRSI 9.95 秒，DeepSeek 1.07 秒，均仅计改稿请求。此次成功限定于人工确认了具体错误的局部回放，报告后续的纳入状态和全文一致性仍需另检。此前用现有服务实测，06 已归档的正式写作输入约 3.7 万 tokens，05 批量改稿请求超过服务上限并返回 HTTP 400。评估继续记录在仓库，生产模型配置未动。 [原始 API 上下文实测](/data1/maxw/astro-dra-artifacts/discoveryrsi-dra-comparison-W2jtpGs0/context-measurements.json) · [DiscoveryRSI 模型卡](https://huggingface.co/Gen-Verse/DiscoveryRSI-27B)

独立发现错误的试验每次只审核一处争议句，两模型使用同一批材料和 1,500 输出 tokens 上限。01 中 DeepSeek 两次判原句受支持。DiscoveryRSI 回包两次也判支持，其跨段拼接的引文被 DRA 保留为待核，均未识别测序标题错误。近视中 DeepSeek 两次判错引为矛盾，DiscoveryRSI 两次标为证据不足。单条审读的调用实测 DiscoveryRSI 为 81.36–90.34 秒，DeepSeek 为 6.72–7.43 秒，反映当前两套部署。较早一次并发审读中 DiscoveryRSI 请求触及 100 秒客户端超时，DeepSeek 的近视 JSON 触及当时的输出上限，均保留为截断／失败记录。 [单条原生审读](/data1/maxw/astro-dra-artifacts/cited-primary-integration-20261208/native-single) · [早期审读日志](/data1/maxw/astro-dra-artifacts/cited-primary-integration-20261208/model-review-pair.log)

### 2026-12-08 · 单独审读列表标签及保留原表两行

参考 VeriScore 把可核实命题和上下文一起交给审读器的做法，使用同一份归档研究原文、DeepSeek 和两个种子。两种试验分别把行首标签单独列为待核属性，以及把标签与第一条关联主张作为审读目标。01 原题的「单细胞测序」两个版本都未识别为错误。原题四项流式门控、独立 Tacoma 的 2.57 °C 空间变化在各臂保留。01 改写中的透明平台限度在两个试验各有一次被误判为待核。标签提示保留在隔离回放。 [VeriScore](https://aclanthology.org/2024.findings-emnlp.552/) · [原生审读与标签属性](/data1/maxw/astro-dra-artifacts/report-label-scope-20261208/runs) · [标签和第一条关联主张](/data1/maxw/astro-dra-artifacts/report-label-scope-20261208/focused) · [Ravindran 原刊](https://www.frontiersin.org/journals/immunology/articles/10.3389/fimmu.2018.02193/full)

窗格 1.1 对照城市实测题原刊。南京论文正文把两个样地地面写成大致相同，表 4 与另一个原文小节分别列明沥青和混凝土，正文的 0.76 也与表 4 的 0.86 不同。DRA 写作同时收到正文和表 4，仍在一处写成「同一种地面」。后续两次审读都指出矛盾，但用省略号复述了两行，现有精确引用校验只将可逐字定位的正文交给改稿。试验通过原有 Markdown 解析器核对两个唯一引句确实落在同一表，按原来源号把表头和两个原行分开保留。不同表或重复行仍拒绝恢复。 [窗格独立原文与位置](/data1/maxw/astro-dra-artifacts/report-label-scope-20261208/urban-audit.md) · [表 4 及正文](https://pmc.ncbi.nlm.nih.gov/articles/PMC10853255/#Tab4) · [表格恢复前后回执](/data1/maxw/astro-dra-artifacts/report-label-scope-20261208/table-runs)

仅恢复原表，两次确认均未应用。改稿和确认先核对同一比较中的正文与表格后，一份保持列表格式并修正，另一份保留旧句。在两臂都补入此前已采集、未进入原写作的明确材质段后，基线 0／2 应用，候选 2／2 应用。两份完整发布稿都把「相同」归为原文的表述，保留四块原温度、引用映射和原列表。一份改句同时列出表 4 的两种材质，另一份在下一句保留了两种材质，并在改句点明了冠层密度的正文与表格差异。改稿加确认各两次调用，基线约 1.88–1.92 秒，候选约 2.13–2.15 秒。候选每次多约 550 输入 tokens，耗时为冻结首审后的局部调用，未重跑初始检索。安装回归候选 517 通过、34 失败，基线 516 通过、35 失败，两臂已有的 34 项失败相同。运行时试验仍隔离，01 尚未解决。 [完整发布稿](/data1/maxw/astro-dra-artifacts/report-label-scope-20261208/publication) · [同步补全文后的基线](/data1/maxw/astro-dra-artifacts/report-label-scope-20261208/full-prose) · [候选回执](/data1/maxw/astro-dra-artifacts/report-label-scope-20261208/full-prose-candidate) · [安装回归](/data1/maxw/astro-dra-artifacts/report-label-scope-20261208/tree-consistent-installed.log) · [试验补丁](/data1/maxw/astro-dra-artifacts/report-label-scope-20261208/runtime-trial.patch)

### 2026-12-08 · 区分已实施的实验和适用范围，恢复机构库全文

01 两种问法的资格核查均已收到群体测序的原表及说明、单细胞 cDNA 质控小节和作者关于测序适用性的原句。上轮冻结回放将未完成的委派检索说明也放入了原始用户请求。生产代码本来将两者分开，本轮从原任务清单恢复用户原话后重放。两个种子下两种问法的基线仍将 2018 年 WEMP 判作完成单细胞测序。增加按实验单位和测量输出写依据的单次请求未能稳定改正。独立读文能把群体测序和建议用途分开，但把原文和读文记录交给核查后仍误收 WEMP。真实实施 Smart-seq2 的 2023 年论文及 STORM 主试验在独立读文对照中均保留。拆分复合条件的额外试验仍误收 WEMP 和 STORM 事后分析，并把 STORM 主试验判为待核。 [窗格 1.1 独立溯源](/data1/maxw/astro-dra-artifacts/eligibility-unit-binding-20261208/peer.md) · [仅原始用户请求](/data1/maxw/astro-dra-artifacts/eligibility-unit-binding-20261208/original-request) · [独立读文](/data1/maxw/astro-dra-artifacts/eligibility-unit-binding-20261208/study-only) · [拆分条件](/data1/maxw/astro-dra-artifacts/eligibility-unit-binding-20261208/parts)

同一批来源用冻结真实写作输入做 16 份发布回放。加读文记录的一份 01 原题触及 6,144 输出上限，同种子两臂用 8,192 重跑均正常结束。该种子的读文稿明确区分群体测序和单细胞质控，但其余稿的范围交付仍有遗漏，01 改写另有把真实 cDNA 质控一并归为计划的表述。近视一对把 STORM 主试验和事后分析正确分开，却将 Hu 2025 学校试验断言为非学校开展。城市对照保留基本设计和南京原温度。Tacoma 同时刻不同点的 2.57 °C 变化在两份基线均保留，读文稿保留一份。读文试验留在隔离回放。 [写作到发布](/data1/maxw/astro-dra-artifacts/eligibility-unit-binding-20261208/writer) · [同预算复跑](/data1/maxw/astro-dra-artifacts/eligibility-unit-binding-20261208/writer-long) · [Hu 原刊方法](https://ira.lib.polyu.edu.hk/bitstream/10397/114137/1/1-s2.0-S0161642025000041-main.pdf#page=2)

Hu 的正式 PDF 明确记载从一所小学招募、按班级随机及部分干预在校内实施。OpenAlex 当前给出香港理工大学的正式档案入口。该 HTTPS 页面把同站 PDF 声明为 HTTP，旧代码丢弃该链接。现仅在已用 HTTPS 打开的 DSpace 档案页，将同一主机的 HTTP 文件声明升为 HTTPS，沿用已有文件 DOI 与题名校验。真实题录、HTML、PDF 的归档传输回放从无全文变为提取到 50,282 字符。候选 515 通过、34 失败，基线 514 通过、35 失败。差异是新增的同站 HTTP 声明用例。 [正式档案](https://ira.lib.polyu.edu.hk/handle/10397/114137?mode=simple) · [基线请求](/data1/maxw/astro-dra-artifacts/eligibility-unit-binding-20261208/primary/repository-baseline.json) · [候选请求及提取原文](/data1/maxw/astro-dra-artifacts/eligibility-unit-binding-20261208/primary/repository-candidate.json) · [安装回归](/data1/maxw/astro-dra-artifacts/eligibility-unit-binding-20261208/tree-consistent-installed.log)

首次自动选段仍遗漏小学招募段。沿现有定向补读可将其送入两次资格核查，两次模型都返回两项条件受支持，但一条地理引语把 PDF 换行写成空格，当前逐字匹配丢弃整项，故两份正式渲染稿仍把该试验放在待核范围。此轮合并的是已独立验证的正式全文路线。资格核查和报告状态仍需完善。 [全文默认选段及成稿](/data1/maxw/astro-dra-artifacts/eligibility-unit-binding-20261208/hu-report) · [定向补读回执及成稿](/data1/maxw/astro-dra-artifacts/eligibility-unit-binding-20261208/hu-targeted)

### 2026-12-08 · 资格核查保留已见 PDF 原文的换行

复用既有 PDF 引文定位器，资格核查先用逐字匹配。逐字匹配失败时，仅对同一已取得 PDF、同一可见来源正文中的唯一引句恢复实际换行，保留原字符及来源块偏移。单词断字、标点、数值和字母必须与原文一致，跨段拼接或重复匹配拒收。读取位置时同时核对原 PDF 提取正文。沿用原有模型判定和调用预算。 [pypdf 的换行说明](https://pypdf.readthedocs.io/en/6.21.1/user/extract-text.html) · [实现](/data1/maxw/astro-dra-artifacts/eligibility-pdf-linewrap-20261208/candidate/local_deep_research/research_verify/task_eligibility.py)

Hu 2025 的学校招募与班级随机原句上轮已进入定向补读。两份已冻结模型回复的第二个地理引句均压平 PDF 换行，基线两次均待核，候选两次保留换行并核实两项条件。两份候选发布稿都纳入 Hu，保留 49 周发病率 13.3%、21.6%、27.8%，其中一份准确说明一所桓台小学。两份开头都仍把 STORM 的事后分析列入主试验，一份还把 Hu 的可用原文错标成仅摘要。 [Hu 原刊方法与结果](https://ira.lib.polyu.edu.hk/bitstream/10397/114137/1/1-s2.0-S0161642025000041-main.pdf#page=2) · [基线资格](/data1/maxw/astro-dra-artifacts/eligibility-pdf-linewrap-20261208/hu-baseline.json) · [恢复后的原文偏移](/data1/maxw/astro-dra-artifacts/eligibility-pdf-linewrap-20261208/hu-candidate.json) · [Hu 成稿对照](/data1/maxw/astro-dra-artifacts/eligibility-pdf-linewrap-20261208/reports/hu)

独立 HAPIN 题的两个候选稿把 Clasen 2022 的随机试验及直接测量列入原始试验，保留产前测量时点和 2.8 对 9.6 µg/m³ 的干预组、对照组数据。旧版宽松归一化曾将 Campbell 2024 的暴露因素分析误列为原始试验。此次限定实际 PDF 换行且逐字比对原引文的非空白字符，该条在两份冻结账本保持待核，两份发布稿也把它放在二次分析范围。 [Clasen 原刊](https://www.nejm.org/doi/10.1056/NEJMoa2206734) · [Campbell 原刊](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11171448/) · [独立稿件及用量](/data1/maxw/astro-dra-artifacts/eligibility-pdf-linewrap-20261208/reports/independent-after)

另对 279 条归档来源记录做同输入配对，只有已核实的 Clasen 原始试验从待核转为确认。05 原题及改写的资格账本未变。05 原题两个种子的发布稿使用字节相同的写作输入和同一回复，输出逐字相同。Jung 断字待核仍保留。安装回归候选 520 通过、34 失败，基线 519 通过、35 失败，原有 34 项失败相同。未修改 5001 配置。 [早期归档回放](/data1/maxw/astro-dra-artifacts/eligibility-pdf-linewrap-20261208/legacy-candidate.json) · [05 改写资格回放](/data1/maxw/astro-dra-artifacts/eligibility-pdf-linewrap-20261208/jung-candidate) · [额外 15 个任务快照](/data1/maxw/astro-dra-artifacts/eligibility-pdf-linewrap-20261208/additional-candidate.json) · [安装回归](/data1/maxw/astro-dra-artifacts/eligibility-pdf-linewrap-20261208/candidate-consistent-installed.log)

### 2026-12-08 · 区分论文角色和写作者实际收到的材料

Hu 2025 的旧回放替换了来源块内的正文，却未同步修改末尾的阅读范围，给写作者同时显示了 PDF 摘录与「仅摘要」。沿用现有阅读范围渲染器，只更新这个来源的范围标签，固定原文、DeepSeek 和 3,800 输出 tokens 重跑两个种子，两稿都去掉了 Hu 仅摘要的错误，分别用时 19.477 和 16.447 秒。只有一稿明确写出按班级随机，两稿均未写出桓台小学名称。该稿又把「主试验报告」误解为「近视发病须为主要结局」，正文将 Hu 放到合格范围外。这处是新回放的写作错误。扫描 1,051 份历史写作范围记录、12,970 个来源视图，其中 104 份记录带补回引文，未出现补回引文同时标为仅摘要或仅题录的视图。已将回放错误和生产证据分开。窗格 1.1 独立核对了两稿和客户 01。 [原刊](https://ira.lib.polyu.edu.hk/handle/10397/114137?mode=simple) · [修正前](/data1/maxw/astro-dra-artifacts/eligibility-pdf-linewrap-20261208/reports/hu/candidate/137/report.md:33) · [修正后](/data1/maxw/astro-dra-artifacts/report-source-scope-20261208/corrected-inventory) · [扫描结果](/data1/maxw/astro-dra-artifacts/report-source-scope-20261208/source-scope-scan.json) · [独立复核](/data1/maxw/astro-dra-artifacts/report-source-scope-20261208/peer.md)

STORM 的 Chen 论文在原稿开头被列为合格主试验，正文又正确称其为事后分析。系统已取得论文方法段，错误在任务规划没有保留「主试验报告」及后续资格核查把母试验做过什么归给了这篇论文。固定五个真实任务的原始请求、两个种子，试验在规划里独立保留用户明确要求的论文角色，再通过安装后的实际资格核查处理相同来源。近视账本两次正确排除 Chen。He 的主试验由基线 2／2 确认变为试验组 1／2 确认、1／2 待核，后者的模型引文改动了题名大小写而未逐字定位。城市对照一个种子也把两个原已确认的研究改为待核，其中一项是城市现场观测，另一项是室外缩尺街道。两个种子均补收了一篇题名写着设计与方法、正文实际给出校园遮阴实测的论文。01 的 WEMP 错收保持。规划每臂 10 次，调用时延中位数 3.389／3.417 秒。资格核查每臂 16 次，中位数 4.353／5.399 秒，总 tokens 为 126,756／129,260。 [主试验原刊](https://doi.org/10.1016/j.ophtha.2022.06.024) · [事后分析原刊](https://bjo.bmj.com/content/early/2025/10/08/bjo-2025-327768) · [校园实测](https://pmc.ncbi.nlm.nih.gov/articles/PMC7792068/pdf/#page=7) · [原题、规划及核查](/data1/maxw/astro-dra-artifacts/report-source-scope-20261208)

把两类 STORM 论文的实测资格状态及核查条件交给同样的写作者和发布器，其他来源和阅读范围逐字相同。四稿均保留主试验随机分组两年发病率 24.9%、20.6%、23.8%。两份候选都把 Chen 移出主试验。其中一稿又将原已确认的 Hu 写成待核。写作中位数为 15.607／15.691 秒，总 tokens 为 88,980／89,463。这组使用冻结材料与选定批次的资格回执，未重跑在线检索。规划提示试验未纳入主线。 [四份报告、原始回复和指标](/data1/maxw/astro-dra-artifacts/report-source-scope-20261208/role-report)

客户 01 的 WEMP 仍有已确认的错述。早期成稿把分选后的群体测序列作单细胞测序，并写 GATA3 未表达。原表的三个计数为 1、1、3，Fig. 6C 对应单细胞 cDNA 质控。独立复核确认作错时两个原文证据均已进写作输入，后续读文对照中有一稿正确分开两步，未形成跨种子的稳定修复。对照中 PMID 36938328、40392631 当时确实只给了摘要，保留这些证据边界。 [原刊表 1 与图 6](https://www.frontiersin.org/journals/immunology/articles/10.3389/fimmu.2018.02193/full) · [写作证据和逐句核对](/data1/maxw/astro-dra-artifacts/report-source-scope-20261208/peer.md)

写作交接另测把论文题名与其资格状态一起显示。近视、独立 HAPIN 和 01 原题各两个种子，每臂六次写作，全部正常结束，调用中位数为 17.826／17.480 秒，总 tokens 为 304,941／307,154。近视一份对照把已确认的 Hu 写成待核，带题名稿恢复桓台小学、49 周结果和对应引文，却把同样合格的 Pan 另列，理由变成试验未获得显著结果。Pan 正式论文确实报告了无显著差异的发病率，用户要求的是有没有检验预防效果。HAPIN 两份带题名稿都保持 Campbell 为二次分析、Clasen 仍待核。其中一份误用常规出版类型标签来证明 Campbell 的分析角色。01 两份带题名稿保留群体测序与单细胞质控细节，未稳定纠正这篇论文在总体结论中的定位。没有采用这项写作改动。 [Pan 正式论文](https://doi.org/10.1111/opo.70038) · [Campbell 原刊](https://pmc.ncbi.nlm.nih.gov/articles/PMC11171448/) · [六对报告及原始调用](/data1/maxw/astro-dra-artifacts/report-source-scope-20261208/writer-labels)

### 2026-12-08 · 从表格的统计单位追到资格与写作

窗格 1.1 独立核对客户 01 原题及改写。WEMP 表 1 的三列是三份 FACS 分选的供体细胞群体，计量为转录本数。图 6C 是单细胞 cDNA 的质量检测，单位为 FU。两者不能用来证明同一批单细胞完成转录组测序。保留原刊支持的肺肥大细胞分离、门控及质控。作者确实把 GATA3 描述为不表达，表 1 列的是 1、1、3 个转录本计数。早期记录里的「未表达」应区分作者解释与实测数值。此外原刊的十倍指 CD45 阳性细胞中的肥大细胞频率，绝对细胞数的比较未达到显著差异。 [原刊表 1 和图 3、4、6](https://www.frontiersin.org/journals/immunology/articles/10.3389/fimmu.2018.02193/full) · [独立核查与三个跨领域对照](</data1/maxw/astro-dra-artifacts/eligibility-title-anchor-20261208/peer-wemp.md>)

旧写作与资格请求把 WEMP 的表题放在一个原文段的末尾，把列名与表体放在下一段。仅在回放合并相邻段，保留原文、字符偏移与已有章节信息。原题两种子均仍误收，改写两种子均继续给出支持判断，但引用把原句开头的 “Thus, the” 改成 “The”，安装版核查据此保留待核。两种问法共四对成稿，原题的一份候选在正文局部区分了群体测序和单细胞质控，开头及待查问题仍暗示该文实现了单细胞测序。资格调用总 tokens 为 18,558／18,320，中位数为 1.384／1.149 秒。写作总 tokens 为 221,345／218,000，中位数为 51.278／42.447 秒。 [冻结请求、回复及成稿](/data1/maxw/astro-dra-artifacts/eligibility-title-anchor-20261208/context-replay) · [安装版账本](/data1/maxw/astro-dra-artifacts/eligibility-title-anchor-20261208/context-ledgers.json)

另在实际选段器试验把明确的表题放回其自身列名和表体所在窗口。原 WEMP 保留字符从 20,971 提前到 20,915，原表与原题名一起送入。用相同模型、固定来源字节做三题各两次的聚焦写作，两臂的 WEMP 稿均答清群体测序、单细胞质控、作者解释及实测计数，南京校园对照均正确说明表 1 的样地类型，Chen 论文均保留 1,369 和 1,825 的视力分层与原试验随机组的区别。写作每臂六次，中位数为 2.282／2.296 秒，总 tokens 为 25,283／25,437。聚焦问题直接询问统计及测量单位，结果不外推到长报告。改动已从试验工作树撤回。 [选段偏移、来源与发布稿](/data1/maxw/astro-dra-artifacts/eligibility-title-anchor-20261208/selection) · [南京原刊](https://pmc.ncbi.nlm.nih.gov/articles/PMC10853255/) · [Chen 原刊](https://bjo.bmj.com/content/early/2025/10/08/bjo-2025-327768)

复查上轮 STORM 主试验未定位的题名引文。题录正文是同篇，模型把题名中的 “Time” 写成 “time”，并省略句尾句点。扫描其余归档中 2,301 份资格请求和 2,578 份资格回复，未找到仅放宽整条题名大小写或末尾句点就能恢复的其他已配对判断。已知 STORM 请求单独校对。继续保留现有逐字定位。 [STORM 原回复](/data1/maxw/astro-dra-artifacts/report-source-scope-20261208/eligibility/myopia/004/publication-role/137/0.reply.txt) · [可复查扫描](/data1/maxw/astro-dra-artifacts/eligibility-title-anchor-20261208/title-variant-scan.json)

固定客户 01 两种问法和两个种子，手工把经核对的 WEMP 从已确认名单移出，保留整篇来源和真实写作入口，四份均保留了有用的分选信息。原题仍有一份把群体测序放在「单细胞层面」，两份改写也没有清楚说明表 1 的统计单位。只改名单无法保证写作忠实。随后将一次真实资格回复中已逐字定位的三条反证交给写作者，原题和改写各写两份，改写稿有一份明确将本篇移出单细胞匹配范围，原题仍有一份使用「单细胞测序」标题，即使后段正确说明是群体测序与单细胞 cDNA 质控。原题反证已在各自原文中，改写稿有原写作上下文未带的引文，逐字核对同篇正文后补入。两组写作时延中位数 46.751／42.614 秒，总 tokens 为 217,640／219,616。两组均为冻结证据的诊断，未使用新检索结果，也未修改生产写作提示。 [仅改资格名单](/data1/maxw/astro-dra-artifacts/eligibility-title-anchor-20261208/status-handoff) · [额外传反证](/data1/maxw/astro-dra-artifacts/eligibility-title-anchor-20261208/negative-receipt)

### 2026-12-08 · 保留文献表格首列与同一行引文的绑定

06 原题存档的四行首列显示草稿号 5–8。该表题录列的原引文与这些号码一一对应，四篇的 DOI 和 PMID 均可由已确认的 PubMed 记录核对。发布器此前只转换带括号的引文，首列的 5–8 在成稿碰巧成了两个其他网站入口和两个厂商页面的书目编号。现沿用 Markdown 表格及引文的原文坐标。相邻题录单元必须含相同的显式引文、已确认身份与一致的标识符，才把裸编号与该引文一起渲染。通用 ID 列还需 PMID 和 DOI 同时匹配。序号和样本列、身份不一致、同一题录单元含多来源等情况保持原文。发布格式 2.11 固定此行为，原 2.10 成稿仍按原规则逐字复现。 [四篇题录之一](https://pubmed.ncbi.nlm.nih.gov/43104532/) · [Markdown 表格语法](https://github.github.com/gfm/#tables-extension-) · [真实草稿与发布映射](/data1/maxw/astro-dra-artifacts/citation-ownership-audit-20261208/publication-pair-audit.json)

同一存档草稿在原生发布和 Quick 入口均将 06 原题四行指向原四篇论文，PMID 分别为 43104532、43100297、43089331、43087710。另用两个独立题的真实来源和同一 DeepSeek 写作，显式要求表格列出原来源号和题录，生成近视四行及城市温度六行。两条发布入口均正确绑定这些行。独立两次写作分别用时 17.956 和 20.111 秒，均正常结束，发布无需额外模型调用。两臂逐行对照，仅改变上述 14 个首列单元。原始报告正文、其余表格单元和书目映射保持一致；06 改写及另四份旧草稿的发布结果逐字一致。安装回归基线 520 通过、34 失败，候选 530 通过、同样 34 个既有失败。5001 继续使用现有部署。 [两种发布入口的前后稿](/data1/maxw/astro-dra-artifacts/citation-ownership-audit-20261208/publication-pair) · [独立写作输入、用量和时间](/data1/maxw/astro-dra-artifacts/citation-ownership-audit-20261208/independent) · [安装回归](/data1/maxw/astro-dra-artifacts/citation-ownership-audit-20261208/final-test.log)

### 2026-12-08 · RNA 质检的测量对象和比例口径

窗格 1.1 用原客户题、书目、自然任务和续跑成稿定位两处错述。第 40 行把整份 RNA 制备物中标志转录本的测定用于判定单个电泳峰的成分。第 28 行把特定临床人群的非人 reads 与跨多种组织数据集的微生物匹配 reads 作为同一指标比较。两处均已出现在首轮写作回复，发布映射指向正确论文。Colajanni 引言转述两项旧研究。Nganou-Makamdop 的原刊明确称 8–10% 为其所讨论的潜在非人 reads，Mangul 图 2g 的 1.4% 是匹配微生物序列的 reads 占总 reads。旧稿把 FFPE 样本浓度标准用于未说明的样本，最新改写未重现该句。客户最初所问的小峰与宿主比对损失关系仍缺直接证据。 [独立原文及写作断点](/data1/maxw/astro-dra-artifacts/citation-ownership-audit-20261208/peer-02.md) · [原刊检测对象](https://www.frontiersin.org/journals/microbiology/articles/10.3389/fmicb.2025.1667452/full) · [统计转述](https://doi.org/10.1093/bib/bbag454) · [两项原研究](https://pmc.ncbi.nlm.nih.gov/articles/PMC8316372/) · [图 2g](https://pmc.ncbi.nlm.nih.gov/articles/PMC5857127/#Fig2)

沿用已有作者参考文献定位器，把两篇原研究的标识连到 02 改写写作输入中已经验证的原文引句。固定同一来源、模型和 4,500 输出 token 上限。两份基线均不写上述两个百分比，候选两份重新写出两个数字，但仍省略特定人群。其中一份又将整体测量用于推断特定峰。原题两臂均保留核心的证据缺口。独立夜光的当次读文笔记没有可附加的标识，输入逐字相同，四份稿均保留两项实际研究的不同测量，其中一份少一条背景书目。三题合计每臂六次写作，中位数 17.135／19.253 秒，总 tokens 229,604／231,327。未采用写作备注变体。 [十二份报告、写作请求及用量](/data1/maxw/astro-dra-artifacts/rna-claim-scope-20261208/reference-ownership)

同一后端做了四项短原文的成对复核。02 的两项错误关系和两项夜光对照都使用带原文的独立问题，直接判定也同时收到一条准确陈述和一条错误陈述。直接判定的 16 个结果均正确，来源问答也正确区分了两种读段类别及实测对象。原生审读保留原稿实际三个待核句，缩减文章内容仍两次误判整份样品能定位单峰。独立夜光缩减材料后，两次都少核实卫星段的一条原有事实。这个差异指向如何审读复合陈述以及是否仍见完整证据。 [成对判定](https://aclanthology.org/2023.emnlp-main.741/) · [短段实际结果](/data1/maxw/astro-dra-artifacts/rna-claim-scope-20261208/scope-probe) · [原生审读配对](/data1/maxw/astro-dra-artifacts/rna-claim-scope-20261208/native-scope)

另在原生回复中要求单独核查建议能否推出所声称结果。两个种子识别出峰成分推论缺证，却把比例比较那一条从待核误改为支持。独立夜光两项仍有证据。用上述实际发现走安装版局部改稿和独立确认，两次均产出候选，两次确认均把原句判为支持，未应用。改稿与确认合计分别约 2.44 和 2.46 秒。控制相同的两个候选和原文，把实际争议子句放进既有的原句核对字段，两次仍然拒绝修改。三个试验提示均留在隔离回放。 [原生推论核查](/data1/maxw/astro-dra-artifacts/rna-claim-scope-20261208/native-inference.log) · [两次自动改稿与确认](/data1/maxw/astro-dra-artifacts/rna-claim-scope-20261208/local-confirmation) · [争议子句确认回放](/data1/maxw/astro-dra-artifacts/rna-claim-scope-20261208/confirm-clause)

保留经逐句核对的 02 改写参考稿，修正第 11、28、40 行。沿用安装版发布与校验，对照证明只改变这三行，两篇书目、其余正文和原有小峰证据限制保持一致。这份参考稿供后续比对自动成稿。 [逐句核对的参考报告](/data1/maxw/astro-dra-artifacts/rna-claim-scope-20261208/reviewed-reference/report.md) · [逐行差异和引文映射](/data1/maxw/astro-dra-artifacts/rna-claim-scope-20261208/reviewed-reference/receipt.json)

### 2026-12-08 · 经正式题录核实的 PMID 和 DOI 入口共用书目

06 的一份真实成稿将 *Benchmarking segmentation methods for spatial transcriptomics* 列为两个来源。原登记号 33 是只带 PMID 的 Europe PMC 入口，37 是只带 DOI 的解析链接。PubMed 同一题录明确给出 PMID 42919952、DOI `10.1038/s41592-026-03272-x` 和 PMCID `PMC13736688`。原有写前标识补全只向外核查仅有 PMCID 的条目。现遇到分开的 PMID 入口和 DOI 候选时，沿用 PubMed 的批量精确查询和现有证据预算，只有返回同一 PMID 且 DOI 与已登记候选匹配时才携带题录回执。保持原来源号、原取证链接和原文快照。 [PubMed 题录](https://pubmed.ncbi.nlm.nih.gov/42919952/) · [实际批量回执](/data1/maxw/astro-dra-artifacts/version-dedup-20261208/metadata/5226a8e52ea94c726eec7040cd71a5d3426f735bd0061bdfdac04f3e8253207e.json)

安装版回放 58 份存档真稿。候选在 Quick 和详细发布均把这份报告的书目从 37 条降到 36 条，合并后的编号保持两个原登记号的映射。SPLIT 的预印本和期刊版仍是两个证据目标。Cervilla 的两个入口在此次基线已能合并，结果维持 31 条。其余 57 份报告在各自发布模式逐字一致，全部 58 份未发布正文逐字一致。只有两个任务触发一次补查，实际为 1.995 和 2.767 秒，无额外模型调用。本轮固定成稿和来源，未测新写作会否消除正文里的重复提及；原客户 PDF 的 ResearchGate 入口仍待自动核实。安装测试基线 536 通过、候选 537 通过，两边共有同样的 34 项旧失败。 [发布对照和时长](/data1/maxw/astro-dra-artifacts/version-dedup-20261208/comparison.json) · [两种成稿](/data1/maxw/astro-dra-artifacts/version-dedup-20261208/candidate-live/live-06-current-pair-syXLsk_5b819b7e) · [安装测试](/data1/maxw/astro-dra-artifacts/version-dedup-20261208/tree-consistent-installed.log)

窗格 1.1 独立复核原反馈与另一次成功完成的原题。反馈表第 30 项所指的是 PDF 引文 26，对应 SITC 832 会议摘要；PDF 引文 30 则是胎肺正式论文。该次重跑的 24 个登记入口对应 23 条发布书目，其中 XenoType 的两个入口已合并为一个预印本。SPLIT 的两版仍各有引文，bioRxiv 给出明确的版本对应。成稿的「22 项独立研究」包含会议摘要、综述和方案，统计单位仍需修正。 [窗格逐条审计](/data1/maxw/astro-dra-artifacts/version-dedup-20261208/peer-version.md) · [成稿的计数句](/data1/maxw/astro-dra-artifacts/repository-public-text-zJiYCOoZ/natural-r3-prior/output/report.md:5) · [会议摘要原刊](https://jitc.bmj.com/content/12/Suppl_2/A940) · [bioRxiv 版本关系](https://api.biorxiv.org/pubs/biorxiv/10.1101/2025.04.23.649965)

### 2026-12-08 · 预印本身份交接与文献计数核对

06 完成稿的首轮写作回复已把 22 项文献写成「独立研究」，发布只重排引用。原任务登记 24 个入口，书目列 23 条记录，其中 13 条是期刊记录、7 条预印本、3 条会议增刊摘要。SPLIT 的两版有明确关系，按作品合并后为 22 项文献。独立的近视试验任务中，STORM 主论文和事后分析可各自引用，同一试验计一次；宜兰的计划书可进入书目，当前没有已报告的试验结果可计。保留 06 的经核对参考稿，逐字对照只改正文第 5、95 行，原 23 条书目及映射保持一致。 [原始写作回复](/data1/maxw/astro-dra-artifacts/repository-public-text-zJiYCOoZ/natural-r3-prior/output/traces/dra-repository-text-r3-zjiycooz-prior/synthesis-268c1a9714fa4ac7921aa9290e984be8/0028-writer_response.json.gz) · [窗格核对及原刊依据](/data1/maxw/astro-dra-artifacts/study-count-scope-20261208/pane-audit.md) · [经核对参考稿](/data1/maxw/astro-dra-artifacts/study-count-scope-20261208/reviewed-reference/report.md) · [研究与出版记录的计数单位](https://www.cochrane.org/authors/handbooks-and-manuals/handbook/current/chapter-04#section-4-2-3)

固定来源和 DeepSeek，对原题、改写、住院运动、城市温度、会议摘要共做 20 次写作发布。两份原题基线均已用文献或作品作计量单位，候选也无证据表明更稳。两臂各十次，均正常结束，耗时中位数 18.220／16.455 秒，总 tokens 334,124／334,105。提示试验已撤回，原稿计数的自动修复继续待验收。 [20 份报告、请求及用量](/data1/maxw/astro-dra-artifacts/study-count-scope-20261208/writer) · [配对用量](/data1/maxw/astro-dra-artifacts/study-count-scope-20261208/comparison.json)

同期确认了写前书目交接的具体问题。Europe PMC 的 XenoType 镜像只返回 PMCID 和通用文章类型。原流程补全 DOI、PMID 后，镜像自身的原回执覆盖不全，写作仍见 `research_article`。同一预印本的 PubMed 回执已给齐 DOI、PMID、PMCID；PMC 自己的原始 XML 也明确声明预印本。现沿用既有回执绑定，只在待确认入口的所有标识符及所给题名均吻合时，传递这份预印本回执。原文、来源号、取证链接和不同 DOI 的版本保持原样，未增加联网或模型调用。 [Europe PMC 原回执](/data1/maxw/astro-dra-artifacts/study-count-scope-20261208/xenotype-epmc.json) · [PMC 原始 XML](/data1/maxw/astro-dra-artifacts/study-count-scope-20261208/xenotype-pmc.xml) · [NLM 预印本标识规范](https://pmc.ncbi.nlm.nih.gov/about/nihpreprints-faq/)

安装版固定源回放使三份 06 原题的镜像标签变为已核实的预印本。06 改写以及住院运动、城市气温、会议摘要、SPRINT 接收稿均逐项一致。另用两份有原始 NLM 记录的耳蜗预印本做异题，对其中一份的 PMC 镜像重现部分题录字段缺失。固定来源上两份基线将镜像状态写为待核，两份候选明确写为预印本，保留原来的摘要范围，继续将另一 DOI 计为第二项文献。06 原题两臂的两份重写各保留 23 条书目，候选仍有一份省略了 SPLIT 两版关系的明确说明。原题写作发布耗时中位数 27.571／25.316 秒，耳蜗 7.924／8.203 秒。使用相同证据与设置，并固定补查及发布输入；此次未重跑联网发现。安装测试 537／538 通过，两边共有 34 项旧失败。 [九组写前交接](/data1/maxw/astro-dra-artifacts/study-count-scope-20261208/handoff-comparison.json) · [八份实际报告](/data1/maxw/astro-dra-artifacts/study-count-scope-20261208/writer-mirror) · [实测用量](/data1/maxw/astro-dra-artifacts/study-count-scope-20261208/mirror-model-results.json) · [安装测试](/data1/maxw/astro-dra-artifacts/study-count-scope-20261208/tree-consistent-installed.log)

### 2026-12-08 · 同刊入口的取证范围与冲突 DOI

06 的两条写作输入中，登记 [8] 的 1,813 字符摘要与 PMC XML 的摘要按空白规范化后逐字相同。登记 [21] 只有题录片段，源视图清单却把它标作 `acquired_text`。写作者同时描述了两次取文，发布再将两个登记号映射到同一个书目号，成稿第 95 行因此先称有摘要，后称仅有题录。异题 SPRINT 的两入口另有实质性共享正文，较短的一段 32,205 字符逐字包含在另一段中，两者各自保留取证链接及所见材料差异。此前人工核验的 06 参考稿已纠正这处成稿矛盾。 [窗格逐句核对及 SPRINT 原刊](/data1/maxw/astro-dra-artifacts/alias-reading-scope-20261208/pane-audit.md) · [06 参考稿](/data1/maxw/astro-dra-artifacts/study-count-scope-20261208/reviewed-reference/report.md) · [SPRINT 正式原刊](https://www.nejm.org/doi/full/10.1056/NEJMoa1511939)

固定证据与 DeepSeek 复测三种写作交接。第一种同时分正题录级别并提示等同书目，在 06 原题两次都诱发正文的同号自我对照。第二种只纠正级别，在日语文献对照中两次均准确说明英文记录只有题录，但 06 两次仍主动叙述双入口，其中一次复现摘要与题录矛盾。第三种在隔离试验中仅从写作材料省去同刊题录镜像，两个 06 写作者从编号间隔推断 [21] 未提供，耳蜗对照也漏答该入口。三种试验均保留在隔离材料，运行时代码已撤回。合计 26 次写作发布均正常结束。第一组基线和候选各八次，中位数 23.691／20.229 秒；单独分级六次中位数 23.109 秒；省去镜像另四次。 [配对请求和报告](/data1/maxw/astro-dra-artifacts/alias-reading-scope-20261208/writer) · [第一组用量](/data1/maxw/astro-dra-artifacts/alias-reading-scope-20261208/comparison.json) · [单独分级用量](/data1/maxw/astro-dra-artifacts/alias-reading-scope-20261208/metadata-only-comparison.json) · [省去镜像用量](/data1/maxw/astro-dra-artifacts/alias-reading-scope-20261208/omit-metadata-mirror-comparison.json)

异题 CRASH-2 确认了一处更早发生的 DOI 串接。Europe PMC 现网回执复现将 *West Indian Medical Journal* 的 PMID 21702233 绑定为 Lancet 的 DOI `10.1016/S0140-6736(10)60835-5`。NLM 同次返回两条 PubMed 题录，显示该 DOI 只在 *Lancet* PMID 20554319 的标识列表中，另一刊载记录无 DOI。底层试验、随机人数与分组人数一致，两个刊载号仍各自保留。扫描 1,049 份可列出的写前来源归档，本次只发现这一组 DOI 与多个不同 PMID 的同池冲突。经 NLM 回执重发的参考稿仅纠正正文第 5 行及该来源的书目标识。自动核验第三方索引的冲突仍待落实。 [实际 Europe PMC 回包](/data1/maxw/astro-dra-artifacts/alias-reading-scope-20261208/crash-epmc.json) · [NLM 批量回包](/data1/maxw/astro-dra-artifacts/alias-reading-scope-20261208/crash-nlm.xml) · [WIMJ 原刊](https://www.mona.uwi.edu/fms/wimj/article/1320) · [扫描清单](/data1/maxw/astro-dra-artifacts/alias-reading-scope-20261208/doi-collision-inventory.json) · [纠正后的真实报告](/data1/maxw/astro-dra-artifacts/alias-reading-scope-20261208/reviewed-crash/report.md)

### 2026-12-08 · 写作前核实冲突 DOI 的归属

窗格 1.1 从 WIMJ 原刊 PDF 进一步核实。第 612 页把 DOI `10.1016/S0140-6736(10)60835-5` 明确列在 *Original publication* 后，指向 *Lancet*。两份刊载有不同 NLM 刊号和 PMID，共用 CRASH-2 的试验登记号。独立的开放获取研究对照里，BMJ 的早期样本纳入了之后 FASEB 的扩大分析，各自 DOI 和随访仍分别保留。 [窗格逐项依据](/data1/maxw/astro-dra-artifacts/doi-owner-20261208/pane-audit.md) · [WIMJ 刊版第 612 页](https://www.mona.uwi.edu/fms/wimj/system/files/article_pdfs/dr_williams-johnson.qxd_.pdf#page=1)

同一 DOI 进入多个 PMID 时，沿用写前现有 PubMed 批量额度。只有所有相关 PMID 均有回包、DOI 只有一个经核实的所有者、刊号不同、待更正入口的 PMID 与题录匹配时，才用这条 PubMed 回执纠正 Europe PMC 记录。仍指向错误 DOI 的原验证已失效，后续取文不会重新采纳这一 DOI。保留原文、引文号和取证链接。同一刊号、两份 PubMed 题录都列同 DOI 或无法核实的情形保持原记录。12 份实际归档回放只有已知冲突的来源登记发生变化，固定正文的两种发布结果逐字一致。冲突额外触发一次两 PMID 的真实请求，实测 3.841 秒。安装测试基线 538 通过、候选 541 通过，两臂同样有 34 项旧失败。 [实际 PubMed 回包](/data1/maxw/astro-dra-artifacts/doi-owner-20261208/replay-candidate/live-pubmed.xml) · [回放与用量核对](/data1/maxw/astro-dra-artifacts/doi-owner-20261208/audit.json) · [安装测试](/data1/maxw/astro-dra-artifacts/doi-owner-20261208/tree-consistent-installed.log)

固定检索、读文和资格答复，用安装版综合入口与同一 DeepSeek 做两组配对重跑。两份基线都把 Lancet DOI 同时归给 WIMJ，两份候选都纠正，在 Quick 和详细成稿保留两次刊载以及 20,211 人、10,096／10,115 两组人数。附加三组固定写作请求的配对结果一致。安装版写作端每臂两次，调用耗时中位数 9.551／11.063 秒、共 26,632／26,946 tokens。另一项错误仍在，部分成稿给 Lancet 原文补写了不存在的页码。Europe PMC 的 `pageInfo` 与 PubMed 的 `Pagination` 均给出 23–32，写作来源未传入该字段。 [安装综合入口的实际成稿](/data1/maxw/astro-dra-artifacts/doi-owner-20261208/synthesized) · [另外六份配对成稿](/data1/maxw/astro-dra-artifacts/doi-owner-20261208/writer) · [原始索引卷期页码](/data1/maxw/astro-dra-artifacts/doi-owner-20261208/lancet-epmc.json)

### 2026-12-09 · 把索引给出的页码或文章编号交给写作者

CRASH-2 的 *Lancet* 刊载在 Europe PMC 和 NLM 原始回执中均有 23–32。Europe PMC 适配器漏掉 `pageInfo`，PubMed 搜索适配器也只在可选检索摘要中显示 `pages`，没有保留用于写作的结构字段。现在两个入口和 PubMed 精确题录读取都会保留已有定位值。写作显示「索引提供的引文定位」，保留 `S144-S145`、`a568`、`e25041` 等原始形式及前缀。PubMed 的 DOI 电子定位字段不会被当成页码。整个交接复用已返回的题录，无新请求或模型调用。 [欧洲索引原回执](/data1/maxw/astro-dra-artifacts/pagination-handoff-20261208/epmc-core.json) · [PubMed 原始 XML](/data1/maxw/astro-dra-artifacts/pagination-handoff-20261208/authoritative.xml) · [NLM Pagination 规范](https://dtd.nlm.nih.gov/ncbi/pubmed/doc/out/250101/el-Pagination.html)

两组安装版综合回放与两组固定写作请求，Lancet 页码正确数从 1／4 到 4／4，候选四份均写出 WIMJ 的 612–624，保留原随机人数、分组和两份书目。独立的 IDWeek 摘要两份基线都缺页码，两份候选都写 S144–S145，并保留摘要号 289 的单独含义。两种配置都能在专门的书目问题中保留 BMJ 的 a568 和 Heliyon 的 e25041。窗格 1.1 从正式出版方核实连续页码、增刊页码及电子文章号。 [定位核对及全部计时](/data1/maxw/astro-dra-artifacts/pagination-handoff-20261208/audit.json) · [窗格原刊核对](/data1/maxw/astro-dra-artifacts/pagination-handoff-20261208/pane-audit.md) · [安装版 CRASH-2 成稿](/data1/maxw/astro-dra-artifacts/pagination-handoff-20261208/synthesized) · [对照成稿](/data1/maxw/astro-dra-artifacts/pagination-handoff-20261208/writer)

同模型固定来源的常规与定位对照共 24 次写作。此外按已修复的预印本回执路径，对 06 原题再做三组配对，两边各保留 23 条书目，双入口在正文换成同号的问题仍可复现。06 改写、开放获取、日语筛选和城市温度也按真实报告做了对照，保留各自的来源类型和筛选要求。安装综合的 CRASH-2 写作耗时中位数 13.685／15.996 秒，共 26,626／27,284 tokens，固定读文和资格答复。安装测试基线 545 通过、候选 551 通过，双方共有同样的 35 项旧失败。 [常规与定位调用](/data1/maxw/astro-dra-artifacts/pagination-handoff-20261208/comparison.json) · [06 额外复测](/data1/maxw/astro-dra-artifacts/pagination-handoff-20261208/writer-06-current) · [安装测试](/data1/maxw/astro-dra-artifacts/pagination-handoff-20261208/tree-consistent-installed.log)

### 2026-12-09 · 同提案确认与逐句改稿的模型对照

用当前安装版和归档的真实报告，先固定原稿、改句、原文及调用预算，只换确认模型。DiscoveryRSI-27B 与 DeepSeek V4.1 Flash 对两次种子复跑的决定一致，均修正自行车气温错引及积雪随机划分，均保留 Tacoma 正确段，均拒绝 RNA 小峰改句。确认 API 中位数为 6.267／0.618 秒。三个超限输入在两臂均改用同一原文短摘录，另一个按原样提交。 [测试方法及回执](/data1/maxw/astro-dra-artifacts/discoveryrsi-confirmation-20261209/README.md) · [调用统计](/data1/maxw/astro-dra-artifacts/discoveryrsi-confirmation-20261209/summary.json)

再固定争议句和证据，仅换改稿模型，候选交给同一 DeepSeek 确认器。DiscoveryRSI 六次均无修订应用，DeepSeek 六次有一次修正 RNA 电泳小峰的错误归因，保留原研究结果和引用，原项目符号丢失。两臂改稿中位数分别为 8.863／1.059 秒。客户 03 的 Shen 论文四份局部候选均未应用。该论文的实际 Xenium、Visium、scRNA-seq 分组已写入原材料，资格回执为确认，首稿仍用混合癌种作为待核理由。该轮计划审读 12 组，预算执行前 4 组，该论文的纳入行未进入已执行的审读。原题允许所列平台的一种或多种。 [03 成稿原行](/data1/maxw/astro-dra-artifacts/writer-eligibility-binding-ZWhw6k4D/installed-pairs/03/reading-receipts/report.md:103) · [原刊题录](https://pubmed.ncbi.nlm.nih.gov/42748914/) · [RNA 已应用报告](/data1/maxw/astro-dra-artifacts/discoveryrsi-confirmation-20261209/revision/rna-peak-scope/deepseek/137/report.md:40)

本次 40 次模型调用结束正常，所有对照的引用映射通过发布校验。就当前 8,192 tokens 的 vLLM 实例，先前实测 06 完整写作输入 37,211 tokens，05 批量改稿最低 15,777 输入 tokens。局部试验没有形成采用 DiscoveryRSI 的收益依据，部署按原配置运行。 [正式调用上下文测量](/data1/maxw/astro-dra-artifacts/discoveryrsi-dra-comparison-W2jtpGs0/context-measurements.json)

同一 03 原稿另做写作入口的限定条件复验。把代码已有的「纳入取决于用户要求」说明也放到已做科学资格核查的写作交接中。固定原题、改写、布拉格步行实测和孕期个人暴露四份请求，16 次写作与发布均正常。Shen 正确纳入由基线 1／2 降至试验 0／2，另有一份试验同时写出 Xenium 队列与平台未明。03 改写四份均保留男性乳腺癌论文的 SeekSpace 与 Xenium 分组。两个独立任务的原有错述仍存，Poriborton 实测方法四份均保留。两臂写作中位数为 20.155／16.137 秒，共 335,827／334,241 tokens。指令试验已撤回。 [原题配对报告](/data1/maxw/astro-dra-artifacts/discoveryrsi-confirmation-20261209/eligibility-placement/03-original/) · [写作调用统计](/data1/maxw/astro-dra-artifacts/discoveryrsi-confirmation-20261209/eligibility-placement-results.json)

### 2026-12-09 · 按任务纳入审读与 04 疗效原刊范围

用相同原稿、来源、资格结果、DeepSeek 与既有预算，复验 03 原题、03 改写、05 改写和三道独立题。试验保留首组，并将有尚未覆盖引文的组提前。初次脚本共享了可变来源，已逐任务隔离输入、校验哈希并冻结外部补查后重跑。24 份发布稿均与各自原稿逐字一致。两臂各 44 次原生审读，总模型调用 67／71，带可定位依据的判定单元 66／53，耗时中位数 91.590／91.007 秒，802,273／831,442 tokens。正式对照两臂均未覆盖 Shen 的错排。另用含这行的实际审读请求做独立复验，明确要求先核对纳入判断的两次答复仍判整行支持。两个审读试验未采用。 [审读前后报告与回执](/data1/maxw/astro-dra-artifacts/review-eligibility-placement-20261209/README.md) · [隔离重跑统计](/data1/maxw/astro-dra-artifacts/review-eligibility-placement-20261209/review-summary.json)

03 保存一份经安装版发布的人工验收参考。Shen 多药耐药论文回到按 IF 排序的主表，保留 scRNA-seq 的 8 人、13 份样本和 5 组同患者配对、独立 Xenium 7 份、Visium 9 份。另一篇男性乳腺癌稿把 286,651 个细胞与 24 份样本移回 Xenium。保留原 17 条书目和恶病质的两套分组计数。 [审定参考](/data1/maxw/astro-dra-artifacts/review-eligibility-placement-20261209/03-reviewed-reference/report.md:71) · [Shen 原文](https://pmc.ncbi.nlm.nih.gov/articles/PMC13710381/) · [男性乳腺癌原文](https://pmc.ncbi.nlm.nih.gov/articles/PMC13614381/)

窗格 1.1 完成客户 04 第 16 项的独立核对。旧报道以疼痛试验支撑足溃疡说法。冻结回放获得疼痛试验摘要后确实写出全体主试验阴性，但最初版本加了“阳性仅见于延展”的断言，原刊还报告 142 人事后组的第 6 月结果。当前 DRA 的 PubMed 取文入口分别用 5.736／7.430 秒取得疼痛与足溃疡两篇原文。随后固定实际校勘写作输入，原只给摘要四份有两份仍写排他断言，补原文但保留旧范围标签为三份，原文和标签同时供给为一份。后者四份均保留全体阴性及中文日期筛选，仍漏掉事后组。教育对照在同样的原刊结果交接后，两份均正确区分即时与一月组间比较。摘要和最终实验各六份写作的调用中位数 18.379／16.017 秒，50,576／58,315 tokens。 [独立审计](/data1/maxw/astro-dra-artifacts/review-eligibility-placement-20261209/pane-04.md) · [疼痛原文](https://pmc.ncbi.nlm.nih.gov/articles/PMC8212761/) · [足溃疡原文](https://pmc.ncbi.nlm.nih.gov/articles/PMC10588355/) · [教育原文](https://www.nature.com/articles/s41599-024-03983-6)

04 人工核对稿将疼痛和足溃疡结局分别引用实际试验，保留主试验和两个疼痛子集的适用边界。发布试验另外复现了局部编号冲突。写作者在待核问题中复述资讯页自己的第 19 条参考文献，补入 DRA 来源 [19] 后被误解析为足溃疡引文。审定稿以文字注明资讯页内部编号，并给相应原试验绑定实际引文。该补证用于旧报告校勘，两篇英文原刊均排除在原问题所求的近期中文研究之外。 [审定参考及对应引文](/data1/maxw/astro-dra-artifacts/review-eligibility-placement-20261209/04-reviewed-reference/report.md:25)

### 2026-12-09 · 保留作者参考文献编号和报告来源的各自归属

04 的资讯原文第 19 项是 Guo 等，PMID 38896199。原稿用裸方括号复述时，发布器会把同一数字按照 DRA 来源 [19] 链接到 Perin 的足溃疡试验，PMID 37230802。既有 JATS 取文已储存文章自己的引文定位，写作交接未带这些标识。现沿用既有行内代码避免把原编号当报告引文，并只为与当前报告编号重合、且确实出现在可见正文的作者编号补送 DOI 或 PMID。用相同类型的标识核对当前来源，显示匹配的报告来源或同号记录的不同标识。沿用读文笔记额度和发布解析。 [资讯原文书目](https://www.cardio-km.com/index/article/detail?id=15872) · [窗格 1.1 独立审计](/data1/maxw/astro-dra-artifacts/article-reference-namespace-20261209/pane-audit.md)

安装版综合、写作、详细和 Quick 发布配对中，04 两个基线均复现第 19 项错链，候选两份均去掉该错链并保留足溃疡与疼痛两项研究各自的引文。一份仍留下未解析的资讯第 23、24 项。独立南京校园题旧稿两份混用了原文 11、12 与同号报告来源，直接传作者标识的试验仍有一份表达矛盾，增加标识对照后两份均正确区分，并保留仪器和四块样地。客户 01 的两份候选将 Rönnberg 的第 14 项绑定到 PMID 30344519，保留原有单细胞测序和 cDNA 质控的分属。独立教育题保持即时和延迟的比较结果。 [正式配对报告和预算](/data1/maxw/astro-dra-artifacts/article-reference-namespace-20261209/README.md) · [南京原刊](https://pubmed.ncbi.nlm.nih.gov/38332000/) · [Ravindran 原刊](https://pubmed.ncbi.nlm.nih.gov/30344519/)

八组配对各使用八次写作，调用中位数 13.341／11.624 秒，耗用 197,197／198,945 tokens，全部正式配对正常结束。01 较长的原问题写作控制仍有截断，04 输出中的日期误写和“仅延展组有疗效”仍有复现。安装回归候选 552 通过，基线 551 通过，35 项已有失败逐项一致。 [调用统计](/data1/maxw/astro-dra-artifacts/article-reference-namespace-20261209/native-summary.json) · [候选回归日志](/data1/maxw/astro-dra-artifacts/article-reference-namespace-20261209/tree-consistent-installed.log)

### 2026-12-09 · 核对了术语和分析范围仍会出现假支持

客户 04 的错误涉及两篇不同研究。旧报告以神经痛研究支撑足溃疡愈合，当前专项回放区分了疼痛和伤口闭合。另一项已确认错误是把「500 人主试验整体阴性，101 人延长期有疼痛信号」概括成「只有延长期有信号」。论文还报告了主试验内 142 人的事后亚组第 6 月的疼痛评分差异。第 9 月两个指标的名义显著差异来自其中未用加巴喷丁或普瑞巴林的 76 人，见作者补表 S11。写作者收到了原文，但挑出的读文笔记没有携带同一引文内的人群限定。按原文定位补齐后，两份首稿依然都遗漏了这项分析。 [神经痛原试验](https://doi.org/10.1111/cts.12977) · [足溃疡原试验](https://pmc.ncbi.nlm.nih.gov/articles/PMC10588355/)

窗格 1.1 核实了独立的伦敦空气质量错误。归档报告正文写出政策开始后三个月中心交通站点 PM₂.₅ 下降 12.7%，结论却称没有显著效益。局部审读在收到原刊例外后仍把两篇报告中的过度概括判为支持。将读文指令改为允许连续两句、或在审读中明示分别检查肯定结论和排他范围，均未稳定纠正这些事实，未合入运行代码。 [伦敦空气质量原刊](https://www.nature.com/articles/s44407-025-00030-9#Fig3)

用人工定位的具体错句和同篇原文比较逐句改稿。DeepSeek 与 DiscoveryRSI 各两次通过既有确认修正了伦敦错句，DiscoveryRSI 的改句少了 ULEZ1 的明确阶段名称。两模型对 04 均未成功应用修订。DiscoveryRSI 有一次补出 142 人的结果，但未明确 12 个月结果属于延长期。固定相同确认请求和证据，两模型的 04 与伦敦各两次确认决定相同。尚无依据用 DiscoveryRSI 替换默认写作或确认模型。完整报告、模型原始答复、调用耗用和人工核对稿位于 `/data1/maxw/astro-dra-artifacts/closed-scope-evidence-20261209/`。

同证据复跑完成六组配对，包括 04 原表述与改写各两个种子、以及教育研究两组对照。04 的八份成稿均保留了两篇试验各自的引用和 LX9211 的剂量差异，但基线三份与候选四份都出现「仅延长期」的过度概括，八份都遗漏 142 人事后分析。四份教育对照都区分了即时测验和一月测验的显著性。基线与候选各用 109／122 次模型调用和 1,355,075／1,420,270 tokens，任务时长中位数 453／437 秒，分别有 13／15 次审读回复达到输出上限。

### 2026-12-09 · 区分原刊例外的审读与局部确认

24 次冻结写作仅移动同篇完整 Results 的位置。客户 04 的限定错误在原位 2/4、移动后两臂各 4/4，12 份都遗漏 142 人事后分析。伦敦的 12.7% 六稿均保留，但移动正文也新添了区域或机制归因错误。04 和独立伦敦的逐句审读中，候选先查原刊 Results 的反例，完整来源下识别由 0/4 提高到 3/4。独立树荫和教育题用已有正确的范围限定作保留对照。 [原刊临床试验](https://doi.org/10.1111/cts.12977) · [伦敦原刊](https://www.nature.com/articles/s44407-025-00030-9#Fig3) · [Camden 原刊](https://pmc.ncbi.nlm.nih.gov/articles/PMC8318120/)

七组安装版真实报告的审读与发布配对均未纠正目标结论。伦敦四次主对照均在抵达目标句前用完 8 次审读预算，缩短回执的独立候选也未抵达。进入 04 相关原句的审读请求未包含该事后分析。候选有一次局部改稿，但相邻段的原错仍在。基线和候选分别用 83／74 次模型调用、1,092,599／1,019,135 tokens，审读到发布前的中位时长为 209／237 秒。候选保持相同的 552 项通过和 35 项既有失败，实验改动已撤回。

对同一人工核实改句启用 DeepSeek 思考后，确认器两次都拒绝旧断言，并允许把主试验、延长期和 142 人事后分析分别写出。确认耗时 35.166／32.878 秒，第二个种子需将输出上限从 3,072 提高到 6,144 tokens。两份局部修改均通过安装版发布校验，原总结的另一处过度概括仍在。原始报告、原刊、时长、调用回执和未采用补丁保存在 `/data1/maxw/astro-dra-artifacts/source-result-priority-20261209/`。

### 2026-12-09 · 审读预算分配、引文保真及伦敦结论修正

用相同的原稿、来源、DeepSeek 和 8 次审读额度对照。基线两次均只送到前两组，漏了伦敦结论。保留其他组一次首审后，两份都送到了含关键结论的第 4 组。根据后端截断缩小后续请求，完成核对的条目从 13／14 增至 18／21，两次各只截断一次，各耗时 178.333／174.545 秒，基线为 208.694／193.998 秒。原先把 PM₂.₅ 概括为无显著效益的句子仍在。客户端 05 的四次回放也送到了含数量误述的组，成稿未纠正。 [伦敦原刊](https://www.nature.com/articles/s44407-025-00030-9#Fig3) · [05 原刊](https://pmc.ncbi.nlm.nih.gov/articles/PMC12367556/)

按原文复制标注的候选使伦敦两份回执都定位到引文，但仍判过度概括为支持。旧金山四次预算对照中，基线及保留改稿额度的候选都修正了首段，保留补表的三个分位面积和正文阈值措辞；普遍加强复制要求的候选没有触发这次补读。因此没有把引文可定位当成语义正确，也没有采用该候选。 [旧金山原刊](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0326562) · [原刊补表](https://doi.org/10.1371/journal.pone.0326562.s001)

对最后一组启用思考后，伦敦种子 41 在第八次请求得到附逐字原文的事实矛盾。沿用现有改稿和独立确认，再用两次调用（13,656 tokens，2.980 秒）完成发布。修正版只改了结论段，写出 2019 年政策后三个月中心交通点 PM₂.₅ 的 12.7% 降幅，保留其他区域、站点和 2023 年扩展结果。它仍有另一处交通点与背景点比较范围的错误。报告、引用映射、耗时、分组回执及待验候选均保存于 `/data1/maxw/astro-dra-artifacts/review-first-pass-20261209/`。

末组预拆的两次伦敦对照在原 8 次内均未改稿，耗时 319.678／302.482 秒。后一个种子定位了原文反例，但同样额外给两次改稿与确认时，确认器仍把原句判为有证据，拒绝了改句。预留和自适应候选分别通过 554／555 项，35 项原有失败一致。实验补丁已还原，只提交核验记录。

### 2026-12-09 · 单篇文献表格的刊名归属

客户 05 第 24 项确认属实。原 PDF 第 3 页把 Xu 和 Bersi 的综述写成 *Pharmacological Research* 2025。NLM 与出版方均登记为 *Cells* 2026 年第 15 卷第 18 期，文章号 1645。原 PDF 生成时的作者请求未找到，后续真实请求已能送达刊名。现沿用权威题录的论文身份回执携带刊名及已登记的缩写。写完后，只有表格里的论文与唯一引文匹配、刊名回执实际已送达、刊名单元恰好用了另一篇已绑定来源的刊名时，才纠正该单元。旧回执没有相应字段时沿用原行为，无新增网络或模型调用。 [NLM 题录](https://pubmed.ncbi.nlm.nih.gov/42782746/) · [原刊](https://www.mdpi.com/2073-4409/15/18/1645) · [窗格 1.1 核对原 PDF](/data1/maxw/astro-dra-artifacts/cited-table-journal-20261209/pane-journal.md)

安装版固定重放原 PDF 表格，Quick 和详细发布均只把刊名单元改为 *Cells*，保留引用的 PMID 42782746、原行其余内容和引用映射。独立 Camden 对照中，正确简写原样保留，将伦敦论文刊名故意写入 Camden 行时也只改回该单元。沿用同一 DeepSeek 对客户题和异题各做两次写作配对，两臂的客户题四份均写对该刊名，未自然复现旧错。异题两臂均只能从给定摘要讨论伦敦 PM₂.₅，不能据此验证原刊正文的局部降幅。模型调用均正常结束，每臂 4 次，基线／候选中位数 11.916／10.916 秒，总量 19,528／19,636 tokens。安装回归 552／554 通过，同样 35 项既有失败。本轮只验证表格刊名，原 PDF 两处正文错刊、表格年份以及 04 的全组错归期刊仍未解决。 [原表修正前](/data1/maxw/astro-dra-artifacts/cited-table-journal-20261209/journal-replay/baseline/original-excerpt/41/report.md) · [原表修正后](/data1/maxw/astro-dra-artifacts/cited-table-journal-20261209/journal-replay/candidate-final/original-excerpt/41/report.md) · [成稿、映射及调用统计](/data1/maxw/astro-dra-artifacts/cited-table-journal-20261209/audit.json)

### 2026-12-09 · 客户 06 的错引与研究范围分别核查

窗格 1.1 将客户 PDF 的 46 处正文链接与 38 条书目对齐，并搜索 236 份可读相关发布回执。找到的多入口合并均有同一作品的标识依据。另一次同题存档的 Space-map 段在代理草稿即用了 SFUMATO 的 [23]，发布只是将该来源重编号为 [19]。以 `2ca87d5f` 的安装版固定重放同一草稿、来源和正式索引回执，两臂都找回 Space-map 的 PMID 43058204，两篇各自被正确引用。两臂首批写作达到输出上限，含目标句的第二批均正常结束。 [窗格证据链](/data1/maxw/astro-dra-artifacts/cited-table-journal-20261209/pane-06-next.md) · [基线成稿](/data1/maxw/astro-dra-artifacts/draft-owner-20261209/baseline/06-original/41/report.md:157) · [原刊题录](https://pubmed.ncbi.nlm.nih.gov/43058204/)

试给写作者附加已核实的草稿编号对应关系。06 原题第二批的读文笔记渲染后已有约 31,370 字符，附注未进入 24,000 字符的附加笔记预算。06 改写未触发。独立夜间照明的故障回放触发附注，但安装版两份及冻结写作的四份都已将 7–10% 天空亮度和 1.8% 卫星辐亮度分别引向原研究。三组安装对照的时长为 290.191／275.465、89.217／83.381、28.198／32.533 秒。两臂各 59 次调用，共 717,864／719,834 tokens。候选已撤回。 [全部回执与计时](/data1/maxw/astro-dra-artifacts/draft-owner-20261209/audit.json) · [未采用补丁](/data1/maxw/astro-dra-artifacts/draft-owner-20261209/draft-identity-note.patch) · [两项夜间照明原刊](https://pubmed.ncbi.nlm.nih.gov/29181445/) · [目测原刊](https://pubmed.ncbi.nlm.nih.gov/36656932/)

在同一个 Space-map 写作请求中，仅将两句相符的原刊段落补入 [47]。两个种子的基线都只用了摘要式的合并表述。两份候选均写出结肠息肉取 30 张切片、第 3–22 张用于最终三维模型，仍未将 CODEX 明确绑定到健康十二指肠和乙状结肠。四份均正常停止，目标仍指向原刊，分别通过 Quick 与详细发布校验。此次是原文交付的隔离验证。 [原刊](https://www.nature.com/articles/s41592-026-03310-8) · [冻结写作及两种成稿](/data1/maxw/astro-dra-artifacts/draft-owner-20261209/matched-writer/06-results)

客户原 PDF 的 [16] 把 Yeung 的多癌种验证缩成结直肠癌专题，并把平台名写成刊名。两份后续原题在引用该文时均保留多癌种和脱钙骨髓。16 份通用改写均未引此文，无法据此确认改写通过。指定文献的另一改写收到全文后仍把 CML 脱钙、两份 AML／MM 穿刺颗粒和蛋白检测的适用范围混在一起，最早可见于写作回包。窗格另定位了 HYPERION 把院内外混合试验的全部人数归为院外人群。摘要的 Methods 未限定发生地点，错误从资格判定进入写作，刊版可核对 27.4% 院内和 72.6% 院外。 [逐项审计](/data1/maxw/astro-dra-artifacts/draft-owner-20261209/pane-06-study-scope.md) · [Yeung 原刊](https://pmc.ncbi.nlm.nih.gov/articles/PMC12288386/) · [HYPERION 原刊](https://www.nejm.org/doi/full/10.1056/NEJMoa1906661)

### 2026-12-09 · 试验人群和实验样本的范围回放

固定 HYPERION 的实际摘要和原始用户条件，当前安装资格核查两次均把没有说明心脏骤停地点的方法句当成院外条件的支持。只补原刊 Methods 和 Results 两段后，两次均未把混合试验确认为纯院外试验。安装版从读文、资格核查到 Quick 和详细发布的两组配对也复现这一变化，两份基线误列 HYPERION，两份补原文稿均单列混合队列，保留正确的 TTM 950／939 与 TTM2 1900／1850。补原文前后各每次用三次模型调用，实测 27.623、28.015／29.181、27.510 秒。自动文章读取以同一 DOI 尝试时，NEJM PDF 返回 403，已知公开副本在当前运行环境返回 403 或 404。回放使用此前封存的原刊 PDF。院外 422 人可以从原刊 Table 1 的两组院外地点行核对，不等同于全试验 584 随机、581 分析。后续 IPD 结果的归属另列。 [原刊及亚组核查](/data1/maxw/astro-dra-artifacts/scope-eligibility-20261209/pane-cohorts.md) · [完整成稿](/data1/maxw/astro-dra-artifacts/scope-eligibility-20261209/e2e/author-methods/cardiac/41/report.md:15) · [原刊](https://www.nejm.org/doi/full/10.1056/NEJMoa1906661) · [后续 IPD](https://pmc.ncbi.nlm.nih.gov/articles/PMC10728804/)

在客户 05 原题的四篇同源对照中，补入三篇同一原刊的样本及平台段。两份候选稿能写出肉瘤过渡区三份样本、膝关节切片使用 Visium，以及心外膜脂肪来源的四人分组。四份资格账本仍确认全部四篇，四份成稿均保留了超过证据的范围归类。单独修改资格措辞只拦住一次摘要场景的 HYPERION 误确认，还使有据的 Jung 内脏脂肪研究两次由确认退为待核。隐藏 MeSH 两次仍误确认，移动结构化摘要的方法只挡住一次，另一份把摘要尚不能证明的条件判为排除。独立 HAPIN 对照各臂均保留两份相关试验并排除方案。运行时试验措辞已撤回。 [成稿及核查回执](/data1/maxw/astro-dra-artifacts/scope-eligibility-20261209/audit.json) · [肉瘤研究](https://pmc.ncbi.nlm.nih.gov/articles/PMC13062979/) · [膝关节研究](https://pmc.ncbi.nlm.nih.gov/articles/PMC12024688/) · [心外膜脂肪研究](https://pmc.ncbi.nlm.nih.gov/articles/PMC11399095/)

Yeung 原刊已可用现有 PMC 路径取得正文。将真实写作请求中三段同篇资料移动到该来源开头，保持其余材料逐字相同。两份移动稿仍将 CML 脱钙的结论扩至 AML／MM 穿刺颗粒，原位两份有一份正确区分，四次均正常结束。另保留一份人工核实的参考报告，改正四行关于两平台、骨髓处理、ROI 分母和 CRC 的表述，保持另篇 SITC 摘要内容及两条引用目标，已通过两种发布流程。 [原文坐标](/data1/maxw/astro-dra-artifacts/scope-eligibility-20261209/pane-cohorts.md) · [核实参考稿](/data1/maxw/astro-dra-artifacts/scope-eligibility-20261209/yeung-reviewed/report.md:32) · [逐行差异](/data1/maxw/astro-dra-artifacts/scope-eligibility-20261209/yeung-reviewed/reviewed.diff) · [Yeung 原刊](https://pmc.ncbi.nlm.nih.gov/articles/PMC12288386/)

### 2026-12-09 · 逐项验收与指南引文范围

按冻结清单把六个任务的 34 个原子问题逐项列在[客户事实与引文反馈验收表](client-feedback-status-20261209.md)。客户 01 的独立核对定位到三个写作交接结果。供者 B 分选已经送达写作，原题回包漏掉了该路线。WEMP 原表的群体 RNA 测序在另一份固定回放的写作回包被放在单细胞测序名下。较早的自然运行在回包中已把 CITE-seq 写成四类细胞的物理分选，随后引用映射准确地保留了这条错述。 [原刊、写作请求及成稿逐段核查](/data1/maxw/astro-dra-artifacts/client-claim-ledger-20261209/pane-01.md)

04 的后续自然成稿把 46 条糖尿病足指南建议及外科治疗归到第一篇的单条引文上。原刊上篇为第 1–25 条，下篇为第 26–46 条。逐篇解析 PMC 的单篇和批量 EFetch 后，按 PMCID 转换服务和原刊核对。上篇有 PMID 41326029，下篇有独立 DOI 和 PMCID。安装版从下篇 DOI 与 PMCID 取文时识别了正确书目。该次 EFetch 只交付摘要，Europe PMC 超时，其余候选分别遇到访问验证和动态页。[原自然稿](/data1/maxw/astro-dra-artifacts/live-guideline-scope-j7ytQQ/04ea8aea/output/report.md:52) · [上篇](https://pmc.ncbi.nlm.nih.gov/articles/PMC12672143/) · [下篇](https://pmc.ncbi.nlm.nih.gov/articles/PMC12754772/) · [单篇取文回执](/data1/maxw/astro-dra-artifacts/client-claim-ledger-20261209/guideline-reviewed/single-archive.json) · [批量回包](/data1/maxw/astro-dra-artifacts/client-claim-ledger-20261209/guideline-parts.xml)

以同一真实写作请求和 DeepSeek，固定两个种子、每次 3,072 输出 tokens，分别保留原摘要、附上篇末条原文、加入下篇独立来源及首末两条原文。六次请求用时 24.165–29.429 秒，输入 34,390–34,718 tokens，两次触及输出上限。摘要臂有一份将 46 条及外科内容只引上篇。加入下篇后有一份对整套建议仍只引上篇，紧接着能正确把第 26、46 条归给下篇。另一份只提及上篇主题。自动改善未通过验收。用原终稿的一个段落做人工参考，保留其他正文，按范围绑定两个原刊，详细发布和 Quick 均校验引文目标。 [请求及实际成稿](/data1/maxw/astro-dra-artifacts/client-claim-ledger-20261209/guideline-writer) · [人工核实参考稿](/data1/maxw/astro-dra-artifacts/client-claim-ledger-20261209/guideline-reviewed/report.md)

同一错句的定向审读另外跑了八次。原摘要和两篇已登记的对照各两次，审读实际只收到原句所引上篇，四次均保留原句。为了单独验证审读可见性，在两份诊断输入中临时把下篇编号也放入该句，原来的范围陈述保留，审读确认收到两篇，仍两次用上篇摘要里的整套指南概述认可「含 46 条」。再加入原刊下篇明确承接上期页码的句子，两次审读仍给出支持。补交来源可以解决证据可见性，这个错误还涉及审读对摘要所指范围的解读。共九次审读调用正常停止，单次用时 5.431–6.893 秒。写作和审读分别实际使用 224,821 和 31,572 tokens。本轮提交验收和回放记录。 [逐次统计](/data1/maxw/astro-dra-artifacts/client-claim-ledger-20261209/guideline-comparison.json) · [八次审读请求、原回包及出版结果](/data1/maxw/astro-dra-artifacts/client-claim-ledger-20261209/guideline-native-review)

窗格 1.1 另逐段对照 05 的原论文与自然成稿。Cells 综述的刊名和年份在原题与改写已有正确结果。Miranda 也有自然成稿分清腹部皮下样本、整合图谱、单核比较和空间子集，其他稿仍有细胞分母写错。Jalkanen 的正式题录已恢复，但原文明确送到写作后，首回包仍将横结肠脂肪垂写成附睾，并把相应富集结果归错。 [05 六项审计及原文坐标](/data1/maxw/astro-dra-artifacts/client-claim-ledger-20261209/pane-05.md)

### 2026-12-09 · 跨语言术语的原文与事实回放

05 两份历史写作的来源块和读文笔记都有横结肠取材的原句，成稿仍把 Jalkanen 的脂肪垂写成附睾或阑尾脂垂。独立的城市自然成稿也出现同类问题，把作者定义近地面气温的气象防辐射罩高度写成「屏幕高度」。同篇术语在该稿其他段落曾正确表达。独立眼科报告是正确对照，保留了黄斑色素光学密度、离子导入和初步研究的限定。 [05 作者 Methods](https://pmc.ncbi.nlm.nih.gov/articles/PMC12989110/pdf/#page=4) · [城市作者 Methods](https://www.nature.com/articles/s41467-026-73716-7) · [两份独立自然成稿的来源和逐字坐标](/data1/maxw/astro-dra-artifacts/source-terms-20261209/pane-independent.md)

在上述四个自然任务的原写作请求中，只试验要求在翻译时保留原词和限定。分为原基线、歧义时保留、首次使用关键术语时保留三臂，共 24 份写作至发布回放。每个任务固定同一模型、来源和输出预算。05 两臂均未恢复横结肠限定，严格保留臂两份原题把附睾和 epiploic 并写。城市的基线与严格保留臂各一份写成屏幕高度，条件臂两份写错。城市各稿分别保留地表辐射温度和近地面空气温度及昼夜两组数值。眼科严格保留臂两份都将经巩膜离子导入正确归给相关综述，作为背景的黄斑色素光学密度均未写入。三臂调用中位数分别为 23.151、26.690、25.742 秒，使用 328,905、329,491、330,201 tokens。最后一臂有两次达到输出上限。 [逐项判分](/data1/maxw/astro-dra-artifacts/source-terms-20261209/result.md) · [逐次耗时、长任务基线及引用回执](/data1/maxw/astro-dra-artifacts/source-terms-20261209/comparison.json)

另沿已有事实审读重放 05 原题和改写的两处错述，各比较两个种子，要求先逐字写出来源术语和限定后再判断。两臂共八次调用，原句均被保留。候选回包逐字引用了横结肠的英文原文，仍把「阑尾脂垂」判为受支持。保留两份订正 05 地点和富集归属的人工参考稿，以及一份订正城市术语的参考稿。均通过 Quick 与详细发布的引用目标核对。本轮试验措辞未进入运行时。 [审读回包](/data1/maxw/astro-dra-artifacts/source-terms-20261209/native) · [人工参考稿](/data1/maxw/astro-dra-artifacts/source-terms-20261209/verified-reference)

### 2026-12-09 · 大学仓储的正式论文标识与重复书目

用原刊、两份大学仓储页和 Crossref 回执复核 Sibai 的 Cell Reports 论文。两个仓储网页在 HTML 页头以 Digital Commons 的字段标明同一正式题名和 DOI，原网页解析只读通用期刊字段，把两个镜像留作无标识的普通网页。现在由定向证据读取入口保留一对无歧义的仓储题名和 DOI，并走既有书目校验。解析不调用模型。期刊日期、刊名仍由正式题录给出。没有 DOI 标签的 Flash Drought 页仍单独登记，正文提到的 DOI 未被用作身份。ResearchGate 的另一篇客户同文可以从公开原页和论文首页人工核实，DRA 采用的直取仍返回 403，该对待自动验收。安装版实取两份 Sibai 仓储页和独立河道页，均获预期 DOI。 [实时取文回执](/data1/maxw/astro-dra-artifacts/source-record-alias-20261209/after/live-read.json) · [Sibai 原刊](https://www.sciencedirect.com/science/article/pii/S2211124724015808) · [Washington University 仓储](https://digitalcommons.wustl.edu/oa_4/4959/) · [Texas Medical Center 仓储](https://digitalcommons.library.tmc.edu/uthgsbs_docs/4682/) · [存档术语来源](https://www.tandfonline.com/doi/pdf/10.1080/0361526X.2016.1160308#page=9)

用真实 HTML 与注册回执重放，三条 Sibai 候选合并为一条正式书目。另在客户 06 原稿的固定出版回放中，把既有同文第二条链接换为大学仓储页，保留原稿字节和别的来源。详细与 Quick 均合并原 [11]、[12]，原刊链接保留，书目从 37 条降到 36 条。两个独立的知情同意、河道迁移对照均从两条降到一条，Flash Drought 对照仍为两条。期刊 DOI 核查在镜像有 DOI 后沿用现有逐来源流程，回放的注册查询次数从 1 增到 3 或 2。候选安装回归 185 项通过，新增四种输入中，原代码仅在应读取仓储标识的那一种失败。 [客户端 Quick](/data1/maxw/astro-dra-artifacts/source-record-alias-20261209/after/client-06-quick.md) · [客户端精确映射](/data1/maxw/astro-dra-artifacts/source-record-alias-20261209/after/client-06-receipt.json) · [对照数据](/data1/maxw/astro-dra-artifacts/source-record-alias-20261209/after/results.json) · [安装回归](/data1/maxw/astro-dra-artifacts/source-record-alias-20261209/candidate-tests.log)

沿安装版写作和发布再用两个任务各做一组配对，验证同一证据快照。客户原题受限于所提供的 Sibai 论文，基线与候选都保留 63 份肿瘤、10 类癌的 Visium 队列，以及三类癌的 Xenium 验证，书目从三条降到一条。独立河道题保留六十年、205 km 的观测范围、两河的准线性关系，以及低沉积物供给下 Minnesota 与 Root River 的分别作用，书目从两条降到一条。合并后仍可能出现相邻同号引文。每份各一次 DeepSeek 写作，均正常停止。Sibai 基线／候选用时 4.999／5.363 秒、5,400／5,447 tokens，独立河道 4.892／4.949 秒、4,014／4,045 tokens。耗时从冻结的来源进入综合算到发布。 [Sibai 基线稿](/data1/maxw/astro-dra-artifacts/source-record-alias-20261209/before/sibai-synthesis/report.md) · [Sibai 合并稿](/data1/maxw/astro-dra-artifacts/source-record-alias-20261209/after/sibai-synthesis/report.md) · [独立河道合并稿](/data1/maxw/astro-dra-artifacts/source-record-alias-20261209/after/river-synthesis/report.md) · [作者原刊](https://doi.org/10.1029/2020JF006058)

窗格 1.1 另按题录标识复核 03 的四篇低于明确阈值的待核候选。四篇均找到已实际召回、后续明确排除的成稿。对 Oncology Research，实际写作收到 2025 JIF 4.6 和未通过的查询回执，出处和排除理由留在最终报告。无 IF 要求的独立 Xenium 题仍可使用其中的低 IF 论文。 [逐篇证据](/data1/maxw/astro-dra-artifacts/source-record-alias-20261209/pane-03.md)

### 2026-12-09 · 保留选中窗口内能装入预算的完整段落

03 改写的实际来源 [13] 已取得 Sci Adv 同版正文，原文 43,296–43,872 含 Xenium 的 24 份独立男性乳腺癌标本和 286,651 个细胞。原选段三组回包中，第二组已点选含该段的窗口 24。全局选段放入五个窗口后只余 1,230 字符，跳过整个 1,988 字符窗，并填入 1,175 字符的概述。按原三个回包和全文快照重放，选段偏移逐个复现。现在只在明确获选的合并窗口过大时，按原有查询词权重选择其中可完整纳入的原文段落，保留原始 URL 和字符位置。未改词表、调用次数或预算。 [作者原刊](https://pmc.ncbi.nlm.nih.gov/articles/PMC13614381/) · [原选段](/data1/maxw/astro-dra-artifacts/cohort-source-handoff-20261209/fixed-shi-before.json) · [候选选段](/data1/maxw/astro-dra-artifacts/cohort-source-handoff-20261209/fixed-shi-after.json)

将同一 03 改写的真实写作请求中对应论文的资料块替换为当前安装版的固定来源渲染，保留其他资料、模型和额度。两个基线没有给出 Xenium 细胞数，两个候选都正确交付 24 份与 286,651 个细胞，同时保留 SeekSpace 7 男、3 女及 143,821 个细胞核。实际段落预算前后为 11,945／11,786 字符。候选稿仍把这篇论文列为待核，资格判断与本次证据缺失分别验收。两臂各两次写作用时 21.075–22.114／23.488–24.259 秒、47,000–47,084／47,422–47,493 tokens。 [基线成稿](/data1/maxw/astro-dra-artifacts/cohort-source-handoff-20261209/before/shi/41/report.md:46) · [候选一](/data1/maxw/astro-dra-artifacts/cohort-source-handoff-20261209/after/shi/41/report.md:47) · [候选二](/data1/maxw/astro-dra-artifacts/cohort-source-handoff-20261209/after/shi/137/report.md:45)

New Haven 独立题的两臂选段及写作输入均逐字相同，四份均保留自行车观测和 156 次骑行，有一份继续沿用摘要中的混乱减法措辞。Poriborton 的两份候选多收到原刊关于意向治疗和测量子集的完整段，保留三访测量人数和主要结局。一份候选把正文的分项死亡数与表 2 的不同合计混写；原表为对照组 141，正文为 142。两题各两种子、各两臂，共八份写作与双出版回放。安装版目标测试 151 项通过，新回归在原代码复现缺段。 [New Haven Methods](https://pmc.ncbi.nlm.nih.gov/articles/PMC10862499/) · [Poriborton 原刊](https://pmc.ncbi.nlm.nih.gov/articles/PMC12911768/) · [配对请求、耗时及成稿](/data1/maxw/astro-dra-artifacts/cohort-source-handoff-20261209/fixed-writing-comparison.json) · [安装回归](/data1/maxw/astro-dra-artifacts/cohort-source-handoff-20261209/candidate-tests.log)

窗格 1.1 另回查 01 的前三条。Hernandez 的自然遗漏仍在独立检索与登记前。Gurtner 历史自然运行曾有独立搜得及入池回执，但仅交付摘要，近期稿只从其他篇来源的参考文献里找到标识。Low 两份历史自然稿已使用摘要，正文请求遇到 Wiley 403，固定原文回放有恢复方法和分母。三条均未据独立取文便标为自动解决。 [自然回执及原文坐标](/data1/maxw/astro-dra-artifacts/cohort-source-handoff-20261209/pane-01.md)


相同 DeepSeek 和三轮 Quick 预算的六个自然任务均完成。原题两臂都未登记 Shi 或 Hu，耗时 81.778／82.834 秒、17／17 次模型调用、113,508／105,804 tokens。改写只在候选登记 Shi，成稿正确给出 Xenium 和 SeekSpace 各自的数值。两臂耗时 124.088／118.397 秒、18／25 次调用、144,485／189,661 tokens。该次候选的写作输入没有使用本修复产生的缩预算段落，修复效果由上述固定回放验证。独立城市题两臂正确给出原补表的三个百分位和实际 60th 大树阈值，耗时 100.112／113.569 秒、19／19 次调用、141,588／142,230 tokens。 [全部六次实跑及来源回执](/data1/maxw/astro-dra-artifacts/cohort-source-handoff-20261209/live-comparison.json) · [03 自然改写候选](/data1/maxw/astro-dra-artifacts/cohort-source-handoff-20261209/live/candidate/03-paraphrase/output/report.md:24) · [城市原表](https://doi.org/10.1371/journal.pone.0326562.s001)

### 2026-12-09 · DiscoveryRSI 的完整后端与固定证据写作

对 gpu30 当前 8,192 tokens 的服务做两组自然 Quick 配对。两臂均两轮检索、最多四条来源、1,536 输出 tokens 并开启事实核查。DiscoveryRSI 在两题的首个检索工具请求上均收到 HTTP 400。服务未配置 vLLM 自动工具选择与工具解析器，均未产生可用报告。DeepSeek 在 77.456 秒完成城市原补表题，在 173.691 秒完成 05 衍生题。后者明确披露未召回指定论文，另述一篇不同研究。回查 PubMed，原查询把作者姓氏放入题名摘要并限定多个概念，仅改作者字段仍为零，更短的作者与主题查询将目标 PMID 排到第一。 [模型请求及真实报告](/data1/maxw/astro-dra-artifacts/discoveryrsi-role-comparison-20261209/backend/comparison.json) · [PubMed 查询回执](/data1/maxw/astro-dra-artifacts/discoveryrsi-role-comparison-20261209/backend/author-field-probe.json)

固定 05 与独立城市题已归档的同一论文资料，两模型用相同的 DRA 写作指令、两种子及 1,200 输出 tokens，共八份写作至发布回放。DiscoveryRSI 两次正确把 Jalkanen 的 epiploic appendices 写成横结肠的结肠脂肪垂，DeepSeek 两次列出横结肠位置并把它写成「阑尾脂肪垂」。两臂都写对 8 名供者、两种测量的样本数及质控后的位点和细胞核数。DiscoveryRSI 两次又把 Harmony 批次校正附加给单核测序，原文仅对空间数据使用 Harmony。DeepSeek 一次写对整合归属，一次颠倒。独立城市题四份均保留正负温差与覆盖范围，且都误译 screen height。DiscoveryRSI 两个种子在各自任务的成稿逐字相同。DeepSeek 一次触及输出上限。DeepSeek／DiscoveryRSI 写作请求中位数 8.131／56.707 秒，总用量 24,574／25,096 tokens。 [逐项核对与原刊](/data1/maxw/astro-dra-artifacts/discoveryrsi-role-comparison-20261209/result.md) · [请求、时间与发布回执](/data1/maxw/astro-dra-artifacts/discoveryrsi-role-comparison-20261209/compact-comparison.json)

面板 1.1 在同一份原报告和原文上比较三种局部改稿模型，每个模型用两个种子重做三例，经同一 DeepSeek 确认后走现有发布器。三臂使用相同请求及 768 输出 tokens，均关闭思考。普通局部输入三臂均为 0／6 修订应用。把人工确认的原文和具体冲突填进已有 claim-check 字段后，生产配置所用的 Qwen 3.8 Flash Next 为 2／6，DeepSeek 和 DiscoveryRSI 均为 0／6。两次 Qwen 修订来自同一 05 样本，修正脂肪垂及富集结果归属，保留引用、平台和其他正文，修订行没有补入「横结肠」限定。01 的混池 RNA 与单细胞质控、独立题的气象术语仍未修正。第二组改稿调用中位数 DeepSeek／DiscoveryRSI／Qwen 为 0.981／8.895／3.388 秒。DiscoveryRSI 保持为实验候选。 [对照成稿和调用统计](/data1/maxw/astro-dra-artifacts/discoveryrsi-role-comparison-20261209/revision-comparison.json) · [05 已应用的报告](/data1/maxw/astro-dra-artifacts/discoveryrsi-role-comparison-20261209/revision/attributed/client05-jalkanen/qwen/41/report.md:14)

### 2026-12-09 · 保留 PubMed 已取得的原始题录

在测试作者检索时，独立大象原始研究 PMID 17075063 的 ESearch 实际命中。候选的三次 ESummary 返回 429，后续 EFetch 返回 200。搜索适配器已经解析 XML 摘要，却只沿 ESummary 记录建立候选，成稿没有登记该论文。沿用已保存的真实 ESearch 与 EFetch 数据，用同样的 ESummary 429 条件重放。现在只补回本批 ESearch 请求中缺少摘要题录的 ID，复用已缓存的 EFetch XML 和现有的正式题录解析。保留原排名，对不匹配的、重复的或缺有效题名的 XML 记录不做恢复。恢复本身无需新增服务请求或模型调用。已有可用的 ESummary 题录仍优先。 [实际限流与取回记录](/data1/maxw/astro-dra-artifacts/author-query-fields-20261209/live/candidate/elephants/pubmed-requests.jsonl:1) · [三份真实题录快照](/data1/maxw/astro-dra-artifacts/pubmed-existing-efetch-20261209/fixtures) · [NLM 对接口的说明](https://www.nlm.nih.gov/dataguide/eutilities/how_eutilities_works.html)

05 的指定作者诊断中，把姓氏放在 title/abstract 的原查询和仅替换 author 字段均返回零条。缩短为作者字段和一个主题概念后，真实 NLM 回包把原论文置于首位。仅在工具说明中增加查询指引的首轮没有稳定恢复，系统说明与工具同时提示的第二轮也漏掉目标。该轮基线通过 Europe PMC 找到原文，写对横结肠脂肪垂。这两版措辞保留为实验材料，运行时已撤回。 [直接字段探针](/data1/maxw/astro-dra-artifacts/discoveryrsi-role-comparison-20261209/backend/author-field-probe.json) · [第一轮自然任务](/data1/maxw/astro-dra-artifacts/author-query-fields-20261209/comparison.json) · [第二轮基线正确稿](/data1/maxw/astro-dra-artifacts/author-query-fields-20261209/v2/live/baseline/05-named/output/report.md:13) · [PubMed 字段说明](https://pubmed.ncbi.nlm.nih.gov/help/#author-au)

窗格 1.1 对照近期 03 的十次自然任务。Hu 的 PMID 未进入任何一期候选，Shi 在五次改写中有四次进入候选，五次原题都未进入。四份取得 Shi 的稿中，三份给出 Xenium 分母，另一份已下载全文，写作材料没有含分母的段落。早期 03 原题曾通过 Europe PMC 匹配 Hu，摘要不足以交付原作者补表的两套分组。现有首次检索窗口回执没有继续同一查询的标识。历史名次回放显示，部分宽查询的目标远在第二页之后。 [十次自然任务及来源阶段](/data1/maxw/astro-dra-artifacts/author-query-fields-20261209/pane-03.md) · [Hu 原刊补表](https://ars.els-cdn.com/content/image/1-s2.0-S0092867426010810-mmc2.xlsx) · [Shi 原文](https://pmc.ncbi.nlm.nih.gov/articles/PMC13614381/)

在相同 DeepSeek、两轮和已保存的真实 NLM 回包下做四组配对。三组只让 ESummary 返回 429，原版三次没有登记任何资料，候选保留全部三个正确的 PMID，且最终引用均指向对应原刊。珊瑚稿区分 3–4 °C-weeks 时开始的死亡与至少 6 °C-weeks 后八个月的群落变化。大象恢复稿保留三只、可见标记和无形假标记，明确只有摘要无法查验通过测试的个体数。05 定向稿正确写出横结肠脂肪垂、组织对比和富集结果，但资格审读把包含其他解剖部位误判为与当前题矛盾，成稿因此添加了用户没有要求的「仅该部位」。不把三篇的恢复计为整体幻觉修复。 [固定响应、用量和成稿](/data1/maxw/astro-dra-artifacts/pubmed-existing-efetch-20261209/comparison.json) · [珊瑚原刊](https://www.nature.com/articles/s41586-018-0041-2) · [大象原刊](https://doi.org/10.1073/pnas.0608062103) · [05 定向成稿](/data1/maxw/astro-dra-artifacts/pubmed-existing-efetch-20261209/live/candidate/jalkanen-loss/output/report.md:3)

上述三个故障回放，原版／候选的全任务用时依次为珊瑚 10.470／99.300 秒，大象 8.152／83.601 秒，05 定向 10.028／176.162 秒。原版各 3 次模型调用便结束，候选读文、成稿及复审分别为 12、10、17 次。两份无故障大象对照都登记同一 ESummary 题录。原版只读摘要，候选自然补到正文，正确记录 Happy 一只通过及首次可见标记与假标记如何放置。该对照存在补读范围差异。安装版共有 162 项通过。旧版也会失败的独立引文覆盖测试仍失败。新增测试在旧版复现匹配记录丢失，在候选通过，并覆盖部分 ESummary 返回、重复 PMID、未请求 PMID 和来源端点。 [候选测试](/data1/maxw/astro-dra-artifacts/pubmed-existing-efetch-20261209/installed-tests.log) · [基线测试](/data1/maxw/astro-dra-artifacts/pubmed-existing-efetch-20261209/baseline-tests.log) · [大象无故障候选](/data1/maxw/astro-dra-artifacts/pubmed-existing-efetch-20261209/live/candidate/elephants-healthy/output/report.md:7)

03 的查回出版社补表和 05 的资格判断分别验收。05 定向稿两次原生资格审读均以包含多个组织部位的准确原文作为「矛盾」依据。用相同第二次审读的实际请求做两种子回放，原提示两次判支持，加一条区分包含和排他的解释后两次判矛盾。独立珊瑚、使用假标记的大象结果均判支持。限定野生大象时，两臂在仅有摘要时判待核，补原刊动物园 Methods 后正确排除。额外措辞未进入运行时。 [05 资格判断与独立对照](/data1/maxw/astro-dra-artifacts/pubmed-existing-efetch-20261209/eligibility) · [作者 Methods](https://doi.org/10.1073/pnas.0608062103)

候选和基线的无注入快测也已完成。05 原题用时 239.395／232.805 秒、29／30 次模型调用、166,494／177,723 tokens。两臂的 PubMed 首次结果相同，Europe PMC 查询和回包不同。基线在两个 Europe PMC 窗口找到 42014051，保留正式题名和 SLACS，候选的这些窗口均无该文，终稿只列两篇预印本作为符合条件的原始研究。两臂均漏 Jalkanen、Miranda。独立大象题用时 26.270／70.563 秒、5／11 次调用、12,495／36,036 tokens。基线没有搜到目标。候选使用常规 ESummary 命中，正确说明三只动物与假标记，仍缺通过测试的个体数。这些自然快测都没有登记由本修复从 EFetch 补回的题录。恢复效果来自四组固定回放。 [四次自然报告和逐条来源](/data1/maxw/astro-dra-artifacts/pubmed-existing-efetch-20261209/natural/comparison.json) · [05 原刊](https://www.e-dmj.org/journal/view.php?doi=10.4093/dmj.2025.1028)

第二轮作者检索的十二份报告均结束。05 原题和改写两臂都未召回这里跟踪的三篇正式论文。独立大象和不指定作者的原补表题两臂都召回目标，珊瑚两臂均漏目标。05 定向候选确曾发出带 [au] 的查询，额外主题字词使返回的三篇均非指定原始论文。 [全部十二份和查询记录](/data1/maxw/astro-dra-artifacts/author-query-fields-20261209/v2/comparison.json) · [保留的试验差异](/data1/maxw/astro-dra-artifacts/author-query-fields-20261209/v2/rejected.patch)

窗格 1.1 将 05 的资格问题定位到首次资格审读返回的无依据排除。多库采样与重度肥胖的原句均实际可见。「仅肠脂垂」首次出现于写作回包。报告第 59 行还有一个翻译错误，把从脂肪组织基质血管组分分出的 CD45 阳性细胞写成了脂肪细胞。用另一个隔离对照让资格模型在判定矛盾时给出字面用户要求及原因。05 两份真实输入各两次回放，候选四次均判矛盾，且用英语规划摘要代替中文原话。独立 Ziter 自行车研究在两臂均正确保留步行条件不满足、卫星条件待核，但返回的用户片段也只是改写。带作者 Methods 的野生大象限定在两臂均正确排除动物园研究。珊瑚和假标记的包含性对照仍给出支持。要求模型解释并未使这批错误判定改善，试验未进运行时。此批 24 次调用均正常终止，基线／试验中位数 1.049／1.511 秒、27,294／28,633 tokens。 [逐阶段审计](/data1/maxw/astro-dra-artifacts/pubmed-existing-efetch-20261209/pane-eligibility.md) · [判断、引文和原话回执](/data1/maxw/astro-dra-artifacts/pubmed-existing-efetch-20261209/eligibility/explicit-basis/comparison.json) · [Jalkanen 的原 Methods](https://pmc.ncbi.nlm.nih.gov/articles/PMC12989110/) · [Ziter 原刊](https://pmc.ncbi.nlm.nih.gov/articles/PMC6462107/)

### 2026-12-09 · 记录实际未派发的审读主张

05 自然稿把 Miranda 的空间数据总量写成每组约 25,000 个细胞。原文已进入写作资料，首份模型回包就写错。归档任务先在首组消耗审读预算，包含这句话的主张 8 没有派发。现在将未派发组的主张编号、批次和对应正文快照哈希保存在 Quick 的原生审读元数据。调用预算、判定、正文和引文沿用原路径。 [原刊结果与图 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC12367556/#Fig1) · [逐阶段审计](/data1/maxw/astro-dra-artifacts/eligibility-request-binding-20261209/pane.md)

固定真实归档回包，重放 05 和独立 Tacoma 的审读至保存。两份发布正文和引用逐字相同，候选元数据分别保留了未派发的 28 和 12 个主张编号，05 包括主张 8。基线在已保存报告里只留下预算耗尽状态。05 的分母错误仍在。安装版测试 90 项通过，12 项现有失败与基线相同，两条针对该交接的新增回归在基线失败。 [05 回执](/data1/maxw/astro-dra-artifacts/eligibility-request-binding-20261209/receipt-replay/candidate/miranda/summary.json) · [Tacoma 回执](/data1/maxw/astro-dra-artifacts/eligibility-request-binding-20261209/receipt-replay/candidate/tacoma/summary.json) · [候选测试](/data1/maxw/astro-dra-artifacts/eligibility-request-binding-20261209/receipt-tests.log) · [基线测试](/data1/maxw/astro-dra-artifacts/eligibility-request-binding-20261209/receipt-baseline-full.log)

另一组固定来源实验只切换资格判断模型。Qwen 3.8 让 Jalkanen 的多部位取材与 Shen 的 Xenium 分组进入对应终稿，保留了步行限制下对 Ziter 自行车研究的排除。DeepSeek 与 Qwen 都把 WEMP 的单细胞 cDNA 质控与混池 RNA 测序合成「完成了单细胞转录组测序」。四对成稿用时增加约 2 至 30 秒，模型调用数相同，没有全局切换。固定来源隔离了资格、写作和发布，召回覆盖需看自然任务。把用户原话附加到资格字段的另一轮配对没有稳定改善，试验留在归档。 [固定来源成稿与用量](/data1/maxw/astro-dra-artifacts/eligibility-request-binding-20261209/synthesis) · [WEMP 原刊图 6](https://www.frontiersin.org/journals/immunology/articles/10.3389/fimmu.2018.02193/full) · [原话配对回执](/data1/maxw/astro-dra-artifacts/eligibility-request-binding-20261209/probe)

### 2026-12-09 · DiscoveryRSI 局部改稿与整稿容量

用已安装的局部改稿、确认和发布函数，对 03、04、05、06 及两项独立题的七个实际报告片段做两种子比较。每组固定草稿、来源、请求和 DeepSeek 确认器，修订三个模型均关闭思考，输出上限 1,536 tokens。每个模型 14 次，最终均没有应用修订，保留了独立正确对照。该批只测已有来源的局部改稿。独立城市题短问题先做诊断，计入结果的是恢复原问题后的配对。记录每次请求、用量和发布稿。 [配对结果](/data1/maxw/astro-dra-artifacts/discoveryrsi-revision-20261209/comparison.json) · [窗格 1.1 的独立核对](/data1/maxw/astro-dra-artifacts/discoveryrsi-revision-20261209/pane-cases.md)

03 的 233,606 来自单细胞测序，286,651 来自另一个 Xenium 数据集。DeepSeek 与 Qwen 的改句写对 233,606，DiscoveryRSI 的改句删除错挂的细胞数，也省掉了正确数字。局部改稿的引用目录只有样本构成原句，因为原审读把关键计数连接成带多个省略号的字符串。确认请求另外收到了两处原文，DeepSeek 仍把恢复正确计数判为更换分析。只切换确认模型时，Qwen 接受正确版本，也在两种子都接受了留有错误细胞数的负例。06 的骨髓样本案例中，DiscoveryRSI 两次只保留参考 TMA 和未报告平台次序，省略用户要求的 CML、AML、MM 与平台对应。独立 Jiang 的改句识别出沥青和混凝土两种场地，确认阶段未采用。 [03 原刊](https://pmc.ncbi.nlm.nih.gov/articles/PMC13614381/) · [06 原刊图 6](https://pmc.ncbi.nlm.nih.gov/articles/PMC12288386/#fig6-18758592241308757) · [城市原刊表 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC10853255/#Tab4) · [确认对照](/data1/maxw/astro-dra-artifacts/discoveryrsi-revision-20261209/confirmation)

在 gpu30 的实际 DiscoveryRSI tokenizer 上，六份旧整稿审读输入为 5,677 至 16,627 tokens，全部超过当前 8,192 上下文减去整稿审读固定输出预算 6,144 的空间。03 实际请求返回 400。05 的一份常规写作请求输入为 43,658 tokens。完整后端先前两次自然快测也在自动工具调用处收到 400。配置及生产 5001 未切换。 [实测容量及 HTTP 回执](/data1/maxw/astro-dra-artifacts/discoveryrsi-revision-20261209/context-probe.json) · [完整后端真实快测](/data1/maxw/astro-dra-artifacts/discoveryrsi-role-comparison-20261209/backend/comparison.json)

关闭思考的局部改稿请求中位数为 DeepSeek 1.25 秒、Qwen 3.8 3.28 秒、DiscoveryRSI 5.44 秒。部署、硬件和共享负载不同。另用 DiscoveryRSI 的原生采样和思考，在 03、05 与独立物候题做 6 次回放，输出预算 3,072 tokens。2 次到输出上限，1 次在 300 秒读超时，另 3 次把推理和 JSON 混在同一字段中。取这 3 次原回复中的完整最终 JSON，重放同一改稿与确认，仍无任何修订应用。05 其中一次改稿候选分清约 25,000 个细胞总量和每组 n=4，共用确认器仍判原句成立。所有 48 份常规回放的发布正文与其各自原始发布正文逐字一致。 [原生采样日志](/data1/maxw/astro-dra-artifacts/discoveryrsi-revision-20261209/native.log) · [使用原回复最终 JSON 的诊断](/data1/maxw/astro-dra-artifacts/discoveryrsi-revision-20261209/parser-probe)

### 2026-12-09 · 局部改稿保留同源的多段原文

Shi 的归档审读用两个省略号分隔三处原文。改稿前的目录由此漏掉了实际 scRNA-seq 计数以及对应 Xenium 的两段文字。现在沿用已有的同来源逐字定位和独立摘录。当一个锚点可在已验证引文所在段落中找到、各锚点均存在于同一被引来源时，将分段的原文逐条交给改稿，保留来源编号。连续引文与 PDF 的原有定位继续使用。安装版 110 项通过，新加入的正例在基线失败，跨源和跨段锚点的对照均保留谨慎行为。 [安装版测试](/data1/maxw/astro-dra-artifacts/revision-exact-anchors-20261209/candidate-tests.log) · [同套旧版回归](/data1/maxw/astro-dra-artifacts/revision-exact-anchors-20261209/baseline-tests.log) · [Shi 原刊](https://pmc.ncbi.nlm.nih.gov/articles/PMC13614381/)

固定草稿与原文，共 36 对局部改稿至发布回放。Shi 四对的改稿目录由 1 条变为 4 条。四次候选均给 233,606 配上对应的原句，Qwen 改稿与 DeepSeek 确认的一次候选只改了目标行，基线四次均未应用。其余三次候选仍在确认阶段被拒。已应用的报告保留了 Xenium 的 24 份标本，仍未在对应行列出 286,651 个 Xenium 细胞。两臂各 64 次调用，共 310,630 和 311,596 tokens。 [配对回执](/data1/maxw/astro-dra-artifacts/revision-exact-anchors-20261209/comparison.json) · [改正并保留引文的终稿](/data1/maxw/astro-dra-artifacts/revision-exact-anchors-20261209/runs/candidate/03/qwen/137/report.md:44)

独立的 Jiang、Tacoma、London 和 Amsterdam 检查了不同的引用范围。Tacoma 的正确原句四对均保留，London 的 ULEZ 结论在本次回放仍未改正。Amsterdam 两臂各有两次修订应用，但都把两个地点的同步比较泛化为遮阴对照。作者将水体、绿地的同步对比与主要靠轮换测站的遮阴对比分开，这两次修订不计为事实改善。 [独立原文核对](/data1/maxw/astro-dra-artifacts/revision-exact-anchors-20261209/pane.md) · [Klok 原刊 Results](https://link.springer.com/article/10.1007/s00484-018-1644-x)

三组自然 Quick 对照均完成。03 原题基线／候选用时 349.735／373.543 秒，29／36 次调用，257,642／334,350 tokens，两稿都没召回 Shi。03 改写用时 339.387／413.985 秒，30／65 次调用，273,041／551,130 tokens，仅候选登记 Shi。它在初稿和终稿都把 SeekSpace 7 男／3 女与 Xenium 24 例、286,651 个细胞分开，仍缺 scRNA-seq 的 233,606。两臂来源和审读次数不同，未在自然成稿中触发这次新增的原文交接。独立树冠题用时 122.752／84.186 秒，21／14 次调用，146,852／80,866 tokens，两稿都保留 S1 表 50、60、70 百分位的数值和第 60 百分位阈值。 [六份自然报告与用量](/data1/maxw/astro-dra-artifacts/revision-exact-anchors-20261209/live-comparison.json) · [03 改写成稿](/data1/maxw/astro-dra-artifacts/revision-exact-anchors-20261209/live/candidate/03-paraphrase/output/report.md:45) · [树冠原刊及补表](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0326562)

### 2026-12-09 · 复核检索窗口、相关性排序和方法段事实

03 原题历史复跑只使用了 PubMed。两臂的首轮相同查询命中 787 条，实际只返回最前面的 8 个 PMID。五条不同的原题宽查询用默认排序和相关性排序各重放一次，所跟踪的 Hu 和 Shi 均不进前八。较窄的改写查询中，Hu 在原始排序为第 17、相关性排序为第 3。同一窄 Visium 查询两种排序都保留 Shi。独立的孕期试验查询命中 14 条，Johnson 从默认排序的第 10 移到相关性排序的第 5。复用已安装的两个检索入口，限定每次八条，重现了相应题录的登记。 [真实查询及两种排序](/data1/maxw/astro-dra-artifacts/retrieval-window-20261209/rank-probe.json) · [安装版工具及正式题录](/data1/maxw/astro-dra-artifacts/retrieval-window-20261209/tool-samples.json) · [独立阶段核查](/data1/maxw/astro-dra-artifacts/retrieval-window-20261209/pane.md) · [NLM E-utilities 文档](https://www.nlm.nih.gov/dataguide/eutilities/utilities.html)

把匹配总量和实际取回的窗口写入工具结果后，03 原题试验改用窄 Visium HD 查询并登记 Shi。一个改写试验通过 Europe PMC 补回 Shi，终稿正确区分 scRNA-seq 233,606 个细胞、Xenium 24 例与 286,651 个细胞，以及 SeekSpace 7 男、3 女。另一改写候选仍未登记这两篇。单独将测试实例的 ESearch 排序设为相关性，03 改写把 Hu 收录为 Cell 正式研究，并说明该摘要未给出分组数。另一次直接核实，Cell 和 ScienceDirect 文章页返回 403，DOI 落地为动态转址，Europe PMC 没有登记 PMC 号或补件。已知作者 S1 的官方 XLSX 仍公开可取。隔离快测缺少生产配置中的有头浏览器，是否能从有头原刊页自动找到文件仍未验收。 [Shi 改写报告](/data1/maxw/astro-dra-artifacts/retrieval-window-20261209/live/candidate/03-paraphrase/output/report.md:18) · [Hu 改写报告](/data1/maxw/astro-dra-artifacts/retrieval-relevance-20261209/live/candidate/03-paraphrase/output/report.md:7) · [出版访问回执](/data1/maxw/astro-dra-artifacts/retrieval-window-20261209/hu-route-probe.json) · [作者 S1](https://ars.els-cdn.com/content/image/1-s2.0-S0092867426010810-mmc2.xlsx)

独立自然对照设置三轮。默认基线遗漏 Johnson，窗口提示臂从 Europe PMC 登记该篇，相关性臂在 PubMed 首屏登记。两个改动臂的终稿均给出两次个人黑碳暴露的 72% 和 70% 降幅，保留同一 HAPIN 试验身份。首次独立试跑从旧配置带入了零轮哨兵值，实际未搜索。这三份结果保留作为测试启动错误，未参与质量比较。 [独立报告及检索回执](/data1/maxw/astro-dra-artifacts/retrieval-window-20261209/live-comparison.json) · [作者原文](https://pmc.ncbi.nlm.nih.gov/articles/PMC9480977/)

窗口提示候选还出现了方法段错误。03 原题的检索草稿把 3 轮中的 6 次查询写成 5 轮，并用「逐条筛查」连接数据库匹配数与候选。固定同一写作输入、模型、证据和两个种子，只给写作阶段补入按查询绑定的匹配量与返回窗口。两份结构化回放都给出 3 轮、6 次，并说明只筛查返回记录。两份基线中一份保留错误。八份定点回放都保留各自目标论文的原引文和实测值，独立对照的两次黑碳降幅完整。结构化写作回放没有测试真实检索方案改变后的终稿效果。 [方法段基线](/data1/maxw/astro-dra-artifacts/retrieval-window-20261209/methodology/client/baseline/137/report.md:3) · [方法段候选](/data1/maxw/astro-dra-artifacts/retrieval-window-20261209/methodology/client/structured/137/report.md:3) · [独立保留对照](/data1/maxw/astro-dra-artifacts/retrieval-window-20261209/methodology/independent/structured/137/report.md:11)

03 原题窗口提示试验最终用时 957.559 秒、120 次调用、1,415,986 tokens。基线为 485.991 秒、28 次、276,184 tokens。候选原题写对 Shi 的 Xenium 24 例和 286,651 个细胞，终稿仍称共检索五轮。后续成稿第 695 行又把多平台图谱超过 660,000 个细胞误归给 scRNA-seq 加 SeekSpace。首次写作没有该句，第 0230 个写作回包重新带入了检索草稿中已有的误归。03 改写基线／窗口初版／窗口位置修正版／相关性试验分别耗时 465.601／530.466／518.289／597.071 秒，44／50／45／53 次调用。改写的初版找回 Shi，位置修正版两篇均未登记，相关性试验只登记 Hu。独立基线／窗口提示／相关性试验分别耗时 495.577／450.718／472.556 秒，46／52／39 次调用。三者返回并登记了不同记录，不能把总耗时的差值归因于排序本身。窗口提示和强制相关性排序均撤回至隔离实验，结构化方法段试验未进入运行时。安装版候选 107 项通过，3 项既有失败与同套基线相同。 [原题终稿的误归](/data1/maxw/astro-dra-artifacts/retrieval-window-20261209/live/candidate/03-original/output/report.md:695) · [原刊图谱规模定义](https://pmc.ncbi.nlm.nih.gov/articles/PMC13614381/) · [完整耗时和用量](/data1/maxw/astro-dra-artifacts/retrieval-window-20261209/live-comparison.json) · [撤回的补丁](/data1/maxw/astro-dra-artifacts/retrieval-window-20261209/provider-window-experiment.patch)

### 2026-12-09 · 论文总量误归子分析的分阶段核查

窗格 1.1 独立核对了 03 原题的自然窗口候选报告。Shi 的论文摘要把超过 660,000 个细胞归于多平台图谱，结果段分别给出 scRNA-seq 233,606 个细胞、SeekSpace 143,821 个细胞核，以及 Xenium 24 个独立标本、286,651 个细胞。最早出错的是检索阶段的工作草稿 `0002`，模型已从检索工具看到完整的摘要。第一批写作没有沿用错句。第三批的写作请求 `0229` 同时包含草稿错句和正确摘要，首回复 `0230` 和续写 `0231` 又分别把总量写进双技术说明与 scRNA-seq 单行。取得的 77,525 字符原文含 233,606，定向抽取与写作视图省掉了这一段，另两项数字仍可见。8 次共享审读额度全用在第一批，第三批 29 组共 171 条均未派发，两处错句在发布回执中均为未审。发布保留正确 PMID，错在引文支持的范围。 [Shi 原刊摘要及结果](https://pmc.ncbi.nlm.nih.gov/articles/PMC13614381/) · [独立阶段核查](/data1/maxw/astro-dra-artifacts/report-aggregate-scope-20261209/pane.md) · [逐阶段回执](/data1/maxw/astro-dra-artifacts/report-aggregate-scope-20261209/audit.json)

固定 DeepSeek、当次写作资料和问题，用两种子对原题、改写及独立积雪论文任务完成 18 份写作到发布的回放。原题两份基线均复现误归。在原指令旁单独补充核对总量与各分析范围的说明，两份仍出错。只保留草稿提纲及来源线索，两份省掉总量错句，仍保留 SeekSpace 和 Xenium 的量，但报告从引用 11／12 条缩到各 2 条。改写六份都准确保留该文三项细胞数；独立积雪六份都保留 Gao 论文的随机 70／30 划分，历史跨研究汇总的误归没有在本次基线重现。本次基线／提纲／范围说明的写作中位数为 30.021／17.829／27.599 秒，总 tokens 为 325,770／317,274／327,115，分别有 1／0／2 份触及输出上限。另以相同的 6,144 输出上限做四份原题回放，只把原文漏掉的段落按同一来源补回。两个候选都保留错归，其中一份另在 scRNA-seq 行写对 233,606。四份各保留 12 条来源并正常结束，基线与补原文中位数为 46.736／48.660 秒，总 tokens 为 120,873／122,072。三个变体均留在隔离实验。 [积雪原刊](https://www.sciencedirect.com/science/article/pii/S0034425723002638) · [回放报告、引用、用量和耗时](/data1/maxw/astro-dra-artifacts/report-aggregate-scope-20261209/audit.json) · [补回的原文及偏移](/data1/maxw/astro-dra-artifacts/report-aggregate-scope-20261209/added-passage.json)

以人工定位的原句与逐字证据作为局部改稿诊断输入，比较 DeepSeek、Qwen 3.8 和 DiscoveryRSI-27B。两条 Shi 错句与独立伦敦空气质量各跑两个种子，共 18 份，经同一 DeepSeek 确认与发布。DiscoveryRSI 在两种子均给出正确的两种技术各自数字，表格候选也恢复正确的 scRNA-seq 数量。共用确认器仍判原错句成立，DiscoveryRSI 有效应用为 0／6。Qwen 同为 0／6。DeepSeek 为 2／6，均只澄清表格行里的总量属于多平台图谱，保留该行 36 位供者及原引用，另一处错句仍在。独立题三臂均提出补回 ULEZ1 市中心交通点三个月的 PM₂.₅ 降幅 12.7%，确认均未接受。三臂改稿请求中位数为 0.939／3.475／7.360 秒，分别共 7,295／7,853／7,776 tokens。DiscoveryRSI 通过 gpu30 的现有 SSH 隧道调用，生产模型和 5001 配置保持原运行状态。结果只覆盖已知问题进入改稿后的行为，未验证自动检测覆盖。 [伦敦原刊](https://www.nature.com/articles/s44407-025-00030-9) · [模型回包、判定和报告差异](/data1/maxw/astro-dra-artifacts/report-aggregate-scope-20261209/revision-audit.json)

### 2026-12-09 · 按原刊表号取得定向 Word 补表

窗格 1.1 复核客户 04 第 16 项。原资讯稿的 VM202 引文对应疼痛试验，足溃疡是另一项研究。疼痛原刊的 500 人主试验未达到疗效终点，另报告 101 人延展的次要疼痛结果。作者 S10 核实 142 人事后组在第 6 月两项疼痛指标的名义 P 值为 .0469、.0416，第 9 月为 .1918、.397。S11 中未用加巴喷丁或普瑞巴林的 76 人在第 9 月的名义 P 值为 .036、.0438。最新通用 04 原题与改写没有召回这篇 2021 年英文论文，其原题近两年中文清单仍需单独验收。 [原刊](https://doi.org/10.1111/cts.12977) · [表 S10](https://pmc-oa-opendata.s3.amazonaws.com/PMC8212761.1/CTS-14-1176-s010.docx) · [表 S11](https://pmc-oa-opendata.s3.amazonaws.com/PMC8212761.1/CTS-14-1176-s009.docx) · [人工核查及参考](/data1/maxw/astro-dra-artifacts/trial-phase-binding-20261209/author-verified.md) · [窗格核查](/data1/maxw/astro-dra-artifacts/trial-phase-binding-20261209/pane.md)

按完整原文预计审读分组成本的候选使 04 原题关键错句有两次同时收到事后组原文，基线未送到原文。固定原题、改写、教育与环境论文的四组审读至发布都未改正目标结论。基线／候选共 31／36 次调用、479,333／553,807 tokens，中位耗时 234.032／193.711 秒。两臂同为 81 项回归通过，候选已撤回。 [审读回放](/data1/maxw/astro-dra-artifacts/trial-phase-binding-20261209/audit.json)

补表漏读另有独立原因。既有路径依次解码 JATS 附件，取得前两份有表格的 Word 文件后停止。临床 S11 在 NLM 归档的文件名以 s009 结尾，名称次序无法据此推断。现在保留同版本 JATS 中附件的标签与标题。当定向补读明确给出补表编号时，先读同篇原刊明确标记该编号的表。兼容 Table S11 和 S3 Table 两种命名，沿用两份有效补件的上限和现有原文、偏移及作者来源绑定。未指定编号按原有顺序，缺少新字段的旧来源也沿用旧行为。三组安装版定向回放每臂均 12 次调用，阅读中位数 3.504／3.541 秒，总量 112,814／121,828 tokens。独立未命名的树冠查询两臂所取文件与写作输入逐字相同，两臂均保留三个百分位。 [归档 XML](https://pmc-oa-opendata.s3.amazonaws.com/PMC8212761.1/PMC8212761.1.xml) · [定向回放与下载回执](/data1/maxw/astro-dra-artifacts/trial-phase-binding-20261209/tables-audit.json) · [安装回归 69 项通过](/data1/maxw/astro-dra-artifacts/trial-phase-binding-20261209/table-tests-actual.log)

相同提问、DeepSeek 与三轮检索上限的四次自然快测均发表一条绑定正确的论文引用，无模型输出截断。04 定向基线误把第 9 月结果给 142 人。候选在终稿区分 142 人、嵌套的 76 人、101 人延展和 500 人主分析，八个指定差异及 P 值与补表一致。候选末段仍笼统称显著性集中在未用加巴喷丁类药物者，S10 本身不支持这种概括。两臂分别耗 194.331／202.117 秒、19／22 次调用、163,988／203,682 tokens。独立树冠基线缺普查区 Moran's I，并用讨论段数值代替表内城市和县数值。候选正确给出 S3 的三个尺度和权重定义，并将讨论段与表的差异明示。两臂用时 163.709／140.473 秒、25／23 次调用、180,753／171,408 tokens。 [04 基线](/data1/maxw/astro-dra-artifacts/trial-phase-binding-20261209/natural/baseline/clinical/output/report.md) · [04 候选](/data1/maxw/astro-dra-artifacts/trial-phase-binding-20261209/natural/named/clinical/output/report.md) · [树冠基线](/data1/maxw/astro-dra-artifacts/trial-phase-binding-20261209/natural/baseline/urban/output/report.md) · [树冠候选](/data1/maxw/astro-dra-artifacts/trial-phase-binding-20261209/natural/named/urban/output/report.md) · [作者 S3 表](https://doi.org/10.1371/journal.pone.0326562.s003)

### 2026-12-09 · 从期刊公开评审追溯作者论文

用 `59426450` 和 DeepSeek 各跑一次客户端原始 05、06，保留三轮检索。05 耗时 287.960 秒，40 次模型调用，297,714 tokens，取得五条引用。未召回第 24 项的 Xu 和 Bersi 综述。06 耗时 345.200 秒，30 次模型调用，242,618 tokens，取得 24 条引用。未召回第 28 项的 Hallinan 原刊。窗格 1.1 核对原 05 PDF 和 55 份提及 Xu 或 Bersi 的后续成稿，后者未见新刊年错归。原 PDF 复用回放仍将表中 2025 当作发表年，两处正文的错刊名也待专门验收。另筛查 914 份存档，在 83 个有唯一引文和可解析年份的表格单元中没有候选年份冲突。此样本没有覆盖正文或未获正式题录的记录。 [05／06 当次报告索引](/data1/maxw/astro-dra-artifacts/bibliography-claim-binding-20261209/audit.json) · [Xu、Bersi 逐页核查](/data1/maxw/astro-dra-artifacts/bibliography-claim-binding-20261209/pane.md) · [已对齐年份的筛查范围](/data1/maxw/astro-dra-artifacts/bibliography-claim-binding-20261209/dated-table-candidates.json)

另一次 06 自然归档的来源池有三个 Hallinan 的评估／公开评审条目，缺作者论文。Crossref 中三条均标为 peer-review，分别明确指向 eLife 的正式版 DOI `10.7554/elife.107070.3` 或修订审阅预印本 DOI `10.7554/elife.107070.2`。期刊正式版于 2026-05-01 上线，同版 PDF 的推荐引文仍用 eLife 2025;14:RP107070。以 2025 为引文年份的显示和正式版上线日期是两个字段。修复保存 Crossref 直接声明的 is-review-of 关系和评审文类，并在合成前沿用 4 次版本查询额度找回题录和有据的摘要。每轮最多补查两个不同的作者 DOI。评审与论文保留独立引用；两条评审指向同一 DOI 时共用已核实的论文来源。某个已登记的正式文献通过 Crossref 明确声明其 DOI 与目标 DOI 相同时，直接复用该记录。审阅预印本的引文和文本保持独立，无需把两版混成同一证据。 [原刊正式 PDF](https://cdn.elifesciences.org/articles/107070/elife-107070-v1.pdf) · [Crossref 关系约定](https://www.crossref.org/documentation/schema-library/markup-guide-metadata-segments/relationships/) · [正式版来源回执](/data1/maxw/astro-dra-artifacts/bibliography-claim-binding-20261209/eliferecord-3.json)

固定该次 06 的检索草稿及取得的来源，用同一 DeepSeek 运行现有合成与发布。基线只引评审、未能概述原刊实验。候选从作者摘要恢复 313 个基因中至少 14 个可能受脱靶影响，以及同一肿瘤块的 Visium CytAssist 与单细胞 RNA 测序佐证，引用指向作者正式版。原有 25 条来源保留，另加入正式版及明确标注的审阅预印本。四次网络请求额度内，Crossref 请求 2 次，原有 bioRxiv 请求从 4 次降为 2 次，该次核对未观察到其他已报告条目受损。已登记正式 DOI 别名的对照复用一个来源，只为另一版请求 Crossref 一次。两臂写作均一次且正常结束，整体用时 19.696／26.903 秒，模型用量 28,824／29,990 tokens。 [原 06 归档](</data1/maxw/astro-dra-artifacts/current-search-scope-zQlVAdez/xenium-crossref-primary/output/report.md>) · [配对基线](/data1/maxw/astro-dra-artifacts/bibliography-claim-binding-20261209/replay/baseline/06-original/report.md) · [配对候选](/data1/maxw/astro-dra-artifacts/bibliography-claim-binding-20261209/replay/candidate/06-original/report.md) · [别名对照与写作回执](/data1/maxw/astro-dra-artifacts/bibliography-claim-binding-20261209/audit.json)

独立 F1000Research 建筑地籍与 Royal Society 交通配时两个对照分别从评审或作者答复找回正式文章。建筑终稿保留厄瓜多尔标准、ISO 19152:2012 和 Riobamba 实施场地。交通终稿从原摘要说明模型的交通信号悖论，并保留未获得排放结果的限定。每份基线和候选均一次模型调用。地籍用时 3.375／7.083 秒、2,483／3,210 tokens，交通用时 4.045／5.094 秒、2,407／3,097 tokens。两种回归均有 12 项原有发布测试失败，新增两个定向用例通过，候选共 223 项通过。06 自然检索何时能召回这些原刊或评审仍待验证；此次修复覆盖评审已进入来源池的路径。 [地籍作者论文](https://f1000research.com/articles/13-301/v1) · [交通作者论文](https://doi.org/10.1098/rsos.251118) · [地籍成稿](/data1/maxw/astro-dra-artifacts/bibliography-claim-binding-20261209/replay/candidate/buildings/report.md) · [交通成稿](/data1/maxw/astro-dra-artifacts/bibliography-claim-binding-20261209/replay/candidate/traffic/report.md)

### 2026-12-09 · 题名和摘要检索的边界

基于 `c928563a` 做六次真实快测。检索保持三轮、每次最多八条结果、同一 DeepSeek V4.1 Flash、同一写作和审读预算。候选只给结构化 Europe PMC 主题词加 `TITLE_ABS`。对同一批历史检索词的接口回放，Jung（PMID 42014051）从第 37 位升至第 3 位，Hallinan（PMID 42065925）从第 17 位升至第 3 位。Miranda（PMID 40634602）从其中一条脂肪检索的匹配集合中消失。实时配对允许研究模型根据不同结果改变后续检索，查询、来源和外部网络耗时均会变化。 [原始接口回包](/data1/maxw/astro-dra-artifacts/record-recall-20261209/queries) · [窗格 1.1 对 05 的独立查验](/data1/maxw/astro-dra-artifacts/record-recall-20261209/pane-05.md) · [Europe PMC 检索字段说明](https://dev.europepmc.org/RestfulWebService)

| 任务 | 用时，基线／候选（秒） | 实际来源池 | 模型响应数 | 记录的总 tokens |
| --- | ---: | ---: | ---: | ---: |
| 05 脂肪组织空间转录组 | 308.967／383.527 | 7／16 | 27／39 | 164,219／309,353 |
| 06 Xenium 文献 | 395.613／438.324 | 24／24 | 37／34 | 245,034／284,555 |
| 独立城市街树残差 | 363.526／90.456 | 3／1 | 33／13 | 284,556／45,553 |

- 05 基线登记 Xu 和 Bersi 的综述，正确显示期刊 *Cells*。候选登记了 Jung，并根据原文写出人体内脏脂肪、SLACS、血管周围区域与脂肪细胞富集区域，以及探索性研究的每组两人。两份成稿都未登记 Miranda 或 Jalkanen。候选保留 Zeng 的正式引文和 hEOS–Mac3 共定位，却把待核的 Zeng 升为确认，未区分 247,406 个单核、bulk 分析的 489 人与来自一名乳腺癌患者的公开 Visium 再分析。Zeng 只有摘要进入写作，补表和原文方法均未送达。相反，候选对 ITIH5 研究本来已核到小鼠脂肪 Visium FFPE 原句，写作已收到该句，首稿和终稿仍自行追加了「必须是核心设计」的条件，并把该篇列待核。这两类问题分别涉及来源完整性和写作采用证据。 [基线](/data1/maxw/astro-dra-artifacts/record-recall-20261209/live/baseline/05-original/output/report.md) · [候选](/data1/maxw/astro-dra-artifacts/record-recall-20261209/live/title-abstract/05-original/output/report.md) · [Jung 原文](https://doi.org/10.4093/dmj.2025.1028) · [Zeng 出版社补表](https://ars.els-cdn.com/content/image/1-s2.0-S1043661826001556-mmc1.docx) · [ITIH5 原文方法 4.13](https://pmc.ncbi.nlm.nih.gov/articles/PMC13156600/)
- 06 候选从查询返回到写作均登记 Hallinan 的正式 PubMed 记录，终稿用同一链接支持乳腺面板中至少 14/313 个基因可能受脱靶影响，并保留同一肿瘤块的 Visium 和单细胞检查。终稿书目沿用无版本后缀 DOI。Crossref 以 `is-same-as` 将它和正式版 .3 绑定，两条记录的正式上线日均为 2026-05-01，终稿未显示此日期。两臂均未登记 Cervilla 和 Space-map。 [Crossref 身份回执](/data1/maxw/astro-dra-artifacts/record-recall-20261209/hallinan-crossref.json) [基线](/data1/maxw/astro-dra-artifacts/record-recall-20261209/live/baseline/06-original/output/report.md) · [候选](/data1/maxw/astro-dra-artifacts/record-recall-20261209/live/title-abstract/06-original/output/report.md:7) · [eLife 正式版](https://doi.org/10.7554/eLife.107070.3)
- 独立题两臂均只使用 PubMed，均漏掉实际测了模型残差且原表报告三个尺度的 PLOS 论文（PMID 40570061）。基线写进了几篇相关研究，错误地把 Schwarz 的 OLS／SAR 拟合比较当作残差诊断的资格依据。该误判已出现于资格回包，且引文只支持模型比较。候选说明当前材料没法回答。此配对中欧洲数据库编译改动没有被调用，时间差和报告差异无法归因于改动。独立的接口定点回放表明，宽题名主题组合可找回 PLOS 论文，但附加残差统计词的三种表达式都漏掉它。 [基线](/data1/maxw/astro-dra-artifacts/record-recall-20261209/live/baseline/urban-methods/output/report.md) · [候选](/data1/maxw/astro-dra-artifacts/record-recall-20261209/live/title-abstract/urban-methods/output/report.md) · [接口回包](/data1/maxw/astro-dra-artifacts/record-recall-20261209/method-membership.json) · [PLOS 的 S3 原表](https://doi.org/10.1371/journal.pone.0326562.s003) · [Schwarz 原表 4](https://doi.org/10.1371/journal.pone.0122051.t004)

05 的这两条问题都已进入原生审读。审读知道 Zeng 的纳入结论证据不足并建议再取全文，终稿仍保留「已确认」。审读引用 ITIH5 的小鼠脂肪原句，却沿用初稿自行加入的「核心设计」条件。两处均能定位到实际审读判断。 [Zeng 审读回包](/data1/maxw/astro-dra-artifacts/record-recall-20261209/live/title-abstract/05-original/output/traces/dra-record-recall-20261209-title-abstract-05-original/synthesis-5e3d775b7ca64359a40cfe3478b3077a/0031-native_check_response.json.gz) · [ITIH5 审读回包](/data1/maxw/astro-dra-artifacts/record-recall-20261209/live/title-abstract/05-original/output/traces/dra-record-recall-20261209-title-abstract-05-original/synthesis-5e3d775b7ca64359a40cfe3478b3077a/0055-native_check_response.json.gz)

窗格 1.1 独立核对 06。基线将 STARComm 的 35 个组织写成 35 张切片，审读改述成原文单位后判支持，未修终稿。候选保留正确单位，但失去基线的 SPLIT 正式论文及预印本，也未在正文提示自己使用的十份预印本。两臂均还有四份增刊摘要只在书目信息中体现文类。 [阶段及原文核查](/data1/maxw/astro-dra-artifacts/record-recall-20261209/pane-live-06.md) · [STARComm 作者摘要](https://pubmed.ncbi.nlm.nih.gov/43134888/)

本轮撤回全局 `TITLE_ABS` 改动。三组相关安装测试合计候选 85 项通过，基线 84 项通过并跳过改动专属断言，两边三项既有失败相同。六次成稿、模型回包、来源登记和原始接口回执已保存。 [机器对照](/data1/maxw/astro-dra-artifacts/record-recall-20261209/comparison.json) · [试验补丁](/data1/maxw/astro-dra-artifacts/record-recall-20261209/title-abstract.patch) · [候选测试](/data1/maxw/astro-dra-artifacts/record-recall-20261209/compiler-tests.log) · [基线测试](/data1/maxw/astro-dra-artifacts/record-recall-20261209/baseline-tests.log)

### 2026-12-09 · 核查纳入依据与空间样本分母

- 窗格 1.1 复核城市树冠原题的首次资格回包、写作、两轮审读及发布。Schwarz 的 OLS／SAR 拟合比较在首次资格审读就被当作残差诊断，后续成稿一边将它列为确认，一边说资料未提供残差统计。原文同时支持一阶 queen 权重及七城拟合比较，两项有用信息可作为背景保留。真正做过残差 Moran’s I 的 Velasquez-Camacho 论文在两份自然快报都未召回。 [独立原文和阶段核查](/data1/maxw/astro-dra-artifacts/criterion-grounding-20261209/criterion-urban-pane.md) · [PLOS 论文](https://doi.org/10.1371/journal.pone.0326562) · [Schwarz 原表](https://doi.org/10.1371/journal.pone.0122051.t004)
- 固定真实分组、原问题、原文和同一 DeepSeek，两种子共跑 16 次原生审读，检查 ITIH5 的附加纳入条件、Zeng 纳入结论、Schwarz 残差和一个原有正确排除。显式要求审读模型按用户原要求给出范围依据，仍两次支持 ITIH5 的额外「核心设计」条件。Zeng 两次改成范围修订，但替代句都继续以两篇已确认或合格的方式计数。Schwarz 的一份修订仍保留确认。正确排除保持。两臂各 8 次请求，用时中位 22.539／22.364 秒，记录 143,101／143,603 tokens。候选停在回放，未进入发布修订。 [分组输入与原始判定](/data1/maxw/astro-dra-artifacts/criterion-grounding-20261209/review-probe)
- 在资格模型调用本身比对三种证据提示，共 40 次请求。核查真实 01 原题、05 原题的两组证据、城市树冠误收记录及已逐字确认的阳性对照。要求先解释实际动作与所作用对象时，Schwarz 由误收变为待核，但 05 中仅基于摘要的 Zeng 被升级为确认。WEMP 有一份回包用用户并未要求四类细胞都出现在同篇作排除理由。要求引用动作与对象同处的原句，保留了真正做残差检验的阳性对照与 05 的 ITIH5，WEMP 两次仍误收，且把 Schwarz 从未证实变成了矛盾。三种写法均未采用。 [全部调用及逐字匹配](/data1/maxw/astro-dra-artifacts/criterion-grounding-20261209/comparison.json)

窗格 1.1 以 PubMed 和 Crossref 对齐 Zeng 的 DOI、PMID 和出版社 PII。出版社重读获取补表 S4 共两次 HTTP 206、98,325 字节，解出与既有记录同一 SHA-256 的 Word 正文 XML。独立的 *Journal of Cleaner Production* 同样用两次 HTTP 206、129,759 字节读到原补表。当前 DRA 在正文取不到时提前返回，出版社附件路径又只接 XLSX，所以这条证据从未进入最近一次 05 自然写作。作者同 DOI 副本的结果第 2.1、2.5 节及方法 4.4 提供另一层证据。247,406 是单核数，489 是 bulk 人数，空间部分是单例公开乳腺脂肪数据。S4 直接给出 Visium。 [现场传输和身份核查](/data1/maxw/astro-dra-artifacts/criterion-grounding-20261209/zeng-access-pane.md) · [Zeng 原刊](https://doi.org/10.1016/j.phrs.2026.108240) · [出版社补表 S4](https://ars.els-cdn.com/content/image/1-s2.0-S1043661826001556-mmc1.docx) · [核对判据](/data1/maxw/astro-dra-artifacts/criterion-grounding-20261209/verified-claims.md)

实际原题和改写各取一次冻结的完整写作请求，使用两个种子并运行当前 DRA 发布器。只补原轮未送达的 Zeng 证据。早期试验把合并列改成简单文本，另以原表格的行列布局复验。四份基线均未写空间单例，四份补入结果、方法和原表的成稿均点明空间数据来自一名患者的公开病例，保留原论文引文与分析发现。仍有成稿把 489 人混写为单核与 bulk 的总规模，或漏报已送达的 Visium。两个原题稿都把 ITIH5 重新纳入适用清单，也仍有额外纳入范围和数量未完全核实。这个对照验证了证据送达后的局部改善，自动获取和整体报告仍须另验。基线与完整证据臂各四次写作，中位 32.531／24.970 秒、187,190／191,925 tokens。后端调用并行，不能用观测时间差推断生产提速。 [基线和初始试验](/data1/maxw/astro-dra-artifacts/criterion-grounding-20261209/writer-verified-source) · [原表复验](/data1/maxw/astro-dra-artifacts/criterion-grounding-20261209/writer-verified-source-exact) · [结果、方法和原表终稿](/data1/maxw/astro-dra-artifacts/criterion-grounding-20261209/writer-results-methods-table)

### 2026-12-09 · 正文不可达时读取出版社 Word 补表

定向补读现在可把身份已绑定的公开补表交给既有段落选择和原生审读，即使正文不可达。文章页面明确列出的 Word 附件沿用 DOI 和共用标识核对。无正文页的 Elsevier 记录只在已绑定的 PubMed PII 或 Crossref 正式落地地址能够确认同一 PII 时，尝试该编号的首个 Word 补件。沿用请求额度、公开网络访问规则、原有 Word 表格解析和出版引文映射。Word 文件使用标准 ZIP 解析，校验 HTTP 范围并只解压正文 XML。补件成功的回执仍记录正文不可达。 [HTTP 范围语义](https://www.rfc-editor.org/rfc/rfc9110.html#name-range-requests) · [原作者文件传输回执](/data1/maxw/astro-dra-artifacts/publisher-word-reread-20261209/verified-transport.json)

- Zeng 的 81,491,772 字节补件实取 98,325 字节，两次范围请求。05 原题用原研究草稿、16 条同源记录、同一 DeepSeek 和审读预算，从登记后重新运行。基线和候选分别为 347.331／361.662 秒、31／17 次模型调用、293,673／238,794 tokens，两边都保留 16 条发布来源。候选在自然生成的审读补查中取回 S4，带 GSE243280 和 Visium 的原表行进入两次原生审读。终稿仍混写单核与 bulk 的规模，也未报告该公开病例的范围或平台。两边初写时的阅读内容已有差异，终稿的差异不能全归于补件。固定改写为 458.049／404.287 秒、47／50 次调用、532,561／603,714 tokens，两端各 21 条引用，既有定向补查未派发 Zeng。 [基线原题](/data1/maxw/astro-dra-artifacts/publisher-word-reread-20261209/replay/baseline/05-original/report.md) · [候选原题](/data1/maxw/astro-dra-artifacts/publisher-word-reread-20261209/replay/word-reread/05-original/report.md) · [阶段与用量](/data1/maxw/astro-dra-artifacts/publisher-word-reread-20261209/comparison.json)
- 独立 Aljoubory 题固定同一正式题录及摘要片段，运行取证、写作、原生审读和发布。基线如实写 S6 待核。两份候选逐格正确保留三种电价及两列 NPV，包括低电价下 EfW+CCS 的唯一负值。优化版根据正负变化限定盈亏平衡区间，保留原刊身份与评估设计。窗格 1.1 也找到一处超出证据的描述。S7 提供发电量和折现的运行费用，成稿将其概括为折现现金流表。最终范围实现用两次请求共 99,732 字节，比第一版少一次和 62,485 字节，两个候选的写作证据哈希相同。基线与优化版为 85.117／149.269 秒、8／10 次调用、22,481／62,676 tokens。同次各阶段并行，文本量和审读截断也影响用时。 [基线报告](/data1/maxw/astro-dra-artifacts/publisher-word-reread-20261209/replay/baseline/aljoubory/report.md) · [优化版报告](/data1/maxw/astro-dra-artifacts/publisher-word-reread-20261209/replay/word-reread-final/aljoubory/report.md:5) · [独立逐格复审](/data1/maxw/astro-dra-artifacts/publisher-word-reread-20261209/pane-independent/paired-audit.md) · [作者补表](https://ars.els-cdn.com/content/image/1-s2.0-S0959652626014617-mmc1.docx)
- 从检索开始的原题快报基线／候选为 304.039／473.645 秒、30／44 次调用、7／11 条发布来源，两边都缺 Zeng。独立精确 DOI 自然任务两边均未登记目标，无法对比取证。真实报表的可复验收益来自已登记来源的回放。安装回归基线 85 通过，候选 89 通过，两边同三项旧失败。 [自然快测](/data1/maxw/astro-dra-artifacts/publisher-word-reread-20261209/live) · [基线测试](/data1/maxw/astro-dra-artifacts/publisher-word-reread-20261209/tests-baseline.log) · [候选测试](/data1/maxw/astro-dra-artifacts/publisher-word-reread-20261209/tests-final.log)
- 05 的定点核查也走已安装取证流程。基线对平台与登记号均保留待核。候选在写作前自动取得 S4，终稿准确给出 Janesick 行的 Visium 和 GSE243280，所引仍为同篇正式记录。作者方法 4.4 与结果 2.1 仍缺，因此报告没有证实空间单例，也把 489 人误述成合计。既有审读两次重复补读该文件。此配对为 77.536／146.740 秒、7／10 次调用、30,220／92,297 tokens。 [定点基线](/data1/maxw/astro-dra-artifacts/publisher-word-reread-20261209/replay/baseline/zeng-focused/report.md) · [定点候选](/data1/maxw/astro-dra-artifacts/publisher-word-reread-20261209/replay/word-reread-final/zeng-focused/report.md:11)

### 2026-12-09 · 发布时保留实际读取的补件

定向补读在选中的附件原文段落上标记补件来源。发布以同一论文的引用编号保留这些附件链接，合并同篇记录时去重。正文中的引用仍跳到对应论文或已有的稿件版本。来源列表将附件标为已获取资料。它们的存在只证明获取和选读，逐句支持仍要看原文与报告的对应关系。 [NLM JATS 补充材料结构](https://jats.nlm.nih.gov/articleauthoring/tag-library/1.4/chapter/essay-tag-supp-mat.html)

对 05 的 Zeng 定点报告和两项独立报告做已安装回放。在同一草稿、同一来源和同一段落选取回包下，基线和候选分别运行 Quick 的引用编号及独立 SQLite 持久化展示、完整发布对象及展示。三份报告的正文哈希、论文链接和编号逐一相同。候选两种展示均保留四个实际读到的附件，旧展示均缺这些链接。Elsevier 两例复用已验明的文件原文与回包，PLOS 两臂重新走 PMC 档案读取，均返回 S1 和 S3 Word 文档，原文段落哈希相同。没有新模型调用。两臂的发布回放用时为 0.298／0.299、0.062／0.062、1.526／1.780 秒，最后一项包含两次公开附件请求。安装测试候选 224 项通过，基线 223 项通过，另有同样 12 项既有失败。 [候选对照](/data1/maxw/astro-dra-artifacts/attachment-citation-20261209/candidate/comparison.json) · [基线对照](/data1/maxw/astro-dra-artifacts/attachment-citation-20261209/baseline/comparison.json) · [独立城市报告](/data1/maxw/astro-dra-artifacts/attachment-citation-20261209/candidate/urban-statistics/quick.md) · [候选测试](/data1/maxw/astro-dra-artifacts/attachment-citation-20261209/tests-candidate.log) · [基线测试](/data1/maxw/astro-dra-artifacts/attachment-citation-20261209/tests-baseline.log)

窗格 1.1 查验 05 的正文。本次公开接口核对中，OpenAlex 有作品记录，Elsevier XML 只有题录，PubMed 和 Europe PMC 无正文档案。作者公开索引的同 DOI 稿可人工核对结果 2.1、2.5 与方法 4.4。247,406 为多队列单核数，489 为 bulk 人数，空间证据为公开数据单例再分析。补表支持平台和登记号，完整正文的自动交接与回放报告残留的分母误述仍待解决。 [查验路径及原文定位](/data1/maxw/astro-dra-artifacts/attachment-citation-20261209/pane-body.md) · [05 候选报告](/data1/maxw/astro-dra-artifacts/attachment-citation-20261209/candidate/zeng-focused/quick.md)

### 2026-12-09 · 保留 PubMed EFetch 返回的出版社编号

03 的 Hu 论文从 Europe PMC 登记时只有 PMID 或 DOI。查同一 PubMed XML 时，解析器读取并校验了出版社 PII，但构造题录回执时只传入了 PMC 编号，后续无法用 XML 确认出版社编号。现在将已解析且无歧义的 PII 一并交给现有题录回执。实际 EFetch 的冻结回放只新增该已核标识，题名、期刊、日期和 DOI 逐项相同。安装版身份测试 15 项通过，基线的四个反例均无法保留 PII。该修复只补足身份数据。补件和分组数进入成稿的验收另行比较。 [NLM 原始记录](https://pubmed.ncbi.nlm.nih.gov/42810340/) · [基线身份](/data1/maxw/astro-dra-artifacts/report-evidence-scope-20261209/pii-baseline.json) · [候选身份](/data1/maxw/astro-dra-artifacts/report-evidence-scope-20261209/pii-candidate.json) · [安装测试](/data1/maxw/astro-dra-artifacts/report-evidence-scope-20261209/tests-pii.log)

### 2026-12-09 · 检查大附表选列与跨批次写作

03 从已登记来源开始，用同一 DeepSeek、同一问题、同一来源和同一原稿回放。出版商 Table S1 是 227 行记录。按作者表里各平台的非空样本 ID 分别去重，按三种恶病质状态统计。scRNA-seq 的 19／10／14、Xenium 的 30／7／29，均能用同一工作簿逐项重数。基线改写与原题报告缺六个数字。候选按列生成有原行号的完整视图，用程序计算两列的组内不同 ID 数。原题回放和改写成稿均补齐六个数字，并链接同一篇 Cell 正式论文及作者 XLSX。原题保留同批男性乳腺癌论文的 scRNA-seq 13 本地受试者、6 男与 17 女公开资料、SeekSpace 7 男与 3 女，以及 Xenium 24 例。 [作者原表](https://ars.els-cdn.com/content/image/1-s2.0-S0092867426010810-mmc2.xlsx) · [原题基线](/data1/maxw/astro-dra-artifacts/report-evidence-scope-20261209/replay/baseline-original/original-frozen/report.md:9) · [原题候选](/data1/maxw/astro-dra-artifacts/report-evidence-scope-20261209/replay/projected-original-bound/original-frozen/report.md:19) · [改写候选](/data1/maxw/astro-dra-artifacts/report-evidence-scope-20261209/replay/projected/paraphrase/report.md:38)

改写的只下载 XLSX 试验使必需材料超出预算，写作未开始。加入选列后第一批写对了六个分组数，首批审读补入另两组来源段落使下一批的必需材料从 193,258 升至 228,083 字符，第二批跳过。完整基线刊出 20 条引用，缺末批的候选为 17 条。原题固定回放用时 512.006／503.703 秒，调用记录 61／83 次、603,073／768,680 tokens、发布 20／21 条引用。两臂的缺口计划均使用同一自然运行回包，计入调用记录，未消耗在线 tokens。改写的 711.773／393.242 秒不能用于推断提速，覆盖范围有差别。 [批次复核](/data1/maxw/astro-dra-artifacts/report-evidence-scope-20261209/paraphrase-budget-boundary.json) · [运行、报告及用量对照](/data1/maxw/astro-dra-artifacts/report-evidence-scope-20261209/comparison.json)

独立河流水质题具体询问 Abra 的未过滤 As、Co、Cr、Cu。基线只能读 Word SI1，八个目标单元格均未答出，而且把图 3 的年通量称为浓度。候选在写作前也获得 XLSX SI2，八个数均与 Figure 3 C4:F4 和 Figure 5 D4:G4 相符，分别标出年通量与平均浓度的单位。沿用既有 Word 路线的 Aljoubory 控制题也给出原 S6 的三组试算数据。独立河流三臂用时为 94.542（基线）、131.100（仅新取表）、121.104 秒（新取表及选列），调用分别 7、11、10 次。最初询问四个采样期逐次数据的试题经原作者工作簿核对不具备所求序列，另存作证据不足例。 [作者论文方法](https://eprints.gla.ac.uk/374573/1/374573.pdf#page=4) · [河流成稿逐格审核](/data1/maxw/astro-dra-artifacts/report-evidence-scope-20261209/pane-river.md)

从检索开始的两份 03 快测均为三轮、八条来源，分别 424.661／443.157 秒。两边均未登记 Hu 或 Shi，仍需自然检索验收。05 的 ITIH5 独立核查显示，资格阶段已核到小鼠脂肪和 Visium，写作实际收到相关原句。首份写作回包增设了用户未要求的「核心设计」条件，审读仍认可这一排除理由。原范围错述仍待修。 [03 基线报告](/data1/maxw/astro-dra-artifacts/report-evidence-scope-20261209/live/03-original/natural-baseline/output/report.md) · [03 候选报告](/data1/maxw/astro-dra-artifacts/report-evidence-scope-20261209/live/03-original/natural-candidate/output/report.md) · [05 逐阶段核查](/data1/maxw/astro-dra-artifacts/report-evidence-scope-20261209/pane-eligibility.md)

第三组在原地重分批也放不下时，用该批重复论文的审读前写作资料完成写作，审读仍能使用新增资料。真实改写第二批恢复发出，保留 20 条发布引用与六个已核分组数。用时 461.144 秒、66 次调用、719,172 tokens。窗格 1.1 同时发现，初版和恢复批次的成稿都把 Zhou 表的「按单元格行数」说明归给 Hu，六个数实际来自 Hu 表的 assay ID 去重。两份固定写作只改用带来源号的结构化工作表计数说明后，错误归属从两份回包中消失；其中一份又把 Cell 写成 Cancer Cell。补表选列、批次恢复、计算说明均保留为隔离变体，尚未达到主分支验收。自然河流基线为 107.061 秒且登记目标，候选为 22.698 秒且未登记来源，该自然配对不用于判定取表质量。 [批次恢复回执](/data1/maxw/astro-dra-artifacts/report-evidence-scope-20261209/replay/compact-writer/paraphrase/trace.jsonl:98) · [恢复批次后的成稿](/data1/maxw/astro-dra-artifacts/report-evidence-scope-20261209/replay/compact-writer/paraphrase/report.md:26) · [窗格逐条核对](/data1/maxw/astro-dra-artifacts/report-evidence-scope-20261209/pane-03-workbook.md) · [计算说明改写回放](/data1/maxw/astro-dra-artifacts/report-evidence-scope-20261209/worksheet-attribution) · [候选安装测试](/data1/maxw/astro-dra-artifacts/report-evidence-scope-20261209/tests-compact-writer.log)

### 2026-12-09 · 核对作者补表归属与资格核查截断

以两份真实补表报告隔离出数字串用的来源边界。在原文摘录旁标明计算结果对应的来源编号、文件和分组单位后，03 改写首批把 Hu 的六个数写成组学样本 ID 计数，另将行数说明归回 Zhou。后续写作仍触顶，终稿出现重复段和 Hu 刊名误写。原题给出六个数，仍误称只读取了部分行。独立环境工作簿对照两臂正确保住 4 个分组数和 8 个测量值，另有独立 Word 补件的九个单元格保持正确。此轮补表候选留在隔离实验。 [原题、改写、独立报告及计量](/data1/maxw/astro-dra-artifacts/workbook-source-binding-20261209/review.md) · [Hu 作者补表](https://ars.els-cdn.com/content/image/1-s2.0-S0092867426010810-mmc2.xlsx)

03 原题的五个来源共用十项资格判据，其中五项是同一原话的转述。模型在 2,048 输出 tokens 中判完 Hu，随后 JSON 截断，五个来源均显示核查不可用。把这五组转述合并，固定输入成稿将 Hu 正确列为符合条件，保留六个分组数字和刊名 Cell。城市自行车对照显示，共用一段原话的不同条件合并后会失去独立状态。两次定向小组重放保留原十项，恢复 50 条判断，Hu 的十项均有本来源的原句。隔离实现只在收到明确的长度截断后把该组分为两组，每组重查一次。安装版 209 项通过。 [资格原始回包与反例](/data1/maxw/astro-dra-artifacts/workbook-source-binding-20261209/eligibility-output-probe) · [安装版测试](/data1/maxw/astro-dra-artifacts/workbook-source-binding-20261209/tests-eligibility-split.log)

窗格 1.1 复核两次自然原题的三轮检索和来源登记，两次的前两轮实际都匹配 Hu、Shi，其默认名次均在首八之外。仍有 16 个来源位。使用现有 Europe PMC 原生工具，固定一条有明确方法字段的定向查询，实际初筛与登记把两篇都带进同一个八条窗口，33.440 秒。独立城市研究宽查询能登记指定论文，仅查一个更窄的短语时在数据库响应阶段漏掉。该试验验证单次查询到登记的路径，下一轮自然任务的自动检索覆盖仍待验收。 [自然任务逐轮追踪](/data1/maxw/astro-dra-artifacts/workbook-source-binding-20261209/pane-search.md) · [正式工具与筛选回执](/data1/maxw/astro-dra-artifacts/workbook-source-binding-20261209/pane-epmc.md)

窗格 1.1 在 03、04、05 的四份自然成稿确认同一资格阶段的长度截断，配置上限为 3,072 或 4,096，每批影响 7 或 8 篇。安装版在固定 1,700 输出 tokens 的故障对照中实际触发拆组，两次恢复请求保留 Hu 的全部十项，额外约 18 秒。更短的独立城市题未触发，两臂均保住自行车与卫星条件的区别。03 的另一份完整候选 302.835 秒，保留六个计数，缺少 Shi 已核的两个细胞总数。该次资格回答正常结束，因此拆组仍待真实预算下的成稿验收。 [四份自然任务及成稿](/data1/maxw/astro-dra-artifacts/workbook-source-binding-20261209/pane-eligibility-length.md) · [隔离故障回执](/data1/maxw/astro-dra-artifacts/workbook-source-binding-20261209/installed-eligibility/split-1700.json) · [完整候选回放](/data1/maxw/astro-dra-artifacts/workbook-source-binding-20261209/replay/split-on-length/original-frozen/report.md:24)


### 2026-12-09 · 按自然任务预算重放资格截断

固定 03 改写和 05 原题的实际来源、草稿、DeepSeek 和 3,072 输出上限，两臂均复现资格 JSON 截断。拆批候选恢复账本，03 的资格确认从 0 到 2，两个终稿均列 Hu 与 Zhang。05 基线错把 Meher 的主动脉瘤原始预印本排作非原始研究，拆批候选又把它确认为脂肪取样空间研究。对照作者 Methods，Visium HD 使用主动脉切面，脂肪细胞识别来自单核分析和免疫组化。保持术式和样本关系的既有提示改写将该篇移到待核，独立校园近视题同时漏列了原刊确认为校内实施的设备干预；该题的写作输入只有摘要。原配额、耗时、调用数、引文和回包已归档。两个资格版本均保留在隔离实验。 [完整核对](/data1/maxw/astro-dra-artifacts/eligibility-live-budget-20261209/review.md) · [窗格原文审计](/data1/maxw/astro-dra-artifacts/eligibility-live-budget-20261209/independent-audit.md) · [近视原文 Methods](https://ira.lib.polyu.edu.hk/bitstream/10397/114137/1/1-s2.0-S0161642025000041-main.pdf#page=3)

03 的未登记线索在草稿已把 Hepatology 写为 Gastroenterology。只改书目抽取提示依然返回空数组。改用同一行完整题名与明确 PMID，经官方 XML 核实后复用登记流程，两份固定题录回放分别恢复 Hepatology 的原刊与独立近视试验的正式记录、随访和两臂发生率。03 候选仍把另外两篇合格论文置为待核，正式题录的实时获取在隔离运行中也有出站拒绝，改动留在候选。 [03 书目对照](/data1/maxw/astro-dra-artifacts/eligibility-live-budget-20261209/frozen-biblio/biblio-exact/03-paraphrase/report.md:53) · [独立书目对照](/data1/maxw/astro-dra-artifacts/eligibility-live-budget-20261209/frozen-biblio/biblio-exact/myopia-lead/report.md:11) · [HCC 原刊](https://doi.org/10.1097/HEP.0000000000001714)

隔离运行接上正常可写的请求节流目录后，两个在线 PubMed EFetch 均通过。03 的 51.752 秒成稿保住 Hu、Zhang，并正确引用 Hepatology HCC 摘要。用真实题录和固定 JCR 库复放正常收集器登记，同一 PMID 和来源号在收集器里已有 2025 JIF 18.0、通过 >10，写作使用的记录却丢了 `_jcr_check`。登记回调交回索引后，写作从旧题录重建了副本。独立近视成稿恢复了 Lijiang 的两臂发生率，同时仍需核查正式结果、研究协议和二次分析的资格区分。 [在线书目报告](/data1/maxw/astro-dra-artifacts/eligibility-live-budget-20261209/live-biblio/biblio-exact/03-paraphrase/report.md:35) · [在线独立对照](/data1/maxw/astro-dra-artifacts/eligibility-live-budget-20261209/live-biblio/biblio-exact/myopia-lead/report.md:10) · [同来源的两个交接记录](/data1/maxw/astro-dra-artifacts/eligibility-live-budget-20261209/late-jif-handoff.json)

### 2026-12-09 · 迟登记论文的期刊证据交接

收集器登记来源后已有当次任务的 JCR 回执。写作只收到来源编号，再从补查材料重建记录，期刊指标随之丢失。现在保留补查题录与同一来源编号，并沿用当前任务的指标投影。面板 1.1 用官方题录构造了一个反例，整条交接旧收集记录会把错刊及其指标传给写作。第二版保留补查题录，期刊标识不同时按当次需求核对该题录的期刊。真实 XML 的错刊对照保住 Hepatology 刊名，用该刊的 18.0 取代错刊的 18.1。仅展示时也能取到正确指标，未要求指标时两臂均无值。原回归在基线上失败，安装版 246 项通过。 [面板独立核对](/data1/maxw/astro-dra-artifacts/late-source-jif-20261209/pane-handoff-audit.md) · [错刊对照](/data1/maxw/astro-dra-artifacts/late-source-jif-20261209/stale-journal-candidate.json) · [安装版测试](/data1/maxw/astro-dra-artifacts/late-source-jif-20261209/tests-v2.log)

固定原始题录、已有检索结果和草稿，两臂同用 DeepSeek、相同预算及书目恢复代码，运行实际写作和发布器。独立城市对照中，基线把 PNAS 的 9.5 写给 Nature Communications，第二版按固定目录写回 18.1 与 9.5。仅展示的对照仍按题意保留原顺序，未要求指标的对照没有引入指标。三个对照都保留两篇论文，明确自行车实测空气温度和卫星地表温度属于不同研究。排序耗时 17.669／16.818 秒，每臂三次调用。 [排序基线](/data1/maxw/astro-dra-artifacts/late-source-jif-20261209/reports/baseline/urban-order/report.md:7) · [排序第二版](/data1/maxw/astro-dra-artifacts/late-source-jif-20261209/reports-v2/candidate/urban-order/report.md:7) · [自行车原文](https://pmc.ncbi.nlm.nih.gov/articles/PMC6462107/) · [卫星原文](https://pmc.ncbi.nlm.nih.gov/articles/PMC8611034/)

03 改写在原 3,072 输出预算下，第二版写回 *Hepatology* 的 18.0、正确 DOI 及 6 人整合分析，基线把指标列为待核。两臂均发生另一个资格批次的截断，第二版还把两篇已知合格研究置于待核。双方各五次调用，耗时 58.748／52.039 秒。用 6,144 做等预算诊断，第二版仍写回正确指标，保留另两篇，但同一输入的资格 JSON 发生一次格式错误，作者摘要已有的论文纳入依然会受影响。Hu 的两类计数争议也仍存在，作者补表给出了正确口径。本轮冻结来源验证证据交接与成稿，保持应用原有的预算。 [03 对照](/data1/maxw/astro-dra-artifacts/late-source-jif-20261209/reports-v2/candidate/03/report.md:9) · [6,144 诊断](/data1/maxw/astro-dra-artifacts/late-source-jif-20261209/reports-6144-v2/candidate/03/report.md:35) · [Hepatology 原刊](https://doi.org/10.1097/HEP.0000000000001714) · [Hu 作者 Table S1](https://ars.els-cdn.com/content/image/1-s2.0-S0092867426010810-mmc2.xlsx)

6,144 的再次配对中，两臂常规结束的资格响应均有一批 JSON 解析失败，Hu 与 Zhang 仍在合格区。基线将 Hepatology 留作 IF 待核，第二版将 IF 18.0 写回，并明确剩余问题在资格预检。两臂均五次调用，59.175／64.595 秒、50,403／51,372 tokens，各发布 12 条来源。增加输出额度能解除截断，不能保证资格结果可解析。 [再次配对基线](/data1/maxw/astro-dra-artifacts/late-source-jif-20261209/reports-6144-repeat/baseline/03/report.md:5) · [再次配对第二版](/data1/maxw/astro-dra-artifacts/late-source-jif-20261209/reports-6144-repeat/candidate/03/report.md:5)

### 2026-12-09 · 资格回包格式与引文复用对照

面板 1.1 复核了两份 03 的原始资格回包。6,144 上限下两臂均正常停止，实际输出约 2,150 tokens。一个条件项将两段引文写为两个并列数组，第二个数组无键，导致四篇来源的资格结果一起丢失。账本应表示资格核查不可用。成稿将其说成论文未通过筛选，并把分组人数当作筛选条件。作者摘要支持两种技术整合和六人总数，各平台分母及分组人数仍待核。 [原始回包和作者资料核对](/data1/maxw/astro-dra-artifacts/eligibility-json-contract-20261209/pane-audit.md)

固定历史来源、问题、草稿、DeepSeek 和合成设置，从读文回放到正式发布。第一种候选只在资格调用启用 vLLM JSON schema。3,072 额度下，03 和 05 的长批次仍触顶。在 6,144 对照中，两臂均完成并正确确认三篇，分别耗时 76.382／72.130 秒，各五次请求。在 3,072 的 JSON schema 路径，SDK 抛出长度异常，实验记录缺该次实际消耗，不能直接用汇总比较成本。 [vLLM 格式文档](https://docs.vllm.ai/en/latest/features/structured_outputs/) · [短预算回执](/data1/maxw/astro-dra-artifacts/eligibility-json-contract-20261209/reports/schema/03/trace.jsonl) · [同预算 6,144 回放](/data1/maxw/astro-dra-artifacts/eligibility-json-contract-20261209/reports-6144/schema/03/report.md:5)

第二种候选允许同一来源的同一段引文一次列出它支持的多个条件。03 在 3,072 额度下，原版仅确认 Hepatology，两个候选分别带与不带 JSON schema，均在成稿确认 Hu、Zhang、Hepatology。原版长批输出 3,072 并截断，两个候选分别正常结束于 1,533 和 1,453。原版／两个候选耗时 70.924／57.261／50.226 秒，各五次调用。Hu 的成稿仍未用作者 Table S1 解决 GEO 口径问题。独立近视课题中，原版和只改格式版把 PMID 41062253 列为原始试验。两个紧凑回放均正确单列该事后分析，并保留丽江和山东两篇试验以及各臂发生率。 [03 纯文本回放](/data1/maxw/astro-dra-artifacts/eligibility-json-contract-20261209/reports/compact-text/03/report.md:5) · [独立报告](/data1/maxw/astro-dra-artifacts/eligibility-json-contract-20261209/full/compact-text/myopia/report.md:1) · [事后分析原刊](https://pubmed.ncbi.nlm.nih.gov/41062253/) · [丽江原刊](https://pubmed.ncbi.nlm.nih.gov/41170675/) · [山东原刊](https://pubmed.ncbi.nlm.nih.gov/39793658/)

05 原题的紧凑版完整确认了 Meher 预印本的八条资格项。两个句子分别涉及既往研究背景和作者对三级淋巴结构的空间测量，合起来仍无法确定 Visium HD 捕获区内是否有脂肪组织。可核的第一版作者 Methods 描述的是主动脉瘤横切面，第二版 PMC 按作者许可仅提供摘要。带 JSON schema 的候选终稿已将这一范围错误计为合格。无 schema 的候选也重现同一错误账本。紧凑候选保留在隔离实验，应用维持原资格实现。 [错误纳入的真实成稿](/data1/maxw/astro-dra-artifacts/eligibility-json-contract-20261209/full/compact/05-original/report.md:10) · [不带 schema 的资格回执](/data1/maxw/astro-dra-artifacts/eligibility-json-contract-20261209/full/compact-text/05-original/trace.jsonl) · [作者方法与样本范围核对](/data1/maxw/astro-dra-artifacts/eligibility-live-budget-20261209/independent-audit.md)

05 的无 schema 紧凑版跑完后，成稿同样确认 Meher。原版、带 schema 的紧凑版和无 schema 的紧凑版分别耗时 252.261、183.999 和 149.048 秒，调用 17、14 和 14 次，合计 203,332、176,418 和 180,770 tokens。三臂确认数量与错误结论均保留在回执中。较短耗时未改变取样归属的验收结果。 [05 无 schema 成稿](/data1/maxw/astro-dra-artifacts/eligibility-json-contract-20261209/full/compact-text/05-original/report.md:51) · [Meher 第二版作者摘要](https://pmc.ncbi.nlm.nih.gov/articles/PMC13738368/#abstract1)

### 2026-12-09 · 资格引文中的研究关系

面板 1.1 复核 05 的正式回放。Meher 的两段引文分别为脂肪组织背景与 Visium HD 对成熟三级淋巴结构的观察，实际把同一对坐标附到了八项通过判定。第二版摘要将脂肪细胞的识别与定位分别归于单核测序和免疫组织学。第一版对人主动脉瘤横切面进行 Visium HD 分析。现有摘录不足以确认测量区包含脂肪组织。当次资料可确认 Dileepan 的人网膜内脏脂肪与 Visium HD 属同一研究，并保留其预印本状态。 [窗格审计](/data1/maxw/astro-dra-artifacts/eligibility-json-contract-20261209/pane-05.md) · [Meher v1 方法](https://www.biorxiv.org/content/10.64898/2026.10.13.758932v1.full) · [Meher v2 摘要](https://pmc.ncbi.nlm.nih.gov/articles/PMC13738368/#abstract1) · [Dileepan 摘要](https://pubmed.ncbi.nlm.nih.gov/43059878/)

同模型、同冻结来源、同 3,072 额度回放三种实验。独立判据加引文索引的版本顺利解析，但 03 少一篇，05 仍误纳入 Meher，独立题误纳入协议与综述。沿用紧凑回包、把判据中的取材与方法关联写清后，03 仍确认三篇，05 成稿只确认 Dileepan。05 用时 145.449 秒，12 次调用、131,732 tokens。该稿仍含一句缺乏支持的范围推断，即只要把 PVAT 算作脂肪组织就足以确认该研究。独立题仍将事后分析和方案写进开头的合格清单。 [索引版 05](/data1/maxw/astro-dra-artifacts/eligibility-related-evidence-20261209/full/indexed/05-original/report.md:3) · [关联版 03](/data1/maxw/astro-dra-artifacts/eligibility-related-evidence-20261209/reports/relation/03/report.md:5) · [关联版 05](/data1/maxw/astro-dra-artifacts/eligibility-related-evidence-20261209/full/relation/05-original/report.md:41) · [关联版独立题](/data1/maxw/astro-dra-artifacts/eligibility-related-evidence-20261209/full/relation/myopia/report.md:1)

再区分论文自己报告的研究设计与母试验的设计。03 仍确认三篇，05 的资格账本重现 Meher 误判，成稿将 Meher 放入待核，却声称 Visium HD 用于其血管脂肪细胞。该稿还将合格预印本错说成非原始研究。独立题正确排除事后分析和方案，但将近视发生率为次要终点的山东随机试验降为待核。原题要求试验测试过近视发生率，未把它限定为主要终点。三种实验均留在隔离工作区。 [05 终稿](/data1/maxw/astro-dra-artifacts/eligibility-related-evidence-20261209/full/design/05-original/report.md:3) · [独立题原稿](/data1/maxw/astro-dra-artifacts/eligibility-related-evidence-20261209/full/design/myopia/report.md:21) · [山东试验原刊](https://pubmed.ncbi.nlm.nih.gov/39793658/)

从大学资料库完整取得山东试验的作者论文 PDF，按页提取干预方法，固定该段原文并补进两臂同一篇的原资料。资格与写作请求均收到明确的校内使用安排。原版与最后候选都在成稿保留山东的 13.3%／21.6%／27.8% 及其随访，后者仍把 STORM 事后分析计为原始试验。原版成稿正确单列该分析，即使资格账本一度收录它。两臂耗时 30.928／37.325 秒、16／22 次调用、149,602／182,143 tokens。此对照固定补读材料，未验证自然搜索能否自动取得全文。 [作者 PDF 第 3 页](https://ira.lib.polyu.edu.hk/bitstream/10397/114137/1/1-s2.0-S0161642025000041-main.pdf#page=3) · [同材料原版成稿](/data1/maxw/astro-dra-artifacts/eligibility-related-evidence-20261209/full/baseline/myopia-methods/report.md:1) · [同材料候选成稿](/data1/maxw/astro-dra-artifacts/eligibility-related-evidence-20261209/full/design/myopia-methods/report.md:1)

### 2026-12-09 · 资格回执到正文的交接对照

在上轮紧凑资格候选之上，将写作入口的“合格”标签改为初步支持，并把仍在同源视图中的反证引句与条件号交给写作。固定历史来源、DeepSeek 和 3,072 输出额度。03 合成发布用时 45.077 秒、五次调用，正文保住三篇。05 用时 171.897 秒、14 次调用，正文只计 Dileepan，Meher 待核，但表内仍把 Visium HD 与脂肪细胞并列为测量对象。独立近视题的账本正确确认丽江、山东两篇，STORM 事后分析的判定和原句已进入写作请求，成稿仍把 STORM 计为有分组发生率的试验，并因丽江主结果无显著差异将其移出主计数。 [03 成稿](/data1/maxw/astro-dra-artifacts/eligibility-writer-handoff-20261209/reports/handoff/03/report.md:3) · [05 表格与限定](/data1/maxw/astro-dra-artifacts/eligibility-writer-handoff-20261209/full/handoff/05-original/report.md:21) · [独立成稿](/data1/maxw/astro-dra-artifacts/eligibility-writer-handoff-20261209/full/handoff/myopia-methods/report.md:3)

固定实际写作请求，仅替换关于研究设计与结果的四句说明。仍使用相同模型、请求预算、来源和引文。近视题两份写作至发布耗时 14.669／17.814 秒，分别用 44,995／45,123 tokens。新稿将 STORM 单列，并保留丽江的 14.1% 对 16.9% 及山东三组发生率。05 两稿都保留一篇确认文献，正文从断定 Meher 的测量在非脂肪样本上完成，收敛为该取材范围待核。明确要求查方案的正向对照保留 234 名儿童、三个干预臂和 18 个月随访，并区分已经完成的试验。这些固定写作请求沿用存档的资料与上游回包，尚不能证明自然运行得到同样质量。 [原稿与新稿](/data1/maxw/astro-dra-artifacts/eligibility-writer-handoff-20261209/writer-only/myopia/explicit-design/report.md:3) · [05 新稿](/data1/maxw/astro-dra-artifacts/eligibility-writer-handoff-20261209/writer-only/adipose/explicit-design/report.md:25) · [方案正向对照](/data1/maxw/astro-dra-artifacts/eligibility-writer-handoff-20261209/writer-only/protocol/explicit-design/report.md:1) · [方案作者全文](https://pmc.ncbi.nlm.nih.gov/articles/PMC11687691/)

新说明接回完整合成后，03 的终资格账本仍只有三篇，但成稿计入两篇平台待核来源，合格数误报为五篇。独立题成稿增加综述转述的试验，主清单未始终区分原试验与二手报告。安装版与原版均为 260 项通过、同五项失败。两种候选保留在隔离工作区。 [03 真实成稿](/data1/maxw/astro-dra-artifacts/eligibility-writer-handoff-20261209/reports/explicit/03/report.md:5) · [独立成稿](/data1/maxw/astro-dra-artifacts/eligibility-writer-handoff-20261209/full/explicit/myopia-methods/report.md:1) · [原版测试](/data1/maxw/astro-dra-artifacts/eligibility-writer-handoff-20261209/tests-main.log) · [候选测试](/data1/maxw/astro-dra-artifacts/eligibility-writer-handoff-20261209/tests-explicit.log)

05 的新说明版以 145.726 秒、12 次调用发布。它保留 Dileepan，Meher 仍为待核，但开头把其他七篇都称作综述，和正文指出 Meher 为预印本矛盾。面板 1.1 复核确认近视题旧稿的错误已发生在首个写作回包，并定位到未进入原写作请求的 STORM 原始试验正式题录 PMID 35779695。 [05 新说明成稿](/data1/maxw/astro-dra-artifacts/eligibility-writer-handoff-20261209/full/explicit/05-original/report.md:3) · [窗格复核](/data1/maxw/astro-dra-artifacts/eligibility-writer-handoff-20261209/pane-audit.md)

以 NLM EFetch 原始 XML 登记 STORM 原始报告，两臂同加该来源并沿用山东试验方法段，其他来源和问题固定。原版与新说明候选均正确引用两年三臂未调整发生率 24.9%／20.6%／23.8%，并保留丽江与山东试验。新说明轮将 STORM 事后分析单列，原版开头仍把它计成又一篇原始试验。两臂用时 31.965／35.175 秒，调用 21／19 次、182,133／167,083 tokens。该回放验证了原始题录和正文分类交接，还未验证自然检索可自动召回母试验。 [NLM 题录](/data1/maxw/astro-dra-artifacts/eligibility-writer-handoff-20261209/storm-pubmed.xml) · [STORM 原始结果](https://pubmed.ncbi.nlm.nih.gov/35779695/) · [回放原版](/data1/maxw/astro-dra-artifacts/eligibility-writer-handoff-20261209/full/main/myopia-primary/report.md:1) · [回放候选](/data1/maxw/astro-dra-artifacts/eligibility-writer-handoff-20261209/full/explicit/myopia-primary/report.md:23)

### 2026-12-09 · 以注册号和作者参考文献找回试验原刊

STORM 二次分析的 JATS 正文给出 NCT02980445，作者书目第 11 条绑定 PMID 35779695。原稿缺失这篇主试验。现有缺口规划可随同一个待核问题标明正文已见的注册号。程序只查询该引用者实际列出的 PubMed 文献与该注册号的交集，并用 EFetch 的 DataBankList 再核对。按正常注册路径给原刊独立来源号。写作收到同一登记试验的对应出版物，分开引用原比较和二次分析。整个查找复用一次既有模型调用，每个选定试验最多两次 PubMed 请求。只要求计划方案或论文自身分析的对照未补取母试验。 [NLM PubMed SI 说明](https://pubmed.ncbi.nlm.nih.gov/help/#secondary-source-id-si) · [STORM EFetch 题录](/data1/maxw/astro-dra-artifacts/primary-reference-recovery-20261209/records/storm-primary.xml)

固定原问题、检索快照及 DeepSeek 预算，在读文至发布的配对回放内实际调用 PubMed，未向快照手工添入目标原刊。近视候选连续两次自动登记 PMID 35779695，并将两年对照／40 分钟／80 分钟三组发生率 24.9%／20.6%／23.8% 绑定主论文明示的组别。它保留山东、丽江试验，正文分开 STORM 主报告与事后分析，开头仍把后者放进合格论文列表。基线回放 27.045 秒、21 次调用、178,400 tokens，最终候选回放 25.513 秒、8 次调用、94,676 tokens。调用差额包含读文和核查调度的波动，不能归因于新增查找。 [旧稿](/data1/maxw/astro-dra-artifacts/primary-reference-recovery-20261209/full/baseline/myopia-methods/report.md:1) · [候选正文](/data1/maxw/astro-dra-artifacts/primary-reference-recovery-20261209/full/verified/myopia-methods/report.md:8) · [作者主结果](https://pubmed.ncbi.nlm.nih.gov/35779695/)

独立 SPRINT 题从 PMID 31637971 的作者书目及相同注册号找回 PMID 26551272。原稿无法引用原始试验，候选按原刊给出两臂年事件率 1.65%／2.19% 和 HR 0.75。两臂均三次调用，8.101／16.377 秒、8,280／9,445 tokens。只问该二次分析的卒中结果时，未引入主报告，两臂均保留二次论文的组别和调整后结果。明确要求查找方案的对照未新增源，05 原题也未触发该路径。安装版 249 项通过，含匹配登记、不同登记号和错误引用来源三个回归用例。本轮固定首轮检索来源，验证的是已有二次论文后的自动回溯。 [SPRINT 候选](/data1/maxw/astro-dra-artifacts/primary-reference-recovery-20261209/full/verified/sprint-primary/report.md:7) · [SPRINT 原刊](https://pubmed.ncbi.nlm.nih.gov/26551272/) · [二次分析对照](/data1/maxw/astro-dra-artifacts/primary-reference-recovery-20261209/full/verified/sprint-own/report.md) · [方案对照](/data1/maxw/astro-dra-artifacts/primary-reference-recovery-20261209/full/linked/protocol-control/report.md) · [安装测试](/data1/maxw/astro-dra-artifacts/primary-reference-recovery-20261209/tests-verified.log)

### 2026-12-09 · 实验归属和资格引文首字母

沿用归档 01 原题、改写、独立近视与城市任务以及 05 原题的实际写作请求，只变动读文阶段生成的原文摘录。试验一给同源摘录标记测量结果、准备或质控、计划或引述。试验二沿用原结构，只要求分别取出每项操作的实验单位和输出。01 原题基线仍把三名供者的群体 RNA 测序放在「单细胞」下。第一种候选保住 CD45、CD14、CD117、FcεRI 和单细胞 cDNA 质控，也区分了约十倍是 CD45 阳性细胞中的频率。成稿仍把实际未报告的单细胞实验写成平台未说明。改变选择措辞的版本在原题再次出现「单细胞层面」表述。两种改写稿都保留 Rönnberg 2023 的真正 Smart-seq2 研究，WEMP 的方法边界仍不稳定。读文候选留在隔离工作区。 [WEMP 原刊 Table 1 和 Fig. 6C](https://www.frontiersin.org/journals/immunology/articles/10.3389/fimmu.2018.02193/full) · [Smart-seq2 原刊](https://www.frontiersin.org/journals/immunology/articles/10.3389/fimmu.2023.1151754/full) · [第一种候选原题](/data1/maxw/astro-dra-artifacts/sequencing-attribution-20261209/replays/01-original/candidate/report.md:47) · [第二种候选原题](/data1/maxw/astro-dra-artifacts/sequencing-attribution-20261209/replays/01-original/select-pairs/report.md:35)

另一处可重复的故障出现在山东随机试验。模型将原文以大写开头的连续引句改成小写，导致该项资格原本两段中的一段未定位，整项丢失。资格定位仍优先逐字匹配。如果唯一差别是以普通小写词开头的引句首字母，且恢复大写后的完整原文在同一来源只出现一次，保存原文和原坐标。原回包的隔离回放，山东从仅剩条件 2 恢复至两项齐全。保持其余书目和写作材料相同，调整后的终稿恢复山东 13.3%／21.6%／27.8% 及 49 周对应关系。两臂写作用时 17.970／16.291 秒，均保留九条书目。 [原错因回执](/data1/maxw/astro-dra-artifacts/primary-reference-recovery-20261209/pane-audit.md) · [恢复后的资格账本](/data1/maxw/astro-dra-artifacts/sequencing-attribution-20261209/capitalization/case-exact/ledger.json) · [恢复后的成稿](/data1/maxw/astro-dra-artifacts/sequencing-attribution-20261209/capitalization/case-exact/report.md:20)

另做实际模型回放，两臂都保留三项原始试验及其发生率。模型仍把计划方案视为满足部分科学条件；把同一份错误回包送入两版资格程序，两版均接受这些逐字引句，该错误属于语义判断。修复不涉及术语或数字的宽松匹配。改变正文单词、ACRONYM 大小写或出现多处相同候选的三个反例保持待核。四项定向回归中，旧版只在需要恢复句首大小写的新用例失败。候选安装版 253 项通过。 [同回包语义反例](/data1/maxw/astro-dra-artifacts/sequencing-attribution-20261209/protocol-verdict/candidate/ledger.json) · [基线测试](/data1/maxw/astro-dra-artifacts/sequencing-attribution-20261209/tests-base-case.log) · [候选测试](/data1/maxw/astro-dra-artifacts/sequencing-attribution-20261209/tests-case.log)

### 2026-12-09 · 保留已核实的 PubMed 题录字段

06 的旧成稿把 PMID 41526977 的题录与出版页分别列出。当前别名流程已能将两来源号绑定到同一 DOI，但已成功处理的 PubMed 回包没有把正式日期交给写作者，已核实的空白刊名、题名也可能在来源交接时丢失。现把 PubMed 明示的期刊日期、电子发表日期随原有题录回执携带，并只在 DOI／PMID 与回执绑定成功后填入空白字段。保留原日期精度和原始正文，不增加取文或模型调用。 [PubMed](https://pubmed.ncbi.nlm.nih.gov/41526977/) · [原刊](https://doi.org/10.1186/s13059-026-03937-y)

以同一真实 ESummary 回包重放 06 的旧报告与独立湿地题。06 发布仍为 31 条来源，原号 25／30 仍指向同一 DOI。候选的写作资料和发布题录保住正式题名，写作资料也得到 Genome Biology、2026 年 1 月 12 日。独立湿地报告保持 2018 年原论文和 2019 年作者更正的两条独立 DOI，引文和正文保持原样。新回归只在基线失败，候选 124 项通过。另发的实时写作请求在 DeepSeek 后端排队超时，尚无新生成全文的质量结论。 [06 写作材料](/data1/maxw/astro-dra-artifacts/verified-bridge-metadata-20261209/candidate/06/material.txt:761) · [湿地对照](/data1/maxw/astro-dra-artifacts/verified-bridge-metadata-20261209/candidate/wetlands/result.json) · [回归](/data1/maxw/astro-dra-artifacts/verified-bridge-metadata-20261209/tests-metadata.log)

### 2026-12-09 · Full-report inline evidence repair verification

The H20 DeepSeek V4 Flash 0731 paired replay used identical archived drafts and source views. Restoring the original client 04 erroneous sentence to the complete draft exercised the repair. The candidate corrected both inline label and body, preserved the three exploratory candidate genes and original reference, and changed no other published line. Both arms made 12 model calls. The unmodified archived 04 report and the unrelated full HAPIN report were byte-identical between arms. The code also passed 31 focused tests and two-seed original and paraphrased sentence replays.

Fresh client 04 runs finished in 479 seconds (main, seven sources) and 270 seconds (candidate, one source). Neither ran the local inline edit, and retrieval differed upstream, so these runs establish application compatibility rather than comparative hallucination or speed. The HAPIN mean-versus-median error remained in both full reports. Separating the reviewer prompt's quantity attributes, inserting the linked trial's original text, and asking for a statistic-specific verdict all failed to repair that error in the frozen review requests. The fresh main report also reproduced a guideline wording error about the type 2 confidence interval, separately documented against the cited underlying analysis.

Outputs and source audit: `/data1/maxw/astro-dra-artifacts/paraptosis-source-attribution-20261209/fresh-04-audit.md`. The stress replay supplied the archived English paper to exercise the factual correction separately from Chinese-language screening.

### 2026-12-09 · Statistic transfer and source-first reading experiments

Frozen full writer requests for HAPIN and client 04 showed no benefit from expanding the numerical attribution instruction. The scoped candidate reproduced the unsupported HAPIN mean in one completed report and asserted significance for the type 2 result in both completed 04 reports. Short quote adjudication also accepted the HAPIN mean with DeepSeek and Qwen, even when the original result sentence was isolated. DiscoveryRSI completed no comparable response under the fixed timeout and output budget.

Source-first extraction with the reviewed claim hidden correctly left the HAPIN statistic unspecified in all eight runs, and correctly retained the explicit median in all four positive runs. Qwen also preserved both positive PM2.5 mean controls, whereas DeepSeek omitted that mean in both. For client 05 Miranda, all four source-first reads attached “per group” to the sample count of four and left that field unspecified for the approximately 25,000 cells. Adding this reading note to full writing did not reliably correct HAPIN. The first Miranda note replay recovered the 25,000 detail omitted by its matched baseline without writing it as a per-group cell count, but transferred a different total across analysis scopes. There is no runtime change from these experiments.

Author passages, claim-local audits and execution logs are in `/data1/maxw/astro-dra-artifacts/paraptosis-source-attribution-20261209/statistics-stage-comparison.md`.

### 2026-12-09 · Miranda review dispatch and citation interpretation

At four native review requests on the real archived 05 draft, protecting later first attempts moved dispatch from groups 1/1/1/1 to 1/2/3/4 and delivered the erroneous spatial cell count to the model. Both reports were byte-identical. The complete target row before truncation still misread the cell count as per-group, with and without a verified source-first note. HAPIN remained byte-identical. Four targeted installed tests passed. The scheduling patch is retained as an experiment, without a runtime change.

Short figure-caption adjudication retained the incorrect qualifier. Independent extraction of both source and draft let DeepSeek explain the mismatch but did not yield a corrected replacement. With a verified scope finding and original evidence, DeepSeek and Qwen local writers still retained the incorrect qualifier or deferred; publication kept the original report. Reports, exact author evidence, timings, request counts and failure receipts are indexed in `/data1/maxw/astro-dra-artifacts/paraptosis-source-attribution-20261209/miranda-scheduling-replay.md`.

### 2026-12-09 · Scope confirmation controls and real 06 source handoff

Created whole-report, citation-validated reference copies for the Miranda cell-count scope and the HAPIN unsupported mean. The installed confirmation path passed neither correct edit in four runs per case, and passed no incorrect controls. A candidate separate qualifier verdict still passed neither correct edit and admitted a swapped HAPIN group comparison in one run. That candidate remains outside runtime. See `qualifier-confirmation-audit.md` in the artifact directory below.

In the natural 06 archive, the wrong SFUMATO citation predated the writer, the correct Space-map article was absent from the same writer batch, and publication merely renumbered SFUMATO. Both matched H20 writer baselines omitted the Space-map entry. Providing the verified publication and author results made both candidate reports cite PMID 43058204 for Space-map, while retaining SFUMATO under its separate reference. The exact assay-to-specimen pairing remained incompletely stated, and the experiment did not test automatic discovery. Full requests, published reports and original-source audit are in `/data1/maxw/astro-dra-artifacts/paraptosis-source-attribution-20261209/space-map-source-handoff-replay.md`.

### 2026-12-09 · Bibliographic nomination and retrieval boundaries

Main's live bibliography handoff recovered Space-map in one of two original-draft replays. The updated nomination prompt identified it twice, but after the first-12 raw output cap. Batching three validated unregistered title leads recovered the original paper twice with two title-stage PubMed calls and kept a same-journal commentary out. The original PMID path still operates. All 166 targeted installed tests passed.

The complete synthesis path first recovered and rebound explicit PMIDs, changing the bibliography model's draft input. Neither arm nominated the Space-map reference at that later boundary. The independent rice reports were byte-identical. The lookup experiment is unmerged because restoring an article in direct replay did not yet restore it in the complete 06 report. [Details and artifacts](/data1/maxw/astro-dra-artifacts/paraptosis-source-attribution-20261209/bibliographic-batch-audit.md)

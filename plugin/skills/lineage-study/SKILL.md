---
name: lineage-study
description: Trace who influenced whom through their work. Research a field, map its family tree and tell its stories.
---

S4/S5 按 [领域版](../lineage-study/field.md) 交付代际谱系与故事书，故事书按时代讲群像，每代以人物、作品和转折串联。S1–S3 按谱系聚类分章，保留序章与章末家谱。

**研究可以复杂，阅读应该轻松。研究者需要证明自己查得足够全面，作者需要让读者愿意一直读下去。**

## 先定主线，再扩写
所有面向读者的文字先执行 [统一编辑和独立验收](../lineage-editor/focus.md)。默认用结构化写作，先把段落提纲写入缩略稿，再扩写正文，用反向提纲和删段测试复验。仅启用话语分析时读 [三项固定指标](../lineage-power/standard.md)，在收集阶段保留年份、完整名单和来源定义。正式报告保留两三个有证据的判断，关键局限随文说明，详细口径折叠。


## 研究范围与条件交付
项目先执行 [尺度与查漏](../lineage-study/scope.md)，优先于旧版固定页面要求。默认按 research/scope.json 的 scale 交付两页。S1、S2、S3 为「作品谱系」与「故事书」。S4、S5 为「代际谱系」与「故事书」，首页按年代分层居中呈现，注明分层依据。优先执行用户明确指定的组合。所有尺度默认关闭话语分析。仅用户选择或明确询问集中度、机会分配等问题时调用 lineage-power，增设第三页。

# lineage-study

围绕人、作品与方法研究传承，按用户语言交付。用户要完整领域研究时默认 deep，交付组合按研究尺度选择。用户只要核实一条关系、修图或写一章时直接走独立模块，不强加整书流程。保持用户已有材料与证据等级。

## 项目入口

1. 先查当前项目目录、工作区同主题的 project.json、PROJECT.md 和 progress.json。延续或恢复时读项目约束、最近一次 history.jsonl 记录及下一项任务，避免重建。新项目读 [执行手册](workflow.md)，用 scripts/project.py init 建在用户工作区。项目级任务从第一轮就落盘。快览用 explore，常规图书用 standard，系统研究用 deep。明确要求优先。不要把测试数据当研究资料。
2. 运行 status、next、context。先履行用户最新要求，再按优先级合并同类任务，每批解决一个问题或一组相邻缺口。缺口有更合适的前置任务时先做前置。任务表是下限，发现新关键线索主动加任务。只读当前需要的档案。每批提交资料、证据、质疑及决定，运行 status，继续下一批。上下文压缩后从磁盘恢复。不要在计划、初稿、某轮成功或例行进度后主动结束，也不要求用户逐步确认。
3. 先读 [研究模块](../lineage-research/SKILL.md) 和 [领域与图像](../lineage-research/practice.md)，先覆盖，后深查，最后换入口反查。研究数据唯一底本 research/lineage.json。每次发现改变主线的证据，更新档案、树与受影响章节，重跑反查。审查按 [验收](quality.md) 做，检查脚本只判断可验证条件。
4. 故事书项目必须调用 [总编辑](../lineage-editor/SKILL.md) 和 [策划协议](../lineage-editor/planning.md)。与研究同步建独立人物传记和故事发现库，先完成七项分析、三套方案、分篇选择和序章三版。先过 editor-structure 再逐章写作，最终执行 editor-use、editor-recall，失败按原因退回。
5. 写作读 [叙事模块](../lineage-story/SKILL.md) 及 [整书编辑](../lineage-story/book.md)。先策划总问题、章节与序章，逐章备料、写作、核实、试读和修订。资料不足立即退回研究。序章最后定稿。每次只载入一章。可视化独立读 [图谱模块](../lineage-visualization/SKILL.md) 和 [布局与验收](references/html.md)，默认多根纵向传承树，保留网络和选区交互。图与稿共用同一批说法 ID。
6. 持续执行至 audit 无阻塞、页面实际复验通过，再用 release。禁止改检查器、复制测试评语、伪造试读、缩小范围或自动循环填 pass 来消除问题。状态有缺口时只允许 preview，无法进一步推进时 limited，交代可用结论、限制、剩余任务、项目位置与重启条件。明确区分自动检查、模型模拟与真实读者反馈。

## 独立操作

- 调研单项可按 research/SKILL.md 给出有出处的判断。完整项目中有数据变化务必同步 status。
- 已有 JSON 单独制图可直接用 scripts/render.py。章节编辑、选区写作可单独调用 story/SKILL.md。收到 WebMCP 选区先读 lineage_read_selection，只按选择证据写作，用 lineage_preview_draft 交给读者预览。没有接口则支持复制选区。浏览器中增订版与项目源文件分开，收录前不自动改研究结论。
- 长期运行依赖当前会话或已授权的外部调度器。停止后文件可供恢复。仅在用户明确要求定时无人值守时按 [执行手册](workflow.md) 配置，避免重复调度。


## 编辑交接

总控调用总编辑并执行独立复述。 故事书项目遵循 [总编格式](../lineage-editor/planning.md)。

## 图文成稿

写作或审稿时先读 [从研究到独立阅读](../lineage-editor/reading.md)。研究可广，写作必须取舍。作者只看精简资料包，先写自然文章，后做证据整理。
启动研究时即为页面做 [主题调查与设计](../lineage-visualization/direction.md)，把 extra.design 写入底稿，按文章场景选图例并实测。

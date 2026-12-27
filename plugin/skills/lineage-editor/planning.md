# 项目交接格式

从项目根运行总控脚本。新项目初始化三个空对象，旧项目按需创建。分批编辑时保留其他键。模板示例均为虚构，换成项目真实 ID。无需将个人生活添为图上的边。

## research/portraits.json

以人物 ID 为键，每个人至少 C 级，提供 rank、public（可公开的连贯小传）、role（本书功能）、refs（来源 ID 数组）。核心人物至少 B，有核心人物时至少一位 A。B 补 formation 成长、choice 选择、action 行为、card 写作卡、materials 数组。A 另填 early 青年处境、habits 工作和兴趣、change 变化、contrast 反差、voice 本人说法及语境。没有证据写清已查来源与未解问题，禁止虚构。档案原文按 research/people/ID.md 保存，含生平时间线和逐项来源。public 自成一篇短传，含实际用到的全部出处，不把编辑意见、内部笔记、个人敏感资料放进 public。若材料稀少，gap 记录查过的不同入口、为何不能补及影响。主角是否展开由编辑按成文判断。

card 写出首次登场、愿望与限制、独特动作、重逢提示、读者印象如何改变。每则材料独立登记，例如
    {"id":"m1","event":"当时处境、具体行动和后果","sourceType":"同期报道，页码","refs":["s1"],"limit":"只能说明习惯，不能推断动机"}
只抽查影响人物理解的主要素材，omit 可选。采用可在章节 JSON 加 uses 数组，如
    [{"person":"p","material":"m1","scene":0,"excerpt":"这一节实际采用的原句","purpose":"建立人物辨识度"}]
scene 从零起算。逐项比对 reviews/material-use.json，不能以提及姓名冒充采用素材。正文与所选故事必须另有 sceneClaims。无关但有趣的个人细节允许保留。

## story/planning/development.json

七项分析各写成有依据的段落，字段依次为 history、generations、comparison、surprises、forks、choices、question。不适用维度说明理由。discoveries 是以故事 ID 为键的对象，每项含 change、hook、alternative、claims 说法 ID 数组。可加人物、实践、待查和可连接章节。proposals 数组至少三项，axis 依次 history、people、theme，各写 outline、gain、loss，decision 单独写选用方案及代价。parts 按正式章节顺序分篇，示意如下。
    [{"title":"另一间教室","question":"知识如何离开师门？","transition":"学徒离开以后怎样独立？","stories":["S1"],"chapters":["school","workshop"]}]
不含序章与尾声。先确定章节 ID 和 type，写入 story/order.json。骨架可在正文前审查，篇内候选要与正文共享确证说法。图谱支系名继续对应章名。

## story/planning/prologue.json

short、stages、cast 分别存约100、300、800字版本，按语言与题目调整。仅在编辑内部跟踪主要问题，不逐章检查原句。序章和尾声 type 用 prologue、epilogue，中间用 chapter。

## 审稿与返工

执行 P packet editor-recall 时只提供序章。先保存不提示姓名和答案的模拟复述，再看策划表。除总控审稿必填字段外，editor-recall 要填 timeline（用几句话说历史）、tree（凭记忆画关系，区分同时代与师承）、curiosity（读者自发问题）、mismatch（逐项对照错记和失落的主线）。editor-structure 填 orderTest、deletionTest、rejected（打乱顺序、删除人物、放弃的方案及实际影响）。editor-use 填 recognition（隐去头衔后凭什么能辨认人物）、omission（遗漏及取舍，含抽查的素材与原句）。人物单独复核还做青年期、情感理解和性格证据测试。只记住名词或没有理由跳到下一篇时 fail，repair 明确到章节、段落、原因和重查条件。人物问题退研究，选题问题退总编，场景问题退作者。复核原材料后重新提交；原材料未变须有新的独立复测和 recheck 说明。真人反馈与模拟分开报告。

## 跨领域示例

建筑史中，两人都用天井不足以说明传授。比较谁教谁做过现场测量、两块地怎样限制采光，分别说明保留和改变。音乐史可对听同一段旋律的停顿、即兴和编曲；同乐队不等于师徒。技术史中，不写“团队推动进步”就结束，追问谁守过夜班、一次故障让他改变了哪个操作、后来谁把经验写入规程。以上都是提问示范，答案须回到记录。

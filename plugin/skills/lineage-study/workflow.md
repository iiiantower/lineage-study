# 持续执行与交接

脚本在技能 scripts 目录。下文 P 代表用 Python 3.9+ 执行该目录 project.py，其他脚本也用绝对路径。Windows 自带 python 启动器失效时检查用户目录 .cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe 或已安装运行时。图片校验使用 Pillow。始终在工作区写项目，命令用 UTF-8，PowerShell 可设置 $env:PYTHONIOENCODING="utf-8"。不要读入整本 HTML 或带内嵌大图的 JSON。

## 启动与恢复

    P --root projects/topic init --topic "主题" --mode deep --brief "用户范围、质量优先、交付要求"
    P --root projects/topic status

导入已有 v1 时在 init 后加 --source 原始.json，章节拆入 story，原文件保留。空目录才能初始化。之后切换到项目根目录操作。补 PROJECT.md，写下用户原话、排除范围、用词和不可遗忘的约束。新项目先查外部参照，按覆盖表第一批立项，勿因数据校验尚未通过而停下。遇到旧 HTML 先定位旁边 JSON，只有 HTML 时提取结构化数据，保留旧图和证据。

    P next
    P context 任务ID
    P packet 任务ID
    P add T-design --priority 0 --brief "从原始馆藏核查第一件作品" --ids p1 w1
    P add T-photo --after T-design --priority 1 --brief "核对作品照片版本"
    P complete T-design --brief "结论和变更" --files research/works/w1.md
    P audit
    P preview
    P release
    P limited --brief "受限原因、仍能使用的部分及重启条件"

next 给最高优先可执行任务。status 给前八项与计数。完整队列在 reviews/acceptance.json，按需筛选键或分页，不能只看首屏。context 可用 --ids 指定少量对象和说法。packet 写入 packets，listen-章节ID 的材料自动隐藏解释与答案。关联多时读 other 中的 ID 再取小包。T- 自定义任务支持前置和输出摘要。自动任务由资料重算，不用 complete。返工优先修正材料并重跑 status。文件被改后旧的自定义完成记录也需复核。避免用整本动态底稿作为小任务的输出依赖。单一写入者串行合并，分工产物写独立批次。异常中断后检查最后一次落盘和待合并批次，再 status，不盲目重做。

## 数据与分批研究

底稿采用 [v1](../lineage-research/references/model.md)。保留 ID，建议英文数字、短横线或下划线。小批次写 packets/b01.json，包含本批新增 nodes、sources、claims、main、key 的任意子集，第一批应能构成最小有效 v1。运行 python scripts/batch.py packets/b01.json，每次先结构检查再合并，旧版存 snapshots。改动已有 ID 先取原记录，核查后 --replace 提交完整记录。撤销、删主线或调整 scope 时备份后直接编辑底稿。修改后必跑 P status。

    python scripts/seed.py branch b1
    python scripts/seed.py person p1
    python scripts/seed.py work w1
    python scripts/seed.py org o1
    python scripts/seed.py round r1
    python scripts/seed.py brief chapter1
    python scripts/seed.py chapter chapter1

模板仅供起步，不能交空模板。branch 和 round 写 packets 下同名 JSON。填写后将支系对象合入 research/coverage.json 数组。候选行允许暂缺，先记缺口。每条纳入支系 id 唯一，group 对应 nodes[].extra.group，core 为主角 ID 数组，main 为总主线中的说法 ID，refs 为外部参照 ID。reason 为独立意义，gap 为遗漏或剩余限制，turn 为转折，cross 为跨支线接触或已查无证的范围，reverse 填独立反查入口名。无独立作品的口传传统用 practice 记录可观察的实践和依据。排除行填 id、excluded 对象名、reason、refs。品牌等 org 补 extra.subtype。全局 key 填关键理由。主线说法含 note，写能支持什么、不能排除什么。sources 用 origin 记录底本。

每次反查先在独立笔记列候选，再填写轮次 entry 入口名、origin 对应底本、found 独立发现、comparison 逐项差异、changed 布尔、branches 支系 ID 数组、refs 来源 ID 数组。运行 python scripts/record.py packets/r1.json 追加到 research/reverse.json，自动关联当前主干版本。主线改变先改底稿再记录，后续重新求稳定。研究决定写 research/decisions.md，注明分歧、取舍、证据和再次开启条件。research/questions.json 存线索数组，每行含 id、title、priority、ids、status，查完写 closed 和 resolution。低优先级线索可明确记入排除范围并写原因。

## 审稿和交付

story/order.json 是按阅读顺序排列的 ID 数组。逐章写 story/ID.json 与资料包，格式见 [整书编辑](../lineage-story/book.md)。运行 P status 取得当前审查任务。python scripts/seed.py review 审查ID 创建 reviews/审查ID.json。按 [质量标准](quality.md) 做实质检查后填写，P review 审查ID --source reviews/审查ID.json 提交。修订时重新读取当前 hash 并重审，保留旧记录在 history.jsonl。仅刷新 hash 不合格。audit 有未结项返回 2，release 有未结项返回非零。预览和受限版分别输出 preview/limited，正式版输出 outputs/lineage.html、同名 JSON 和 MD，探索版是 exploration，保留预览标记。项目受影响后旧 HTML 不能代表新结论，先看 progress.json 和 outputs/last-build.json。

## 运行模式

explore 只作局部研究，至少一次独立反查，无整书验收。standard 需要两轮、主角图像调查、完整图书和试读。deep 增加全对象图像调查、逐章资料包、尾声、多轮编辑和交互验证。每轮研究使用实际可用的资料检索工具，程序不提供网络推理。定期给用户报告有意义的发现与缺口，继续执行。需要真正定时续做时，只有得到明确调度请求且环境支持才创建项目专用任务，指定绝对工作目录、频率和互斥运行。提示词包含“读取 PROJECT.md，status 后从 next 续做，按质量规范提交证据，保存进度，release 成功或受限停止时结束调度”。没有调度器时保存检查点，不承诺自动唤醒。


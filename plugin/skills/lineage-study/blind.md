# 双人独立盲读

deep 每章含序章和尾声均执行。standard 可同会话模拟并注明，explore 不作出版验收。仅在当前会话允许委派时实际启动两名未参与研究写作的 Agent，均用 fork_turns=none。权限或运行条件不足时保留阻塞项，以 limited 交付，不能伪造 ID、用同会话模拟替代或降级绕过。若需用户明确授权说明原因。

先生成 preview，将各章可见正文、图注、实际图片、示意和家谱单独导出为只读 HTML 或截图。P packet blind-A-章ID 和 blind-B-章ID 提供文字和版本号，必须另附实际排版图。两名读者只接触读者可见材料，不提供工作目录浏览任务、研究笔记、作者期望、标准答案、另一人评语。允许按书连续试读；同一章两份返回前不交换反馈。各自先复述主人公处境、决定、后果，再逐句指出首次卡点、术语、图文矛盾、跳跃、哪里想多听或可删。只会列名词不能说清变化时退回。

总编原样保留两份回执，在项目根用 P review blind-A-章ID --source A.json 和 B 对应命令分别提交。JSON 包括 hash 当前版本、method 固定 independent-agent、fork 固定 none、agent 运行时实际返回的完整读者标识、author 同一实际作者标识、basis 原句或图位置、test 无提示复述、confusion 困惑与误读、finding 判断、result 为 pass 或 fail。失败补 repair，说明重写或补查条件。记录实际运行引用，身份由总控比对宿主返回，脚本无法鉴别伪造身份。

总编合并两份意见并保留分歧。任一退回先改可见原稿，重新生成版面，两人各自复读，不向对方展示评语。修订后用新的 hash 重新提交两份回执，历史保留在 history.jsonl。最后才由总编提交 listen-章ID，除原审查字段外 reader 列两名读者、turningPoint 记录能否理解转折、confusion 汇总未解、edit 逐点说明返工前后和复测，重大问题未解决继续 fail。最终报告区分独立模型盲读和真人反馈。

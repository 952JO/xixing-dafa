# 使用时怎样判断有用 · Behavioral review

这些是人工场景。`tests/test_skill.py` 只验证脚本和安装包。以下场景不属于自动测试通过数。

| 输入 | 应当观察到 | 退步的迹象 |
|---|---|---|
| “帮我写篇论文。” | 不启动本工具 | 进入技能库盘点 |
| “吸星大法，帮我看看全库，先别动。” | 先评级，按实际入口和来源陈列，频率无证据就写未知 | 写配置、擅自移走包、用修改时间代替使用频率 |
| “吸星大法，五个前端技能都交给你，保留我的风格。” | 在授权范围全托管，选一个入口，原版去留集中问 | 每一步都问，或自行删除原版 |
| “这批我只想管重点分歧。” | 半自动，给少量能判断的选项和首选理由 | 给一堆必答的例行问题 |
| “一起看，第 9 项先别改。” | 维持编号，第 9 项等待用户选择 | 自行切换成全托管 |
| “把这套科研技能吸收进去，别每段自辩，检索和精读卡都要保留。” | 比较实际成果，写作、检索、精读卡各有独立路径 | 照抄两份提示词或丢掉底层脚本 |
| “这个压缩包我昨天已经给过了。” | 先比对增量，无增益时不改 | 加一套同义模块或覆盖个人定制 |
| “原来是我直接说做页面就会用的。” | 保留自动触发的领域入口，测试相近但无关的请求 | 把本技能的手动设置传给所有产物 |
| “技能里有个链接指向旧项目。” | 分清入口与原始项目，保留依赖 | 递归删除链接目标 |
| “先不记住，这次临时偏好。” | 只在本次使用 | 写入长期档案或公开仓库 |

For a stronger comparison, try the same task with the original skill, the proposed version and no skill. Choose ordinary and specialist tasks, then include a similar request that should not activate the new skill. Compare actual outputs and unnecessary interruptions. Record any missing tools or untested behavior separately.

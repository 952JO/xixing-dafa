# 设计取舍与公开参考 · Design notes

下面的公开材料帮助确定取舍。项目中的整合方法、场景、测试和工具在此独立编写。下列项目均非运行依赖。

| 参考 | 吸收的部分 | 本项目的选择 |
|---|---|---|
| [Agent Skills 规范](https://agentskills.io/specification) | 可携带的目录和分层资料 | 通用包只放必要字段，按宿主分别打包 |
| [Agent Skills 触发优化](https://agentskills.io/skill-creation/optimizing-descriptions) | 测试应该命中和容易误命中的请求 | 同时保留旧用户说法、冷门专项和近邻反例 |
| [Agent Skills 效果评估](https://agentskills.io/skill-creation/evaluating-skills) 与 [OpenAI 的技能评测实践](https://developers.openai.com/blog/eval-skills) | 在同等条件下与旧版本或无技能基线比较 | 以产物为准，小改可以复用旧证据，不固定每次跑完整套评测 |
| [Morrison Lab · consolidate-skills](https://github.com/Morrison-Lab/ai-config/blob/main/skills/consolidate-skills/SKILL.md) | 区分同义入口、真正重复与相邻职责，照顾旧的调用方式 | 优先复用已有主入口，只在需要精确兼容时保留转接 |
| [skill-compact](https://github.com/JuanJoseGonGi/skill-compact) | 盘点、追踪来源、保留恢复路径 | 工具处理文件事实，模型评判语义，重复率不决定去留 |
| [skill-cleaner](https://github.com/trleo/skill-cleaner) | 区分审计与退出，保留恢复选择 | 旧版由使用者单独决定去留，默认不清理 |
| [Claude Code Skills](https://code.claude.com/docs/en/skills) 与 [OpenAI Skills](https://developers.openai.com/codex/skills/) | 不同宿主对技能调用有不同约定 | Codex 包含 agents/openai.yaml，Claude 包在头部加手动开关，其他宿主给出显式指令 |

## Why the three operations are separate

A good cleanup can end without merging anything. A good intake can reject every suggestion in a new package. A useful fusion can leave a specialized utility independently maintained. The agent should be able to explain these decisions in terms of a real user task.

Names, hashes, paths and policy hints are useful observations. They cannot tell whether a new source improves a user's work. The agent reads the actual instructions and traces any critical tool or file handoff. It checks the result against the user's own examples. The included inspector only reads source metadata and ordinary links. It never installs a source, executes its code or retires an entry.

The public examples use fictional material and workflows adapted from practical skill maintenance. No user history, preference file or existing third-party skill package is needed.

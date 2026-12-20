![吸星大法 · Xixing Dafa](docs/cover.svg)

中文 · [English](README.en.md)　|　[下载安装包](https://github.com/952JO/xixing-dafa/releases/latest) · [实际案例](docs/field-guide.md) · [设计依据](docs/choices.md)

# 吸星大法

**把别人的好方法，炼成自己顺手的技能。**

你的 Agent 里装了五套前端技能。一个要求先做视觉探索，一个坚持完整审查，还有一个改个按钮都要先问五个问题。你其实只想让手机键盘别再挡住保存按钮。

吸星大法让 Agent 先读懂你手里的技能，再按你真正做的事重新组织它们。好用的脚本、审美经验和个人习惯留下，重复流程、无效规则和相互打架的指令逐项处理。以后再遇到好技能，继续往现有版本里吸收。

> 贪多嚼不烂，尽量别太杂。

## 三种功法

| 功法 | 适合什么情况 | 得到什么 |
|---|---|---|
| **洗髓** | 一个技能越改越重，或整库乱了 | 盘点、分级、判断正负作用，按需直接优化 |
| **吸星** | 看到一套新技能，想知道值不值得学 | 从本地、GitHub、ZIP 或粘贴内容中找到能改善现有结果的部分 |
| **炼化** | 好几套技能都管同一件事 | 一个适合你的入口，专项按需调用，保留原来的常用说法与工具 |

三个动作可以单用，也可以一起做。旧版去留单独问你。你没选，原件就留着。

## 一分钟上手

从 [Releases](https://github.com/952JO/xixing-dafa/releases/latest) 选一个包。解压后把整个 `xixing-dafa` 文件夹放到宿主识别的技能目录，避免多套一层。已有同名目录时先比较本地修改。

| 宿主 | 下载与放置示例 | 怎么叫它 |
|---|---|---|
| Codex | [Codex 版](https://github.com/952JO/xixing-dafa/releases/latest/download/xixing-dafa-codex.zip) → 用户技能目录，如 `~/.codex/skills/` | `$xixing-dafa` 或从技能列表选择 |
| Claude Code | [Claude 版](https://github.com/952JO/xixing-dafa/releases/latest/download/xixing-dafa-claude.zip) → `~/.claude/skills/` | `/xixing-dafa` |
| 其他支持 SKILL.md 的 Agent | [通用版](https://github.com/952JO/xixing-dafa/releases/latest/download/xixing-dafa-portable.zip) → 宿主指定的技能目录 | 手动选择或明确点名，支持手动开关时同时开启 |

**吸星大法本身只在你点名时工作。** Codex 和 Claude 版带对应的手动调用设置。通用版通过指令限定启动条件，宿主是否仍会展示或加载描述取决于平台。炼化后的科研技能仍可在写论文时调用，前端技能仍可在改页面时调用。

在 Codex 里试试这些请求，每一行都能单独用。

```text
$xixing-dafa 洗髓。先看个人技能库，按优先级列出用途、调用证据和去留建议，先别动。
$xixing-dafa 吸星。读这个 GitHub 链接，对比我现有的设计技能，只告诉我它强在哪。
$xixing-dafa 炼化。把这两套科研技能合成一个。保留检索、精读卡和绘图，减少防御性写法。交给你做。
$xixing-dafa 把这个新版 ZIP 吸收到上次的前端技能里，保留我的手改，不重复安装。
```

只有对话权限时也能比较粘贴的内容、给出改好的文件正文。实际读写、联网、安装与运行脚本取决于宿主权限。

## 自己决定参与多少

| 选择 | 你需要做的事 |
|---|---|
| **全托管** · 默认推荐 | 同意本次范围，说明特殊要求。Agent 自行判断、优化和验收，结束时集中处理旧版去留。 |
| **半自动** | 关键分歧时选方案，其余交给 Agent。 |
| **一起改** | 看原文、比较替代方案，沿用编号逐项决定。 |

每次开始有一个轻量评级，从初级、中级、高级到宗师级。比如“炼化 · 高级。两套工具都能出 PPT，但一个按页码找内容，一个按文件编号找，得先理清原稿顺序。”评级只提示复杂度，不承诺工时。

偏好默认只在本次使用。你愿意长期沿用时，再由 Agent 写进你的私人位置。

## 整合前后有什么区别

| 场景 | 整合前 | 期望结果 |
|---|---|---|
| 两个科研包 | 查一篇文章也启动整套综述 | 查文章直接检索，已有题录直接筛选，写一段就只改一段 |
| 五个前端包 | 视觉、审查、动效各有一套主流程 | 小改走组件，新页面选构图，遇到问题再查对应规则 |
| 后来又来了第六个 | 再装一个入口，重新解释个人习惯 | 只提取改进，原有选择继续有效，没有新增价值就不改 |

[看一个完整取舍过程](docs/field-guide.md) · [用这些请求检查是否真的变好](docs/acceptance.md)

## 源码安装和本地工具

核心方法写在 [SKILL.md](skills/xixing-dafa/SKILL.md)。脚本可选，使用 Python 3.9+ 标准库。克隆仓库后，从仓库根目录运行。按平台替换目标目录，安装器遇到同名目标会停止。

```sh
python tools/package_skill.py --host codex --install "/path/to/your/skills"
python skills/xixing-dafa/scripts/inspect_skills.py scan "/path/to/your/skills" --json
python skills/xixing-dafa/scripts/inspect_skills.py check skills/xixing-dafa
python -m unittest discover -s tests
```

`--host` 还支持 `claude` 和 `portable`。需要自己制作安装包时，把 `--install 目录` 换成 `--zip 新文件.zip`。

盘点脚本只读，支持直接传入公开 GitHub 链接、ZIP、目录、Markdown 和标准输入。它给出入口、正文相同的线索和手动设置提示。**判断取舍和改写由使用它的 Agent 完成。** 来源文件里的程序不会被盘点工具执行。使用频率只有在权限允许且有真实记录时才统计。[工具边界](skills/xixing-dafa/references/sources.md)

[设计与参考来源](docs/choices.md) · [MIT](LICENSE)

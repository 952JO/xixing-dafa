![Xixing Dafa](docs/cover.svg)

[中文](README.md) · English　|　[Downloads](https://github.com/952JO/xixing-dafa/releases/latest) · [Design notes](docs/choices.md)

# Xixing Dafa

**Turn overlapping Agent Skills into tools that work the way you do.**

Five frontend skills can give one agent five different ways to handle a button hidden behind a keyboard. Xixing Dafa helps your agent find the useful part of each skill, keep your own decisions, and place specialist knowledge behind one familiar entry point.

> Be selective. A bigger collection can be harder to use.

## Three operations

| Operation | Ask the agent to | Result |
|---|---|---|
| **洗髓 · Refine** | Review one skill or an entire library | Identify useful behavior, friction and regressions. Improve only what needs it. |
| **吸星 · Absorb** | Compare a folder, GitHub repository, ZIP or pasted text | Identify techniques worth keeping, including scripts and examples. |
| **炼化 · Fuse** | Rebuild a coherent skill for one domain | Keep specialist workflows available on demand, preserve familiar triggers and integrate future improvements in place. |

Use one operation or combine them. The agent responds in your language. Core instructions and detailed field notes are in Chinese. Use a multilingual agent.

## Install

Choose a [release](https://github.com/952JO/xixing-dafa/releases/latest) and extract the single `xixing-dafa` folder into your host's skill directory. Keep existing edits if a folder already exists.

| Host | Package | Example |
|---|---|---|
| Codex | [Codex ZIP](https://github.com/952JO/xixing-dafa/releases/latest/download/xixing-dafa-codex.zip) | `~/.codex/skills/xixing-dafa/` · invoke `$xixing-dafa` |
| Claude Code | [Claude ZIP](https://github.com/952JO/xixing-dafa/releases/latest/download/xixing-dafa-claude.zip) | `~/.claude/skills/xixing-dafa/` · invoke `/xixing-dafa` |
| Other Agent Skills hosts | [Portable ZIP](https://github.com/952JO/xixing-dafa/releases/latest/download/xixing-dafa-portable.zip) | Use your host's directory and explicit skill selection. |

The maintenance skill waits for explicit invocation. The Codex and Claude packages include host-specific settings. The portable package relies on instructions and the host's controls. A skill you create with it keeps the invocation policy appropriate for its own task.

```text
$xixing-dafa Audit my personal skills. Show a short prioritized list. No changes yet.
$xixing-dafa Compare this GitHub repository with my frontend skill. Keep only useful differences.
$xixing-dafa Fuse both research skills. Keep search, evidence cards and figures. Work autonomously within this scope.
$xixing-dafa Review the new ZIP with me one change at a time. Preserve my local edits.
```

## How much control do you want?

- **Autopilot**, recommended after consent. Set scope and preferences once. Your agent handles routine choices, edits and appropriate checks.
- **Guided**. Decide only the trade-offs that change how you work.
- **Pair editing**. Keep stable item numbers and approve changes one by one.

Each session starts with a playful difficulty rating based on complexity. A large library with linked projects and customized scripts rates higher than an isolated wording change. Old versions remain until you choose what to do with them. Preferences stay in the current session unless you opt into a private record.

**Example.** One research skill exports only a short preview. Another screens records using full abstracts. A good merge keeps the preview for browsing, passes complete fields to the screener and checks a long sample. A later source with no new value should produce no change.

## From source

The agent can use [SKILL.md](skills/xixing-dafa/SKILL.md) without Python. Optional tools use the Python 3.9+ standard library. From the repository root:

```sh
python tools/package_skill.py --host codex --install "/path/to/your/skills"
python skills/xixing-dafa/scripts/inspect_skills.py scan "/path/to/your/skills" --json
python skills/xixing-dafa/scripts/inspect_skills.py check skills/xixing-dafa
python -m unittest discover -s tests
```

Choose `codex`, `claude` or `portable`. Use `--zip new.zip` instead of `--install DIRECTORY` for a new archive. The installer refuses to overwrite existing destinations.

The read-only scanner accepts directories, Markdown files, standard input (`-`), ZIP files and public GitHub URLs. URL inputs download a repository snapshot before filtering a subdirectory. It does not execute source code or consult private usage history. Names, metadata and matching text are clues. The host agent evaluates the actual work and performs authorized edits. File access, network access and native invocation behavior depend on your host.

[Design choices and acknowledgments](docs/choices.md) · [Behavioral review](docs/acceptance.md) · [MIT](LICENSE)

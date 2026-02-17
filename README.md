# Poetry Chain Skill / 顶针诗 Skill

`poetry-chain` is a Claude Code skill for writing chained Chinese poetry (顶针诗): the first character of the next line must match the last character of the previous line.

`poetry-chain` 是一个用于 Claude Code 的顶针诗创作技能：下一句首字必须等于上一句末字。

## Features / 功能

- Auto-load current poem on session start (`SessionStart`)
- Prompt expected next starting character before writes (`PreToolUse`)
- Validate chain rule after writes (`PostToolUse`)
- Return non-zero on validation failures (`check` exits with code `2`)
- Legacy migration from `shi.md` to `poetry.md`

- 会话开始自动读取当前诗句（`SessionStart`）
- 写入前提示下一句应以哪个字开头（`PreToolUse`）
- 写入后自动校验顶针规则（`PostToolUse`）
- 校验失败返回非 0（`check` 返回码为 `2`）
- 支持从旧文件 `shi.md` 自动迁移到 `poetry.md`

## Repository Layout / 目录结构

```text
.
├── .claude/
│   ├── settings.json
│   └── skills/
│       └── poetry-chain/
│           ├── SKILL.md
│           └── scripts/
│               └── check_chain.py
├── poetry.md            # runtime poem file (generated/maintained)
├── shi.md               # legacy file (optional, for migration)
└── LICENSE
```

## Requirements / 环境要求

- Claude Code with skills/hooks support
- Python 3

- 支持 skills/hooks 的 Claude Code
- Python 3

## Installation / 安装

1. Put this skill under `.claude/skills/poetry-chain/`.
2. Ensure `.claude/settings.json` allows:
   - `Read(./poetry.md)`
   - `Write(./poetry.md)`
   - `Edit(./poetry.md)`
   - `Read(./shi.md)` (legacy migration)
   - `Bash(python3:*)`

1. 将该技能放到 `.claude/skills/poetry-chain/`。
2. 确认 `.claude/settings.json` 包含上述权限。

## Usage / 使用方法

```text
/poetry-chain
/poetry-chain 春风送暖入屠苏
```

Manual checks / 手动检查：

```bash
python3 .claude/skills/poetry-chain/scripts/check_chain.py show
python3 .claude/skills/poetry-chain/scripts/check_chain.py next
python3 .claude/skills/poetry-chain/scripts/check_chain.py check
```

## Rules / 规则

- Next line first character must equal previous line last character.
- Poem is stored in project root `poetry.md`.
- Add one line at a time for clear validation.

- 下一句首字必须等于上一句末字。
- 诗句存储在项目根目录 `poetry.md`。
- 建议每次只新增一句，便于校验。

## Migration Note / 迁移说明

If `poetry.md` does not exist but `shi.md` exists, the script automatically migrates content from `shi.md` to `poetry.md` on first run.

如果不存在 `poetry.md` 但存在 `shi.md`，脚本会在首次运行时自动把 `shi.md` 内容迁移到 `poetry.md`。

## Example / 示例

```text
春眠不觉晓
晓看红湿处
处处闻啼鸟
鸟语花香满园春
```

## Troubleshooting / 常见问题

- Hooks not firing:
  - Check skill path: `.claude/skills/poetry-chain/`
  - Check permissions in `.claude/settings.json`
- `python3` command not found:
  - Install Python 3 and retry
- Empty result from `show`:
  - No poem file yet; create first line or run `/poetry-chain` to start

- Hook 不触发：检查技能路径与 `.claude/settings.json` 权限
- 找不到 `python3`：安装 Python 3 后重试
- `show` 为空：尚未创建诗句，先写第一句

## License

See `LICENSE`.

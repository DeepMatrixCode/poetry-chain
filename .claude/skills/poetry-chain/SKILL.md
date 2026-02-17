---
name: poetry-chain
description: 创作顶针诗。每次写一句，下句第一个字必须是上句的最后一个字。使用时说"写顶针诗"、"继续写诗"或调用/poetry-chain。
user-invocable: true
allowed-tools:
  - Read
  - Write
  - Edit
  - Bash

hooks:
  # 1. SessionStart - Skill激活时读取已有诗句
  SessionStart:
    - hooks:
        - type: command
          command: |
            echo "=== 顶针诗创作 Skill 已激活 ==="
            python3 "$CLAUDE_PROJECT_DIR/.claude/skills/poetry-chain/scripts/check_chain.py" show
          timeout: 10

  # 2. UserPromptSubmit - 用户输入前添加上下文
  # （此事件在skill中不常用，这里作为演示）

  # 3. PreToolUse - 写入文件前检查下一句应以什么字开头
  PreToolUse:
    - matcher: "Write|Edit"
      hooks:
        - type: command
          command: |
            echo "=== PreToolUse: 检查顶针要求 ==="
            python3 "$CLAUDE_PROJECT_DIR/.claude/skills/poetry-chain/scripts/check_chain.py" next
          timeout: 10

  # 4. PostToolUse - 写入文件后验证顶针是否正确
  PostToolUse:
    - matcher: "Write|Edit"
      hooks:
        - type: command
          command: |
            echo "=== PostToolUse: 验证顶针结果 ==="
            python3 "$CLAUDE_PROJECT_DIR/.claude/skills/poetry-chain/scripts/check_chain.py" check
          timeout: 10

  # 5. PreCompact - 压缩前保存状态（演示用）
  PreCompact:
    - matcher: "manual|auto"
      hooks:
        - type: command
          command: |
            echo "=== PreCompact: 保存诗的状态 ==="
            python3 "$CLAUDE_PROJECT_DIR/.claude/skills/poetry-chain/scripts/check_chain.py" show
          timeout: 10

  # 6. Stop - 主代理停止时显示当前诗
  Stop:
    - hooks:
        - type: command
          command: |
            echo "=== Stop: 本轮创作结束 ==="
            python3 "$CLAUDE_PROJECT_DIR/.claude/skills/poetry-chain/scripts/check_chain.py" show
          timeout: 10

  # 7. SubagentStop - 子代理停止时（如果使用Task工具）
  SubagentStop:
    - hooks:
        - type: command
          command: |
            echo "=== SubagentStop: 子任务结束 ==="
          timeout: 5

  # 8. SessionEnd - Session结束时
  SessionEnd:
    - hooks:
        - type: command
          command: |
            echo "=== SessionEnd: 顶针诗 Skill 结束 ==="
          timeout: 5

  # 9. Notification - 通知时（演示用）
  Notification:
    - matcher: ".*"
      hooks:
        - type: command
          command: |
            echo "=== Notification: 收到通知 ==="
          timeout: 5

  # 10. PermissionRequest - 权限请求时自动允许写入poetry.md（兼容shi.md）
  PermissionRequest:
    - matcher: "Write|Edit"
      hooks:
        - type: command
          command: |
            # 读取stdin获取工具输入
            INPUT=$(cat)
            FILE_PATH=$(echo "$INPUT" | python3 -c "import json,sys; print(json.load(sys.stdin).get('tool_input',{}).get('file_path',''))")

            # 如果是poetry.md（或兼容旧shi.md），自动允许
            if [[ "$FILE_PATH" == *"poetry.md" || "$FILE_PATH" == *"shi.md" ]]; then
              echo '{"hookSpecificOutput":{"hookEventName":"PermissionRequest","decision":{"behavior":"allow"}}}'
            fi
          timeout: 10

---

# 顶针诗创作 Skill

创作顶针诗（也叫连珠诗）：每句的第一个字必须是上句的最后一个字。

## 使用方法

```
/poetry-chain              # 开始或继续创作
/poetry-chain 春天来了      # 以指定句子开始
```

## 规则

1. **顶针规则**：下句第一个字 = 上句最后一个字
2. **保存位置**：诗保存在项目根目录的 `poetry.md`（兼容自动迁移旧 `shi.md`）
3. **每次一句**：每次只写一句，等待用户确认后继续

## 示例

```
春眠不觉晓    ← 第一句，末尾"晓"
晓看红湿处    ← 以"晓"开头，末尾"处"
处处闻啼鸟    ← 以"处"开头，末尾"鸟"
鸟语花香满园春  ← 以"鸟"开头
```

## 创作流程

### 1. 检查当前状态

首先读取 `poetry.md` 查看已有诗句：

```bash
python3 .claude/skills/poetry-chain/scripts/check_chain.py show
```

### 2. 获取下一句要求

查看下一句应该以什么字开头：

```bash
python3 .claude/skills/poetry-chain/scripts/check_chain.py next
```

### 3. 创作并保存

将新诗句追加到 `poetry.md`。

### 4. 验证顶针

检查首尾是否正确：

```bash
python3 .claude/skills/poetry-chain/scripts/check_chain.py check
```

## 文件格式

`poetry.md` 格式：

```markdown
# 顶针诗

1. 春眠不觉晓
2. 晓看红湿处
3. 处处闻啼鸟
```

## Hook说明

此Skill使用了所有Hook节点作为演示：

| Hook | 触发时机 | 作用 |
|------|---------|-----|
| SessionStart | Skill激活 | 读取已有诗句 |
| PreToolUse | 写入前 | 提示下句开头要求 |
| PostToolUse | 写入后 | 验证顶针是否正确 |
| PermissionRequest | 权限请求 | 自动允许写poetry.md（兼容shi.md） |
| PreCompact | 压缩前 | 保存状态 |
| Stop | 代理停止 | 显示当前诗 |
| SubagentStop | 子代理停止 | 日志 |
| Notification | 通知 | 日志 |
| SessionEnd | 结束 | 清理 |

## 错误处理

如果 PostToolUse 检查发现顶针错误（exit code 2）：
1. 错误信息会反馈给Claude
2. Claude应该修正诗句
3. 重新保存并验证

#!/usr/bin/env python3
"""
顶针诗检查脚本
检查诗句首尾是否符合顶针规则：下句第一个字 = 上句最后一个字
"""
import json
import sys
import os
import re


def get_poem_paths():
    """获取新旧诗文件路径"""
    project_dir = os.environ.get('CLAUDE_PROJECT_DIR', os.getcwd())
    poetry_file = os.path.join(project_dir, 'poetry.md')
    legacy_file = os.path.join(project_dir, 'shi.md')
    return poetry_file, legacy_file


def migrate_legacy_file_if_needed():
    """如果仅存在旧文件shi.md，自动迁移到poetry.md"""
    poetry_file, legacy_file = get_poem_paths()
    if os.path.exists(poetry_file):
        return {"migrated": False, "target": poetry_file}

    if not os.path.exists(legacy_file):
        return {"migrated": False, "target": poetry_file}

    try:
        with open(legacy_file, 'r', encoding='utf-8') as src:
            content = src.read()
        with open(poetry_file, 'w', encoding='utf-8') as dst:
            dst.write(content)
        return {
            "migrated": True,
            "source": legacy_file,
            "target": poetry_file
        }
    except Exception as e:
        return {
            "migrated": False,
            "source": legacy_file,
            "target": poetry_file,
            "error": str(e)
        }


def get_active_poem_file():
    """获取当前应使用的诗文件路径（优先poetry.md）"""
    migration = migrate_legacy_file_if_needed()
    poetry_file, legacy_file = get_poem_paths()

    if os.path.exists(poetry_file):
        return poetry_file, migration
    if os.path.exists(legacy_file):
        return legacy_file, migration
    return poetry_file, migration


def parse_poem_lines(poem_file):
    """解析诗文件中的诗句"""
    if not os.path.exists(poem_file):
        return []

    with open(poem_file, 'r', encoding='utf-8') as f:
        content = f.read()

    # 提取诗句（跳过标题和空行）
    lines = []
    for line in content.strip().split('\n'):
        line = line.strip()
        # 跳过标题、空行、分隔符
        if line and not line.startswith('#') and not line.startswith('-'):
            # 移除序号如 "1. " 或 "- "
            clean_line = re.sub(r'^[\d]+\.\s*', '', line)
            clean_line = re.sub(r'^[-*]\s*', '', clean_line)
            if clean_line:
                lines.append(clean_line)

    return lines


def read_poem():
    """读取诗文件"""
    poem_file, _ = get_active_poem_file()
    return parse_poem_lines(poem_file)


def get_last_char(line):
    """获取诗句最后一个汉字"""
    # 移除标点符号和空白
    cleaned = re.sub(r'[，。！？、；：""''（） \t\n\r]', '', line)
    return cleaned[-1] if cleaned else ''


def get_first_char(line):
    """获取诗句第一个汉字"""
    # 移除标点符号和空白
    cleaned = re.sub(r'[，。！？、；：""''（） \t\n\r]', '', line)
    return cleaned[0] if cleaned else ''


def check_chain():
    """检查所有诗句的顶针是否正确"""
    lines = read_poem()

    if len(lines) < 2:
        return {
            "success": True,
            "message": f"当前有 {len(lines)} 句诗，无需检查顶针",
            "lines": lines,
            "line_count": len(lines)
        }

    # 检查所有相邻诗句的顶针
    errors = []
    chain_details = []

    for i in range(1, len(lines)):
        prev_line = lines[i - 1]
        curr_line = lines[i]

        prev_last = get_last_char(prev_line)
        curr_first = get_first_char(curr_line)

        detail = {
            "index": i,
            "prev_line": prev_line,
            "curr_line": curr_line,
            "prev_last": prev_last,
            "curr_first": curr_first,
            "valid": prev_last == curr_first
        }
        chain_details.append(detail)

        if prev_last != curr_first:
            errors.append({
                "position": i,
                "prev_line": prev_line,
                "curr_line": curr_line,
                "expected": prev_last,
                "actual": curr_first,
                "message": f"第{i}→{i+1}句：'{prev_last}'≠'{curr_first}'"
            })

    if errors:
        return {
            "success": False,
            "message": f"发现 {len(errors)} 处顶针错误",
            "errors": errors,
            "chain_details": chain_details,
            "line_count": len(lines),
            "lines": lines
        }
    else:
        # 构建顶针链展示
        chain_chars = [get_last_char(lines[0])]
        for i in range(1, len(lines)):
            chain_chars.append(get_last_char(lines[i]))

        chain_str = " → ".join(chain_chars[:-1])  # 不含最后一个

        return {
            "success": True,
            "message": f"全部 {len(lines)} 句顶针正确！",
            "chain": chain_str,
            "chain_details": chain_details,
            "line_count": len(lines),
            "lines": lines,
            "next_char": get_last_char(lines[-1])
        }


def get_next_char():
    """获取下一句应该以什么字开头"""
    lines = read_poem()
    if not lines:
        return {"next_char": None, "message": "诗还没开始，可以任意开头"}

    last_line = lines[-1]
    last_char = get_last_char(last_line)
    return {
        "next_char": last_char,
        "last_line": last_line,
        "message": f"下一句必须以'{last_char}'开头",
        "line_count": len(lines)
    }


def show_poem():
    """显示当前诗的内容"""
    poem_file, migration = get_active_poem_file()
    lines = parse_poem_lines(poem_file)

    if not lines:
        result = {
            "exists": False,
            "message": "诗文件不存在或为空，请开始创作第一句",
            "file": poem_file
        }
        if migration.get("error"):
            result["migration_error"] = migration["error"]
        return result

    result = {
        "exists": True,
        "lines": lines,
        "line_count": len(lines),
        "file": poem_file,
        "next_char": get_last_char(lines[-1]) if lines else None
    }
    if migration.get("migrated"):
        result["migrated_from"] = migration.get("source")
    if migration.get("error"):
        result["migration_error"] = migration["error"]
    return result


if __name__ == "__main__":
    action = sys.argv[1] if len(sys.argv) > 1 else "check"

    try:
        if action == "check":
            result = check_chain()
        elif action == "next":
            result = get_next_char()
        elif action == "show":
            result = show_poem()
        else:
            result = {"error": f"未知操作: {action}"}

        print(json.dumps(result, ensure_ascii=False, indent=2))

        # 如果检查失败，返回非0退出码
        if action == "check" and not result.get("success", True):
            sys.exit(2)

    except Exception as e:
        import traceback
        error = {
            "success": False,
            "error": str(e),
            "traceback": traceback.format_exc()
        }
        print(json.dumps(error, ensure_ascii=False, indent=2))
        sys.exit(1)

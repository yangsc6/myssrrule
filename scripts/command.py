#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""处理 GitHub Issue 里的规则指令（给快捷指令用）。

用法：
    python3 scripts/command.py --title "add proxy a.com b.com" --body "..."
    python3 scripts/command.py --title "del reject *.ad.com" --dry-run

指令格式：
    add  proxy|direct|reject  域名1 域名2 ...
    del  proxy|direct|reject  域名1 域名2 ...
    list                      查看当前三个列表
    help                      查看帮助

退出码：0 = 成功（可能有改动）；2 = 指令无效（会输出帮助）
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ruleslib  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "source"

ACTIONS = {
    "add": "add", "append": "add", "plus": "add", "添加": "add", "加": "add",
    "del": "del", "delete": "del", "remove": "del", "rm": "del", "删除": "del", "删": "del",
    "list": "list", "ls": "list", "列表": "list", "查看": "list",
    "help": "help", "帮助": "help", "?": "help",
}
TYPES = {
    "proxy": "proxy", "代理": "proxy", "proxies": "proxy",
    "direct": "direct", "直连": "direct", "direct-connect": "direct",
    "reject": "reject", "block": "reject", "ban": "reject", "拒绝": "reject", "屏蔽": "reject", "拦截": "reject",
}

HELP = """### 规则指令格式

```text
add proxy a.com b.com     添加：走代理（a.com 含所有子域）
add direct *.qq.com       添加：直连
add reject =ads.a.com     添加：拒绝（= 前缀表示只匹配这一个域名，不含子域）
del proxy a.com           删除：从代理列表移除
list                      查看当前三个列表
```

- 一行可以写多个域名，用空格、逗号分隔都可以；
- 也支持 `kw:关键字`、`ip:1.2.3.0/24`、`re:正则`、`ua:UA`；
- 提交后会自动重新构建规则，约 1 分钟后生效。
"""


def parse_command_line(text: str):
    """解析一段文本（标题或正文的一行），返回 (action, type, entries) 或 None。"""
    tokens = text.replace(",", " ").replace("，", " ").replace(";", " ").replace("；", " ").split()
    tokens = [t.lstrip("/#").strip() for t in tokens if t.strip()]
    if not tokens:
        return None
    action = ACTIONS.get(tokens[0].lower())
    if action is None:
        return None
    rest = tokens[1:]
    if action == "list":
        return ("list", None, [])
    if action == "help":
        return ("help", None, [])
    if not rest:
        return None
    type_key = TYPES.get(rest[0].lower())
    if type_key:
        entries = rest[1:]
    else:
        type_key = "proxy"
        entries = rest
    return (action, type_key, entries)


def body_lines(body: str):
    out = []
    for raw in (body or "").splitlines():
        line = raw.strip()
        if not line or line.startswith(">") or line.startswith("<!--") or line.startswith("|"):
            continue
        line = line.lstrip("-*+").strip()
        if line:
            out.append(line)
    return out


def load_entries(type_key: str):
    path = SOURCE / ruleslib.TYPES[type_key][1]
    return [ruleslib.canonical(k, v) for k, v, _raw in ruleslib.read_list(path)]


def save_entries(type_key: str, entries, dry_run: bool):
    path = SOURCE / ruleslib.TYPES[type_key][1]
    if dry_run:
        return
    ruleslib.write_list(path, entries)


def counts_line():
    parts = []
    for t, (_p, filename, label) in ruleslib.TYPES.items():
        n = len(ruleslib.read_list(SOURCE / filename))
        parts.append(f"{label} {n}")
    return "｜".join(parts)


def run(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--title", default="")
    ap.add_argument("--body", default="")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)

    parsed = parse_command_line(args.title)
    extra = []
    if parsed is None:
        # 标题不是指令时，尝试把正文当成指令脚本（一行一条）
        commands = [c for c in (parse_command_line(ln) for ln in body_lines(args.body)) if c]
        if not commands:
            print("### 没看懂这条指令\n")
            print(HELP)
            return 2
        parsed = commands[0]
        extra = commands[1:]
        entries_from_body = []
    else:
        entries_from_body = body_lines(args.body)

    action, type_key, entries = parsed

    if action == "help":
        print(HELP)
        return 0

    if action == "list":
        print("### 当前规则列表\n")
        for t, (_p, filename, label) in ruleslib.TYPES.items():
            items = load_entries(t)
            print(f"**{label}（{len(items)} 条）**\n")
            if items:
                print("```text")
                print("\n".join(items[:200]))
                if len(items) > 200:
                    print(f"... 还有 {len(items) - 200} 条")
                print("```\n")
            else:
                print("_空_\n")
        return 0

    raw_entries = list(entries) + list(entries_from_body)
    for _a, _t, more in extra:
        raw_entries += list(more)

    if not raw_entries:
        print("### 没有识别到域名\n")
        print(HELP)
        return 2

    added, removed, invalid = [], [], []
    current = load_entries(type_key)
    pool = set(current)

    for raw in raw_entries:
        parsed_entry = ruleslib.parse_entry(raw)
        if not parsed_entry:
            invalid.append(raw)
            continue
        entry = ruleslib.canonical(*parsed_entry)
        if action == "add":
            if entry in pool:
                continue
            pool.add(entry)
            added.append(entry)
        else:
            if entry not in pool:
                removed.append(f"{entry}（本来就没有）")
                continue
            pool.discard(entry)
            removed.append(entry)

    if added or [r for r in removed if "本来就没有" not in r]:
        save_entries(type_key, sorted(pool, key=str.lower), args.dry_run)

    label = ruleslib.TYPES[type_key][2]
    path = ruleslib.TYPES[type_key][1]
    dry = "（预演，未写入）" if args.dry_run else ""
    print(f"### 指令已执行{dry}：{label}列表\n")
    if added:
        print(f"**新增 {len(added)} 条**\n")
        print("```text")
        print("\n".join(added))
        print("```\n")
    if removed:
        print(f"**移除 {len(removed)} 条**\n")
        print("```text")
        print("\n".join(removed))
        print("```\n")
    if invalid:
        print(f"**无法识别 {len(invalid)} 条**（不是合法域名，已忽略）\n")
        print("```text")
        print("\n".join(invalid))
        print("```\n")
    if not (added or removed):
        print("列表没有变化。\n")

    print(f"文件：`source/{path}`　当前：{counts_line()}\n")
    print("规则会自动重新构建，约 1 分钟后可在小火箭里更新配置生效。")
    return 0


if __name__ == "__main__":
    sys.exit(run())

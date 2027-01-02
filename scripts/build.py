#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""构建 Shadowrocket 规则文件（一次产出多套基线版本）。

流程：
  1. 读取 source/manual_proxy.list、manual_direct.list、manual_reject.list；
  2. 按 config/config.json 的 variants 列表逐个取基线：优先本仓 base/ 镜像 → 上游原文 → 本地缓存，
     全部失败则中止（不发布残缺规则）；
  3. 把「我的自定义规则」插到每份基线 [Rule] 段最前面（自定义优先于基线）；
  4. 输出到 dist/：sr.conf（默认那套）+ 其余基线各自的 .conf、custom.conf（规则片段）、meta.json、index.html。

本地运行：python3 scripts/build.py
"""

from __future__ import annotations

import json
import os
import shutil
import sys
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ruleslib  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
UA = "Mozilla/5.0 (Shadowrocket-Rules-Builder)"


def load_config():
    cfg = json.loads((ROOT / "config" / "config.json").read_text(encoding="utf-8"))
    repo = os.environ.get("GITHUB_REPOSITORY") or cfg.get("repo") or "OWNER/REPO"
    cfg["repo"] = repo
    return cfg


def variants_of(cfg):
    """返回要产出的成套版本；没配 variants 时退回「只出一份 sr.conf」的老行为。"""
    vs = cfg.get("variants") or []
    if vs:
        return vs
    return [
        {
            "file": cfg.get("output_rule", "sr.conf"),
            "base": cfg.get("base_url", ""),
            "name": cfg.get("base_name", "上游配置"),
            "desc": "",
        }
    ]


def _looks_like_conf(text: str) -> bool:
    return "[Rule]" in text and len(text) >= 1000


def fetch(local: str, origin: str, cache: Path, timeout: int = 60) -> tuple[str, str]:
    """取一份基线配置：优先本仓镜像（base/），其次上游原文，最后本地缓存。

    返回 (内容, 来源说明)。全部失败则中止，避免发布残缺规则。
    """
    cache.parent.mkdir(parents=True, exist_ok=True)
    local = (local or "").strip()
    origin = (origin or "").strip()

    if local and not local.startswith(("http://", "https://")):
        # 本仓镜像：base 分支每天同步下来的文件
        path = ROOT / local
        if path.is_file():
            text = path.read_text(encoding="utf-8", errors="replace")
            if _looks_like_conf(text):
                cache.write_text(text, encoding="utf-8")
                return text, f"本仓镜像 {local}"
            print(f"[警告] 本仓镜像内容不像一份配置：{local}")
        else:
            print(f"[警告] 本仓镜像不存在：{local}（先跑一次「镜像基线」工作流）")
        if origin:
            print(f"[提示] 回落到上游原文：{origin}")
            try:
                req = urllib.request.Request(origin, headers={"User-Agent": UA})
                with urllib.request.urlopen(req, timeout=timeout) as resp:
                    text = resp.read().decode("utf-8", errors="replace")
                if _looks_like_conf(text):
                    cache.write_text(text, encoding="utf-8")
                    return text, "上游原文（镜像缺失时的兜底）"
                print("[警告] 上游原文内容异常")
            except Exception as exc:  # noqa: BLE001
                print(f"[警告] 上游原文也拉不到：{exc}")
    elif local:
        try:
            req = urllib.request.Request(local, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                text = resp.read().decode("utf-8", errors="replace")
            if _looks_like_conf(text):
                cache.write_text(text, encoding="utf-8")
                return text, "在线拉取"
            print("[警告] 返回内容不像一份 Shadowrocket 配置")
        except Exception as exc:  # noqa: BLE001
            print(f"[警告] 拉取上游失败：{exc}")

    if cache.exists():
        text = cache.read_text(encoding="utf-8")
        print(f"[提示] 改用本地缓存 {cache.relative_to(ROOT)}（{len(text)} 字节）")
        return text, "本地缓存"
    print("[错误] 没有可用的基线配置，停止构建（不会发布残缺规则）")
    sys.exit(1)


UPSTREAM_NOTE = "# 规则来源：Johnshall/Shadowrocket-ADBlock-Rules-Forever（by Moshel and Johnshall）· 由本仓 base 分支镜像同步"


def take_over_header(text: str, note: str = UPSTREAM_NOTE) -> str:
    """把基线文件开头的上游署名注释块压成一行来源注明，其余内容原样保留。"""
    lines = text.splitlines()
    i = 0
    head = []
    while i < len(lines) and (not lines[i].strip() or lines[i].lstrip().startswith("#")):
        head.append(lines[i])
        i += 1
    joined = "\n".join(head)
    if "Johnshall" in joined or "Moshel" in joined:
        rest = lines[i:]
        return "\n".join([note, ""] + rest).rstrip("\n") + "\n"
    return text


def insert_rules(base_text: str, block_lines, banner: str) -> str:
    """把 banner 放在文件最前面，把自定义规则插到 [Rule] 段的第一行之后。"""
    lines = base_text.splitlines()
    idx = next((i for i, ln in enumerate(lines) if ln.strip().lower() == "[rule]"), None)
    # 基线里已经有完全相同的规则行时不再重复追加（策略不同的行会保留并排在前面，从而覆盖基线）
    base_rules = {ln.strip().lower() for ln in lines if "," in ln and not ln.lstrip().startswith("#")}
    block_lines = [ln for ln in (block_lines or []) if ln.strip().lower() not in base_rules]
    block = ["", "# ===== 我的自定义规则开始（由 source/*.list 自动生成，请勿手改）====="]
    block += block_lines or ["# （当前列表为空，可用 README 里的快捷指令或直接编辑 source/*.list 添加）"]
    block += ["# ===== 我的自定义规则结束 =====", ""]
    if idx is None:
        new = lines + ["[Rule]"] + block
    else:
        new = lines[: idx + 1] + block + lines[idx + 1 :]
    return "\n".join([banner, ""] + new).rstrip("\n") + "\n"


def build():
    cfg = load_config()
    repo = cfg["repo"]
    policies = cfg.get("policies", {})
    tz = timezone(timedelta(hours=cfg.get("timezone_offset_hours", 8)))
    upstream_base = (cfg.get("upstream_base") or "").strip()
    if upstream_base and not upstream_base.endswith("/"):
        upstream_base += "/"

    data, conflicts = ruleslib.load_all(ROOT / "source")
    counts = {t: len(v) for t, v in data.items()}
    block = ruleslib.build_rule_block(data, policies)

    now = datetime.now(tz)
    stamp = now.strftime("%Y-%m-%d %H:%M")
    owner, name = repo.split("/")
    pages = f"https://{owner.lower()}.github.io/{name}"

    DIST.mkdir(parents=True, exist_ok=True)
    variants = variants_of(cfg)
    default_file = variants[0]["file"]
    produced = []

    for i, v in enumerate(variants):
        file_name = v.get("file") or default_file
        local = (v.get("base") or "").strip()
        origin = (v.get("origin") or "").strip()
        if not origin and upstream_base and local:
            origin = upstream_base + Path(local).name
        cache = ROOT / (cfg.get("cache_file", "cache/upstream.conf") if i == 0 else f"cache/{file_name}.conf")

        base_text, base_from = fetch(local, origin, cache)
        base_text = take_over_header(base_text)

        banner = "\n".join(
            [
                "# ============================================================",
                "# 我的 Shadowrocket 规则 —— 自动构建产物，请勿直接修改本文件",
                f"# 仓库：https://github.com/{repo}",
                f"# 构建时间：{stamp}（UTC+8）",
                f"# 基线：{v.get('name', '上游配置')}（{base_from}）",
                f"# 自定义规则：代理 {counts.get('proxy', 0)} 条 / 直连 {counts.get('direct', 0)} 条 / 拒绝 {counts.get('reject', 0)} 条",
                f"# 修改入口：https://github.com/{repo}/tree/main/source",
                "# ============================================================",
            ]
        )
        full_conf = insert_rules(base_text, block, banner)
        (DIST / file_name).write_text(full_conf, encoding="utf-8")
        produced.append(
            {
                "file": file_name,
                "name": v.get("name", ""),
                "desc": v.get("desc", ""),
                "badge": v.get("badge", ""),
                "base": local,
                "base_from": base_from,
                "lines": full_conf.count("\n"),
                "size": len(full_conf.encode("utf-8")),
                "url_pages": f"{pages}/{file_name}",
                "url_raw": f"https://raw.githubusercontent.com/{repo}/release/{file_name}",
            }
        )
        print(f"[完成] {file_name}：{v.get('name', '')} ← {base_from}（{full_conf.count(chr(10))} 行）")

    # 兼容旧地址：默认那套额外写一份别名（默认 sr.conf），老地址不断
    alias = (cfg.get("alias_rule") or "").strip()
    if alias and alias != default_file:
        (DIST / alias).write_text((DIST / default_file).read_text(encoding="utf-8"), encoding="utf-8")
        print(f"[完成] {alias}：{default_file} 的兼容副本（老地址继续可用）")

    snippet = (
        "# ============================================================\n"
        "# 仅包含「我的自定义规则」的片段，不含上游基线\n"
        f"# 生成时间：{stamp}（UTC+8）｜仓库：https://github.com/{repo}\n"
        "# 用法：把它粘贴到自己已有配置的 [Rule] 段最前面即可生效\n"
        "# ============================================================\n\n[Rule]\n"
        + "\n".join(block or ["# （当前没有任何自定义规则）"])
        + "\n\n# 如需单独使用本文件，把下一行取消注释即为兜底策略\n# FINAL,direct\n"
    )
    (DIST / cfg.get("output_snippet", "custom.conf")).write_text(snippet, encoding="utf-8")

    meta = {
        "repo": repo,
        "build_time": now.strftime("%Y-%m-%d %H:%M:%S"),
        "build_time_utc": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S"),
        "base": produced[0]["name"],
        "base_from": produced[0]["base_from"],
        "counts": counts,
        "lines": {p["file"]: p["lines"] for p in produced},
        "urls": {
            "pages": f"{pages}/{default_file}",
            "raw": f"https://raw.githubusercontent.com/{repo}/release/{default_file}",
        },
        "variants": produced,
        "conflicts": [{"domain": d, "kept": a, "ignored": b} for d, a, b in conflicts],
    }
    (DIST / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")

    index_src = ROOT / "docs" / "index.html"
    if index_src.exists():
        html = index_src.read_text(encoding="utf-8")
        html = (
            html.replace("__REPO__", repo)
            .replace("__RULE_URL__", f"{pages}/{default_file}")
            .replace("__RULE_FILE__", default_file)
            .replace("__PAGES_BASE__", pages)
            .replace("__BUILD_TIME__", stamp)
            .replace("__COUNTS__", f"上次构建 {stamp} · 我的自定义规则：代理 {counts.get('proxy', 0)} 条 · 直连 {counts.get('direct', 0)} 条 · 拒绝 {counts.get('reject', 0)} 条（基线规则不在此计数）")
        )
        (DIST / "index.html").write_text(html, encoding="utf-8")
    # 站点图标：docs/icon.png 一起发到站点根目录，页面 favicon / 添加到主屏幕都用它
    icon_src = ROOT / "docs" / "icon.png"
    if icon_src.exists():
        shutil.copyfile(icon_src, DIST / "icon.png")

    print(f"[完成] 共 {len(produced)} 套配置，自定义规则 {len(block)} 条：{counts}")
    if conflicts:
        print(f"[提示] 有 {len(conflicts)} 个条目在多个列表里重复，已按 拒绝 > 直连 > 代理 保留：")
        for domain, kept, ignored in conflicts[:10]:
            print(f"       {domain}：保留 {kept}，忽略 {ignored}")
    print(f"[完成] 输出目录：{DIST}")


if __name__ == "__main__":
    build()

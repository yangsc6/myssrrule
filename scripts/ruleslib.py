# -*- coding: utf-8 -*-
"""规则解析与生成的核心逻辑，build.py 与 command.py 共用。

一份列表文件里的每一行可以写成下面任意一种形式：

    google.com          域名及其所有子域（DOMAIN-SUFFIX）
    *.google.com        同上，写法等价
    =mail.google.com    只有这一个域名（DOMAIN）
    kw:doubleclick      域名关键字（DOMAIN-KEYWORD）
    ip:1.2.3.0/24       网段（IP-CIDR / IP-CIDR6，附带 no-resolve）
    re:^https?://ad\\.    正则（URL-REGEX）
    ua:AdsBot            User-Agent（USER-AGENT）
    # 注释              以 # 开头整行忽略
"""

from __future__ import annotations

import ipaddress
import re
from pathlib import Path

# 类型 -> (策略名, 列表文件, 中文名)
TYPES = {
    "proxy": ("Proxy", "manual_proxy.list", "代理"),
    "direct": ("direct", "manual_direct.list", "直连"),
    "reject": ("Reject", "manual_reject.list", "拒绝"),
}

FILE_TO_TYPE = {v[1]: k for k, v in TYPES.items()}

# 规则类型排序：越靠前越先匹配（越精确）
KIND_ORDER = {
    "domain_exact": 0,
    "ip": 1,
    "domain_suffix": 2,
    "keyword": 3,
    "regex": 4,
    "ua": 5,
}

DOMAIN_RE = re.compile(
    r"^(?=.{3,253}$)[a-z0-9_]([a-z0-9_-]{0,61}[a-z0-9_])?"
    r"(\.[a-z0-9_]([a-z0-9_-]{0,61}[a-z0-9_])?)+$"
)

HEADER_PROXY = """# 代理列表：命中这些规则的请求走代理
# 语法：a.com 或 *.a.com（含全部子域）、=a.com（仅此域名）、kw:关键字、ip:1.2.3.0/24、re:正则、ua:UA
# 改完保存后，GitHub Actions 会自动重新构建规则文件，无需手动改任何 .conf
"""

HEADER_DIRECT = """# 直连列表：命中这些规则的请求不走代理
# 语法：a.com 或 *.a.com（含全部子域）、=a.com（仅此域名）、kw:关键字、ip:1.2.3.0/24、re:正则、ua:UA
# 改完保存后，GitHub Actions 会自动重新构建规则文件，无需手动改任何 .conf
"""

HEADER_REJECT = """# 拒绝列表：命中这些规则的请求直接中断（去广告 / 拦截）
# 语法：a.com 或 *.a.com（含全部子域）、=a.com（仅此域名）、kw:关键字、ip:1.2.3.0/24、re:正则、ua:UA
# 改完保存后，GitHub Actions 会自动重新构建规则文件，无需手动改任何 .conf
"""

HEADERS = {"proxy": HEADER_PROXY, "direct": HEADER_DIRECT, "reject": HEADER_REJECT}


def _strip_comment(line: str) -> str:
    """去掉行尾的 ` # 注释` 或 ` ; 注释`。"""
    line = line.strip()
    for sep in (" #", "\t#", " ;", "\t;"):
        idx = line.find(sep)
        if idx != -1:
            line = line[:idx]
    return line.strip()


def parse_entry(raw: str):
    """把一行文本解析成 (kind, value)，无法识别时返回 None。"""
    s = _strip_comment(raw or "")
    if not s or s.startswith("#") or s.startswith("//") or s.startswith("!"):
        return None

    low = s.lower()

    # 关键字 / 正则 / UA
    for prefix, kind in (("kw:", "keyword"), ("keyword:", "keyword"), ("re:", "regex"), ("url-regex:", "regex"), ("ua:", "ua"), ("user-agent:", "ua")):
        if low.startswith(prefix):
            value = s[len(prefix):].strip()
            return (kind, value) if value else None

    # 网段
    for prefix in ("ip:", "ip-cidr:", "cidr:"):
        if low.startswith(prefix):
            value = s[len(prefix):].strip()
            try:
                net = ipaddress.ip_network(value, strict=False)
            except ValueError:
                return None
            return ("ip", str(net))

    # 网段：先用整行试一次，避免 `2001:db8::/32` 里的 `/` 被当成网址路径截掉
    try:
        return ("ip", str(ipaddress.ip_network(s, strict=False)))
    except ValueError:
        pass

    # 去掉协议头与路径，容错粘贴整条 URL
    if "://" in s:
        s = s.split("://", 1)[1]
    s = s.split("/")[0]
    s = s.split("?")[0]
    s = s.split("#")[0]

    exact = False
    if s.startswith("="):
        exact = True
        s = s[1:]
    if s.startswith("*."):
        s = s[2:]
    if s.startswith("."):
        s = s[1:]
    if s.endswith("."):
        s = s[:-1]
    # 去掉端口
    if re.fullmatch(r"[a-z0-9_.\[\]:]+:\d{2,5}", s.lower()) and not s.lower().startswith("["):
        s = s.rsplit(":", 1)[0]
    s = s.lower().strip()

    if not s:
        return None
    # 纯 IP 也接受（去掉端口/路径之后）
    try:
        net = ipaddress.ip_network(s, strict=False)
        return ("ip", str(net))
    except ValueError:
        pass
    if not DOMAIN_RE.match(s):
        return None
    # 顶级域必须含字母，避免把 1.2.3 这类数字串当成域名
    if not re.search(r"[a-z]", s.rsplit(".", 1)[-1]):
        return None
    return ("domain_exact" if exact else "domain_suffix", s)


def canonical(kind: str, value: str) -> str:
    """规范化的列表写法（写回文件时使用）。"""
    if kind == "domain_suffix":
        return "*." + value
    if kind == "domain_exact":
        return "=" + value
    if kind == "keyword":
        return "kw:" + value
    if kind == "ip":
        return "ip:" + value
    if kind == "regex":
        return "re:" + value
    if kind == "ua":
        return "ua:" + value
    raise ValueError(kind)


def to_rule(kind: str, value: str, policy: str) -> str:
    """生成 Shadowrocket 规则行。"""
    if kind == "domain_suffix":
        return f"DOMAIN-SUFFIX,{value},{policy}"
    if kind == "domain_exact":
        return f"DOMAIN,{value},{policy}"
    if kind == "keyword":
        return f"DOMAIN-KEYWORD,{value},{policy}"
    if kind == "ip":
        is_v6 = ":" in value
        return f"{'IP-CIDR6' if is_v6 else 'IP-CIDR'},{value},{policy},no-resolve"
    if kind == "regex":
        return f"URL-REGEX,{value},{policy}"
    if kind == "ua":
        return f"USER-AGENT,{value},{policy}"
    raise ValueError(kind)


def read_list(path: Path):
    """读取列表文件，返回 [(kind, value, 原始行)]。"""
    out = []
    if not path.exists():
        return out
    for line in path.read_text(encoding="utf-8").splitlines():
        parsed = parse_entry(line)
        if parsed:
            out.append((parsed[0], parsed[1], line.strip()))
    return out


def load_all(source_dir: Path):
    """读取三个列表，返回 {type: [(kind, value)]}，并跨类型去重（拒绝 > 直连 > 代理）。"""
    data = {t: [] for t in TYPES}
    for t, (_policy, filename, _label) in TYPES.items():
        data[t] = [(k, v) for k, v, _raw in read_list(source_dir / filename)]

    seen = {}
    priority = {"reject": 0, "direct": 1, "proxy": 2}
    result = {t: [] for t in TYPES}
    conflicts = []
    for t in sorted(TYPES, key=lambda x: priority[x]):
        for kind, value in data[t]:
            key = value.lower()
            if key in seen:
                if seen[key] != t:
                    conflicts.append((value, seen[key], t))
                continue
            seen[key] = t
            result[t].append((kind, value))
    return result, conflicts


def write_list(path: Path, entries):
    """把规范化后的条目写回列表文件（注释集中在文件头，条目排序）。"""
    entry_type = FILE_TO_TYPE.get(path.name)
    header = HEADERS.get(entry_type, "").rstrip("\n")
    lines = [header, ""] if header else []
    lines += sorted(set(entries), key=str.lower)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def build_rule_block(data, policy_override=None):
    """把 {type: [(kind, value)]} 变成规则行列表。"""
    rows = []
    for t, (_policy, _filename, _label) in TYPES.items():
        policy = (policy_override or {}).get(t) or TYPES[t][0]
        for kind, value in data[t]:
            rows.append((KIND_ORDER[kind], t, to_rule(kind, value, policy)))
    rows.sort(key=lambda r: (r[0], r[1]))
    seen = set()
    out = []
    for _order, _t, rule in rows:
        key = rule.lower()
        if key in seen:
            continue
        seen.add(key)
        out.append(rule)
    return out

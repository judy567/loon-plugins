#!/usr/bin/env python3
"""把 script.hub 那 9 条「实时转换插件」在本地离线转成静态 Loon 插件。

原来这些条目依赖 script.hub 服务端把 Surge module / Quantumult X rewrite 转成
Loon plugin。script.hub 一旦故障（实测后端 DNS 全挂），这 9 条就全部失效，
而且 Loon 侧只表现为「插件加载了但没效果」。

这里做三件事：
1. 把原始源文件（sgmodule / snippet / js）备份进仓
2. 能在本地等价转换的，直接转成 Loon 插件写法
3. 转换不了的（例如 Surge 的 jq body rewrite），用等价的小 JS 脚本实现

转换只做语法搬运，不改写规则逻辑：正则原样保留，脚本 URL 原样保留（后续由
sync.py 统一改写成本仓直链）。
"""
import re

# name, kind, source_url, 说明
HUB_ITEMS = [
    ("JDPure", "native",
     "https://raw.githubusercontent.com/Hey-sayiwanna/Surge-Modules/main/JDPure.plugin",
     "作者自带 Loon 版，无需转换"),
    ("youtube-enhance", "surge",
     "https://raw.githubusercontent.com/gholts/surge/main/modules/youtube-enhance.sgmodule",
     "Surge module → Loon"),
    ("MiJia", "jq",
     "https://raw.githubusercontent.com/luoxmc/loon/main/surge/Plugins/MiJia.sgmoudle",
     "Surge jq body rewrite → 等价 JS"),
    ("MT", "filter",
     "https://raw.githubusercontent.com/ZenmoFeiShi/Qx/refs/heads/main/MT.snippet",
     "QX 分流规则 → Loon [Rule]"),
    ("migu_vip_share", "qx",
     "https://raw.githubusercontent.com/ZenmoFeiShi/Qx/refs/heads/main/migu_vip_share.snippet",
     "QX rewrite → Loon"),
    ("mgtv_vip", "qx",
     "https://raw.githubusercontent.com/ZenmoFeiShi/Qx/refs/heads/main/mgtv_vip.snippet",
     "QX rewrite → Loon"),
    ("pixivAds", "hybrid",
     "https://raw.githubusercontent.com/ddgksf2013/Scripts/master/pixivAds.js",
     "JS 内嵌 QX 规则 → Loon"),
    ("kuwo", "hybrid",
     "https://raw.githubusercontent.com/WeiGiegie/666/main/kuwo.js",
     "JS 内嵌 QX 规则 → Loon"),
    ("ximalaya", "hybrid",
     "https://raw.githubusercontent.com/WeiGiegie/666/main/ximalaya.js",
     "JS 内嵌 QX 规则 → Loon"),
]

QX_SCRIPT = {
    "script-response-body": ("http-response", True),
    "script-response-header": ("http-response", False),
    "script-request-body": ("http-request", True),
    "script-request-header": ("http-request", False),
}
QX_REWRITE = {"reject", "reject-200", "reject-img", "reject-dict", "reject-array", "reject-video"}


def _meta(text):
    out = {}
    for line in text.splitlines():
        line = line.strip()
        if not line.startswith("#!"):
            continue
        body = line[2:]
        for sep in ("=", ":"):
            if sep in body:
                k, v = body.split(sep, 1)
                out[k.strip().lower()] = v.strip().strip('"')
                break
    return out


def _header(meta, extra=""):
    lines = ["#!name = " + meta.get("name", "未命名插件")]
    desc = meta.get("desc") or meta.get("description") or ""
    if extra:
        desc = (desc + " " if desc else "") + extra
    if desc:
        lines.append("#!desc = " + desc)
    for k in ("author", "homepage", "icon", "date", "tag", "category"):
        if meta.get(k):
            lines.append(f"#!{k} = {meta[k]}")
    lines.append("#!loon_version = 3.2.1")
    return lines


_HOST_CHARS = re.compile(r"^[A-Za-z0-9_.*?-]+$")
_IPV4_RE = re.compile(r"^(25[0-5]|2[0-4]\d|1\d\d|[1-9]?\d)(\.(25[0-5]|2[0-4]\d|1\d\d|[1-9]?\d)){3}$")


def mitm_ok(host: str) -> bool:
    """MITM hostname 条目是否「结构上可能成立」。

    Loon 的 hostname 支持 glob（`*.a.com`、`upos-*-mirror.a.com` 都合法），所以
    这里只排掉结构性错误：空条目、首尾点、连续点、被截断的 IP（`39.156.12.`）、
    带端口的写法（`x.com:443` 去掉端口后判断）、以及含非法字符的乱码。

    上游尤其可莉那批 [MITM] 里混着 `.kuwo.`、`39.156.12.:443` 这类残条。它们
    匹配不到任何请求，却可能让 Loon 对整行 hostname 的解析出问题，MITM 一断，
    脚本就永不触发——表现就是「插件装了没反应」。
    """
    h = host.strip()
    if not h:
        return False
    if h.upper().startswith("%APPEND%"):
        h = h[8:].strip()
    if h.count(":") == 1 and h.rsplit(":", 1)[1].strip().isdigit():
        h = h.rsplit(":", 1)[0]
    if not h or h.startswith(".") or h.endswith(".") or ".." in h:
        return False
    if not _HOST_CHARS.match(h):
        return False
    if re.fullmatch(r"[\d.]+\.?", h):            # 纯数字点分：必须是完整 IPv4
        return bool(_IPV4_RE.fullmatch(h))
    return "." in h or h == "localhost"


def _mitm(hosts):
    seen, out = set(), []
    for raw in hosts:
        h = raw.strip()
        if h.upper().startswith("%APPEND%"):
            h = h[8:].strip()
        if not mitm_ok(h):
            continue
        if h.count(":") == 1:
            h = h.rsplit(":", 1)[0]
        if h not in seen:
            seen.add(h)
            out.append(h)
    return out


def surge_to_loon(text, extra=""):
    """Surge .sgmodule → Loon plugin。只转 [Script]/[MITM]，其余节丢弃并注明。"""
    meta = _meta(text)
    scripts, hosts = [], []
    dropped = []
    section = None
    for raw in text.splitlines():
        s = raw.strip()
        if s.startswith("[") and s.endswith("]"):
            section = s.lower()
            if section not in ("[script]", "[mitm]"):
                dropped.append(s)
            continue
        if not s or s.startswith("#"):
            continue
        if section == "[mitm]":
            if "=" in s:
                hosts += s.split("=", 1)[1].split(",")
            continue
        if section != "[script]":
            continue
        m = re.match(r"^[^=]+=\s*(.+)$", s)
        if not m:
            continue
        cfg = m.group(1)
        typ = re.search(r"type\s*=\s*([a-z\-]+)", cfg)
        pat = re.search(r"pattern\s*=\s*(.+?)(?=,\s*(?:requires-body|max-size|timeout|engine|script-path|binary-body-mode|argument|script-update-interval)\s*=)", cfg + ",")
        sp = re.search(r"script-path\s*=\s*(\S+?)(?:,\s*\w+\s*=|$)", cfg + ",")
        if not (typ and pat and sp):
            continue
        ltype = "http-response" if typ.group(1) == "http-response" else "http-request"
        rb = re.search(r"requires-body\s*=\s*(\w+)", cfg)
        mx = re.search(r"max-size\s*=\s*(\d+)", cfg)
        to = re.search(r"timeout\s*=\s*(\d+)", cfg)
        parts = [f"script-path={sp.group(1)}"]
        parts.append("requires-body=" + ("true" if rb and rb.group(1) in ("1", "true") else "false"))
        size = int(mx.group(1)) if mx else 0
        parts.append("max-size=" + ("-1" if size == 0 else str(size)))
        parts.append("timeout=" + (to.group(1) if to else "60"))
        scripts.append(f"{ltype} {pat.group(1)}, " + ", ".join(parts))

    lines = _header(meta, extra)
    if dropped:
        keep = [d for d in dropped if d.lower() in ("[rule]", "[host]", "[rewrite]")]
        if keep:
            lines.append(f"# 注意：上游模块含 {', '.join(dropped)} 等节，Loon 插件语法不同，本次未转换")
    if scripts:
        lines += ["", "[Script]"] + scripts
    if hosts:
        lines += ["", "[MITM]", "hostname = " + ", ".join(_mitm(hosts))]
    return "\n".join(lines) + "\n"


def qx_to_loon(text, extra="", meta_over=None):
    """QX rewrite(.snippet / 内嵌块) → Loon plugin。"""
    meta = _meta(text)
    if meta_over:
        meta.update({k: v for k, v in meta_over.items() if v})
    scripts, rewrites, hosts = [], [], []
    for raw in text.splitlines():
        s = raw.strip()
        if not s or s.startswith("#") or s.startswith("["):
            continue
        if s.lower().startswith("hostname") and "=" in s:
            hosts += s.split("=", 1)[1].split(",")
            continue
        m = re.match(r"^(\S+)\s+url\s+(\S+)(?:\s+(\S+))?", s)
        if not m:
            continue
        pattern, action, arg = m.groups()
        if action in QX_REWRITE:
            rewrites.append(f"{pattern} {action}")
        elif action in QX_SCRIPT and arg:
            ltype, body = QX_SCRIPT[action]
            scripts.append(f"{ltype} {pattern}, script-path={arg}, requires-body="
                           f"{'true' if body else 'false'}, max-size=-1, timeout=60")
    lines = _header(meta, extra)
    if scripts:
        lines += ["", "[Script]"] + scripts
    if rewrites:
        lines += ["", "[Rewrite]"] + rewrites
    if hosts:
        lines += ["", "[MITM]", "hostname = " + ", ".join(_mitm(hosts))]
    return "\n".join(lines) + "\n"


def filter_to_loon(text, extra=""):
    """QX 分流规则 → Loon [Rule]。"""
    meta = _meta(text)
    rules = []
    for raw in text.splitlines():
        s = raw.strip()
        if not s or s.startswith("#"):
            continue
        parts = [p.strip() for p in s.split(",")]
        if len(parts) < 3:
            continue
        kind, val, policy = parts[0].lower(), parts[1], parts[2].lower()
        pol = "REJECT" if policy == "reject" else ("DIRECT" if policy == "direct" else "REJECT")
        if kind == "host":
            rules.append(f"DOMAIN,{val},{pol}")
        elif kind == "host-suffix":
            rules.append(f"DOMAIN-SUFFIX,{val},{pol}")
        elif kind == "host-keyword":
            rules.append(f"DOMAIN-KEYWORD,{val},{pol}")
        elif kind == "host-wildcard":
            rules.append(f"DOMAIN-WILDCARD,{val},{pol}")
        elif kind == "ip-cidr":
            rules.append(f"IP-CIDR,{val},{pol},no-resolve")
    lines = _header(meta, extra)
    lines += ["", "[Rule]"] + rules
    return "\n".join(lines) + "\n"


def hybrid_to_loon(text, js_url, extra="", fallback_meta=None):
    """JS 文件里内嵌的 QX 规则 → Loon plugin，脚本指向 JS 自身。

    这类文件（如 kuwo.js / ximalaya.js）把 [rewrite_local] 规则写在文件头注释里，
    有的带 [rewrite_local] 小标题，有的直接就是 hostname= + 规则行，两种都收。
    """
    lines_out = []
    for raw in text.splitlines():
        s = raw.strip()
        if not s or s.startswith("#") or s.startswith("//"):
            continue
        if re.match(r"^\[\s*(rewrite_local|rewrite|mitm)\s*\]$", s, re.I):
            continue
        if s.lower().startswith("hostname") and "=" in s:
            lines_out.append(s)
            continue
        if re.match(r"^\S+\s+url\s+(reject\S*|script-\S+)", s, re.I):
            lines_out.append(s)
    if not lines_out:
        return None
    snippet = "\n".join(lines_out)
    # 规则行没写脚本地址的，补一条指向 JS 本身
    snippet = re.sub(r"(^\S+\s+url\s+script-response-body)\s*$",
                     r"\1 " + js_url, snippet, flags=re.M)
    if "script-response-body" not in snippet and "script-request-header" not in snippet:
        first = next((l for l in lines_out if " url " in l and "reject" not in l), None)
        if first:
            snippet += f"\n{first} url script-response-body {js_url}"
    return qx_to_loon(snippet, extra, meta_over=fallback_meta)


def jq_to_loon(text, js_url, extra=""):
    """Surge [Body Rewrite] 的 http-response-jq → 自带等价 JS。"""
    meta = _meta(text)
    rules, hosts = [], []
    for raw in text.splitlines():
        s = raw.strip()
        if not s or s.startswith("#"):
            continue
        if s.lower().startswith("hostname") and "=" in s:
            hosts += s.split("=", 1)[1].split(",")
            continue
        m = re.match(r'^http-response-jq\s+(\S+)\s+"\(\.?([\w.]+)\)\s*=\s*\[\]"', s)
        if m:
            rules.append((m.group(1), m.group(2)))
    lines = _header(meta, extra)
    lines += ["", "[Script]"]
    for pat, _ in rules:
        lines.append(f"http-response {pat}, script-path={js_url}, requires-body=true, max-size=-1, timeout=60")
    if hosts:
        lines += ["", "[MITM]", "hostname = " + ", ".join(_mitm(hosts))]
    return "\n".join(lines) + "\n", rules


def build(name, kind, text, js_url=None):
    """返回 (plugin_text, 备注)。转换失败返回 (None, 原因)。"""
    if kind == "native":
        return text, "作者自带 Loon 版"
    if kind == "surge":
        out = surge_to_loon(text, "（由上游 Surge 模块转换）")
        return (out, "已转换") if "[Script]" in out else (None, "未解析到 [Script]")
    if kind == "qx":
        out = qx_to_loon(text, "（由上游 QX 重写转换）")
        ok = "[Script]" in out or "[Rewrite]" in out
        return (out, "已转换") if ok else (None, "未解析到规则")
    if kind == "filter":
        out = filter_to_loon(text, "（由上游 QX 分流规则转换）")
        return (out, "已转换") if "[Rule]" in out else (None, "未解析到规则")
    if kind == "hybrid":
        m = re.search(r"(?:应用名称|软件名称|脚本功能|脚本名称|插件名称)\s*[:：]\s*(.+)", text)
        title = (m.group(1).strip() if m else name)
        title = re.sub(r"[*#\s]+$", "", title)
        out = hybrid_to_loon(text, js_url, "（由上游内嵌 QX 规则转换）",
                            fallback_meta={"name": title})
        if out:
            # 内嵌规则里的脚本地址就是文件自身，统一指向本仓副本
            out = re.sub(r"script-path=\S+?(?=,|\s|$)", "script-path=" + js_url, out)
        return (out, "已转换") if out else (None, "未找到内嵌规则块")
    if kind == "jq":
        out, rules = jq_to_loon(text, js_url, "（上游 jq 重写已改写为等价 JS）")
        return (out, f"已转换 {len(rules)} 条 jq") if rules else (None, "未解析到 jq 规则")
    return None, f"未知类型 {kind}"


MIJIA_JS = r"""// 米家去广告（由 Surge jq body rewrite 等价改写）
// 上游用 http-response-jq 把指定字段清空，Loon 不支持 jq，这里用同样的字段路径做等价处理。
const RULES = __RULES__;

(function () {
  const url = ($request && $request.url) || "";
  const hit = RULES.find(function (r) { return url.indexOf(r[0]) >= 0; });
  if (!hit) return $done({});
  try {
    const obj = JSON.parse($response.body);
    const parts = hit[1].split(".");
    let cur = obj;
    for (let i = 0; i < parts.length - 1; i++) {
      if (cur === null || typeof cur !== "object" || !(parts[i] in cur)) return $done({});
      cur = cur[parts[i]];
    }
    if (cur === null || typeof cur !== "object") return $done({});
    cur[parts[parts.length - 1]] = [];
    $done({ body: JSON.stringify(obj) });
  } catch (e) {
    $done({});
  }
})();
"""


def mijia_js(rules):
    import json
    return MIJIA_JS.replace("__RULES__", json.dumps(rules, ensure_ascii=False))


# 有些条目在原始配置里指向的源，和最终采用的源不同（例如 JDPure 直接用了作者
# 自带的 Loon 版 .plugin，而原配置里写的是 .sgmodule）。这里做别名登记。
EXTRA_SOURCES = {
    "https://raw.githubusercontent.com/Hey-sayiwanna/Surge-Modules/main/JDPure.sgmodule": "JDPure",
}


# ---------------------------------------------------------------- 插件体检

# 个别插件清理完残条后需要补回真正有用的域名（残条写法不合法，但意图是这些域）
MITM_ADD = {
    "02-会员解锁/bdyy.lpx": ["*.l.qq.com"],
}


def normalize_plugin(text: str, path: str = ""):
    """插件体检：清掉会让 MITM 整行失效的 hostname 残条。

    上游（尤其是可莉那批）的 [MITM] 里常混进 `.kuwo.`、`39.156.12.:443`、
    `*.mysteel.*`、`51*.com`、`114.80.99.*` 这类残条——它们不匹配任何请求，
    更麻烦的是 Loon 解析 hostname 时遇到非法项，容易整行不生效，MITM 一断，
    脚本就永远不触发，表现正是「插件装了没反应」。

    这里只做减法：删掉非法条目、去掉域名后面的端口。规则、脚本、语法一律不动
    （可莉那批插件本身依赖 Loon 3.5 的 if/then 写法，改了反而加载不了）。

    返回 (新文本, 变更说明列表)。
    """
    changes = []
    out = []
    section = None
    for raw in text.splitlines():
        s = raw.strip()
        if s.startswith("[") and s.endswith("]"):
            section = s.lower()
            out.append(raw)
            continue
        if section == "[mitm]" and s.lower().startswith("hostname") and "=" in s:
            hosts = [h for h in s.split("=", 1)[1].split(",")]
            keep = _mitm(hosts)
            dropped = [h.strip() for h in hosts if h.strip() and h.strip() not in keep
                       and not (h.strip().count(":") == 1 and h.strip().rsplit(":", 1)[0] in keep)]
            extra = [h for h in MITM_ADD.get(path, []) if h not in keep]
            keep += extra
            out.append("hostname = " + ", ".join(keep))
            if dropped:
                changes.append(f"MITM 清理 {len(dropped)} 条非法/无效：{', '.join(dropped[:8])}")
            if extra:
                changes.append(f"MITM 补回 {', '.join(extra)}")
            continue
        out.append(raw)
    return "\n".join(out), changes

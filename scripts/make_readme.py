#!/usr/bin/env python3
"""根据仓库实际内容生成 README（根目录 + 每个分类目录 + 可莉归档索引）。

README 不手写，全部由脚本生成，所以永远和仓库里的文件一致：
仓库里有什么、分在哪一类、叫什么名字、来自谁，都以文件系统 + sources.json 为准。

用法:
    python3 scripts/make_readme.py
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from catalog import APP_ALIAS, CATEGORIES, DEFAULT_CAT, DISPLAY, NOTES, dir_of, mask  # noqa: E402

BASE = "https://raw.githubusercontent.com/judy567/loon-plugins/main/"
REPO = "https://github.com/judy567/loon-plugins"

DESC_MAX = 46
SORT_FILE = Path(__file__).resolve().parent / "sortkeys.json"
SORTKEYS = {}
if SORT_FILE.exists():
    SORTKEYS = json.loads(SORT_FILE.read_text(encoding="utf-8"))


def sort_key(name: str, fallback: str = ""):
    """按拼音顺序排（顺序预先生成在 sortkeys.json 里，保证本地与 Actions 一致）。

    未收录的新插件排在最后，跑一次 `python3 scripts/make_readme.py --sortkeys` 即可纳入。
    """
    return (SORTKEYS.get(name, 10 ** 6), fallback or name)


def rebuild_sortkeys(names) -> None:
    """用系统中文排序规则重新生成拼音顺序表（只在本地手动跑）。"""
    import locale
    names = sorted(set(names) - {""})
    try:
        locale.setlocale(locale.LC_COLLATE, "")
        ordered = sorted(names, key=locale.strxfrm)
    except Exception:
        ordered = sorted(names)
    SORT_FILE.write_text(json.dumps({n: i for i, n in enumerate(ordered)},
                                    ensure_ascii=False, indent=0) + "\n", encoding="utf-8")
    print(f"排序表已更新：{len(ordered)} 个名称 -> {SORT_FILE.name}")


def read_meta(path: Path) -> dict:
    """从插件头部取 #!name / #!desc / #!author。"""
    if not path.exists():
        return {}
    text = path.read_text(encoding="utf-8", errors="ignore")[:6000]
    meta = {}
    for key in ("name", "desc", "author", "homepage"):
        m = re.search(rf"^#!{key}\s*=\s*(.+)$", text, re.M)
        if m:
            meta[key] = m.group(1).strip()
    return meta


def clean_desc(s: str) -> str:
    s = s.replace("\\n", " ").replace("\n", " ")
    s = re.sub(r"\s+", " ", s).strip()
    if len(s) > DESC_MAX:
        s = s[: DESC_MAX - 1].rstrip("，、。 ") + "…"
    return s or "—"


def app_key(name: str, src: str) -> str:
    """插件 → 归属的 App 名，用于「按 App 速查」。"""
    if src in APP_ALIAS:
        return mask(APP_ALIAS[src])
    s = re.sub(r"^[^\w\u4e00-\u9fa5]+", "", name)          # 去 emoji
    s = re.sub(r"(去广告|广告过滤|解锁会员|解锁|会员|增强|净化|精简|重定向|过滤器|挂载)$", "", s)
    s = s.strip(" ·-—:：+")
    return mask(s) or Path(src).stem


def collect():
    """汇总仓库里所有「在用插件」，返回按分类分组的有序结构。"""
    items = json.loads((ROOT / "sources.json").read_text(encoding="utf-8"))["items"]
    rows = []
    for it in items:
        p = ROOT / it["path"]
        meta = read_meta(p)
        rows.append({
            "path": it["path"],
            "file": it["path"].rsplit("/", 1)[-1],
            "cat": it["path"].split("/", 1)[0],
            "name": DISPLAY.get(it["src"]) or re.sub(r"^[^\w\u4e00-\u9fa5]+", "", meta.get("name", Path(it["path"]).stem)),
            "desc": clean_desc(meta.get("desc", "")),
            "author": it["src"].split("/", 1)[0],
            "src": it["src"],
            "note": NOTES.get(it["src"], ""),
            "kind": "mirror",
            "exists": p.exists(),
        })

    # script.hub 那批本地离线化出来的插件
    try:
        from hub_convert import EXTRA_SOURCES, HUB_ITEMS
        hub = [(name, src, note) for name, _kind, src, note in HUB_ITEMS]
        hub += [(name, src, "作者自带 Loon 版") for src, name in EXTRA_SOURCES.items()]
    except Exception:
        hub = []
    for name, src, conv_note in hub:
        rel = f"{dir_of('hub/' + name)}/{name}.plugin"
        p = ROOT / rel
        if not p.exists():
            continue
        meta = read_meta(p)
        rows.append({
            "path": rel,
            "file": rel.rsplit("/", 1)[-1],
            "cat": rel.split("/", 1)[0],
            "name": DISPLAY.get("hub/" + name) or re.sub(r"^[^\w\u4e00-\u9fa5]+", "", meta.get("name", name)),
            "desc": clean_desc(meta.get("desc", "")),
            "author": "script.hub 转换",
            "src": "hub/" + name,
            "note": NOTES.get("hub/" + name, ""),
            "kind": "hub",
            "exists": True,
        })
    seen, uniq = set(), []
    for r in rows:
        if r["path"] in seen:
            continue
        seen.add(r["path"])
        uniq.append(r)
    for r in uniq:                    # 国内 App 名统一换成拼音首字母，见 catalog.MASK
        r["name"] = mask(r["name"])
        r["desc"] = mask(r["desc"])
        r["note"] = mask(r["note"])
    return uniq


def group(rows):
    out = {c: [] for c, _ in CATEGORIES}
    for r in rows:
        out.setdefault(r["cat"], []).append(r)
    for c in out:
        out[c].sort(key=lambda r: sort_key(r["name"], r["file"]))
    return out


def table(rows, show_author=True) -> str:
    head = "| 插件 | 作用 | 文件 | 来源 |\n|---|---|---|---|" if show_author \
        else "| 插件 | 作用 | 文件 |\n|---|---|---|"
    lines = [head]
    for r in rows:
        name = f"**{r['name']}**"
        if r["note"]:
            name += f"<br><sub>{r['note']}</sub>"
        author = "本地转换" if r["kind"] == "hub" else f"`{r['author']}`"
        file = f"[`{r['file']}`]({BASE}{r['path'].replace(' ', '%20')})"
        if show_author:
            lines.append(f"| {name} | {r['desc']} | {file} | {author} |")
        else:
            lines.append(f"| {name} | {r['desc']} | {file} |")
    return "\n".join(lines)


def build_root(rows, groups) -> str:
    total = len(rows)
    cat_rows = []
    for cat, desc in CATEGORIES:
        n = len(groups.get(cat, []))
        if not n:
            continue
        cat_rows.append(f"| [`{cat}/`]({cat}/) | {desc} | {n} |")
    cat_table = "| 目录 | 用途 | 数量 |\n|---|---|---|\n" + "\n".join(cat_rows)

    sections = []
    for cat, desc in CATEGORIES:
        rs = groups.get(cat, [])
        if not rs:
            continue
        body = [f"## {cat}", "", f"> {desc}", "",
                f"<sub>{len(rs)} 个插件 · [本目录说明]({cat}/README.md)</sub>", "",
                table(rs), ""]
        sections.append("\n".join(body))

    # 按 App 速查
    by_app = {}
    for r in rows:
        if r["cat"] == "00-必装基础":
            continue          # 基础依赖不是「某个 App 的插件」
        by_app.setdefault(app_key(r["name"], r["src"]), []).append(r)
    app_lines = ["| App | 可用插件 |", "|---|---|"]
    for app in sorted(by_app, key=lambda x: sort_key(x, x.lower())):
        rs = sorted(by_app[app], key=lambda r: r["cat"])
        cells = []
        for r in rs:
            cells.append(f"{r['name']} <sub>{r['cat'].split('-', 1)[1]}</sub>")
        app_lines.append(f"| {app} | " + "<br>".join(cells) + " |")
    app_table = "\n".join(app_lines)

    return f"""# Loon 插件库 · 按用途分类

把散落在几十个作者、若干已失效站点上的 Loon 插件，集中到一个仓库里，**按用途分好类**，
每天自动同步上游。你只需要记住一件事：所有插件都在

```
https://raw.githubusercontent.com/judy567/loon-plugins/main/<分类目录>/<文件名>
```

共 **{total}** 个可用插件，分 {len([c for c in groups if groups[c]])} 类。上游更新后，你 Loon 里的链接不用换，内容会自己变。

---

## 30 秒上手

1. **先装基础**：`00-必装基础/` 里的 `BlockAdvertisers.lpx` 和 `Block_HTTPDNS.lpx`，这两条是绝大多数去广告插件的前置依赖。
2. **再挑 App**：去 `01-去广告/` 找你在用的 App，一条 App 装一条插件就够。
3. **整段配置**：不想一条条加，直接拿仓库根目录的 [`Plugin.mirrored.conf`](Plugin.mirrored.conf)，整段替换你 Loon 配置里的 `[Plugin]` 段。

---

## 目录地图

{cat_table}

分类原则：**一个插件只进一个类，按「它主要解决什么问题」分**，不按作者。
同一个 App 如果有多个插件分散在不同类里，看下面的「按 App 速查」。

---

{chr(10).join(sections)}
---

## 按 App 速查

找「XX App 有什么能装的」用这张表，比翻目录快。

{app_table}

---

## 仓库结构

```
<分类目录>/<文件名>.lpx        在用插件，Loon 订阅指向这里
  README.md                    每个分类的说明，GitHub 上点进去自动显示
_deps/<owner>/<repo>/<分支>/   插件运行依赖的 JS / jq / 图标（插件内已改写指向本仓）
_hub/                          script.hub 那批条目的转换中间产物（上游原文 + 生成的等价脚本）
_archive/kelee-full/          可莉（fkingikelee）整仓备份，275 个 lpx + 106 个 js，
  INDEX.md                    备份清单（按用途分组）

sources.json                   唯一真相：分类路径 ← 上游身份 ← 上游 URL
deps.json                      依赖映射：上游 URL → 本仓路径
sync-report.json               最近一次同步的结果（失败条目、清理记录）
Plugin.mirrored.conf           指向本仓的 [Plugin] 配置段
scripts/
  catalog.py                   分类表（哪个插件归哪一类，改这里）
  make_manifest.py             从 Loon 配置生成 sources.json
  make_config.py               生成 [Plugin] 配置段
  make_readme.py               生成本文件与各分类说明
  sync.py                      同步执行器
  hub_convert.py               Surge / QX → Loon 的离线转换器
```

---

## 自动同步

- 每天 **北京时间 04:00** 由 GitHub Actions 跑一次，也可以到 [Actions]({REPO}/actions/workflows/sync.yml) 手动 `Run workflow`。
- 每次同步会：抓上游插件 → 抓它们依赖的 JS → 把插件里的上游 URL 改写成本仓直链 → 抓可莉整仓备份 → 清理上游已删除的文件 → 重新生成本 README。
- **改写是在每次抓到的上游原始内容上做的**，所以上游更新会自然带进来，不会积累改不动的内容。
- 判定失败的标准：插件本体抓取失败，或超过 10% 的依赖抓不到。个别 JS 被上游删掉只提示、不报错——那是常态。

---

## 已知问题

- **`02-会员解锁` 和 `01-去广告` 里各有一条 MGTV 插件**（`MangoTV-VIP.lpx` 与 `MangoTV_remove_ads.lpx`），功能重叠，**只开一条**。
- **Pixiv 有三条**：`01-去广告/Pixiv.lpx`、`01-去广告/pixivAds.plugin`（去广告，二选一）、`04-应用增强/PixivEnhanced.plugin`（汉化翻译，可一起开）。
- **`02-会员解锁/Nicegram.plugin`**、`CamScanner.plugin` 解锁的是两三年前的接口，装上没反应属于正常。
- **会员解锁这一类（KWYY / BDYY / XMLY）装完没反应，先看这三点**：
  1. Loon 的 `[MITM]` 证书要装上并信任，插件列表里要能看到它的「MITM」是开着的；
  2. 三个插件都需要 `requires-body`，抓不到响应体就等于没跑，Loon 日志里能看脚本有没有被触发；
  3. 上游脚本都绑定 App 版本（KWYY 11.3.8 / BDYY 5.2.5 / XMLY 9.4.50），App 升级到新大版本后接口变了，解锁自然会失效——这种情况只能等作者更新。
- 如果 `raw.githubusercontent.com` 在你的网络下打不开（Loon 下载插件是直连的），换仓库根目录的 [`Plugin.mirrored.cdn.conf`](Plugin.mirrored.cdn.conf)，同一份文件换成 jsDelivr 线路。
- **`08-其他/APPheji_Guding.plugin`** 作者已停更，只作留存。
- **`05-网络与访问/dev-loopback.lpx` 上游仓库已删除该文件**（2026-12 起返回 404），仓内为最后一份可用副本，不再更新；同步遇到这类 404 只记进 `sync-report.json`，不再把每天的任务判红。
- 三个上游只有 Cloudflare Workers / Pages 部署、没有 GitHub 源的插件（Forward 解锁、糖心 Vlog、墨鱼 ScriptHub）**仓库里没有对应文件**，`Plugin.mirrored.conf` 里仍保留原链（上游活着就能用，挂了就没有备份）。
- 目录名带中文，所以直链里也有中文。GitHub 对原始中文和 `%E5%BF%85...` 这种编码两种写法都返回 200，Loon 导入时会自动编码，不用手动改。

---

## 维护

**加一个新插件**：在上游地址加进你的 Loon 配置 → 跑 `python3 scripts/make_manifest.py` 生成清单 →
到 `scripts/catalog.py` 的 `CAT_MAP` 里加一行归类（忘了加会落到 `08-其他`，不会丢）→ `python3 scripts/sync.py` 拉取并改写 → `python3 scripts/make_config.py <你的用户名>`。

**调整分类**：只改 `scripts/catalog.py` 里的 `CAT_MAP` / `RENAME`，然后重跑 `make_manifest.py` + `sync.py`，
旧的错误位置会被自动清理，不会留垃圾文件。

**表格排序**：按拼音排，顺序存在 `scripts/sortkeys.json` 里（这样本地和 Actions 生成的结果完全一致）。
新增插件想让它排到正确位置，本地跑一次 `python3 scripts/make_readme.py --sortkeys`。

---

<sub>本文件由 `scripts/make_readme.py` 自动生成，请勿手改。分类定义在 `scripts/catalog.py`。</sub>
"""


def build_category(cat: str, desc: str, rows) -> str:
    total = len(rows)
    body = [f"# {cat}", "", f"> {desc}", "",
            f"共 {total} 个插件。订阅前缀 `{BASE}{cat}/`", ""]
    if cat == "00-必装基础":
        body += ["> ⚠️ **这一类的插件不是给某个 App 用的**，是下面所有去广告插件的前身。",
                 "> 没装它们，`01-去广告` 里的插件大多不会生效。", ""]
    body += [table(rows), ""]
    if cat == "01-去广告":
        body += ["> 绝大多数条目需要先装 `00-必装基础` 里的两条依赖。",
                 "> 每个 App 只开一条，重复开容易互相干扰。", ""]
    if cat == "02-会员解锁":
        body += ["> 这类插件解锁的是 App 内的付费内容，**失效是常态**——App 一更新接口就变。",
                 "> 装上没效果先别怀疑配置，多半是接口已经换了。", ""]
    body += [f"[← 返回总目录](../README.md)", ""]
    return "\n".join(body)


def build_archive_index() -> int:
    d = ROOT / "_archive" / "kelee-full"
    if not d.exists():
        return 0
    rows = []
    for p in sorted(d.rglob("*.lpx")):
        meta = read_meta(p)
        name = re.sub(r"^[^\w\u4e00-\u9fa5]+", "", meta.get("name", p.stem))
        rows.append((name, p.relative_to(d).as_posix(), clean_desc(meta.get("desc", ""))))

    def kind_of(name: str, desc: str) -> str:
        blob = name + desc
        if re.search(r"解锁|会员|订阅|付费|VIP|内购", blob):
            return "会员 / 付费"
        if re.search(r"去广告|广告|净化|精简", blob):
            return "去广告"
        if re.search(r"增强|汉化|翻译|签到|重定向|拦截", blob):
            return "增强 / 工具"
        return "其他"

    grouped = {}
    for name, f, desc in rows:
        grouped.setdefault(kind_of(name, desc), []).append((name, f, desc))

    lines = ["# 可莉整仓备份（归档）", "",
             "> 这是 `fkingikelee/fkikelee` 的**整仓备份**，用于防止上游删库，不是「在用清单」。",
             "> 日常使用请看仓库根目录的分类目录；这里只在需要翻旧版、或找某个 App 的历史插件时才用。",
             f"> 共 {len(rows)} 个 `.lpx`（另有 100+ 个 JS / jq，同目录下按原路径保留）。", "",
             "## 分类概览", ""]
    for kind in sorted(grouped, key=lambda k: -len(grouped[k])):
        lines.append(f"- **{kind}**：{len(grouped[kind])} 个")
    lines.append("")
    for kind in sorted(grouped, key=lambda k: -len(grouped[k])):
        lines += [f"## {kind}", "", "| 插件 | 作用 | 文件 |", "|---|---|---|"]
        for name, f, desc in sorted(grouped[kind], key=lambda x: sort_key(x[0], x[1])):
            lines.append(f"| {name} | {desc[:40]} | [`{f}`]({BASE}_archive/kelee-full/{f}) |")
        lines.append("")
    lines += ["", "---", "",
              f"<sub>由 `scripts/make_readme.py` 自动生成</sub>", ""]
    (d / "INDEX.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    return len(rows)


def main() -> None:
    rows = collect()

    if "--sortkeys" in sys.argv:
        all_names = [r["name"] for r in rows] + [app_key(r["name"], r["src"]) for r in rows]
        arc = ROOT / "_archive" / "kelee-full"
        if arc.exists():
            for p in arc.rglob("*.lpx"):
                all_names.append(re.sub(r"^[^\w\u4e00-\u9fa5]+", "", read_meta(p).get("name", p.stem)))
        rebuild_sortkeys(all_names)
        SORTKEYS.clear()
        SORTKEYS.update(json.loads(SORT_FILE.read_text(encoding="utf-8")))

    groups = group(rows)
    (ROOT / "README.md").write_text(build_root(rows, groups), encoding="utf-8", newline="\n")

    per = 0
    for cat, desc in CATEGORIES:
        rs = groups.get(cat, [])
        d = ROOT / cat
        if not rs:
            continue
        d.mkdir(exist_ok=True)
        (d / "README.md").write_text(build_category(cat, desc, rs), encoding="utf-8", newline="\n")
        per += 1

    apps = build_archive_index()
    print(f"README 已生成：根目录 1 个 + 分类 {per} 个；归档索引收录 {apps} 个文件")
    print(f"统计：{len(rows)} 个在用插件，{len([c for c in groups if groups[c]])} 个分类")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""从 chajian.txt 生成 sources.json —— 记录「分类目录内路径 ← 上游 URL」的对应关系。

每条记录三个字段：
  src   上游身份 `<owner>/<文件名>`，用于追溯来源、给 _deps 定位，也是 catalog 的分类键
  path  本仓内的实际路径 `<分类目录>/<文件名>`，Loon 订阅用的就是它
  url   上游地址

只处理能直接抓到文件的源：
  - raw.githubusercontent.com
  - github.com/.../releases/latest/download/...
其余（script.hub 转换产物、workers.dev、pages.dev 等）保持原样，不纳入镜像。
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from catalog import RENAME, dir_of  # noqa: E402

SRC = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(r"C:\Users\22769\Downloads\chajian.txt")
OUT = Path(__file__).resolve().parent.parent / "sources.json"

# 已完成替换的映射（原 URL 前缀 -> 新 URL 前缀）
KELEE_OLD = "https://kelee.one/Tool/Loon/Lpx/"
KELEE_NEW = "https://raw.githubusercontent.com/fkingikelee/fkikelee/main/lpx/"

REPLACEMENTS = {
    "https://kelvinlab.wuyra.com/Lpx/Pillow.lpx":
        "https://raw.githubusercontent.com/may3rr/loon/master/Lpx/Pillow.lpx",
    "https://kelvinlab.wuyra.com/Lpx/MangoTV.lpx":
        "https://raw.githubusercontent.com/may3rr/loon/master/Lpx/MangoTV.lpx",
    "https://yfamilys.com/plugin/nicegram.plugin":
        "https://raw.githubusercontent.com/I-am-R-E/Functional-Store-Hub/Master/Nicegram/Loon.plugin",
    "https://yfamilys.com/plugin/CamScanner.plugin":
        "https://raw.githubusercontent.com/zelbloo/Loon_Plugin/main/CamScanner.plugin",
    "https://reven.jsforbaby.workers.dev/reven/iTunes.lpx":
        "https://raw.githubusercontent.com/jams9488/Loon/main/Plugin/iTunes.plugin",
    # BiliUniverse 已改名为 Biliverse，旧链靠 301 跳转维持，这里直接用新名
    "https://github.com/BiliUniverse/Global/releases/latest/download/BiliBili.Global.plugin":
        "https://github.com/Biliverse/Global/releases/latest/download/BiliBili.Global.plugin",
    "https://github.com/BiliUniverse/Redirect/releases/latest/download/BiliBili.Redirect.plugin":
        "https://github.com/Biliverse/Redirect/releases/latest/download/BiliBili.Redirect.plugin",
}

# 已知无法镜像的源
UNMIRRORABLE = {
    "https://mock.forward1.workers.dev/forward/forward.lpx": "Forward 解锁：仅 Cloudflare Workers 部署，无 GitHub 源",
    "https://txscript.pages.dev/tx/tx.lpx": "糖心Vlog：仅 Cloudflare Pages 部署，无 GitHub 源",
    "https://ddgksf2013.top/module/ScriptHub.Loon.plugin": "墨鱼 ScriptHub：/module/ 路径已失效，返回 HTML 首页，无 GitHub 版",
}


def normalize(url: str) -> str:
    if url.startswith(KELEE_OLD):
        url = KELEE_NEW + url[len(KELEE_OLD):]
    url = REPLACEMENTS.get(url, url)
    # github.com/<owner>/<repo>/raw/<rest> 等价于 raw.githubusercontent.com/<owner>/<repo>/<rest>
    m = re.match(r"https://github\.com/([^/]+/[^/]+)/raw/(.+)", url)
    if m:
        return f"https://raw.githubusercontent.com/{m.group(1)}/{m.group(2)}"
    return url


def dest_for(url: str) -> str | None:
    """给可镜像的 URL 算一个仓内路径：<上游 owner>/<文件名>。不可镜像返回 None。"""
    m = re.match(r"https://raw\.githubusercontent\.com/([^/]+)/[^/]+/(.+)", url)
    if not m:
        m2 = re.match(r"https://github\.com/([^/]+)/[^/]+/releases/latest/download/(.+)", url)
        if not m2:
            return None
        owner, name = m2.group(1), m2.group(2)
    else:
        owner, name = m.group(1), m.group(2).split("?")[0]
    name = name.rstrip("/").split("/")[-1]
    return f"{owner}/{name}"


def main() -> None:
    lines = SRC.read_text(encoding="utf-8").splitlines()
    items, skipped, unmirrorable = [], [], []
    used: set[str] = set()

    for ln in lines:
        if not ln.startswith("http"):
            continue
        url = ln.split(",")[0].strip()
        url = normalize(url)

        if url in UNMIRRORABLE:
            unmirrorable.append({"url": url, "reason": UNMIRRORABLE[url]})
            continue
        if "script.hub" in url:
            skipped.append({"url": url, "reason": "script.hub 转换产物，需服务端转换，不静态镜像"})
            continue

        dest = dest_for(url)
        if dest is None:
            skipped.append({"url": url, "reason": "非 GitHub 直链"})
            continue

        src = dest                      # <owner>/<文件名>
        cat = dir_of(src)               # 按用途归到某个分类目录
        name = RENAME.get(src, src.rsplit("/", 1)[-1])
        path = f"{cat}/{name}"
        # 同一分类里出现同名文件时，用 owner 前缀区分，绝不覆盖
        owner = src.split("/", 1)[0]
        candidate, n = path, 2
        while candidate.lower() in used:
            base, _, fn = path.rpartition("/")
            candidate = f"{base}/{owner}-{fn}" if n == 2 else f"{base}/{owner}{n}-{fn}"
            n += 1
        used.add(candidate.lower())
        items.append({"src": src, "path": candidate, "url": url})

    OUT.write_text(json.dumps({
        "_note": "path 是仓库内相对路径（按用途分类），src 是上游身份，url 是上游地址。",
        "items": sorted(items, key=lambda x: x["path"].lower()),
        "skipped": skipped,
        "unmirrorable": unmirrorable,
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(f"可镜像 {len(items)} 条 | 跳过 {len(skipped)} 条 | 无法镜像 {len(unmirrorable)} 条")
    for s in skipped:
        print("  skip:", s["url"][:95])
    for u in unmirrorable:
        print("  dead:", u["url"][:95])


if __name__ == "__main__":
    main()

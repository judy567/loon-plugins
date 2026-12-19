#!/usr/bin/env python3
"""把上游插件 + 它们依赖的 JS/资源 + 可莉全量仓库，同步进本仓。

分阶段执行，任一条目失败不中断整体，最后汇总并返回退出码 1：

  1. plugins   —— 按 sources.json 抓 .lpx/.plugin（校验不是 HTML 兜底页）
  2. deps      —— 扫描插件里引用的 js/jq/png/json，逐条抓进 _deps/
  3. deps2     —— 再扫一层：JS 内部引用的 raw 链接也抓下来（只备份不改写）
  4. rewrite   —— 把插件内的上游 URL 改写成本仓直链
  5. kelee     —— 可莉全量仓库备份（几百个插件 + 全部 JS/JQ）
  6. report    —— 写 sync-report.json

设计要点：
- 改写是在「每次抓到的上游原始字节」上做的，所以上游更新会自然带入，不会积累脏改动
- 依赖路径由 URL 确定性推导（`_deps/<owner>/<repo>/<branch>/<path>`），不依赖运行顺序
- 抓不到 / 内容像 HTML 的依赖，该条保留上游原链，下次再试，不会写出坏文件
"""
import hashlib
import json
import re
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "sources.json"
DEPS_INDEX = ROOT / "deps.json"
KEFULL_TREE = ROOT / "kelee-tree.json"
REPORT = ROOT / "sync-report.json"

OWNER = "judy567"
REPO = "loon-plugins"
BRANCH = "main"
BASE = f"https://raw.githubusercontent.com/{OWNER}/{REPO}/{BRANCH}/"

KEFULL_SRC = "fkingikelee/fkikelee"
KEFULL_BRANCH = "main"
KEFULL_DIR = "_archive/kelee-full"

sys.path.insert(0, str(ROOT / "scripts"))
from catalog import dir_of  # noqa: E402

UA = "loon-plugins-sync/2.0 (+https://github.com)"
TIMEOUT = 30
WORKERS = 8

# 需要镜像的引用类型（README/md 属于文档不是运行依赖，不镜像；apple CDN 之类不碰）
DEP_EXTS = {"js", "jq", "json", "png", "jpg", "jpeg", "gif", "webp"}
IMAGE_MAGIC = (b"\x89PNG", b"\xff\xd8", b"GIF8", b"RIFF")
IMAGE_EXTS = {"png", "jpg", "jpeg", "gif", "webp"}
URL_RE = re.compile(r"https?://[^\s,;\"'\)>\]}]+")


# ---------------------------------------------------------------- 抓取

class Gone(Exception):
    """上游返回 404/410：文件是真的没了，不是网络抖动。

    这类条目保留仓内最后一份可用副本，记进 sync-report 的 gone_upstream /
    deps_gone，但不让整次运行判红——否则每条失效源都会把每天的任务染成失败。
    """


def is_gone_body(data: bytes) -> bool:
    return data[:40].lstrip().startswith(b"404: Not Found")


def _curl(url: str) -> bytes:
    import subprocess
    # -f：HTTP >= 400 直接失败退出（否则 404 的 "404: Not Found" 会被当成内容收下）
    out = subprocess.run(
        ["curl", "-sSLf", "--max-time", str(TIMEOUT), "-A", UA, url],
        capture_output=True,
    )
    if out.returncode != 0 or not out.stdout:
        raise RuntimeError(f"curl 失败: {out.stderr[:100]!r}")
    return out.stdout


def _get(url: str) -> bytes:
    """urllib 取一次；404/410 明确抛 Gone，其它异常原样抛。"""
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
            return r.read()
    except urllib.error.HTTPError as e:
        if e.code in (404, 410):
            raise Gone(f"上游已删除（HTTP {e.code}）") from None
        raise


def fetch(url: str) -> bytes:
    gone = False
    last = None
    for attempt in (1, 2):
        try:
            return _get(url)
        except Gone as e:
            gone, last = True, e
            break                      # 404 重试没意义，直接走备用镜像
        except Exception as e:
            last = e
            time.sleep(0.3 * attempt)
    try:
        return _curl(url)
    except Exception as e:
        last = last or e
    if "raw.githubusercontent.com/" in url:
        tail = url.split("raw.githubusercontent.com/", 1)[1]
        owner, rest = tail.split("/", 1)
        repo, _, path = rest.partition("/")
        branch, _, sub = path.partition("/")
        mirror = f"https://cdn.jsdelivr.net/gh/{owner}/{repo}@{branch}/{sub}"
        try:
            data = _get(mirror)
            if not is_gone_body(data):
                return data
        except Gone:
            gone = True
    if gone:
        raise Gone("上游已删除（HTTP 404）")
    raise RuntimeError(f"all endpoints failed: {last}")


# ---------------------------------------------------------------- 校验

def looks_like_plugin(data: bytes) -> bool:
    head = data[:400].lstrip().lower()
    if head.startswith(b"<!doctype html") or head.startswith(b"<html"):
        return False
    low = data[:4000].lower()
    return b"#!name" in low or b"[script]" in low or b"[rewrite]" in low or b"[mitm]" in low


def looks_like_asset(data: bytes, ext: str) -> bool:
    if not data:
        return False
    head = data[:400].lstrip().lower()
    if head.startswith(b"<!doctype html") or head.startswith(b"<html"):
        return False
    # 图片只认「是图片」，不强制扩展名与格式一致（上游常见 png 实为 jpeg）
    if ext in IMAGE_EXTS and not data.startswith(IMAGE_MAGIC):
        return False
    if data.startswith(b"404: Not Found"):
        return False
    return True


def jsdelivr(url: str):
    m = re.match(r"https://github\.com/([^/]+)/([^/]+)/(?:blob|raw)/([^/]+)/(.+)", url)
    if m:
        o, r, b, rest = m.groups()
        return f"https://cdn.jsdelivr.net/gh/{o}/{r}@{b}/{rest.split('?')[0]}"
    if "raw.githubusercontent.com/" not in url:
        return None
    tail = url.split("raw.githubusercontent.com/", 1)[1]
    owner, rest = tail.split("/", 1)
    repo, _, path = rest.partition("/")
    branch, _, sub = path.partition("/")
    return f"https://cdn.jsdelivr.net/gh/{owner}/{repo}@{branch}/{sub}"


# ---------------------------------------------------------------- 依赖路径

def _safe(seg: str) -> str:
    seg = re.sub(r"%(?![0-9A-Fa-f]{2})", "_", seg)
    seg = re.sub(r"[^A-Za-z0-9._%@+-]", "_", seg)
    return seg[:120] or "_"


def dep_path(url: str):
    """URL → 仓内路径（不含 BASE）。无法镜像的返回 None。"""
    clean = url.split("#")[0]
    path_part, _, query = clean.partition("?")

    m = re.match(r"https://raw\.githubusercontent\.com/([^/]+)/([^/]+)/([^/]+)/(.+)", path_part)
    if m:
        o, r, b, rest = m.groups()
        segs = [_safe(s) for s in rest.split("/")]
        return "/".join(["_deps", _safe(o), _safe(r), _safe(b)] + segs), query

    m = re.match(r"https://github\.com/([^/]+)/([^/]+)/releases/download/([^/]+)/(.+)", path_part)
    if m:
        o, r, tag, rest = m.groups()
        segs = [_safe(s) for s in rest.split("/")]
        return "/".join(["_deps", _safe(o), _safe(r), "release", _safe(tag)] + segs), query

    m = re.match(r"https://github\.com/([^/]+)/([^/]+)/releases/latest/download/(.+)", path_part)
    if m:
        o, r, rest = m.groups()
        segs = [_safe(s) for s in rest.split("/")]
        return "/".join(["_deps", _safe(o), _safe(r), "release", "latest"] + segs), query

    m = re.match(r"https://github\.com/([^/]+)/([^/]+)/(?:raw|blob)/([^/]+)/(.+)", path_part)
    if m:
        o, r, b, rest = m.groups()
        segs = [_safe(s) for s in rest.split("/")]
        return "/".join(["_deps", _safe(o), _safe(r), _safe(b)] + segs), query

    m = re.match(r"https://gist\.githubusercontent\.com/([^/]+)/([^/]+)/raw/(.+)", path_part)
    if m:
        u, gid, rest = m.groups()
        segs = [_safe(s) for s in rest.split("/")]
        return "/".join(["_deps", "gist", _safe(u), _safe(gid)] + segs), query

    m = re.match(r"https://cdn\.jsdelivr\.net/gh/([^/@]+)/([^/@]+)@([^/]+)/(.+)", path_part)
    if m:
        o, r, b, rest = m.groups()
        segs = [_safe(s) for s in rest.split("/")]
        return "/".join(["_deps", _safe(o), _safe(r), _safe(b)] + segs), query

    return None


def hub_dest(name: str, suffix: str = ".plugin") -> str:
    """hub 离线转换出来的插件，同样按用途归到分类目录。"""
    return f"{dir_of('hub/' + name)}/{name}{suffix}"


def hub_src_dest(name: str, suffix: str) -> str:
    """转换过程的中间产物（上游原文、生成的等价脚本）放 _hub/，不进分类目录。"""
    return f"_hub/_source/{name}{suffix}"


def ext_of(url: str) -> str:
    tail = url.split("?")[0].split("#")[0].rsplit("/", 1)[-1]
    return tail.rsplit(".", 1)[-1].lower() if "." in tail else ""


def collect_dep_urls(text: str):
    """收集运行期依赖 URL。整行注释里的链接属于说明文档，不算依赖。"""
    body = "\n".join(l for l in text.splitlines()
                     if not (l.lstrip().startswith("#") and not l.lstrip().startswith("#!")))
    out = set()
    for u in URL_RE.findall(body):
        u = u.rstrip(".,);'\"")
        if ext_of(u) in DEP_EXTS:
            out.add(u)
    return out


# ---------------------------------------------------------------- 主流程

def write_if_changed(path: Path, data: bytes, changed: list):
    if path.exists() and hashlib.sha256(path.read_bytes()).hexdigest() == hashlib.sha256(data).hexdigest():
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    changed.append(path.relative_to(ROOT).as_posix())
    return True


def main() -> int:
    skip = set()
    for a in sys.argv[1:]:
        if a.startswith("--skip="):
            skip = {x.strip() for x in a.split("=", 1)[1].split(",") if x.strip()}

    changed, failed = [], []
    gone = []          # 上游已删除（404），保留旧副本、不判失败
    frozen = []        # 其中仓内确实留着旧副本的插件路径
    items = json.loads(MANIFEST.read_text(encoding="utf-8"))["items"]

    # ---- 阶段 1：插件本体
    plugins = {}   # path -> bytes
    offline = "plugins" in skip
    for it in items:
        if offline:
            f = ROOT / it["path"]
            if f.exists() and f.stat().st_size > 0:
                plugins[it["path"]] = f.read_bytes()
            else:
                failed.append([it["path"], "plugin", "离线模式且仓内无此文件"])
            continue
        data = None
        err = None
        is_gone = False
        for attempt in range(3):
            try:
                data = fetch(it["url"])
                break
            except Gone as e:
                err, is_gone = e, True
                break                  # 404 再试也不会变，直接记下
            except Exception as e:
                err = e
                time.sleep(1.0 + attempt)
        if is_gone:
            f = ROOT / it["path"]
            if f.exists() and f.stat().st_size > 0:
                frozen.append(it["path"])
            else:
                failed.append([it["path"], "plugin", f"{err}，且仓内无旧副本"])
            gone.append([it["path"], "plugin", str(err)])
            continue
        if data is None:
            failed.append([it["path"], "plugin", f"下载失败: {err}"])
            continue
        if not looks_like_plugin(data):
            failed.append([it["path"], "plugin", f"内容不像插件（{len(data)}B）"])
            continue
        plugins[it["path"]] = data
    print(f"[1/7] 插件 {len(plugins)}/{len(items)} 抓取成功"
          + (f"，上游已删 {len(gone)} 条（保留旧副本 {len(frozen)}）" if gone else ""))

    # ---- 阶段 2：script.hub 那批「实时转换」条目，本地离线转成静态插件
    hub_plugins = {}   # hub/<name>.plugin -> bytes
    hub_notes = []
    if "hub" not in skip:
        try:
            from hub_convert import HUB_ITEMS, build, mijia_js
        except ImportError:
            sys.path.insert(0, str(ROOT / "scripts"))
            from hub_convert import HUB_ITEMS, build, mijia_js
        for name, kind, src, note in HUB_ITEMS:
            dest = hub_dest(name)
            if offline:
                f = ROOT / dest
                if f.exists() and f.stat().st_size > 0:
                    hub_plugins[dest] = f.read_bytes()
                    hub_notes.append({"name": name, "kind": kind, "note": "离线模式复用",
                                      "src": src, "path": dest})
                else:
                    failed.append([dest, "hub", "离线模式且仓内无此文件"])
                continue
            try:
                text = fetch(src).decode("utf-8", "ignore")
            except Exception as e:
                failed.append([dest, "hub", f"源下载失败: {e}"])
                continue
            src_dest = hub_src_dest(name, Path(src).suffix)
            write_if_changed(ROOT / src_dest, text.encode("utf-8"), changed)
            js_url = None
            if kind in ("hybrid", "jq"):
                # 脚本本体就是源文件（hybrid）或本地生成的等价脚本（jq）
                js_url = (BASE + src_dest) if kind == "hybrid" else (BASE + "_hub/js/mijia_jq.js")
            out, why = build(name, kind, text, js_url)
            if not out:
                failed.append([hub_dest(name), "hub", f"转换失败: {why}"])
                continue
            if kind == "jq":
                import hub_convert
                _, rules = hub_convert.jq_to_loon(text, js_url)
                write_if_changed(ROOT / "_hub" / "js" / "mijia_jq.js", mijia_js(rules).encode("utf-8"), changed)
            hub_plugins[hub_dest(name)] = out.encode("utf-8")
            hub_notes.append({"name": name, "kind": kind, "note": why, "src": src, "path": hub_dest(name)})
        print(f"[2/7] script.hub 离线化 {len(hub_plugins)}/{len(HUB_ITEMS)}")

    # ---- 阶段 3：依赖清单
    dep_map = {}     # upstream url -> local path
    for text in [p.decode("utf-8", "ignore") for p in plugins.values()] + \
                [p.decode("utf-8", "ignore") for p in hub_plugins.values()]:
        for u in collect_dep_urls(text):
            if u.startswith(BASE):
                continue          # 已经指向本仓的文件，不需要再镜像
            got = dep_path(u)
            if got:
                dep_map[u] = got[0]
    print(f"[2/7] 依赖条目 {len(dep_map)} 条待镜像")

    # ---- 阶段 3：抓依赖（并发）
    dep_ok, dep_bad, dep_cached = {}, {}, set()
    if "deps" in skip:
        for u, local in dep_map.items():
            if (ROOT / local).exists() and (ROOT / local).stat().st_size > 0:
                dep_cached.add(u)
        print(f"[3/7] 跳过依赖抓取，复用本地 {len(dep_cached)} 条")
    def _urllib_get(url):
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        try:
            with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code in (404, 410):
                raise Gone(f"HTTP {e.code}") from None
            raise

    def grab(u):
        """依次试 urllib → curl → jsDelivr，每一层都要内容校验通过才收。

        有的链路会把拦截页/错误页以 200 返回（实测 246KB HTML 冒充 .js），
        所以不能「拿到就算」，必须逐层校验。
        返回 (u, data, err, is_gone)；is_gone=True 表示各层都明确 404。
        """
        ext = ext_of(u)
        err = "未知错误"
        was_gone = False
        for label, url in (("direct", u), ("curl", u), ("jsdelivr", jsdelivr(u))):
            if not url:
                continue
            try:
                data = _curl(url) if label == "curl" else _urllib_get(url)
            except Gone as e:
                was_gone = True
                err = f"{label}: {e}"
                continue
            except Exception as e:
                err = f"{label}: {e}"
                continue
            if is_gone_body(data):
                was_gone = True
                err = f"{label}: HTTP 404"
                continue
            if looks_like_asset(data, ext):
                return u, data, None, False
            err = f"{label}: 内容异常（{len(data)}B）"
        return u, None, err, was_gone

    if "deps" in skip:
        dep_map_pending = {}
    else:
        dep_map_pending = dep_map
    dep_gone = set()
    with ThreadPoolExecutor(WORKERS) as ex:
        for u, data, err, is_gone in ex.map(grab, sorted(dep_map_pending)):
            if err:
                dep_bad[u] = err
                if is_gone:
                    dep_gone.add(u)
            else:
                dep_ok[u] = data
                write_if_changed(ROOT / dep_map[u], data, changed)

    # raw.githubusercontent 在并发高时会返回错误页（实测 246KB HTML 冒充 .js），
    # 失败的条目串行重试一次，多数能捡回来。
    if dep_bad:
        still = {}
        for i, u in enumerate(sorted(dep_bad)):
            time.sleep(1.0 + 0.2 * (i % 3))
            _, data, _err, is_gone = grab(u)
            if data:
                dep_ok[u] = data
                write_if_changed(ROOT / dep_map[u], data, changed)
                dep_gone.discard(u)
            else:
                still[u] = (dep_bad[u], is_gone)
        # 本轮抓不到但仓里已有旧副本的，保持指向本仓（陈旧好过回退上游）
        for u in list(still):
            f = ROOT / dep_map[u]
            err, is_gone = still[u]
            if f.exists() and f.stat().st_size > 0:
                dep_cached.add(u)
                del still[u]
            elif is_gone:
                # 上游明确 404 且没有旧副本：记成「已消失」，不算运行失败
                del still[u]
                dep_gone.add(u)
            else:
                dep_gone.discard(u)
        for u, (err, _) in still.items():
            failed.append([dep_map[u], "dep", err])
        dep_bad = {u: e for u, (e, _) in still.items()}
    gone_deps = [[dep_map[u], "dep", "上游已删除（HTTP 404），仓内无旧副本"]
                 for u in sorted(dep_gone)]
    print(f"[3/7] 依赖已镜像 {len(dep_ok)} / 失败 {len(dep_bad)}"
          + (f"，上游已删 {len(dep_gone)}" if dep_gone else ""))

    # ---- 阶段 3.5：再扫一层（JS 里引用别的 raw 文件，只备份不改写）
    deep = {}
    for u, data in dep_ok.items():
        if ext_of(u) not in ("js", "jq"):
            continue
        for inner in collect_dep_urls(data.decode("utf-8", "ignore")):
            if inner in dep_map:
                continue
            got = dep_path(inner)
            if got:
                deep[inner] = got[0]
    deep_ok = 0
    if deep:
        def grab2(u):
            try:
                data = fetch(u)
                return u, (data if looks_like_asset(data, ext_of(u)) else None)
            except Exception:
                return u, None
        with ThreadPoolExecutor(WORKERS) as ex:
            for u, data in ex.map(grab2, sorted(deep)):
                if data:
                    deep_ok += 1
                    write_if_changed(ROOT / deep[u], data, changed)
    print(f"[4/7] JS 内二级引用 {deep_ok}/{len(deep)} 已备份（不改写）")

    # ---- 阶段 5：改写插件里的上游 URL → 本仓直链（含 hub 转换出来的插件）
    def rewrite(data):
        text = data.decode("utf-8", "ignore")
        new = text
        for u, local in dep_map.items():
            if u not in dep_ok and u not in dep_cached:
                continue
            _, _, query = u.split("#")[0].partition("?")
            target = BASE + local + (("?" + query) if query else "")
            new = new.replace(u, target)
        return new.encode("utf-8") if new != text else data

    # 写完再做一次体检：Loon 3.5 语法 → 经典语法、MITM 残条清理。
    # 不体检的话，`if ${url} ~= /.../i then script(...)` 这种写法在旧版 Loon 里
    # 直接加载失败，`.kuwo.` / `*.mysteel.*` 这类残条会让整行 hostname 解析失败，
    # 两者都会表现成「插件装了但没效果」。
    try:
        from hub_convert import normalize_plugin
    except ImportError:
        sys.path.insert(0, str(ROOT / "scripts"))
        from hub_convert import normalize_plugin
    plugin_fix = []
    for table in (plugins, hub_plugins):
        for path, data in list(table.items()):
            text = data.decode("utf-8", "ignore")
            fixed, changes = normalize_plugin(text, path)
            if changes:
                table[path] = fixed.encode("utf-8")
                plugin_fix.append({"path": path, "changes": changes})

    for path, data in plugins.items():
        write_if_changed(ROOT / path, rewrite(data), changed)
    for path, data in hub_plugins.items():
        write_if_changed(ROOT / path, rewrite(data), changed)
    print(f"[5/7] 插件已写入（含依赖改写），体检修正 {len(plugin_fix)} 个")

    # ---- 阶段 6：可莉全量仓库
    tree = []
    if "kelee" in skip:
        print("[6/7] 跳过可莉全量备份（--skip=kelee）")
        tree = json.loads(KEFULL_TREE.read_text(encoding="utf-8")) if KEFULL_TREE.exists() else []
    else:
      try:
        api = f"https://api.github.com/repos/{KEFULL_SRC}/git/trees/{KEFULL_BRANCH}?recursive=1"
        token = __import__("os").environ.get("GITHUB_TOKEN") or __import__("os").environ.get("GH_TOKEN")
        hdrs = {"User-Agent": UA, "Accept": "application/vnd.github+json"}
        if token:
            hdrs["Authorization"] = f"Bearer {token}"
        req = urllib.request.Request(api, headers=hdrs)
        with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
            d = json.loads(r.read())
        tree = [x["path"] for x in d.get("tree", []) if x["type"] == "blob"]
        print(f"[6/7] 可莉仓库文件树：{len(tree)} 个文件（API 实时获取）")
      except Exception as e:
        if KEFULL_TREE.exists():
            tree = json.loads(KEFULL_TREE.read_text(encoding="utf-8"))
            print(f"[6/7] 文件树 API 失败（{e}），用仓内缓存 {len(tree)} 条")
        else:
            failed.append(["kelee-full", "tree", f"文件树获取失败: {e}"])

    if tree and "kelee" not in skip:
        tree = [p for p in tree if ext_of(p) in ("lpx", "js", "jq", "json", "md", "png", "txt")]
        KEFULL_TREE.write_text(json.dumps(tree, ensure_ascii=False, indent=1), encoding="utf-8")

        def grabk(p):
            url = f"https://raw.githubusercontent.com/{KEFULL_SRC}/{KEFULL_BRANCH}/{p}"
            try:
                return p, fetch(url)
            except Exception as e:
                return p, None

        kok = 0
        with ThreadPoolExecutor(WORKERS) as ex:
            for p, data in ex.map(grabk, tree):
                if not data:
                    failed.append([f"{KEFULL_DIR}/{p}", "kelee", "下载失败"])
                    continue
                kok += 1
                write_if_changed(ROOT / KEFULL_DIR / p, data, changed)
        print(f"[6/7] 可莉全量备份 {kok}/{len(tree)}")

    # ---- 清理：分类目录里不在本次清单内的旧插件文件（上游改名/删文件后残留）
    # 只清理「上游确实没有这个文件了」的；本次抓取失败的那几条要保留旧副本，
    # 否则一次网络抖动就会把插件从仓库里删掉。
    failed_paths = {p for p, _k, _w in failed}
    keep = set(plugins) | set(hub_plugins) | set(frozen)
    removed = []
    for d in sorted(ROOT.glob("[0-9][0-9]-*")):
        if not d.is_dir():
            continue
        for f in d.iterdir():
            if f.is_file() and f.suffix.lower() in (".lpx", ".plugin"):
                rel = f.relative_to(ROOT).as_posix()
                if rel not in keep and rel not in failed_paths:
                    f.unlink()
                    removed.append(rel)
    if removed:
        print(f"清理旧文件 {len(removed)} 个：" + ", ".join(removed[:5]))

    # ---- README：按实际文件重新生成（失败不影响同步结果）
    try:
        import make_readme
        make_readme.main()
    except Exception as e:
        print(f"README 生成失败（不影响同步）: {e}")

    # ---- 依赖索引 & 报告
    index = {
        "_note": "上游 URL → 本仓路径。插件内已把这些 URL 改写为 BASE+path。",
        "base": BASE,
        "items": {u: dep_map[u] for u in sorted(dep_ok)},
        "deep_only": {u: deep[u] for u in sorted(deep)},
    }
    DEPS_INDEX.write_text(json.dumps(index, ensure_ascii=False, indent=1), encoding="utf-8")

    REPORT.write_text(json.dumps({
        "plugins": len(plugins),
        "hub_static": hub_notes,
        "plugin_fixes": plugin_fix,
        "deps_mirrored": len(dep_ok),
        "deps_failed": len(dep_bad),
        "deps_cached": len(dep_cached),
        "deep_mirrored": deep_ok,
        "kelee_files": len(tree),
        "failed": failed,
        "gone_upstream": gone,
        "deps_gone": gone_deps,
        "frozen_plugins": sorted(frozen),
        "changed": len(changed),
        "removed": removed,
        "skipped_stages": sorted(skip),
    }, ensure_ascii=False, indent=1), encoding="utf-8")

    print(f"更新 {len(changed)} 个文件 / 失败 {len(failed)} 条")
    for p in changed[:20]:
        print("  +", p)
    if len(changed) > 20:
        print(f"  ... 另有 {len(changed)-20} 个")
    for p, kind, why in failed[:25]:
        print("  !", kind, p, "->", why)
    gone_all = gone + gone_deps
    if gone_all:
        print(f"上游已删除 {len(gone_all)} 条（保留旧副本、不判失败）：")
        for p, kind, why in gone_all[:25]:
            print("  -", kind, p, "->", why)

    plugin_fail = [f for f in failed if f[1] in ("plugin", "hub")]
    dep_fail = [f for f in failed if f[1] == "dep"]
    dep_total = max(1, len(dep_ok) + len(dep_fail))
    hard = bool(plugin_fail) or len(dep_fail) > max(3, int(dep_total * 0.1))

    if changed:
        (ROOT / ".changed").write_text("\n".join(changed), encoding="utf-8")
    if dep_fail and not hard:
        print(f"提示：{len(dep_fail)} 条依赖已从上游消失（不影响其它文件，不判失败）")
    return 1 if hard else 0


if __name__ == "__main__":
    sys.exit(main())

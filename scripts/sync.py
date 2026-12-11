#!/usr/bin/env python3
"""按 sources.json 把上游文件同步到本仓库。

- 内容有变化才写盘；全部无变化则退出码 0 且不产生 commit（工作流据此判断）
- 单个源失败不会中断整体，最后汇总失败清单并以退出码 1 结束
- raw.githubusercontent.com 失败时自动回退到 jsDelivr
"""
import hashlib
import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "sources.json"
UA = "loon-plugins-sync/1.0 (+https://github.com)"
TIMEOUT = 25


def _curl(url: str) -> bytes:
    """urllib 对部分 release 跳转不友好，退回系统 curl。"""
    import subprocess
    out = subprocess.run(
        ["curl", "-sSL", "--max-time", str(TIMEOUT), "-A", UA, url],
        capture_output=True,
    )
    if out.returncode != 0 or not out.stdout:
        raise RuntimeError(f"curl 失败: {out.stderr[:120]!r}")
    return out.stdout


def fetch(url: str) -> bytes:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
            return r.read()
    except Exception:
        pass
    try:
        return _curl(url)
    except Exception:
        pass
    # 回退 jsDelivr（仅 raw 链接有效）
    if "raw.githubusercontent.com/" in url:
        tail = url.split("raw.githubusercontent.com/", 1)[1]
        owner, rest = tail.split("/", 1)
        repo, _, path = rest.partition("/")
        branch, _, sub = path.partition("/")
        mirror = f"https://cdn.jsdelivr.net/gh/{owner}/{repo}@{branch}/{sub}"
        req = urllib.request.Request(mirror, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
            return r.read()
    raise RuntimeError("all endpoints failed")


def looks_like_plugin(data: bytes) -> bool:
    head = data[:400].lstrip().lower()
    if head.startswith(b"<!doctype html") or head.startswith(b"<html"):
        return False
    return b"#!name" in data[:800] or b"[script]" in data[:4000].lower() or b"[rewrite]" in data[:4000].lower()


def main() -> int:
    items = json.loads(MANIFEST.read_text(encoding="utf-8"))["items"]
    changed, failed, unchanged = [], [], 0

    for it in items:
        path = ROOT / it["path"]
        try:
            data = fetch(it["url"])
        except Exception as e:
            failed.append((it["path"], f"下载失败: {e}"))
            continue

        if not looks_like_plugin(data):
            failed.append((it["path"], f"内容不像插件（{len(data)}B，可能被拦截或返回 HTML）"))
            continue

        if path.exists() and hashlib.sha256(path.read_bytes()).hexdigest() == hashlib.sha256(data).hexdigest():
            unchanged += 1
            continue

        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        changed.append(it["path"])
        time.sleep(0.05)

    print(f"更新 {len(changed)} / 未变 {unchanged} / 失败 {len(failed)}")
    for p in changed:
        print("  +", p)
    for p, why in failed:
        print("  !", p, "->", why)

    if changed:
        (ROOT / ".changed").write_text("\n".join(changed), encoding="utf-8")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""生成指向自己仓库的 Loon [Plugin] 配置段。

用法:
    python3 scripts/make_config.py <你的GitHub用户名> [输出文件]

逻辑：凡是已镜像进本仓的源，整条换成自己仓的 raw 地址；其余（script.hub 转换产物、
以及 3 个无 GitHub 源的）保持原样。除了 URL 本身，enabled/pin/tag/img-url/policy
等属性一律不动。
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from make_manifest import normalize  # noqa: E402
from hub_convert import EXTRA_SOURCES, HUB_ITEMS  # noqa: E402
from catalog import dir_of  # noqa: E402


def hub_path(name: str) -> str:
    """hub 离线转换出来的插件在仓内的位置（按用途分类）。"""
    return f"{dir_of('hub/' + name)}/{name}.plugin"


# 原来由 script.hub 服务端实时转换的条目：按源地址反查本地离线化后的静态插件
HUB_BY_SOURCE = {src: hub_path(name) for name, _kind, src, _note in HUB_ITEMS}
HUB_BY_SOURCE.update({src: hub_path(name) for src, name in EXTRA_SOURCES.items()})


def main() -> None:
    pos = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not pos:
        sys.exit("用法: python3 scripts/make_config.py <GitHub用户名> [输出文件] [--urlencode] [--cdn]")
    user = pos[0]
    out_path = Path(pos[1]) if len(pos) > 1 else ROOT / "Plugin.mirrored.conf"

    # --urlencode：分类目录名是中文，个别客户端不认非 ASCII 路径时用编码形式
    if "--urlencode" in sys.argv:
        from urllib.parse import quote

        def enc(rel: str) -> str:
            return "/".join(quote(seg) for seg in rel.split("/"))
    else:
        def enc(rel: str) -> str:
            return rel

    src = Path(pos[2]) if len(pos) > 2 else Path(r"C:\Users\22769\Downloads\chajian.txt")
    manifest = json.loads((ROOT / "sources.json").read_text(encoding="utf-8"))
    url2path = {it["url"]: it["path"] for it in manifest["items"]}
    raw_base = f"https://raw.githubusercontent.com/{user}/loon-plugins/main/"
    base = raw_base
    if "--cdn" in sys.argv:
        # raw.githubusercontent.com 在国内常被 DNS 污染；jsDelivr 走同一份仓库内容
        base = f"https://cdn.jsdelivr.net/gh/{user}/loon-plugins@main/"

    lines, mapped, kept, hub = [], 0, 0, 0
    for ln in src.read_text(encoding="utf-8").splitlines():
        if not ln.startswith("http"):
            lines.append(ln)
            continue
        url, _, rest = ln.partition(",")
        url = url.strip()
        # ① script.hub 实时转换条目 → 本仓离线化静态插件
        m = re.search(r"/_start_/(https?://.+?)/_end_/", url)
        if m and m.group(1) in HUB_BY_SOURCE:
            lines.append(base + enc(HUB_BY_SOURCE[m.group(1)]) + ("," + rest if rest else ""))
            hub += 1
            continue
        # ② 普通插件源
        norm = normalize(url)
        if norm in url2path:
            lines.append(base + enc(url2path[norm]) + ("," + rest if rest else ""))
            mapped += 1
        elif url.startswith(raw_base):
            # 输入本身就是本仓的 conf（比如拿 Plugin.mirrored.conf 再生成 CDN 版）：换前缀即可
            lines.append(base + enc(url[len(raw_base):]) + ("," + rest if rest else ""))
            mapped += 1
        else:
            lines.append(ln)
            kept += 1

    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print(f"已指向自己的仓: {mapped} 条 | script.hub 离线化: {hub} 条 | 保留原链: {kept} 条 -> {out_path.name}")


if __name__ == "__main__":
    main()

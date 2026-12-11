# loon-plugins

Loon 插件镜像仓。把散落在几十个上游作者、以及若干已失效站点上的 `.lpx` / `.plugin`
集中到一处，用自己的 raw 地址分发，避免上游删库、改名、被 Cloudflare 拦截时整套配置一起崩。

- 仓库：<https://github.com/judy567/loon-plugins>
- 直链前缀：`https://raw.githubusercontent.com/judy567/loon-plugins/main/`
- 例如：`https://raw.githubusercontent.com/judy567/loon-plugins/main/fkingikelee/BaiduSearchWebpage_remove_ads.lpx`

## 怎么工作

- `sources.json` —— 唯一的真相来源：`path` 是仓内路径，`url` 是上游地址
- `scripts/sync.py` —— 按清单拉取，内容有变化才写盘；raw 拉不到时回退 curl → jsDelivr
- `.github/workflows/sync.yml` —— 每天北京时间 04:00 自动跑，也可在 Actions 页手动触发

同步是**覆盖式**的：上游改了就直接覆盖，不会产生冲突。你的 Loon 里用的链接始终不变。

```
<上游 owner>/<文件名>        在用插件，例如 fkingikelee/BaiduSearchWebpage_remove_ads.lpx
_deps/<owner>/<repo>/<分支>/ 插件依赖的 JS / jq / 图标（内容已改写指向本仓）
hub/                         script.hub 那批「实时转换」条目的离线化静态插件
kelee-full/                  可莉(fkingikelee)整仓备份：275 个 lpx + 106 个 js + 6 个 jq
sources.json                 源清单
deps.json                    依赖映射：上游 URL → 本仓路径
kelee-tree.json              可莉仓库文件树缓存
scripts/make_manifest.py     从自己的 Loon 配置生成清单
scripts/make_config.py       生成指向本仓的 [Plugin] 段
scripts/sync.py              同步执行器
scripts/hub_convert.py       Surge module / QX rewrite → Loon 插件的离线转换器
```

## 已部署状态

仓库已建成并完成首次全量同步（2026-12-11），Actions `sync-plugins` 首跑 success。
如果以后要把这套东西搬到另一个账号：

1. 建一个 **public** 仓库（私有仓的 raw 链接要带 token，Loon 填不了）
2. 把本目录推到仓库根
3. Actions 会自动启用；到 Actions 页点一次 `sync-plugins` → `Run workflow`
4. 跑完后生成自己的配置段：

```bash
python3 scripts/make_config.py <你的GitHub用户名> Plugin.mirrored.conf
```

把这个 `[Plugin]` 段替换进 Loon 配置即可。当前 `Plugin.mirrored.conf` 已是 `judy567` 版本。

## 当前状态

- 清单 83 条插件 → 指向本仓 **80** 条（71 条镜像 + 9 条 script.hub 离线化），保留原链 **3** 条
- 71 条自建仓直链已逐条实测，**71/71 HTTP 200 且内容含 `#!` 头**
- 可莉（kelee.one）那 44 条全部落在 `fkingikelee/` 目录，与原文件名一致
- 保留原链的 3 条：`txscript.pages.dev`、`mock.forward1.workers.dev`、`ddgksf2013.top/module`
  路径，上游本身没有可用的 GitHub 源（见 `sources.json` 的 `unmirrorable`）
- 依赖镜像 **200/203**：`_deps/` 下 246 个文件（JS / jq / 图标 / release 资产），
  插件内 `script-path=` 与 `#!icon=` 全部改写为本仓直链，全仓 0 条指向缺失文件

## 需要知道的几件事

**上游改名不会断，但镜像不会自动跟着改。** 例如 BiliUniverse 已改名为 `Biliverse`
（旧名靠 301 维持）。仓库里用的是新名，如果上游再改名，需要改 `sources.json` 里那一行。

**插件能加载 ≠ 功能生效。** 很多 `.lpx` 只有一行 `script-path=`，真正干活的 JS 在别的仓库。
本仓现在把这些 JS 一起镜像进 `_deps/`，并把插件里的 URL 改写成本仓直链，所以上游删仓
也不会再让插件静默失效。（铁律：改写是在每次抓到的上游原始内容上做的，上游更新会自然带入。）

**Release 型插件抓的是 latest。** `BiliUniverse`、`NSRingo`、`DualSubs`、`Duncan588`
走 `releases/latest/download`。如果上游删掉旧 tag 只留新 tag，镜像会在下次同步时跟着换，
这也是为什么建议每天跑而不是手动。

## 版权

本仓仅做个人备份与分发，不做任何修改。每个文件的 `#!author`、`#!homepage` 等署名信息
原样保留，版权归各原作者。上游多为 CC BY-NC-SA 4.0 或未声明许可；**请勿用于商业用途，
请勿在境内平台公开传播**。若原作者要求撤下，请提 issue，会立即移除对应文件。

上游来源见 `sources.json`。

# Loon 插件库 · 按用途分类

把散落在几十个作者、若干已失效站点上的 Loon 插件，集中到一个仓库里，**按用途分好类**，
每天自动同步上游。你只需要记住一件事：所有插件都在

```
https://raw.githubusercontent.com/judy567/loon-plugins/main/<分类目录>/<文件名>
```

共 **80** 个可用插件，分 9 类。上游更新后，你 Loon 里的链接不用换，内容会自己变。

---

## 30 秒上手

1. **先装基础**：`00-必装基础/` 里的 `BlockAdvertisers.lpx` 和 `Block_HTTPDNS.lpx`，这两条是绝大多数去广告插件的前置依赖。
2. **再挑 App**：去 `01-去广告/` 找你在用的 App，一条 App 装一条插件就够。
3. **整段配置**：不想一条条加，直接拿仓库根目录的 [`Plugin.mirrored.conf`](Plugin.mirrored.conf)，整段替换你 Loon 配置里的 `[Plugin]` 段。

---

## 目录地图

| 目录 | 用途 | 数量 |
|---|---|---|
| [`00-必装基础/`](00-必装基础/) | 去广告的依赖：全局广告平台拦截 + HTTPDNS 拦截。装任何去广告插件前先装这里 | 3 |
| [`01-去广告/`](01-去广告/) | 去掉各 App 的开屏 / 信息流 / 弹窗广告，精简界面 | 42 |
| [`02-会员解锁/`](02-会员解锁/) | 解锁 App 内会员、订阅、付费内容 | 10 |
| [`03-音视频增强/`](03-音视频增强/) | 视频、音乐类 App 的功能增强：换区、去广告、歌词、后台播放 | 6 |
| [`04-应用增强/`](04-应用增强/) | 非去广告类的功能增强：翻译、净化、网盘挂载 | 4 |
| [`05-网络与访问/`](05-网络与访问/) | 改网络请求走向：解锁外链、重定向、IP 优选、本机回环 | 6 |
| [`06-工具与自动化/`](06-工具与自动化/) | 订阅管理、规则转换、数据管理、每日签到这类工具型插件 | 5 |
| [`07-系统与账户/`](07-系统与账户/) | iOS / macOS 系统服务与证书相关的调整 | 3 |
| [`08-其他/`](08-其他/) | 暂未归类或已停止维护，装之前先看说明 | 1 |

分类原则：**一个插件只进一个类，按「它主要解决什么问题」分**，不按作者。
同一个 App 如果有多个插件分散在不同类里，看下面的「按 App 速查」。

---

## 00-必装基础

> 去广告的依赖：全局广告平台拦截 + HTTPDNS 拦截。装任何去广告插件前先装这里

<sub>3 个插件 · [本目录说明](00-必装基础/README.md)</sub>

| 插件 | 作用 | 文件 | 来源 |
|---|---|---|---|
| **HTTPDNS拦截器**<br><sub>**所有去广告插件的依赖**，先装它</sub> | 此插件是所有去广告插件的依赖，拦截常见的HTTPDNS服务，以确保这些请求都能够在Loon… | [`Block_HTTPDNS.lpx`](https://raw.githubusercontent.com/judy567/loon-plugins/main/00-必装基础/Block_HTTPDNS.lpx) | `fkingikelee` |
| **广告平台拦截器**<br><sub>**所有去广告插件的依赖**，先装它</sub> | 此插件是所有去广告插件的依赖，只针对广告平台处理。你依然需要安装其他去广告插件来搭配使用… | [`BlockAdvertisers.lpx`](https://raw.githubusercontent.com/judy567/loon-plugins/main/00-必装基础/BlockAdvertisers.lpx) | `fkingikelee` |
| **可莉广告过滤器**<br><sub>作者自用全局过滤器，可与上面两条共存</sub> | 可莉自用的广告过滤器 | [`Remove_ads_by_keli.lpx`](https://raw.githubusercontent.com/judy567/loon-plugins/main/00-必装基础/Remove_ads_by_keli.lpx) | `fkingikelee` |

## 01-去广告

> 去掉各 App 的开屏 / 信息流 / 弹窗广告，精简界面

<sub>42 个插件 · [本目录说明](01-去广告/README.md)</sub>

| 插件 | 作用 | 文件 | 来源 |
|---|---|---|---|
| **12306去广告** | 过滤12306应用内广告及开屏广告 | [`12306_remove_ads.lpx`](https://raw.githubusercontent.com/judy567/loon-plugins/main/01-去广告/12306_remove_ads.lpx) | `fkingikelee` |
| **Keep去广告** | 移除开屏广告、搜索推荐和弹窗广告，精简底栏和首页标签。移除关注推荐、文章相关推荐和信息流中… | [`Keep_remove_ads.lpx`](https://raw.githubusercontent.com/judy567/loon-plugins/main/01-去广告/Keep_remove_ads.lpx) | `fkingikelee` |
| **MGTV 去广告**<br><sub>与 `02-会员解锁/MangoTV-VIP.lpx`、`02-会员解锁/mgtv_vip.plugin` 功能重叠，**只开一条**</sub> | 移除开屏广告、信息流广告、播放页广告，精简我的页面。 | [`MangoTV_remove_ads.lpx`](https://raw.githubusercontent.com/judy567/loon-plugins/main/01-去广告/MangoTV_remove_ads.lpx) | `fkingikelee` |
| **Pixiv 去广告（规则版）**<br><sub>与 `01-去广告/Pixiv.lpx` 目标相同，**只开一条**</sub> | （由上游内嵌 QX 规则转换） | [`pixivAds.plugin`](https://raw.githubusercontent.com/judy567/loon-plugins/main/01-去广告/pixivAds.plugin) | 本地转换 |
| **Pixiv去广告**<br><sub>与同目录 `pixivAds.plugin` 目标相同，**只开一条**</sub> | 去除Pixiv应用内广告 | [`Pixiv.lpx`](https://raw.githubusercontent.com/judy567/loon-plugins/main/01-去广告/Pixiv.lpx) | `chaoscard` |
| **QQ音乐去广告** | 过滤QQ音乐广告 | [`QQMusic_remove_ads.lpx`](https://raw.githubusercontent.com/judy567/loon-plugins/main/01-去广告/QQMusic_remove_ads.lpx) | `fkingikelee` |
| **Reddit去广告** | 过滤应用内推广，阻止NSFW提示。 | [`Reddit_remove_ads.lpx`](https://raw.githubusercontent.com/judy567/loon-plugins/main/01-去广告/Reddit_remove_ads.lpx) | `fkingikelee` |
| **XMLY 去广告** | 移除开屏广告、播放器广告、各类推荐内容，精简频道和我的页面。 | [`Himalaya_remove_ads.lpx`](https://raw.githubusercontent.com/judy567/loon-plugins/main/01-去广告/Himalaya_remove_ads.lpx) | `fkingikelee` |
| **YouTube去广告** | 移除YouTube视频、瀑布流、搜索和Shorts中的广告，移除底栏的Shorts按钮和上… | [`YouTube_remove_ads.lpx`](https://raw.githubusercontent.com/judy567/loon-plugins/main/01-去广告/YouTube_remove_ads.lpx) | `fkingikelee` |
| **爱奇艺去广告** | 移除开屏广告、焦点图广告、瀑布流广告、搜索页面广告、移除青少年弹窗，精简底栏和我的页面。 | [`iQiYi_Video_remove_ads.lpx`](https://raw.githubusercontent.com/judy567/loon-plugins/main/01-去广告/iQiYi_Video_remove_ads.lpx) | `fkingikelee` |
| **百度地图去广告** | 移除开屏广告、出行页面推广、周边页面推广、打车页面推广，精简我的页面。此插件需要IPA签名… | [`BaiduMap_remove_ads.lpx`](https://raw.githubusercontent.com/judy567/loon-plugins/main/01-去广告/BaiduMap_remove_ads.lpx) | `fkingikelee` |
| **百度网盘去广告** | 移除开屏广告、首页卡片广告、传输页面广告、各类弹窗，精简侧拉抽屉和我的页面。 | [`BaiduNetDisk_remove_ads.lpx`](https://raw.githubusercontent.com/judy567/loon-plugins/main/01-去广告/BaiduNetDisk_remove_ads.lpx) | `fkingikelee` |
| **百度网页去广告** | 移除百度搜索移动端网页的首页广告信息流 | [`BaiduSearchWebpage_remove_ads.lpx`](https://raw.githubusercontent.com/judy567/loon-plugins/main/01-去广告/BaiduSearchWebpage_remove_ads.lpx) | `fkingikelee` |
| **百度文库去广告** | 移除开屏广告、横幅广告、弹窗广告、信息流推广、搜索发现、热门搜索、资料库搜索推荐，精简我的… | [`BaiduWenku_remove_ads.lpx`](https://raw.githubusercontent.com/judy567/loon-plugins/main/01-去广告/BaiduWenku_remove_ads.lpx) | `fkingikelee` |
| **哔哩哔哩漫画去广告** | 移除开屏广告、应用内悬浮窗、各类横幅广告、你可能喜欢、小说推荐、首页弹窗，精简首页标签、底… | [`BiliComic_remove_ads.lpx`](https://raw.githubusercontent.com/judy567/loon-plugins/main/01-去广告/BiliComic_remove_ads.lpx) | `fkingikelee` |
| **高德地图去广告** | 移除开屏广告、首页推荐、搜索推荐、打车广告、地点推荐及广告，精简我的页面。 | [`Amap_remove_ads.lpx`](https://raw.githubusercontent.com/judy567/loon-plugins/main/01-去广告/Amap_remove_ads.lpx) | `fkingikelee` |
| **航旅纵横去广告** | 过滤航旅纵横广告 | [`Umetrip_remove_ads.lpx`](https://raw.githubusercontent.com/judy567/loon-plugins/main/01-去广告/Umetrip_remove_ads.lpx) | `fkingikelee` |
| **京东 去广告 + 精简** | v22：支持京东 16.2.0、京东外卖 16.1.83。主要功能：去除开屏广告及各类弹窗… | [`JDPure.plugin`](https://raw.githubusercontent.com/judy567/loon-plugins/main/01-去广告/JDPure.plugin) | 本地转换 |
| **酷安去广告** | 过滤酷安广告 | [`CoolApk_remove_ads.lpx`](https://raw.githubusercontent.com/judy567/loon-plugins/main/01-去广告/CoolApk_remove_ads.lpx) | `fkingikelee` |
| **夸克去广告** | 移除阅读广告、各页面弹窗及横幅，精简我的页面。 | [`QuarkBrowser_remove_ads.lpx`](https://raw.githubusercontent.com/judy567/loon-plugins/main/01-去广告/QuarkBrowser_remove_ads.lpx) | `fkingikelee` |
| **米家去广告** | 移除米家开屏广告，移除设备页面顶部广告，移除我的页面轮播图广告。 （上游 jq 重写已改写… | [`MiJia.plugin`](https://raw.githubusercontent.com/judy567/loon-plugins/main/01-去广告/MiJia.plugin) | 本地转换 |
| **拼多多去广告** | 移除开屏广告、底栏多多视频、会场入口、聊天页面精选推荐及推广，精简首页和个人中心。 | [`PinDuoDuo_remove_ads.lpx`](https://raw.githubusercontent.com/judy567/loon-plugins/main/01-去广告/PinDuoDuo_remove_ads.lpx) | `fkingikelee` |
| **七猫小说去广告** | 移除大部分七猫小说广告，但受限于七猫小说自身对MitM和VPN状态的检测，部分页面广告无法… | [`SevenCat_remove_ads.lpx`](https://raw.githubusercontent.com/judy567/loon-plugins/main/01-去广告/SevenCat_remove_ads.lpx) | `fkingikelee` |
| **起点读书去广告** | 移除起点读书开屏广告、每日导读、各类弹窗、文末广告、搜索填充词，精简我的页面。 | [`QiDian_remove_ads.lpx`](https://raw.githubusercontent.com/judy567/loon-plugins/main/01-去广告/QiDian_remove_ads.lpx) | `fkingikelee` |
| **什么值得买去广告** | 移除开屏广告、信息流广告、各类横幅广告、搜索页广告、文章内广告，移除活动皮肤、精简我的页面。 | [`smzdm_remove_ads.lpx`](https://raw.githubusercontent.com/judy567/loon-plugins/main/01-去广告/smzdm_remove_ads.lpx) | `fkingikelee` |
| **顺丰速运去广告** | 移除开屏广告、首页下拉抽屉、首页推广、应用内悬浮窗、横幅广告，移除主题，精简我的页面。 | [`SF-Express_remove_ads.lpx`](https://raw.githubusercontent.com/judy567/loon-plugins/main/01-去广告/SF-Express_remove_ads.lpx) | `fkingikelee` |
| **淘宝去广告** | 移除开屏广告与弹窗广告 移除「首页」金刚区图标栏、信息流广告与营销卡片、支持自定义顶栏频道… | [`Taobao.plugin`](https://raw.githubusercontent.com/judy567/loon-plugins/main/01-去广告/Taobao.plugin) | `xingjiu29` |
| **网易邮箱大师去广告** | 移除网易邮箱大师开屏广告、签到任务提醒，精简侧拉抽屉和我的页面。 | [`MailMaster_remove_ads.lpx`](https://raw.githubusercontent.com/judy567/loon-plugins/main/01-去广告/MailMaster_remove_ads.lpx) | `fkingikelee` |
| **网易云音乐去广告** | 过滤网易云音乐广告，并允许自定义界面。 | [`NeteaseCloudMusic_remove_ads.lpx`](https://raw.githubusercontent.com/judy567/loon-plugins/main/01-去广告/NeteaseCloudMusic_remove_ads.lpx) | `fkingikelee` |
| **微博轻享版去广告** | 移除开屏广告、时间线广告及评论区广告，移除发现页面横幅推广、最常访问、主页访客及热门视频… | [`Weibo_intl_remove_ads.lpx`](https://raw.githubusercontent.com/judy567/loon-plugins/main/01-去广告/Weibo_intl_remove_ads.lpx) | `fkingikelee` |
| **微信公众号去广告** | 过滤微信公众号广告 | [`Weixin_Official_Accounts_remove_ads.lpx`](https://raw.githubusercontent.com/judy567/loon-plugins/main/01-去广告/Weixin_Official_Accounts_remove_ads.lpx) | `fkingikelee` |
| **微信小程序去广告** | 收录常用小程序的去广告，作者署名在插件内。 | [`WexinMiniPrograms_Remove_ads.lpx`](https://raw.githubusercontent.com/judy567/loon-plugins/main/01-去广告/WexinMiniPrograms_Remove_ads.lpx) | `fkingikelee` |
| **下厨房去广告** | 移除开屏广告、页面推广及横幅，精简首页标签。 | [`XiaChuFang_remove_ads.lpx`](https://raw.githubusercontent.com/judy567/loon-plugins/main/01-去广告/XiaChuFang_remove_ads.lpx) | `fkingikelee` |
| **闲鱼去广告** | 移除开屏广告、商品信息流广告、关注推荐、搜索栏填充词、首页签到入口及悬浮广告，精简我的页面。 | [`FleaMarket_remove_ads.lpx`](https://raw.githubusercontent.com/judy567/loon-plugins/main/01-去广告/FleaMarket_remove_ads.lpx) | `fkingikelee` |
| **香港抖音去广告** | 精简左右侧边栏、移除底栏切换，其余内容后续再完善。 | [`HKDouYin_remove_ads.lpx`](https://raw.githubusercontent.com/judy567/loon-plugins/main/01-去广告/HKDouYin_remove_ads.lpx) | `fkingikelee` |
| **小黑盒去广告** | 移除开屏广告和热点板块信息流广告 | [`XiaoHeiHe_remove_ads.lpx`](https://raw.githubusercontent.com/judy567/loon-plugins/main/01-去广告/XiaoHeiHe_remove_ads.lpx) | `fkingikelee` |
| **小红书去广告** | 过滤信息流推广，移除图片及视频水印，如有异常，请先清除缓存再尝试。 | [`RedPaper_remove_ads.lpx`](https://raw.githubusercontent.com/judy567/loon-plugins/main/01-去广告/RedPaper_remove_ads.lpx) | `fkingikelee` |
| **小米音箱去广告** | 移除开屏广告、应用内横幅广告及弹窗广告。 | [`XiaomiSpeaker_remove_ads.lpx`](https://raw.githubusercontent.com/judy567/loon-plugins/main/01-去广告/XiaomiSpeaker_remove_ads.lpx) | `fkingikelee` |
| **小睡眠去广告** | 移除开屏广告、信息流广告、弹窗广告、轮播图广告、侧边栏横幅广告，精简搜索页面。 | [`HeartideBrainWave_remove_ads.lpx`](https://raw.githubusercontent.com/judy567/loon-plugins/main/01-去广告/HeartideBrainWave_remove_ads.lpx) | `fkingikelee` |
| **迅雷去广告** | 移除开屏广告、首页横幅广告、左上角广告入口，精简我的页面。 | [`XunLei_remove_ads.lpx`](https://raw.githubusercontent.com/judy567/loon-plugins/main/01-去广告/XunLei_remove_ads.lpx) | `fkingikelee` |
| **优酷视频去广告** | 移除开屏广告、视频广告、信息流广告。其余广告由于请求已加密，故无法移除。 | [`YouKu_Video_remove_ads.lpx`](https://raw.githubusercontent.com/judy567/loon-plugins/main/01-去广告/YouKu_Video_remove_ads.lpx) | `fkingikelee` |
| **中国移动云盘去广告** | 移除中国移动云盘开屏广告及应用内广告，首页的多余卡片可滑到最底部自定义隐藏掉，插件对此不做… | [`mobileClouds_remove_ads.lpx`](https://raw.githubusercontent.com/judy567/loon-plugins/main/01-去广告/mobileClouds_remove_ads.lpx) | `fkingikelee` |

## 02-会员解锁

> 解锁 App 内会员、订阅、付费内容

<sub>10 个插件 · [本目录说明](02-会员解锁/README.md)</sub>

| 插件 | 作用 | 文件 | 来源 |
|---|---|---|---|
| **BDYY 解锁+下载** | 会员调试 + 去广告 + 下载歌曲(珍藏下载支持付费专辑导出文件) + 付费专辑解锁 | [`bdyy.lpx`](https://raw.githubusercontent.com/judy567/loon-plugins/main/02-会员解锁/bdyy.lpx) | `Tartarus2014` |
| **iTunes**<br><sub>插件设置里可切换三套原作者脚本</sub> | iTunes系列解锁合集，在设置中选择需要使用的原作者脚本以使用此插件。 | [`iTunes.plugin`](https://raw.githubusercontent.com/judy567/loon-plugins/main/02-会员解锁/iTunes.plugin) | `jams9488` |
| **KWYY 解锁**<br><sub>已换成 WeiGiegie 版脚本（本地改写，不联网、不需要 BoxJS 授权）</sub> | （由上游内嵌 QX 规则转换） | [`kuwo.plugin`](https://raw.githubusercontent.com/judy567/loon-plugins/main/02-会员解锁/kuwo.plugin) | 本地转换 |
| **MGSP 解锁会员** | （由上游 QX 重写转换） | [`migu_vip_share.plugin`](https://raw.githubusercontent.com/judy567/loon-plugins/main/02-会员解锁/migu_vip_share.plugin) | 本地转换 |
| **MGTV 解锁+去广告**<br><sub>含去广告，与 `01-去广告/MangoTV_remove_ads.lpx` 重叠，**只开一条**</sub> | 解锁 MGTV 会员，提升画质，移除广告，页面优化。 | [`MangoTV-VIP.lpx`](https://raw.githubusercontent.com/judy567/loon-plugins/main/02-会员解锁/MangoTV-VIP.lpx) | `may3rr` |
| **MGTV 解锁会员**<br><sub>仅解锁会员，可与去广告插件共存；是本地转换版</sub> | （由上游 QX 重写转换） | [`mgtv_vip.plugin`](https://raw.githubusercontent.com/judy567/loon-plugins/main/02-会员解锁/mgtv_vip.plugin) | 本地转换 |
| **Nicegram 会员**<br><sub>解锁 2022 年接口，新版 Nicegram 大概率已失效</sub> | 解锁Nicegram会员(2022.11.19) | [`Nicegram.plugin`](https://raw.githubusercontent.com/judy567/loon-plugins/main/02-会员解锁/Nicegram.plugin) | `I-am-R-E` |
| **Pillow** | 解锁订阅，进入软件后即可正常解锁，非一次性解锁，使用期间需保持插件始终开启。如有异常卸载重… | [`Pillow.lpx`](https://raw.githubusercontent.com/judy567/loon-plugins/main/02-会员解锁/Pillow.lpx) | `may3rr` |
| **SMQNW 解锁**<br><sub>脚本来自 NobyDa 旧版，可能已失效</sub> | 解锁 SMQNW | [`CamScanner.plugin`](https://raw.githubusercontent.com/judy567/loon-plugins/main/02-会员解锁/CamScanner.plugin) | `zelbloo` |
| **XMLY 会员调试**<br><sub>脚本经过混淆，建议先小范围试；与 `01-去广告/Himalaya_remove_ads.lpx` 二选一</sub> | （由上游内嵌 QX 规则转换） | [`ximalaya.plugin`](https://raw.githubusercontent.com/judy567/loon-plugins/main/02-会员解锁/ximalaya.plugin) | 本地转换 |

## 03-音视频增强

> 视频、音乐类 App 的功能增强：换区、去广告、歌词、后台播放

<sub>6 个插件 · [本目录说明](03-音视频增强/README.md)</sub>

| 插件 | 作用 | 文件 | 来源 |
|---|---|---|---|
| **BiliBili: 🌐 Global**<br><sub>与本目录 `BiliBili.Redirect` 可同时开，作用是换区 + 全区搜索</sub> | 哔哩哔哩：全球模式 中国站自动线路及全区搜索 | [`BiliBili.Global.plugin`](https://raw.githubusercontent.com/judy567/loon-plugins/main/03-音视频增强/BiliBili.Global.plugin) | `Biliverse` |
| **BiliBili: 🔀 Redirect**<br><sub>CDN 自定义，网络差时再开</sub> | 哔哩哔哩：重定向 中国站CDN自定义 | [`BiliBili.Redirect.plugin`](https://raw.githubusercontent.com/judy567/loon-plugins/main/03-音视频增强/BiliBili.Redirect.plugin) | `Biliverse` |
| **DualSubs: 🎵 Spotify** | Spotify 增强及双语歌词 | [`DualSubs.Spotify.plugin`](https://raw.githubusercontent.com/judy567/loon-plugins/main/03-音视频增强/DualSubs.Spotify.plugin) | `DualSubs` |
| **Spotify(>=iOS15)** | 2025.06.27 部分解锁premium,音质不能设置为超高(建议登录后再打开脚本,重… | [`spotify.plugin`](https://raw.githubusercontent.com/judy567/loon-plugins/main/03-音视频增强/spotify.plugin) | `app2smile` |
| **YouTube Enhance** | Block ads. Enable background play, PiP, up to… | [`youtube-enhance.plugin`](https://raw.githubusercontent.com/judy567/loon-plugins/main/03-音视频增强/youtube-enhance.plugin) | 本地转换 |
| **哔哩哔哩增强** | 拜托，没有广告的哔哩哔哩真的超酷的 | [`bilibili.lpx`](https://raw.githubusercontent.com/judy567/loon-plugins/main/03-音视频增强/bilibili.lpx) | `kokoryh` |

## 04-应用增强

> 非去广告类的功能增强：翻译、净化、网盘挂载

<sub>4 个插件 · [本目录说明](04-应用增强/README.md)</sub>

| 插件 | 作用 | 文件 | 来源 |
|---|---|---|---|
| **Discord Translate** | Discord 实时翻译 V1.21 | [`Discord.Translate.plugin`](https://raw.githubusercontent.com/judy567/loon-plugins/main/04-应用增强/Discord.Translate.plugin) | `Duncan588` |
| **Fileball网盘挂载** | 支持挂载阿里云盘、夸克网盘和PikPak网盘，点击下方署名查看使用方法。 | [`Fileball_mount.lpx`](https://raw.githubusercontent.com/judy567/loon-plugins/main/04-应用增强/Fileball_mount.lpx) | `fkingikelee` |
| **Pixiv · 全局增强翻译** | 适配 8.9.2 等版本：全页面日文深度汉化 · AI 视觉多模态漫翻 · 内置设置中心… | [`PixivEnhanced.plugin`](https://raw.githubusercontent.com/judy567/loon-plugins/main/04-应用增强/PixivEnhanced.plugin) | `TomCatXue` |
| **微信读书 · 防强更去广告** | 净化微信读书界面，去除各类广告、弹窗及商业营销： • 去除书城横幅推广与轮播营销 (Ban… | [`WeReadEnhance.plugin`](https://raw.githubusercontent.com/judy567/loon-plugins/main/04-应用增强/WeReadEnhance.plugin) | `TomCatXue` |

## 05-网络与访问

> 改网络请求走向：解锁外链、重定向、IP 优选、本机回环

<sub>6 个插件 · [本目录说明](05-网络与访问/README.md)</sub>

| 插件 | 作用 | 文件 | 来源 |
|---|---|---|---|
| **Fuck Telegram bad IPs** | 将 tg 的垃圾 IP 转移到好的 IP 上 | [`FKTG.lpx`](https://raw.githubusercontent.com/judy567/loon-plugins/main/05-网络与访问/FKTG.lpx) | `Tartarus2014` |
| **Google搜索重定向** | 将Google搜索重定向至.com域名，如遇频繁跳转请禁用本插件。 | [`Google.lpx`](https://raw.githubusercontent.com/judy567/loon-plugins/main/05-网络与访问/Google.lpx) | `fkingikelee` |
| **QQ链接解锁** | 解除QQ内访问非白名单之外的地址提示停止访问该页面的限制，并移除跟踪参数，使用前需要清除Q… | [`QQ_Redirect.lpx`](https://raw.githubusercontent.com/judy567/loon-plugins/main/05-网络与访问/QQ_Redirect.lpx) | `fkingikelee` |
| **本机开发服务回环**<br><sub>上游已删除（2026-12 起 404），仓内为最后可用副本；需要手工在 `[General]` 加 `include-tun`，不是装上就生效</sub> | 配置[General]中添加参数 include-tun，与 bypass-tun 作用相… | [`dev-loopback.lpx`](https://raw.githubusercontent.com/judy567/loon-plugins/main/05-网络与访问/dev-loopback.lpx) | `ios151` |
| **美团 分流规则**<br><sub>本质是**分流规则**不是重写，接管美团相关域名走向</sub> | （由上游 QX 分流规则转换） | [`MT.plugin`](https://raw.githubusercontent.com/judy567/loon-plugins/main/05-网络与访问/MT.plugin) | 本地转换 |
| **微信外部链接解锁** | 解锁微信外部链接访问限制，跳过中间界面。支付宝链接、被封禁链接进行通知弹窗跳转，在微信中用… | [`Weixin_external_links_unlock.lpx`](https://raw.githubusercontent.com/judy567/loon-plugins/main/05-网络与访问/Weixin_external_links_unlock.lpx) | `fkingikelee` |

## 06-工具与自动化

> 订阅管理、规则转换、数据管理、每日签到这类工具型插件

<sub>5 个插件 · [本目录说明](06-工具与自动化/README.md)</sub>

| 插件 | 作用 | 文件 | 来源 |
|---|---|---|---|
| **BoxJs** | Data manager | [`BoxJs.plugin`](https://raw.githubusercontent.com/judy567/loon-plugins/main/06-工具与自动化/BoxJs.plugin) | `chavyleung` |
| **Loon 订阅解析器** | 专门用于解析订阅节点的插件, 需 Loon 3.5.0(969)及以上版本. 若需要完整版… | [`Loon-parser.plugin`](https://raw.githubusercontent.com/judy567/loon-plugins/main/06-工具与自动化/Loon-parser.plugin) | `sub-store-org` |
| **Script Hub: 重写 & 规则集转换** | https://script.hub | [`script-hub.loon.plugin`](https://raw.githubusercontent.com/judy567/loon-plugins/main/06-工具与自动化/script-hub.loon.plugin) | `Script-Hub-Org` |
| **Sub-Store** | 高级订阅管理工具. 定时任务默认为每天 23 点 55 分, 可在插件设置中自定义. 定时… | [`Sub-Store.plugin`](https://raw.githubusercontent.com/judy567/loon-plugins/main/06-工具与自动化/Sub-Store.plugin) | `sub-store-org` |
| **起点读书签到** | 支持多账号对于"起点读书App"的签到功能，默认仅签到，其他任务需手动开启开关。 | [`qdreader.loon.plugin`](https://raw.githubusercontent.com/judy567/loon-plugins/main/06-工具与自动化/qdreader.loon.plugin) | `Yuheng0101` |

## 07-系统与账户

> iOS / macOS 系统服务与证书相关的调整

<sub>3 个插件 · [本目录说明](07-系统与账户/README.md)</sub>

| 插件 | 作用 | 文件 | 来源 |
|---|---|---|---|
| **Apple证书屏蔽验证**<br><sub>让过期签名证书继续可用，与 TrollStore / 自签工具配合</sub> | 精准屏蔽 Apple p12证书验证，让已过期证书能够继续使用 | [`AntiRevoke.plugin`](https://raw.githubusercontent.com/judy567/loon-plugins/main/07-系统与账户/AntiRevoke.plugin) | `salem-2007` |
| **iRingo: 🌤 WeatherKit** | iOS 18 & macOS 15 & watchOS 11 1.解锁全部天气功能 2.修… | [`iRingo.WeatherKit.lpx`](https://raw.githubusercontent.com/judy567/loon-plugins/main/07-系统与账户/iRingo.WeatherKit.lpx) | `NSRingo` |
| **iRingo: 🗺️ Maps** | 自定义 Maps app 添加国际版功能 自定义服务版本 | [`iRingo.Maps.plugin`](https://raw.githubusercontent.com/judy567/loon-plugins/main/07-系统与账户/iRingo.Maps.plugin) | `NSRingo` |

## 08-其他

> 暂未归类或已停止维护，装之前先看说明

<sub>1 个插件 · [本目录说明](08-其他/README.md)</sub>

| 插件 | 作用 | 文件 | 来源 |
|---|---|---|---|
| **APP脚本合集-骨钉**<br><sub>作者已停止更新（“不更了”），仅作留存</sub> | 不更了 | [`APPheji_Guding.plugin`](https://raw.githubusercontent.com/judy567/loon-plugins/main/08-其他/APPheji_Guding.plugin) | `Guding88` |

---

## 按 App 速查

找「XX App 有什么能装的」用这张表，比翻目录快。

| App | 可用插件 |
|---|---|
| 12306 | 12306去广告 <sub>去广告</sub> |
| Apple 地图 | iRingo: 🗺️ Maps <sub>系统与账户</sub> |
| Apple 天气 | iRingo: 🌤 WeatherKit <sub>系统与账户</sub> |
| BDYY | BDYY 解锁+下载 <sub>会员解锁</sub> |
| BoxJs | BoxJs <sub>工具与自动化</sub> |
| Discord | Discord Translate <sub>应用增强</sub> |
| Fileball | Fileball网盘挂载 <sub>应用增强</sub> |
| Google | Google搜索重定向 <sub>网络与访问</sub> |
| iOS 证书 | Apple证书屏蔽验证 <sub>系统与账户</sub> |
| iTunes | iTunes <sub>会员解锁</sub> |
| Keep | Keep去广告 <sub>去广告</sub> |
| KWYY | KWYY 解锁 <sub>会员解锁</sub> |
| MGSP | MGSP 解锁会员 <sub>会员解锁</sub> |
| MGTV | MGTV 去广告 <sub>去广告</sub><br>MGTV 解锁+去广告 <sub>会员解锁</sub><br>MGTV 解锁会员 <sub>会员解锁</sub> |
| Nicegram | Nicegram 会员 <sub>会员解锁</sub> |
| Pillow | Pillow <sub>会员解锁</sub> |
| Pixiv | Pixiv去广告 <sub>去广告</sub><br>Pixiv 去广告（规则版） <sub>去广告</sub><br>Pixiv · 全局增强翻译 <sub>应用增强</sub> |
| QQ | QQ链接解锁 <sub>网络与访问</sub> |
| Reddit | Reddit去广告 <sub>去广告</sub> |
| Script Hub | Script Hub: 重写 & 规则集转换 <sub>工具与自动化</sub> |
| SMQNW | SMQNW 解锁 <sub>会员解锁</sub> |
| Spotify | DualSubs: 🎵 Spotify <sub>音视频增强</sub><br>Spotify(>=iOS15) <sub>音视频增强</sub> |
| Sub-Store | Loon 订阅解析器 <sub>工具与自动化</sub><br>Sub-Store <sub>工具与自动化</sub> |
| Telegram | Fuck Telegram bad IPs <sub>网络与访问</sub> |
| XMLY | XMLY 去广告 <sub>去广告</sub><br>XMLY 会员调试 <sub>会员解锁</sub> |
| YouTube | YouTube去广告 <sub>去广告</sub><br>YouTube Enhance <sub>音视频增强</sub> |
| 爱奇艺 | 爱奇艺去广告 <sub>去广告</sub> |
| 百度地图 | 百度地图去广告 <sub>去广告</sub> |
| 百度搜索（网页） | 百度网页去广告 <sub>去广告</sub> |
| 百度网盘 | 百度网盘去广告 <sub>去广告</sub> |
| 百度文库 | 百度文库去广告 <sub>去广告</sub> |
| 哔哩哔哩 | BiliBili: 🌐 Global <sub>音视频增强</sub><br>哔哩哔哩增强 <sub>音视频增强</sub><br>BiliBili: 🔀 Redirect <sub>音视频增强</sub> |
| 哔哩哔哩漫画 | 哔哩哔哩漫画去广告 <sub>去广告</sub> |
| 抖音（香港版） | 香港抖音去广告 <sub>去广告</sub> |
| 高德地图 | 高德地图去广告 <sub>去广告</sub> |
| 航旅纵横 | 航旅纵横去广告 <sub>去广告</sub> |
| 脚本合集 | APP脚本合集-骨钉 <sub>其他</sub> |
| 京东 | 京东 去广告 + 精简 <sub>去广告</sub> |
| 开发调试 | 本机开发服务回环 <sub>网络与访问</sub> |
| 酷安 | 酷安去广告 <sub>去广告</sub> |
| 夸克 | 夸克去广告 <sub>去广告</sub> |
| 美团 | 美团 分流规则 <sub>网络与访问</sub> |
| 米家 | 米家去广告 <sub>去广告</sub> |
| 拼多多 | 拼多多去广告 <sub>去广告</sub> |
| 七猫小说 | 七猫小说去广告 <sub>去广告</sub> |
| 起点读书 | 起点读书去广告 <sub>去广告</sub><br>起点读书签到 <sub>工具与自动化</sub> |
| 什么值得买 | 什么值得买去广告 <sub>去广告</sub> |
| 顺丰速运 | 顺丰速运去广告 <sub>去广告</sub> |
| 淘宝 | 淘宝去广告 <sub>去广告</sub> |
| 网易邮箱大师 | 网易邮箱大师去广告 <sub>去广告</sub> |
| 网易云音乐 | 网易云音乐去广告 <sub>去广告</sub> |
| 微博（轻享版） | 微博轻享版去广告 <sub>去广告</sub> |
| 微信 | 微信公众号去广告 <sub>去广告</sub><br>微信小程序去广告 <sub>去广告</sub><br>微信外部链接解锁 <sub>网络与访问</sub> |
| 微信读书 | 微信读书 · 防强更去广告 <sub>应用增强</sub> |
| 下厨房 | 下厨房去广告 <sub>去广告</sub> |
| 闲鱼 | 闲鱼去广告 <sub>去广告</sub> |
| 小黑盒 | 小黑盒去广告 <sub>去广告</sub> |
| 小红书 | 小红书去广告 <sub>去广告</sub> |
| 小米音箱 | 小米音箱去广告 <sub>去广告</sub> |
| 小睡眠 | 小睡眠去广告 <sub>去广告</sub> |
| 迅雷 | 迅雷去广告 <sub>去广告</sub> |
| 优酷 | 优酷视频去广告 <sub>去广告</sub> |
| 中国移动云盘 | 中国移动云盘去广告 <sub>去广告</sub> |
| QQ音乐 | QQ音乐去广告 <sub>去广告</sub> |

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

- 每天 **北京时间 04:00** 由 GitHub Actions 跑一次，也可以到 [Actions](https://github.com/judy567/loon-plugins/actions/workflows/sync.yml) 手动 `Run workflow`。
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

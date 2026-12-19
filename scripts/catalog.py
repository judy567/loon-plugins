#!/usr/bin/env python3
"""插件分类目录表 —— 本仓唯一的「哪个插件属于哪一类」定义。

设计原则：
- 按**用途**分类，不按作者。用户找插件时想的是「我要干什么」，不是「这是谁写的」。
- 分类键（key）用上游身份 `<owner>/<文件名>`，与 sources.json 的 `src` 字段一致；
  本地离线转换出来的用 `hub/<名称>`。这样上游更新、改名都不影响归类。
- 一个插件只能属于一个类。同一个 App 有多个用途插件时，靠 README 的「按 App 速查」表聚合。

新增插件时：在上面的 CAT_MAP 里加一行；忘了加会落到 `08-其他`，不会丢。
"""
import re

# (目录名, 用途一句话说明) —— 顺序即 README 与仓库中的展示顺序
CATEGORIES = [
    ("00-必装基础", "去广告的依赖：全局广告平台拦截 + HTTPDNS 拦截。装任何去广告插件前先装这里"),
    ("01-去广告", "去掉各 App 的开屏 / 信息流 / 弹窗广告，精简界面"),
    ("02-会员解锁", "解锁 App 内会员、订阅、付费内容"),
    ("03-音视频增强", "视频、音乐类 App 的功能增强：换区、去广告、歌词、后台播放"),
    ("04-应用增强", "非去广告类的功能增强：翻译、净化、网盘挂载"),
    ("05-网络与访问", "改网络请求走向：解锁外链、重定向、IP 优选、本机回环"),
    ("06-工具与自动化", "订阅管理、规则转换、数据管理、每日签到这类工具型插件"),
    ("07-系统与账户", "iOS / macOS 系统服务与证书相关的调整"),
    ("08-其他", "暂未归类或已停止维护，装之前先看说明"),
]

DEFAULT_CAT = "08-其他"

# 上游身份 → 分类目录
CAT_MAP = {
    # ---------------- 00 必装基础 ----------------
    "fkingikelee/BlockAdvertisers.lpx": "00-必装基础",
    "fkingikelee/Block_HTTPDNS.lpx": "00-必装基础",
    "fkingikelee/Remove_ads_by_keli.lpx": "00-必装基础",

    # ---------------- 01 去广告 ----------------
    "fkingikelee/12306_remove_ads.lpx": "01-去广告",
    "fkingikelee/Amap_remove_ads.lpx": "01-去广告",
    "fkingikelee/BaiduMap_remove_ads.lpx": "01-去广告",
    "fkingikelee/BaiduNetDisk_remove_ads.lpx": "01-去广告",
    "fkingikelee/BaiduSearchWebpage_remove_ads.lpx": "01-去广告",
    "fkingikelee/BaiduWenku_remove_ads.lpx": "01-去广告",
    "fkingikelee/BiliComic_remove_ads.lpx": "01-去广告",
    "fkingikelee/CoolApk_remove_ads.lpx": "01-去广告",
    "fkingikelee/FleaMarket_remove_ads.lpx": "01-去广告",
    "fkingikelee/HeartideBrainWave_remove_ads.lpx": "01-去广告",
    "fkingikelee/Himalaya_remove_ads.lpx": "01-去广告",
    "fkingikelee/HKDouYin_remove_ads.lpx": "01-去广告",
    "fkingikelee/iQiYi_Video_remove_ads.lpx": "01-去广告",
    "fkingikelee/Keep_remove_ads.lpx": "01-去广告",
    "fkingikelee/MailMaster_remove_ads.lpx": "01-去广告",
    "fkingikelee/MangoTV_remove_ads.lpx": "01-去广告",
    "fkingikelee/mobileClouds_remove_ads.lpx": "01-去广告",
    "fkingikelee/NeteaseCloudMusic_remove_ads.lpx": "01-去广告",
    "fkingikelee/PinDuoDuo_remove_ads.lpx": "01-去广告",
    "fkingikelee/QiDian_remove_ads.lpx": "01-去广告",
    "fkingikelee/QQMusic_remove_ads.lpx": "01-去广告",
    "fkingikelee/QuarkBrowser_remove_ads.lpx": "01-去广告",
    "fkingikelee/Reddit_remove_ads.lpx": "01-去广告",
    "fkingikelee/RedPaper_remove_ads.lpx": "01-去广告",
    "fkingikelee/SevenCat_remove_ads.lpx": "01-去广告",
    "fkingikelee/SF-Express_remove_ads.lpx": "01-去广告",
    "fkingikelee/smzdm_remove_ads.lpx": "01-去广告",
    "fkingikelee/Umetrip_remove_ads.lpx": "01-去广告",
    "fkingikelee/Weibo_intl_remove_ads.lpx": "01-去广告",
    "fkingikelee/Weixin_Official_Accounts_remove_ads.lpx": "01-去广告",
    "fkingikelee/WexinMiniPrograms_Remove_ads.lpx": "01-去广告",
    "fkingikelee/XiaChuFang_remove_ads.lpx": "01-去广告",
    "fkingikelee/XiaoHeiHe_remove_ads.lpx": "01-去广告",
    "fkingikelee/XiaomiSpeaker_remove_ads.lpx": "01-去广告",
    "fkingikelee/XunLei_remove_ads.lpx": "01-去广告",
    "fkingikelee/YouKu_Video_remove_ads.lpx": "01-去广告",
    "fkingikelee/YouTube_remove_ads.lpx": "01-去广告",
    "chaoscard/Pixiv.lpx": "01-去广告",
    "xingjiu29/Taobao.plugin": "01-去广告",
    "hub/JDPure": "01-去广告",
    "hub/MiJia": "01-去广告",
    "hub/pixivAds": "01-去广告",

    # ---------------- 02 会员解锁 ----------------
    "jams9488/iTunes.plugin": "02-会员解锁",
    "may3rr/Pillow.lpx": "02-会员解锁",
    "may3rr/MangoTV.lpx": "02-会员解锁",
    "I-am-R-E/Loon.plugin": "02-会员解锁",
    "zelbloo/CamScanner.plugin": "02-会员解锁",
    "Tartarus2014/bdyy.lpx": "02-会员解锁",
    "hub/mgtv_vip": "02-会员解锁",
    "hub/migu_vip_share": "02-会员解锁",
    "hub/kuwo": "02-会员解锁",
    "hub/ximalaya": "02-会员解锁",

    # ---------------- 03 音视频增强 ----------------
    "Biliverse/BiliBili.Global.plugin": "03-音视频增强",
    "Biliverse/BiliBili.Redirect.plugin": "03-音视频增强",
    "kokoryh/bilibili.lpx": "03-音视频增强",
    "hub/youtube-enhance": "03-音视频增强",
    "app2smile/spotify.plugin": "03-音视频增强",
    "DualSubs/DualSubs.Spotify.plugin": "03-音视频增强",

    # ---------------- 04 应用增强 ----------------
    "TomCatXue/WeReadEnhance.plugin": "04-应用增强",
    "TomCatXue/PixivEnhanced.plugin": "04-应用增强",
    "Duncan588/Discord.Translate.plugin": "04-应用增强",
    "fkingikelee/Fileball_mount.lpx": "04-应用增强",

    # ---------------- 05 网络与访问 ----------------
    "fkingikelee/QQ_Redirect.lpx": "05-网络与访问",
    "fkingikelee/Weixin_external_links_unlock.lpx": "05-网络与访问",
    "fkingikelee/Google.lpx": "05-网络与访问",
    "Tartarus2014/FKTG.lpx": "05-网络与访问",
    "hub/MT": "05-网络与访问",
    "ios151/dev-loopback.lpx": "05-网络与访问",

    # ---------------- 06 工具与自动化 ----------------
    "chavyleung/boxjs.rewrite.loon.plugin": "06-工具与自动化",
    "sub-store-org/Loon.plugin": "06-工具与自动化",
    "sub-store-org/Loon-parser.plugin": "06-工具与自动化",
    "Script-Hub-Org/script-hub.loon.plugin": "06-工具与自动化",
    "Yuheng0101/qdreader.loon.plugin": "06-工具与自动化",

    # ---------------- 07 系统与账户 ----------------
    "NSRingo/iRingo.Maps.plugin": "07-系统与账户",
    "NSRingo/iRingo.WeatherKit.lpx": "07-系统与账户",
    "salem-2007/AntiRevoke.plugin": "07-系统与账户",

    # ---------------- 08 其他 ----------------
    "Guding88/APPheji_Guding.plugin": "08-其他",
}

# 需要在 README 里额外提示的风险 / 冲突 / 前置条件（key 同上）
NOTES = {
    "fkingikelee/Block_HTTPDNS.lpx": "**所有去广告插件的依赖**，先装它",
    "fkingikelee/BlockAdvertisers.lpx": "**所有去广告插件的依赖**，先装它",
    "fkingikelee/Remove_ads_by_keli.lpx": "作者自用全局过滤器，可与上面两条共存",
    "fkingikelee/MangoTV_remove_ads.lpx": "与 `02-会员解锁/MangoTV-VIP.lpx`、`02-会员解锁/mgtv_vip.plugin` 功能重叠，**只开一条**",
    "may3rr/MangoTV.lpx": "含去广告，与 `01-去广告/MangoTV_remove_ads.lpx` 重叠，**只开一条**",
    "hub/mgtv_vip": "仅解锁会员，可与去广告插件共存；是本地转换版",
    "hub/kuwo": "已换成 WeiGiegie 版脚本（本地改写，不联网、不需要 BoxJS 授权）",
    "hub/ximalaya": "脚本经过混淆，建议先小范围试；与 `01-去广告/Himalaya_remove_ads.lpx` 二选一",
    "chaoscard/Pixiv.lpx": "与同目录 `pixivAds.plugin` 目标相同，**只开一条**",
    "hub/pixivAds": "与 `01-去广告/Pixiv.lpx` 目标相同，**只开一条**",
    "I-am-R-E/Loon.plugin": "解锁 2022 年接口，新版 Nicegram 大概率已失效",
    "zelbloo/CamScanner.plugin": "脚本来自 NobyDa 旧版，可能已失效",
    "Guding88/APPheji_Guding.plugin": "作者已停止更新（“不更了”），仅作留存",
    "hub/MT": "本质是**分流规则**不是重写，接管美团相关域名走向",
    "ios151/dev-loopback.lpx": "上游已删除（2026-12 起 404），仓内为最后可用副本；需要手工在 `[General]` 加 `include-tun`，不是装上就生效",
    "salem-2007/AntiRevoke.plugin": "让过期签名证书继续可用，与 TrollStore / 自签工具配合",
    "jams9488/iTunes.plugin": "插件设置里可切换三套原作者脚本",
    "Biliverse/BiliBili.Global.plugin": "与本目录 `BiliBili.Redirect` 可同时开，作用是换区 + 全区搜索",
    "Biliverse/BiliBili.Redirect.plugin": "CDN 自定义，网络差时再开",
}

# 供 README「按 App 速查」使用：插件 key → App 名（未列出的按文件名推测）
APP_ALIAS = {
    "fkingikelee/BaiduNetDisk_remove_ads.lpx": "百度网盘",
    "fkingikelee/BaiduSearchWebpage_remove_ads.lpx": "百度搜索（网页）",
    "fkingikelee/BaiduMap_remove_ads.lpx": "百度地图",
    "fkingikelee/HKDouYin_remove_ads.lpx": "抖音（香港版）",
    "fkingikelee/Weibo_intl_remove_ads.lpx": "微博（轻享版）",
    "fkingikelee/WexinMiniPrograms_Remove_ads.lpx": "微信小程序",
    "fkingikelee/Weixin_Official_Accounts_remove_ads.lpx": "微信公众号",
    "fkingikelee/iQiYi_Video_remove_ads.lpx": "爱奇艺",
    "fkingikelee/YouKu_Video_remove_ads.lpx": "优酷",
    "fkingikelee/HeartideBrainWave_remove_ads.lpx": "小睡眠",
    "fkingikelee/mobileClouds_remove_ads.lpx": "中国移动云盘",
    "fkingikelee/QQMusic_remove_ads.lpx": "QQ音乐",
    "fkingikelee/NeteaseCloudMusic_remove_ads.lpx": "网易云音乐",
    "Tartarus2014/bdyy.lpx": "波点音乐",
    "app2smile/spotify.plugin": "Spotify",
    "DualSubs/DualSubs.Spotify.plugin": "Spotify",
    "may3rr/Pillow.lpx": "Pillow",
    "hub/kuwo": "酷我音乐",
    "hub/ximalaya": "喜马拉雅",
    "hub/migu_vip_share": "咪咕视频",
    "hub/mgtv_vip": "芒果TV",
    "may3rr/MangoTV.lpx": "芒果TV",
    "fkingikelee/MangoTV_remove_ads.lpx": "芒果TV",
    "I-am-R-E/Loon.plugin": "Nicegram",
    "zelbloo/CamScanner.plugin": "扫描全能王",
    "chavyleung/boxjs.rewrite.loon.plugin": "BoxJs",
    "sub-store-org/Loon.plugin": "Sub-Store",
    "sub-store-org/Loon-parser.plugin": "Sub-Store",
    "Script-Hub-Org/script-hub.loon.plugin": "Script Hub",
    "hub/JDPure": "京东",
    "hub/MiJia": "米家",
    "hub/MT": "美团",
    "ios151/dev-loopback.lpx": "开发调试",
    "salem-2007/AntiRevoke.plugin": "iOS 证书",
    "NSRingo/iRingo.Maps.plugin": "Apple 地图",
    "NSRingo/iRingo.WeatherKit.lpx": "Apple 天气",
    "Biliverse/BiliBili.Global.plugin": "哔哩哔哩",
    "Biliverse/BiliBili.Redirect.plugin": "哔哩哔哩",
    "kokoryh/bilibili.lpx": "哔哩哔哩",
    "TomCatXue/PixivEnhanced.plugin": "Pixiv",
    "fkingikelee/YouTube_remove_ads.lpx": "YouTube",
    "hub/youtube-enhance": "YouTube",
    "sub-store-org/Loon-parser.plugin": "Sub-Store",
    "Tartarus2014/FKTG.lpx": "Telegram",
    "fkingikelee/Google.lpx": "Google",
    "fkingikelee/Fileball_mount.lpx": "Fileball",
    "Guding88/APPheji_Guding.plugin": "脚本合集",
    "TomCatXue/WeReadEnhance.plugin": "微信读书",
    "Duncan588/Discord.Translate.plugin": "Discord",
    "fkingikelee/QQ_Redirect.lpx": "QQ",
    "fkingikelee/Weixin_external_links_unlock.lpx": "微信",
    "fkingikelee/Weixin_Official_Accounts_remove_ads.lpx": "微信",
    "fkingikelee/WexinMiniPrograms_Remove_ads.lpx": "微信",
    "Yuheng0101/qdreader.loon.plugin": "起点读书",
    "xingjiu29/Taobao.plugin": "淘宝",
    "hub/JDPure": "京东",
    "hub/MiJia": "米家",
    "hub/MT": "美团",
    "hub/pixivAds": "Pixiv",
    "chaoscard/Pixiv.lpx": "Pixiv",
}


# 上游文件名有歧义或没信息量的，在仓内改名（只改本地文件名，不改上游 URL）
RENAME = {
    "I-am-R-E/Loon.plugin": "Nicegram.plugin",          # 上游叫 Loon.plugin，实际是 Nicegram 解锁
    "sub-store-org/Loon.plugin": "Sub-Store.plugin",     # 上游叫 Loon.plugin，实际是 Sub-Store
    "chavyleung/boxjs.rewrite.loon.plugin": "BoxJs.plugin",
    "may3rr/MangoTV.lpx": "MangoTV-VIP.lpx",             # 与 01 目录的另一条芒果插件区分
}


# 表格里显示的名字（上游 #!name 有歧义或不够清楚时这里覆盖；不影响插件文件本身）
DISPLAY = {
    "may3rr/MangoTV.lpx": "芒果TV 解锁+去广告",
    "hub/mgtv_vip": "芒果TV 解锁会员",
    "hub/kuwo": "酷我音乐 解锁",
    "hub/ximalaya": "喜马拉雅 会员调试",
    "hub/pixivAds": "Pixiv 去广告（规则版）",
    "hub/MT": "美团 分流规则",
    "hub/JDPure": "京东 去广告 + 精简",
    "I-am-R-E/Loon.plugin": "Nicegram 会员",
    "hub/migu_vip_share": "咪咕视频 解锁会员",
    "zelbloo/CamScanner.plugin": "扫描全能王 解锁",
    "Tartarus2014/bdyy.lpx": "波点音乐 解锁+下载",
}


# README 里涉及国内付费 App 的解锁类插件，只写拼音首字母，不直接点名
# （公开仓库，点名容易招来投诉；插件文件本体和文件名不受影响）
MASK = {
    "波点音乐": "BDYY",
    "酷我音乐": "KWYY",
    "芒果TV": "MGTV",
    "咪咕视频": "MGSP",
    "喜马拉雅": "XMLY",
    "扫描全能王": "SMQNW",
}


def mask(text: str) -> str:
    """把国内 App 名换成拼音首字母（只在替换处补空格，其它文字不动）。"""
    if not text:
        return text
    for k, v in MASK.items():
        if k in text:
            text = text.replace(k, f" {v} ")
    text = re.sub(r"[ \t]{2,}", " ", text).strip()
    # 缩写贴着标点时把空格收掉，例如 "MGTV 解锁" 保持，", MGTV " 这类不动
    text = re.sub(r"\s+([，。、；：？！）」』])", r"\1", text)
    return text


def dir_of(key: str) -> str:
    """上游身份 → 分类目录名。"""
    return CAT_MAP.get(key, DEFAULT_CAT)


def order_of(directory: str) -> int:
    for i, (name, _desc) in enumerate(CATEGORIES):
        if name == directory:
            return i
    return len(CATEGORIES)


def dest_name(filename: str, key: str) -> str:
    """仓内文件名：优先用 RENAME 里的更名，否则保留上游文件名。"""
    return RENAME.get(key, filename)


# 输入框里可能出现全角/空格，统一清洗成文件名安全的字符串
def sanitize(name: str) -> str:
    return re.sub(r'[\\/:*?"<>|]', "-", name).strip()

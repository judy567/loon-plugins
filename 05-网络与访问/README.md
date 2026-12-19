# 05-网络与访问

> 改网络请求走向：解锁外链、重定向、IP 优选、本机回环

共 6 个插件。订阅前缀 `https://raw.githubusercontent.com/judy567/loon-plugins/main/05-网络与访问/`

| 插件 | 作用 | 文件 | 来源 |
|---|---|---|---|
| **Fuck Telegram bad IPs** | 将 tg 的垃圾 IP 转移到好的 IP 上 | [`FKTG.lpx`](https://raw.githubusercontent.com/judy567/loon-plugins/main/05-网络与访问/FKTG.lpx) | `Tartarus2014` |
| **Google搜索重定向** | 将Google搜索重定向至.com域名，如遇频繁跳转请禁用本插件。 | [`Google.lpx`](https://raw.githubusercontent.com/judy567/loon-plugins/main/05-网络与访问/Google.lpx) | `fkingikelee` |
| **QQ链接解锁** | 解除QQ内访问非白名单之外的地址提示停止访问该页面的限制，并移除跟踪参数，使用前需要清除Q… | [`QQ_Redirect.lpx`](https://raw.githubusercontent.com/judy567/loon-plugins/main/05-网络与访问/QQ_Redirect.lpx) | `fkingikelee` |
| **本机开发服务回环**<br><sub>上游已删除（2026-12 起 404），仓内为最后可用副本；需要手工在 `[General]` 加 `include-tun`，不是装上就生效</sub> | 配置[General]中添加参数 include-tun，与 bypass-tun 作用相… | [`dev-loopback.lpx`](https://raw.githubusercontent.com/judy567/loon-plugins/main/05-网络与访问/dev-loopback.lpx) | `ios151` |
| **美团 分流规则**<br><sub>本质是**分流规则**不是重写，接管美团相关域名走向</sub> | （由上游 QX 分流规则转换） | [`MT.plugin`](https://raw.githubusercontent.com/judy567/loon-plugins/main/05-网络与访问/MT.plugin) | 本地转换 |
| **微信外部链接解锁** | 解锁微信外部链接访问限制，跳过中间界面。支付宝链接、被封禁链接进行通知弹窗跳转，在微信中用… | [`Weixin_external_links_unlock.lpx`](https://raw.githubusercontent.com/judy567/loon-plugins/main/05-网络与访问/Weixin_external_links_unlock.lpx) | `fkingikelee` |

[← 返回总目录](../README.md)

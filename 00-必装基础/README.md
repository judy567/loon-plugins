# 00-必装基础

> 去广告的依赖：全局广告平台拦截 + HTTPDNS 拦截。装任何去广告插件前先装这里

共 3 个插件。订阅前缀 `https://raw.githubusercontent.com/judy567/loon-plugins/main/00-必装基础/`

> ⚠️ **这一类的插件不是给某个 App 用的**，是下面所有去广告插件的前身。
> 没装它们，`01-去广告` 里的插件大多不会生效。

| 插件 | 作用 | 文件 | 来源 |
|---|---|---|---|
| **HTTPDNS拦截器**<br><sub>**所有去广告插件的依赖**，先装它</sub> | 此插件是所有去广告插件的依赖，拦截常见的HTTPDNS服务，以确保这些请求都能够在Loon… | [`Block_HTTPDNS.lpx`](https://raw.githubusercontent.com/judy567/loon-plugins/main/00-必装基础/Block_HTTPDNS.lpx) | `fkingikelee` |
| **广告平台拦截器**<br><sub>**所有去广告插件的依赖**，先装它</sub> | 此插件是所有去广告插件的依赖，只针对广告平台处理。你依然需要安装其他去广告插件来搭配使用… | [`BlockAdvertisers.lpx`](https://raw.githubusercontent.com/judy567/loon-plugins/main/00-必装基础/BlockAdvertisers.lpx) | `fkingikelee` |
| **可莉广告过滤器**<br><sub>作者自用全局过滤器，可与上面两条共存</sub> | 可莉自用的广告过滤器 | [`Remove_ads_by_keli.lpx`](https://raw.githubusercontent.com/judy567/loon-plugins/main/00-必装基础/Remove_ads_by_keli.lpx) | `fkingikelee` |

[← 返回总目录](../README.md)

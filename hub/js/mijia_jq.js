// 米家去广告（由 Surge jq body rewrite 等价改写）
// 上游用 http-response-jq 把指定字段清空，Loon 不支持 jq，这里用同样的字段路径做等价处理。
const RULES = [["^https:\\/\\/home\\.mi\\.com\\/cgi-op\\/api\\/v1\\/recommendation\\/model\\/banner", "data.list"], ["^https:\\/\\/home\\.mi\\.com\\/cgi-op\\/api\\/v1\\/resource\\/realtime\\/openingBanner", "data.list"], ["^https:\\/\\/home\\.mi\\.com\\/cgi-op\\/api\\/v1\\/recommendation\\/openingBanner", "data.list"], ["^https:\\/\\/home\\.mi\\.com\\/cgi-op\\/api\\/v1\\/recommendation\\/carousel\\/banners", "data.list"], ["^https:\\/\\/home\\.mi\\.com\\/cgi-op\\/api\\/v1\\/recommendation\\/myTab", "data.banners"]];

(function () {
  const url = ($request && $request.url) || "";
  const hit = RULES.find(function (r) { return url.indexOf(r[0]) >= 0; });
  if (!hit) return $done({});
  try {
    const obj = JSON.parse($response.body);
    const parts = hit[1].split(".");
    let cur = obj;
    for (let i = 0; i < parts.length - 1; i++) {
      if (cur === null || typeof cur !== "object" || !(parts[i] in cur)) return $done({});
      cur = cur[parts[i]];
    }
    if (cur === null || typeof cur !== "object") return $done({});
    cur[parts[parts.length - 1]] = [];
    $done({ body: JSON.stringify(obj) });
  } catch (e) {
    $done({});
  }
})();

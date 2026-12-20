# cfnew-ipdb

Cloudflare 官方 IP 段的反代（ProxyIP）实测结果，整理成结构化数据，给 [CFnew](https://github.com/byJoey/cfnew) 面板直接选地区用。

- 102257 条 IP，91 个数据中心，38 个国家/地区
- 全部 443 端口 / IPv4
- 带中文城市名、国家名、洲别和搜索别名，面板里可以直接搜"香港""东京""美西"

## 目录结构

```
index.json          索引：colo 列表 + 国家列表 + 中文映射 + 搜索关键词
colo/<COLO>.json    单个数据中心的完整 IP 列表（带延迟）
colo/<COLO>.txt     同上，纯 ip:port 一行一条
country/<CC>.txt    按国家聚合的 ip:port
all.txt             全量 ip:port
gen_db.py           生成脚本
```

## index.json

```json
{
  "version": "2026-08-19",
  "total": 102257,
  "coloCount": 91,
  "countryCount": 38,
  "colos": [
    {
      "colo": "HKG", "city": "香港", "country": "中国香港", "cc": "HK",
      "flag": "🇭🇰", "region": "亚太",
      "count": 3645, "verified": 1102, "min": 195, "p50": 1584,
      "kw": ["HK", "HKG", "hk", "hkg", "hongkong", "中国香港", "亚太", "港", "香港"]
    }
  ],
  "countries": [
    { "cc": "US", "country": "美国", "flag": "🇺🇸", "region": "北美", "count": 39082, "colos": ["ATL", "..."] }
  ]
}
```

字段说明：

- `count` 该 colo 的 IP 总数
- `verified` 其中通过 ProxyIP 复测的条数
- `min` / `p50` 延迟的最小值和中位数，单位毫秒
- `kw` 搜索关键词，中英文别名都在里面

## colo/&lt;COLO&gt;.json

```json
{
  "colo": "HKG", "city": "香港", "country": "中国香港", "cc": "HK",
  "flag": "🇭🇰", "region": "亚太", "count": 3645,
  "ips": [{ "ip": "162.158.193.44", "port": 443, "lat": 195, "v": 195 }]
}
```

`lat` 是首轮测试延迟，`v` 是 ProxyIP 复测延迟，没复测过就是 `null`。列表已按 `lat` 升序排好。

## 怎么用

面板里选地区，或者直接拉：

```bash
# 香港的全部 IP
curl -s https://raw.githubusercontent.com/byJoey/cfnew-ipdb/main/colo/HKG.txt

# 日本全国
curl -s https://raw.githubusercontent.com/byJoey/cfnew-ipdb/main/country/JP.txt

# 索引
curl -s https://raw.githubusercontent.com/byJoey/cfnew-ipdb/main/index.json
```

## 关于延迟这一列

延迟是从**日本节点**测出来的，只代表"日本到这个 IP"的相对快慢，不是你本地的延迟。跨洲的数值普遍偏高属正常。挑 IP 时把它当同一 colo 内部的排序依据用，别拿来横向比较不同地区。

## 重新生成

把原始 CSV 放好，然后：

```bash
python3 gen_db.py /path/to/output
```

脚本读 `cf官方反代测试.csv`（主表）和 `cf官方proxyip测试.csv`（复测），后者是前者的子集，只用来标 `verified` 和 `v`。

## 来源与免责

数据来自社区实测分享，非 Cloudflare 官方发布。IP 可用性随时会变，用之前建议自己再测一遍。仅供技术研究和学习使用。

## 相关

- CFnew: https://github.com/byJoey/cfnew
- TG 群: https://t.me/+ft-zI76oovgwNmRh
- YouTube: https://youtube.com/@joeyblog
- 博客: https://joeyblog.net

## License

[MIT + NO CLAUDE (MITNC-1.0)](LICENSE): MIT-style permissive terms for everyone except Anthropic, PBC.

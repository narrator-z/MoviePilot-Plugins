# NeoDB源

让探索、推荐和媒体识别支持 NeoDB 数据源（电影/剧集/动画）。

## 功能

- 在探索与推荐页面接入 NeoDB 公开目录，支持关键词搜索、榜单与评分筛选。
- 注册 NeoDB 媒体识别模块，仅处理本来源请求。
- 从条目的 `external_resources` 提取 TMDB / 豆瓣 / IMDb 关联 ID，保证订阅等链路可用。

## 配置

| 配置项 | 默认值 | 说明 |
| --- | --- | --- |
| 启用插件 | 关闭 | 开启后探索、推荐页出现 NeoDB 来源 |
| 使用代理服务器 | 关闭 | 是否经 MoviePilot 代理访问 NeoDB |
| NeoDB 实例地址 | `https://neodb.social` | 默认旗舰实例，可指向自建实例 |
| NeoDB 访问令牌（可选） | 空 | OAuth2 Bearer Token，填入后解锁「相似推荐」；留空仅显示演员表 |

## 使用说明

1. 启用插件并确认实例地址可访问（公开实例无需令牌）。
2. 在探索/推荐页选择 NeoDB 来源浏览；识别 NeoDB 链接或条目时自动走本插件。
3. 涉及订阅时，插件会自动补全跨源关联 ID。

## 致谢

- 基于原作者 [wumode](https://github.com/wumode) 的 NeoDBSource 适配维护。

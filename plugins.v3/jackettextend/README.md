# JackettExtend

扩展检索以支持 Jackett 站点资源。

## 功能

- 在 MoviePilot 站点资源检索链路中聚合 Jackett 的 Torznab 搜索结果。
- 自动将 Jackett 索引器同步为 MoviePilot 站点配置，并按站点维度并发检索。
- 支持定时同步与可选的媒体类型分类过滤。

## 配置

| 配置项 | 默认值 | 说明 |
| --- | --- | --- |
| 启用插件 | 关闭 | 开启后参与检索扩展 |
| 使用代理服务器 | 关闭 | 是否经 MoviePilot 代理访问 Jackett |
| 按媒体类型分类过滤 | 关闭 | 默认关闭；公开索引器大多不支持 `cat=2000/5000`，开启可能导致搜索无结果 |
| 立即运行一次 | 关闭 | 保存后立即同步索引器列表 |
| Jackett地址 | 空 | Jackett 服务地址，含 http/https 前缀与端口 |
| Api Key | 空 | Jackett 页面的 API Key |
| 密码 | 空 | Jackett 开启 Admin password 时必填，用于获取会话 Cookie |
| 更新周期 | `0 0 */24 * *` | 索引器同步 Cron，默认每 24 小时 |

## 使用说明

1. 在配置页填写 Jackett 地址、Api Key（以及密码，如已设置）并保存。
2. 开启「立即运行一次」或等待定时同步，索引器会自动注册到 MoviePilot 站点管理。
3. 搜索时会自动聚合已同步索引器的 Torznab 结果。

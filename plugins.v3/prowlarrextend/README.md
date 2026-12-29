# ProwlarrExtend

扩展检索以支持 Prowlarr 站点资源。

## 功能

- 在 MoviePilot 站点资源检索链路中聚合 Prowlarr 的索引器搜索结果。
- 自动将 Prowlarr 索引器同步为 MoviePilot 站点配置，并按索引器并发搜索。
- 支持定时同步，并对结果做去重与规范处理。

## 配置

| 配置项 | 默认值 | 说明 |
| --- | --- | --- |
| 启用插件 | 关闭 | 开启后参与检索扩展 |
| 使用代理服务器 | 关闭 | 是否经 MoviePilot 代理访问 Prowlarr |
| 立即运行一次 | 关闭 | 保存后立即同步索引器列表 |
| 更新周期 | `0 0 */24 * *` | 索引器同步 Cron，默认每 24 小时 |
| Prowlarr地址 | 空 | Prowlarr 服务地址，含 http/https 前缀与端口 |
| Api Key | 空 | Prowlarr 设置中的 API Key |

## 使用说明

1. 在配置页填写 Prowlarr 地址与 Api Key 并保存。
2. 开启「立即运行一次」或等待定时同步，索引器会自动注册到 MoviePilot 站点管理。
3. 搜索时会自动聚合已同步索引器的结果。

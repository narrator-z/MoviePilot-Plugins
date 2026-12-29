# ChineseSubFinder

整理入库时通知 ChineseSubFinder 下载字幕（修复 API 失败、增加连接测试与诊断）。

## 功能

- 监听 MoviePilot 整理入库事件，将入库媒体信息推送给 ChineseSubFinder 触发字幕下载。
- 调用失败时记录状态码与 CSF 返回原因，并通过 MoviePilot 通知推送。
- 内置连接测试与失败重试，便于排查服务连通性与路径映射问题。

## 配置

| 配置项 | 默认值 | 说明 |
| --- | --- | --- |
| 启用插件 | 关闭 | 开启后监听整理入库事件 |
| 发送通知 | 开启 | 调用失败时将原因通过 MoviePilot 通知推送 |
| 服务器地址 | 空 | ChineseSubFinder 的 WebUI 地址，含 http/https 前缀与端口，例如 `http://192.168.1.10:19035` |
| API Token | 空 | CSF 设置中的「外部 API Token」，不是 Web 登录密码 |
| 本地路径 | 空 | MoviePilot 看到的媒体路径前缀（可选映射） |
| 远端路径 | 空 | ChineseSubFinder 看到的媒体路径前缀（可选映射） |
| 任务优先级 | 3 | CSF 字幕下载任务优先级 |

## 使用说明

1. 部署并配置好 ChineseSubFinder 服务，开启外部 API 并设置 ApiToken。
2. 在插件配置中填写服务器地址与 API Token；若两侧容器路径不同，再填写本地路径与远端路径。
3. 保存并启用插件，整理入库后会自动触发字幕下载；失败原因可在通知中查看。

## 注意事项

- `/api/v1` 外部接口要求 `Authorization: Bearer <ApiToken>`，填成 Web 登录密码会返回 HTTP 401。
- 若返回「physical video file not found」，说明 CSF 容器内看不到该文件，需检查路径映射。

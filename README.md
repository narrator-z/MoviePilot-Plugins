# MoviePilot 插件（narrator-z 维护仓库）

> **免责声明**  
> 本项目及其插件仅供学习与交流使用，严禁用于任何商业或非法用途。请遵守当地法律法规，因使用本项目产生的任何后果由使用者自行承担。

本仓库基于 [MoviePilot 官方插件仓库](https://github.com/jxxghp/MoviePilot-Plugins) 的目录与索引规范维护。
本文以 **MoviePilot V3** 为主要基准，内容同步至 **2026-12-30**；具体安装参数、镜像标签和操作命令请以 [MoviePilot Wiki](https://wiki.movie-pilot.org) 的最新说明为准。

## 从这里开始

- 开发新的 V3 插件：阅读 [MoviePilot 插件开发指南（V3）](https://github.com/jxxghp/MoviePilot-Plugins/blob/main/docs/Plugin_Development.md)。
- 把旧插件迁移到 V3：先读主指南，再查看 [V2 插件迁移到 V3](https://github.com/jxxghp/MoviePilot-Plugins/blob/main/docs/V3_Plugin_Adaptation.md)。
- 维护仓库或发布版本：查看 [仓库与发布指南](https://github.com/jxxghp/MoviePilot-Plugins/blob/main/docs/Repository_Guide.md)。
- 了解 V2 到 V3 的功能与架构变化：查看 [V2 到 V3 版本变化总览](https://raw.githubusercontent.com/jxxghp/MoviePilot/refs/heads/v3/docs/v2-to-v3-overview.md)。
- 本仓库历史 V2 开发参考：[V2 插件开发指南](./docs/V2_Plugin_Development.md)（仅作历史版本参考，新插件不要从该文档开始）。

## 仓库负责什么

本仓库不是独立运行时：

- `MoviePilot` 负责插件加载、事件分发、API、服务、配置、数据、工作流与 Agent 运行时。
- `MoviePilot-Frontend` 负责配置页、详情页、仪表板与 Vue 联邦组件渲染。
- 本仓库负责插件源码、市场索引、图标、测试、文档与发布流程。

## 当前目录

```text
MoviePilot-Plugins/
├── plugins.v3/              # 当前 V3 专用插件，新插件放这里
├── tests/v3/                # V3 插件测试
├── package.v3.json          # V3 插件市场索引
├── plugins.v2/              # V2 历史专用实现
├── package.v2.json          # V2 历史索引
├── package.json             # 默认历史索引（v3-only 插件在此声明 v3:true）
├── icons/                   # 插件图标
├── docs/                    # 文档
└── .github/                 # CI 与 Release 工作流
```

## 插件目录

| 插件 ID | 显示名 | V3 版本 | V2 版本 | 简介 |
| --- | --- | --- | --- | --- |
| `LunaTVSource` | LunaTV 资源订阅 | 0.4.113 | — | 接入 LunaTV/MoonTV 苹果 CMS 资源，复用 MoviePilot 原生搜索、订阅、目录、整理与媒体库链路（V3 专用） |
| `JackettExtend` | JackettExtend | 6.0.4 | 6.0.3 | 扩展检索以支持 Jackett 站点资源 |
| `StuckDownloadGuard` | 下载守卫 | 1.1.4 | 1.1.3 | 监控下载任务，长时间无速度则降级排至队尾重试，重试无效则切换下载源/清理 |
| `ChineseSubFinder` | ChineseSubFinder | 6.0.3 | 6.0.2 | 整理入库时通知 ChineseSubFinder 下载字幕（修复 API 失败、增加连接测试与诊断） |
| `ProwlarrExtend` | ProwlarrExtend | 6.0.1 | 6.0.0 | 扩展检索以支持 Prowlarr 站点资源 |
| `NeoDBSource` | NeoDB源 | 1.0.5 | 1.0.4 | 让探索、推荐和媒体识别支持 NeoDB 数据源（电影/剧集/动画） |
| `JackettIndexer` | Jackett索引器 | 6.1.1 | 6.1.0 | 集成 Jackett 索引器搜索，支持 Torznab 协议多站点搜索 |

各插件的详细配置项、默认值与使用说明见对应插件目录下的 `README.md`。

## 索引与版本约定

- 一个插件一个目录，目录名必须是插件主类名的小写形式，主类定义在目录的 `__init__.py`；索引键名使用插件 ID（主类名）。
- 插件类 `plugin_version`、对应代际索引 `version` 与 `history` 当前版本置顶条目必须一致；全部历史按语义版本降序排列。
- 存在 V3 专用实现时，旧索引同名条目声明 `"v3": false`，避免 V3 回退到不兼容的旧合同实现；V3 专用条目声明 `"system_version": ">=3.0.0"`。
- V3 插件声明额外 Python 依赖使用插件目录下的 `pyproject.toml`（`[project].dependencies` + `dynamic = ["version"]`），不提交插件级锁文件；V2 历史实现继续使用 `requirements.txt`。
- 声明 `"release": true` 的插件由 `.github/workflows/release.yml` 自动打包：Tag 为 `插件ID_v版本号`，压缩包为 `插件目录小写_v版本号.zip`。

## 提交前检查

```bash
python3 .github/scripts/check_plugin_versions.py package.json package.v2.json package.v3.json
python3 .workbuddy/repo_audit.py
python3 -m pytest -q tests/v3/lunatvsource
python3 tests/v3/stuckdownloadguard/test_stuck.py
git diff --check
```

## 常用链接

- [MoviePilot Wiki：插件市场](https://wiki.movie-pilot.org/zh/plugin)
- [MoviePilot Wiki：插件开发](https://wiki.movie-pilot.org/zh/plugindev)
- [官方插件仓库](https://github.com/jxxghp/MoviePilot-Plugins)
- [MoviePilot 后端（v3）](https://github.com/jxxghp/MoviePilot)
- [插件 API 响应适配指南](https://github.com/jxxghp/MoviePilot-Plugins/blob/main/docs/V3_API_Response_Adaptation.md)
- [插件仓测试说明](https://github.com/jxxghp/MoviePilot-Plugins/blob/main/tests/README.md)

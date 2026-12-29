# Repository Guidelines

本仓库为 MoviePilot 第三方插件市场与插件源码仓库，默认分支 `main`。当前开发目标为 MoviePilot V3（`plugins.v3/` 与 `package.v3.json`）；上游规范见 [MoviePilot-Plugins 官方仓库](https://github.com/jxxghp/MoviePilot-Plugins)。

## 文档导航

| 主题 | 文档 |
| --- | --- |
| 仓库职责、目录结构、代际索引与发布流程 | [docs/Repository_Guide.md](https://github.com/jxxghp/MoviePilot-Plugins/blob/main/docs/Repository_Guide.md) |
| V3 插件从零开发指南 | [docs/Plugin_Development.md](https://github.com/jxxghp/MoviePilot-Plugins/blob/main/docs/Plugin_Development.md) |
| V2 升级 V3 与接口响应适配 | [V3_Plugin_Adaptation.md](https://github.com/jxxghp/MoviePilot-Plugins/blob/main/docs/V3_Plugin_Adaptation.md) |
| MoviePilot V2 → V3 总览 | [v2-to-v3-overview.md](https://raw.githubusercontent.com/jxxghp/MoviePilot/refs/heads/v3/docs/v2-to-v3-overview.md) |

## 目录、元数据与文档约定

- 一个插件对应一个与插件主类名全小写一致的目录（如 `class JackettIndexer` 对应 `plugins.v3/jackettindexer/`），主类定义在 `__init__.py`，索引键名使用插件 ID（主类名）。
- 插件类属性（`plugin_name`、`plugin_desc`、`plugin_version`、`plugin_author`、`plugin_icon`）必须与对应代际索引保持同步；图标放入 `icons/`。存在 V3 专用实现时，旧索引同名条目声明 `"v3": false`。
- V3 插件优先使用 `app.sdk` 稳定出口与 `app.db.oper.*`；无 SDK 出口的已登记兼容路径需注明原因。
- 插件 `README.md` 中的配置项中文名、默认值与可选枚举须与 `get_form` 完全一致，不暴露源码行号或内部方法名。
- V3 额外 Python 依赖写入插件目录 `pyproject.toml`（`[project].dependencies` + `dynamic = ["version"]`）；V2 保留 `requirements.txt`。

## 测试与提交前检查

- 所有单元测试放在仓库根 `tests/v3/<plugin_id>/`，严禁放入插件源码目录（插件按整目录下发，目录内测试会被带入运行时副本）。
- 提交前运行：
  - `python3 .github/scripts/check_plugin_versions.py package.json package.v2.json package.v3.json`
  - `python3 .workbuddy/repo_audit.py`
  - `python3 -m pytest -q tests/v3/lunatvsource`（或 `pytest -q tests/v3/lunatvsource`）、`python3 tests/v3/stuckdownloadguard/test_stuck.py`
  - `git diff --check`

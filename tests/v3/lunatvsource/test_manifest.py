import hashlib
import json
import os
import re
from pathlib import Path

import app.plugins.lunatvsource as plugin_module
from app.plugins.lunatvsource import LunaTVSource
from app.plugins.lunatvsource.m3u8_engine import N_M3U8DL_RE_SPEC


def test_generate_nfo_config_is_exposed_and_enabled_by_default():
    form, defaults = LunaTVSource().get_form()
    models = []
    pending = [form]
    while pending:
        value = pending.pop()
        if isinstance(value, dict):
            props = value.get("props")
            if isinstance(props, dict) and "model" in props:
                models.append(props["model"])
            pending.extend(value.values())
        elif isinstance(value, list):
            pending.extend(value)

    assert "generate_nfo" in models
    assert defaults["generate_nfo"] is True


def test_manifest_and_plugin_icons_are_consistent():
    project_root = Path(__file__).resolve().parents[3]
    package = json.loads((project_root / "package.v3.json").read_text(encoding="utf-8"))

    manifest = package["LunaTVSource"]
    manifest_icon = manifest["icon"]
    plugin_icon = LunaTVSource.plugin_icon

    assert manifest["project_url"] == (
        "https://github.com/OneBigMoon/moviepilot-v3-lunatv-source"
    )
    assert manifest_icon == plugin_icon == "lunatvsource.png"
    assert (project_root / "icons" / "lunatvsource.png").is_file()


def test_linux_engine_archives_and_license_are_bundled_and_verified():
    project_root = Path(__file__).resolve().parents[3]
    vendor_dir = (
        project_root
        / "plugins.v3"
        / "lunatvsource"
        / "vendor"
        / "n_m3u8dl_re"
    )

    assert (vendor_dir / "LICENSE").is_file()
    assert (vendor_dir / "README.md").is_file()
    for platform_key in (("linux", "x86_64"), ("linux", "aarch64")):
        asset = N_M3U8DL_RE_SPEC.assets[platform_key]
        archive = vendor_dir / asset.filename
        assert archive.is_file()
        assert hashlib.sha256(archive.read_bytes()).hexdigest() == asset.sha256


def test_manifest_version_and_history_match_release_metadata():
    project_root = Path(__file__).resolve().parents[3]
    manifest = json.loads((project_root / "package.v3.json").read_text(encoding="utf-8"))["LunaTVSource"]
    package = json.loads(
        (project_root / "plugins.v3" / "lunatvsource" / "package.json").read_text(encoding="utf-8")
    )
    lockfile = json.loads(
        (project_root / "plugins.v3" / "lunatvsource" / "package-lock.json").read_text(encoding="utf-8")
    )

    expected_version = manifest["version"]
    assert manifest["version"] == expected_version
    assert LunaTVSource.plugin_version == expected_version
    assert package["version"] == expected_version
    assert lockfile["version"] == expected_version
    assert lockfile["packages"][""]["version"] == expected_version
    release_tag = os.getenv("LUNATV_RELEASE_TAG", "").strip()
    if release_tag:
        expected_tag = f"LunaTVSource_v{expected_version}"
        assert release_tag == expected_tag, (
            f"release tag {release_tag!r} must match manifest tag {expected_tag!r}"
        )

    history = manifest["history"]
    assert next(iter(history)) == expected_version
    assert str(history[expected_version]).strip()
    versions = list(history)
    assert versions[0] == expected_version
    assert all(str(history[version]).strip() for version in versions)
    # 历史按语义版本降序，允许 v2 遗留的 v 前缀
    def semver(value):
        return tuple(int(part) for part in re.findall(r"\d+", value.lstrip("vV")))

    assert all(semver(a) >= semver(b) for a, b in zip(versions, versions[1:]))


def test_plugin_api_declarations_are_explicitly_enveloped_for_v3():
    api = LunaTVSource().get_api()

    assert len(api) == 14
    assert all(item.get("summary") for item in api)
    assert all("response_model" in item for item in api)
    assert all(item["methods"] for item in api)


def test_api_response_uses_host_envelope_when_available(monkeypatch):
    class FakeResponse:
        def __init__(self, *, success, message, data):
            self.success = success
            self.message = message
            self.data = data

    monkeypatch.setattr(
        plugin_module,
        "_schemas",
        type("Schemas", (), {"Response": FakeResponse}),
    )

    response = plugin_module._api_response(
        success=True,
        data={"ready": True},
    )

    assert isinstance(response, FakeResponse)
    assert response.success is True
    assert response.message == ""
    assert response.data == {"ready": True}


def test_api_declarations_keep_models_when_host_schema_is_available(monkeypatch):
    class FakeResponse:
        @classmethod
        def __class_getitem__(cls, data_type):
            return (cls.__name__, data_type)

    monkeypatch.setattr(
        plugin_module,
        "_schemas",
        type("Schemas", (), {"Response": FakeResponse, "MediaInfo": dict}),
    )

    api = LunaTVSource().get_api()

    assert all(item["response_model"] is not None for item in api)
    assert api[9]["path"] == "/discover"


def test_app_page_shows_loading_state_before_empty_sources():
    project_root = Path(__file__).resolve().parents[3]
    app_page = (
        project_root / "plugins.v3" / "lunatvsource" / "src" / "components" / "AppPage.vue"
    ).read_text(encoding="utf-8")

    loading_state = '<div v-if="loading" class="empty">正在读取资源站配置…</div>'
    empty_state = '<div v-else-if="!sources.length" class="empty">暂未读取到资源站配置</div>'

    assert "const loading = ref(true)" in app_page
    assert "{{ loading ? '…' : sources.length }}" in app_page
    assert loading_state in app_page
    assert empty_state in app_page
    assert app_page.index(loading_state) < app_page.index(empty_state)


def test_app_page_queue_summary_excludes_terminal_tasks_and_is_independent_from_source_count():
    project_root = Path(__file__).resolve().parents[3]
    app_page = (
        project_root / "plugins.v3" / "lunatvsource" / "src" / "components" / "AppPage.vue"
    ).read_text(encoding="utf-8")
    queue = {"pending": 206, "running": 2, "paused": 1, "failed": 3, "completed": 10}
    sources = list(range(19))

    assert sum(queue.values()) == 222
    assert len(sources) == 19
    assert "const queueStatus = computed(() => status.value.queue || {})" in app_page
    assert "const queueTotal = computed(() => ['pending', 'running', 'paused']" in app_page
    assert "失败 {{ queueStatus.failed || 0 }}" not in app_page
    assert "下载队列" in app_page
    assert "等待 {{ queueStatus.pending || 0 }} · 暂停 {{ queueStatus.paused || 0 }} · 活动 {{ queueTotal }}" in app_page
    assert "并发上限：{{ downloadSettings.max_concurrent_tasks || 2 }} 任务 × {{ downloadSettings.segment_thread_count || 16 }} 分片" in app_page
    assert "{{ loading ? '…' : sources.length }}" in app_page


def test_app_page_keeps_one_refresh_action_and_separates_ad_filter_tab():
    project_root = Path(__file__).resolve().parents[3]
    app_page = (
        project_root / "plugins.v3" / "lunatvsource" / "src" / "components" / "AppPage.vue"
    ).read_text(encoding="utf-8")

    assert '立即刷新' in app_page
    assert '刷新中…' in app_page
    assert '立即健康检查' not in app_page
    assert 'role="tablist"' in app_page
    assert 'activeTab === \'ad-filter\'' in app_page
    assert 'id="ad-filter-panel"' in app_page
    assert '次命中，${adEvents.length} 次扫描' in app_page
    assert 'tab-count-wide' in app_page
    assert 'h3>扫描日志</h3>' in app_page
    assert '调试开关只影响日志详细程度' in app_page
    assert '<section v-else' in app_page
    assert "<div class=\"section-title\">资源站" in app_page


def test_app_page_follows_moviepilot_theme_and_fills_plugin_dialog():
    project_root = Path(__file__).resolve().parents[3]
    app_page = (
        project_root / "plugins.v3" / "lunatvsource" / "src" / "components" / "AppPage.vue"
    ).read_text(encoding="utf-8")
    vite_config = (
        project_root / "plugins.v3" / "lunatvsource" / "vite.config.js"
    ).read_text(encoding="utf-8")

    assert "width: 100%" in app_page
    assert "max-width: none" in app_page
    assert "rgb(var(--v-theme-background" in app_page
    assert "rgb(var(--v-theme-primary" in app_page
    assert "#101018" not in app_page
    assert "postcssPlugin: 'vuetify-filter'" in vite_config
    assert not list(
        (project_root / "plugins.v3" / "lunatvsource" / "dist" / "assets").glob(
            "__federation_shared_vuetify/styles-*.css"
        )
    )


def test_frontend_uses_native_download_management_and_explicit_config_contract():
    project_root = Path(__file__).resolve().parents[3]
    app_page = (
        project_root / "plugins.v3" / "lunatvsource" / "src" / "components" / "AppPage.vue"
    ).read_text(encoding="utf-8")
    config_page = (
        project_root / "plugins.v3" / "lunatvsource" / "src" / "components" / "Config.vue"
    ).read_text(encoding="utf-8")

    assert "const tasks = ref([])" not in app_page
    assert "apiCall('get', '/tasks')" not in app_page
    assert "retryTask" not in app_page
    assert "失败任务" not in app_page

    assert "download_root: ''" in config_page
    assert "probe_allowed_private_ranges: ''" in config_page
    assert "hls_ad_filter_regex:" in config_page
    assert 'v-model="config.download_root"' in config_page
    assert 'v-model="config.source_allowlist"' in config_page
    assert 'v-model="config.source_strategy"' in config_page
    assert 'v-model="config.probe_allowed_private_ranges"' in config_page
    assert 'v-model="config.hls_ad_filter_regex"' in config_page
    assert "download_root: String(config.download_root || '').trim()" in config_page
    assert "source_allowlist: String(config.source_allowlist || '').trim()" in config_page
    assert "probe_allowed_private_ranges: String(config.probe_allowed_private_ranges || '').trim()" in config_page
    assert "hls_ad_filter_regex: String(config.hls_ad_filter_regex || '').trim()" in config_page
    assert 'v-model="config.mode"' in config_page
    assert 'v-model="config.generate_nfo"' in config_page
    assert 'v-model="config.moviepilot_organize"' in config_page
    assert 'v-model="config.ffmpeg_path"' in config_page
    assert 'v-model="config.mediaserver_name"' in config_page
    assert "绿联兼容必须开启" in config_page
    assert "STRM 只保存原始直链，不经过原生整理，也不会生成 NFO" in config_page
    assert "已有错误条目需先让 MoviePilot 覆盖旧 NFO" in config_page
    assert "normalizeBoolean" in config_page
    assert "function unwrapApiResponse(response)" in config_page
    assert "response?.data?.success !== undefined" in config_page
    assert "['generate_nfo', true]" in config_page
    assert "source_strategy: config.source_strategy === 'all' ? 'all' : 'first'" in config_page
    assert "ffmpeg_path: String(config.ffmpeg_path || '').trim() || 'ffmpeg'" in config_page
    assert "mediaserver_name: String(config.mediaserver_name || '').trim()" in config_page
    assert "...config," not in config_page.split("const payload = {", 1)[1].split("const response", 1)[0]
    for deprecated_key in ("use_moviepilot_dirs", "ai_enabled", "tmdb_association", "native_recognize"):
        assert deprecated_key not in config_page
    assert '下载到本地并整理（去广告）' in config_page
    assert '生成 STRM（原始直链，不去广告）' in config_page
    assert "const mode = config.mode === 'strm' ? 'strm' : 'download'" in config_page
    assert "本地下载模式会执行 HLS 广告分片过滤并由原生整理生成 NFO" in config_page
    native_form, native_defaults = LunaTVSource().get_form()
    native_text = str(native_form)
    assert native_defaults["source_strategy"] == "first"
    for model in ("source_allowlist", "source_strategy", "download_root", "ffmpeg_path", "queue_minutes", "mediaserver_name"):
        assert f"'model': '{model}'" in native_text
    legacy_form, _ = LunaTVSource().get_form_legacy()
    legacy_text = str(legacy_form)
    assert "生成 NFO 元数据" in legacy_text
    assert "下载到本地并整理（去广告）" in legacy_text
    assert "生成 STRM（原始直链，不去广告）" in legacy_text
    assert "旧版同名配置仅为升级兼容保留" in legacy_text
    for deprecated_key in ("use_moviepilot_dirs", "ai_enabled", "tmdb_association", "native_recognize"):
        assert f'"model": "{deprecated_key}"' not in legacy_text
    assert "TMDB 由 MoviePilot 原生链关联" in app_page
    assert "response?.success !== undefined" in app_page
    assert "response?.data?.success !== undefined" in app_page
    assert "feedback: 'silent'" in app_page
    assert "componentUnmounted" in app_page
    assert "onBeforeUnmount" in config_page
    assert "请填写下载目录" not in config_page
    assert "下载目录（可留空）" in config_page
    assert "MoviePilot 传入目录、订阅保存目录、按媒体类型的本地下载目录" in config_page
    assert "config.download_root = defaults.download_root" not in config_page


def test_config_serializes_source_strategy_and_defaults_to_first():
    project_root = Path(__file__).resolve().parents[3]
    config_page = (
        project_root / "plugins.v3" / "lunatvsource" / "src" / "components" / "Config.vue"
    ).read_text(encoding="utf-8")
    defaults = config_page.split("const defaults = {", 1)[1].split("const config", 1)[0]
    payload = config_page.split("const payload = {", 1)[1].split("const response", 1)[0]

    assert "source_strategy: 'first'," in defaults
    assert "source_strategy: config.source_strategy === 'all' ? 'all' : 'first'" in payload
    assert "...config," not in payload


def test_v3_plugin_documentation_and_release_gate_are_present():
    project_root = Path(__file__).resolve().parents[3]
    plugin_readme = project_root / "plugins.v3" / "lunatvsource" / "README.md"
    plugin_tests = project_root / "tests" / "v3" / "lunatvsource"
    version_gate = project_root / ".github" / "scripts" / "check_plugin_versions.py"
    test_conftest = project_root / "tests" / "conftest.py"
    workflow = (project_root / ".github" / "workflows" / "release.yml").read_text(encoding="utf-8")

    assert plugin_readme.is_file()
    assert plugin_tests.is_dir()
    assert list(plugin_tests.glob("test_*.py"))
    readme_text = plugin_readme.read_text(encoding="utf-8")
    assert "MoviePilot V3" in readme_text
    assert "不支持同一宿主内创建多个 LunaTVSource 虚拟分身" in readme_text
    assert version_gate.is_file()
    assert ".github/scripts/check_plugin_versions.py" in workflow
    assert 'PACKAGE_NAME = "app.plugins.lunatvsource"' in test_conftest.read_text(
        encoding="utf-8"
    )
    legacy_import_markers = (
        "import " + "lunatvsource_test",
        "from " + "lunatvsource_test",
    )
    assert not any(
        any(
            marker in path.read_text(encoding="utf-8")
            for marker in legacy_import_markers
        )
        for path in (project_root / "tests").rglob("test_*.py")
    )


def test_source_health_ui_uses_cached_reads_and_persists_interval():
    project_root = Path(__file__).resolve().parents[3]
    app_page = (
        project_root / "plugins.v3" / "lunatvsource" / "src" / "components" / "AppPage.vue"
    ).read_text(encoding="utf-8")
    config_page = (
        project_root / "plugins.v3" / "lunatvsource" / "src" / "components" / "Config.vue"
    ).read_text(encoding="utf-8")

    assert "onMounted(load)" in app_page
    assert "onMounted(startHealthCheck)" not in app_page
    assert "'/sources/refresh'" in app_page
    assert "'/sources/state'" in app_page
    assert "const silent = options?.silent === true" in app_page
    assert "await loadHealthStatus()" in app_page
    assert "await load({ silent: true })" in app_page
    assert "页面读取缓存" in app_page
    assert "当前显示缓存状态" in app_page
    assert "来源会按后台健康检查结果参与搜索" in app_page
    assert "setSourceConfig(source, $event)" in app_page
    assert '@click="recheckSource(source)"' in app_page
    assert "source_check_minutes: 60" in config_page
    assert 'v-model="config.source_check_minutes"' in config_page
    assert "来源健康检查间隔（分钟）" in config_page
    assert "15–1440" in config_page

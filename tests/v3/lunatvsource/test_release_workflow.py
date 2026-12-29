import importlib.util
import json
from pathlib import Path

import pytest


def _project_root() -> Path:
    return Path(__file__).resolve().parents[3]


def _load_script(name: str):
    script = _project_root() / ".github" / "scripts" / name
    spec = importlib.util.spec_from_file_location(name.removesuffix('.py'), script)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_release_workflow_gates_versions_and_publishes_plugin_assets():
    workflow = (_project_root() / ".github" / "workflows" / "release.yml").read_text(encoding="utf-8")
    assert ".github/scripts/check_plugin_versions.py" in workflow
    assert ".github/scripts/gen_release_matrix.py" in workflow
    assert "TAG=\"${PID}_v${VER}\"" in workflow
    assert "ZIP=\"${BASE,,}_v${VER}.zip\"" in workflow
    assert "-x \"*/__pycache__/*\"" in workflow


def test_release_matrix_uses_per_plugin_tag_and_release_flag(monkeypatch: pytest.MonkeyPatch):
    matrix = _load_script("gen_release_matrix.py")
    manifest = json.loads((_project_root() / "package.v3.json").read_text(encoding="utf-8"))
    assert manifest["LunaTVSource"]["release"] is True
    assert matrix.changed_since_tag("LunaTVSource", "0.4.113", "plugins.v3/lunatvsource") is True
    monkeypatch.setattr(matrix.subprocess, "run", lambda *_args, **_kwargs: type("R", (), {"stdout": "", "returncode": 0})())
    monkeypatch.setattr(matrix.subprocess, "check_output", lambda *_args, **_kwargs: "")
    assert matrix.changed_since_tag("LunaTVSource", "0.4.113", "plugins.v3/lunatvsource") is False

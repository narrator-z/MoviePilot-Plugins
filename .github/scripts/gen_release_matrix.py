#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 release 矩阵：仅索引中 release:true 且目录自上个同插件 Tag 以来有变化的插件。

按 Repository_Guide §8：
- 索引文件严格映射 plugins/、plugins.v2/、plugins.v3/
- Tag 格式 插件ID_v插件版本号；zip 文件名 插件目录小写_v插件版本号.zip
- 目录自该插件的 Tag 以来无变化则跳过
"""
import json
import os
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

INDEX_DIR = {
    "package.v2.json": "plugins.v2",
    "package.json": "plugins",
    "package.v3.json": "plugins.v3",
}


def changed_since_tag(pid: str, version: str, dirpath: str) -> bool:
    """仅比较该插件自己的 Tag；无对应 Tag 时按有变化处理。"""
    tag = f"{pid}_v{version}"
    has_tag = subprocess.run(
        ["git", "rev-parse", "-q", "--verify", f"refs/tags/{tag}"],
        cwd=ROOT, capture_output=True, text=True,
    ).returncode == 0
    if not has_tag:
        return True
    files = subprocess.run(
        ["git", "diff", "--name-only", tag, "HEAD", "--", dirpath],
        cwd=ROOT, capture_output=True, text=True,
    ).stdout.strip()
    return bool(files)


def main() -> None:
    matrix = []
    seen = set()  # 同一插件同一版本可能同时出现在基础与代际索引中，只打包一次
    for idx, generation in INDEX_DIR.items():
        path = os.path.join(ROOT, idx)
        if not os.path.isfile(path):
            continue
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        for pid, entry in data.items():
            if not (isinstance(entry, dict) and entry.get("release")):
                continue
            version = str(entry.get("version", ""))
            if (pid, version) in seen:
                continue
            dirpath = os.path.join(generation, pid.lower())
            if not os.path.isdir(os.path.join(ROOT, dirpath)):
                continue
            if not changed_since_tag(pid, version, dirpath):
                continue
            seen.add((pid, version))
            matrix.append({"id": pid, "version": version, "dir": dirpath})
    payload = json.dumps(matrix)
    print(f"matrix={payload}")
    # 供 workflow 使用：outputs.matrix = ${{ steps.gen.outputs.matrix }}
    output_path = os.environ.get("GITHUB_OUTPUT")
    if output_path:
        with open(output_path, "a", encoding="utf-8") as f:
            f.write(f"matrix={payload}\n")


if __name__ == "__main__":
    main()

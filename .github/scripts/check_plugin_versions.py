#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""版本一致性门禁（Repository_Guide §6.3 / Plugin_Development §11.1）：

- 三份索引条目必须有同名（小写）源码目录与 __init__.py
- 索引 version == 插件类 plugin_version；索引 author == plugin_author
- history 顶键（忽略 v 前缀）== 当前版本；全部历史按语义版本降序
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

INDEX_MAP = {
    "package.json": ("plugins", "plugins.v2", "plugins.v3"),
    "package.v2.json": ("plugins.v2",),
    "package.v3.json": ("plugins.v3",),
}


def version_key(value):
    """把 "v6.0.3" / "1.4" 归一为可比较的语义版本元组。"""
    parts = [int(x) for x in re.findall(r"\d+", str(value).lstrip("vV"))]
    return tuple(parts + [0] * max(0, 3 - len(parts)))


def find_init(idx, pid, entry):
    """按索引代际和兼容标记定位唯一的源码 __init__.py。"""
    if idx == "package.json":
        if entry.get("v3") is True:
            candidates = ("plugins.v3",)
        elif entry.get("v2") is True or entry.get("v3") is False:
            candidates = ("plugins.v2",)
        else:
            candidates = INDEX_MAP[idx]
    else:
        candidates = INDEX_MAP[idx]
    for cand in candidates:
        path = os.path.join(ROOT, cand, pid.lower(), "__init__.py")
        if os.path.isfile(path):
            return path
    return None


def main() -> int:
    indexes = sys.argv[1:] or list(INDEX_MAP)
    errs = []
    for idx in indexes:
        if idx not in INDEX_MAP:
            errs.append(f"未知索引文件: {idx}")
            continue
        path = os.path.join(ROOT, idx)
        if not os.path.isfile(path):
            continue
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        for pid, entry in data.items():
            if not isinstance(entry, dict):
                continue
            # 基础索引中既未声明 v2/v3 兼容、也未启用 release 的旧条目不参与安装，无需与源码同步
            if idx == "package.json" and not (entry.get("release") or entry.get("v2") or entry.get("v3")):
                continue
            init = find_init(idx, pid, entry)
            if not init:
                errs.append(f"{idx}:{pid} 缺少源码目录/__init__.py（候选 {INDEX_MAP[idx]}）")
                continue
            with open(init, encoding="utf-8") as f:
                code = f.read()
            m = re.search(r"^\s*plugin_version\s*=\s*[\"\']([^\"\']+)[\"\']", code, re.M)
            if not m:
                errs.append(f"{init}: 未找到 plugin_version")
            elif m.group(1) != entry.get("version"):
                errs.append(
                    f"{idx}:{pid} version={entry.get('version')} != plugin_version={m.group(1)}"
                )
            ma = re.search(r"^\s*plugin_author\s*=\s*[\"\']([^\"\']+)[\"\']", code, re.M)
            if ma and entry.get("author") and ma.group(1) != entry["author"]:
                errs.append(
                    f"{idx}:{pid} author={entry['author']} != plugin_author={ma.group(1)}"
                )
            hist = entry.get("history") or {}
            keys = list(hist.keys())
            if keys:
                top = keys[0].lstrip("vV")
                if top != str(entry.get("version")):
                    errs.append(
                        f"{idx}:{pid} history 顶键 {keys[0]} != version {entry.get('version')}"
                    )
                for prev, cur in zip(keys, keys[1:]):
                    if version_key(prev) < version_key(cur):
                        errs.append(
                            f"{idx}:{pid} history 非语义版本降序: {prev} < {cur}"
                        )
    if errs:
        print("\n".join(errs))
        return 1
    print("check_plugin_versions: OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())

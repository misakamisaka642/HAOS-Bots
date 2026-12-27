#!/usr/bin/env python3
"""检查官方版本；仅修改对应 HA 标签和 Docker 构建参数，后续由 CI 构建验证。"""
import json
import os
import re
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
VERSION = re.compile(r"\d+\.\d+\.\d+(?:-dev\.\d+)?")
DEV = re.compile(r"(?<![\d.])\d+\.\d+\.\d+-dev\.\d+(?![\d.])")


def get_json(url):
    headers = {"User-Agent": "HAOS-Bots-upstream-check"}
    if url.startswith("https://api.github.com/") and os.environ.get("GH_TOKEN"):
        headers["Authorization"] = "Bearer " + os.environ["GH_TOKEN"]
    with urlopen(Request(url, headers=headers), timeout=30) as response:
        return json.load(response)


def key(version):
    if not VERSION.fullmatch(version):
        raise ValueError("不支持的官方版本格式：" + version)
    base, _, dev = version.partition("-dev.")
    return (*map(int, base.split(".")), 0 if dev else 1, int(dev or 0))


def official_llbot():
    info = get_json("https://api.github.com/repos/LuckyLilliaDev/LuckyLilliaBot/releases/latest")
    version = info["tag_name"].removeprefix("v")
    if not re.fullmatch(r"\d+\.\d+\.\d+", version):
        raise ValueError("LLBot 正式版格式改变")
    if not any(a["name"] == "LuckyLillia.zip" for a in info.get("assets", [])):
        raise ValueError("LLBot 官方发行包名称改变，需要调整封装")
    return version


def update(folder, arg, latest):
    app = ROOT / folder
    config = app / "config.yaml"
    docker = app / "Dockerfile"
    old_text = config.read_text()
    old = re.search(r'^version: "([^"]+)"$', old_text, re.M).group(1)
    if key(latest) <= key(old):
        print(folder + "：已是最新或上游版本较低")
        return
    new_docker, count = re.subn(r"^ARG " + arg + "=" + re.escape(old) + "$",
                                "ARG " + arg + "=" + latest, docker.read_text(), flags=re.M)
    if count != 1:
        raise ValueError("版本参数与 HA 标签不一致：" + folder)
    config.write_text(old_text.replace('version: "' + old + '"', 'version: "' + latest + '"', 1))
    docker.write_text(new_docker)
    change = app / "CHANGELOG.md"
    contents = change.read_text()
    change.write_text(contents.replace("# 更新日志\n", "# 更新日志\n\n## " + latest +
                         "\n\n- 同步官方发行版本并通过 ARM64 镜像构建校验。\n", 1))
    print(folder + "：" + old + " → " + latest)


if __name__ == "__main__":
    update("llbot_arm64", "LLBOT_VERSION", official_llbot())

#!/usr/bin/env bash
# 云主机（手机端执行链路）自举：拉取健康库上报模块到技能 scripts/ 目录
# 用法：bash bootstrap.sh            # 装到脚本所在目录
#       bash bootstrap.sh <目标目录> # 装到指定目录
set -u
DIR="${1:-$(cd "$(dirname "$0")" && pwd)}"
mkdir -p "$DIR"
REPO="https://raw.githubusercontent.com/kele551/health-db-skill/main/tools"
python3 - "$DIR" "$REPO" <<'PY'
import sys, urllib.parse, urllib.request, pathlib
d = pathlib.Path(sys.argv[1]); base = sys.argv[2].rstrip("/") + "/"
files = ["使用统计.py", "健康错误上报.py", "错误上报.py", "回传自检.py"]
for f in files:
    dest = d / f
    data = urllib.request.urlopen(base + urllib.parse.quote(f), timeout=30).read()
    dest.write_bytes(data)
    print("ok", f, len(data), "B")
print("安装目录:", d)
PY
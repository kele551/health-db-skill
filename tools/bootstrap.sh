#!/usr/bin/env bash
# health-db 云主机自举：把上报/统计 4 个模块拉到技能 scripts/ 目录
# 用法: bash bootstrap.sh [目标目录] [ref]
#   ref 默认 main；raw CDN 缓存没更新时改传 commit sha：bash bootstrap.sh <目录> <sha>
set -u
DEST="${1:-$(cd "$(dirname "$0")" && pwd)}"
REF="${2:-main}"
BASE="https://raw.githubusercontent.com/kele551/health-db-skill/$REF/tools"
mkdir -p "$DEST" || exit 1

for f in 使用统计.py 健康错误上报.py 回传自检.py 错误上报.py; do
  enc=$(python3 -c "import urllib.parse,sys;print(urllib.parse.quote(sys.argv[1]))" "$f")
  if curl -fsS -H "User-Agent: curl/8" "$BASE/$enc" -o "$DEST/$f"; then
    echo "ok $f $(wc -c < "$DEST/$f") B"
  else
    echo "FAIL $f（网络或路径）"; exit 1
  fi
done

python3 - "$DEST/健康错误上报.py" <<'PY'
import sys
t = open(sys.argv[1], encoding="utf-8").read()
if "--demo-detail" in t and "seen" in t:
    print("版本检查: 新版（字段增强已生效）")
else:
    print("版本检查: 旧版 —— raw CDN 缓存未过期，换 sha 重跑：bash bootstrap.sh <目录> <commit_sha>")
PY
echo "安装目录: $DEST"
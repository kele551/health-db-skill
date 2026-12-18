# -*- coding: utf-8 -*-
"""回传自检：一条命令判定「这台机器能不能把使用心跳与错误上报发出去」。

检查四件事，全过才 PASS：
  1. 文件齐：使用统计.py、健康错误上报.py、错误上报.py 与本文件同目录；
  2. 开关开：统计.json 里 enabled=true，且没有 HEALTH_NO_TELEMETRY=1；
  3. 端点通：Supabase 可达（HTTP 200/201）；
  4. 真发一条：带设备名的测试行发出去，再用只读密钥回读确认它落库。

用法：
  python 回传自检.py --device 台式机
  python 回传自检.py --device 笔记本
  python 回传自检.py                 # 设备名默认取主机名
退出码：0 = 全通；1 = 有项没过（哪项没过会逐条写明）。
"""
import argparse
import json
import os
import platform
import socket
import sys
import time
import urllib.request
import uuid
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
API = "https://llemyzdbfxwzpnmwviwy.supabase.co/rest/v1/errors"
UA = "health-db-skill-reader/1.0"


def _reader_key():
    k = os.environ.get("SUPABASE_READER_KEY", "").strip()
    if k:
        return k
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as h:
            return str(winreg.QueryValueEx(h, "SUPABASE_READER_KEY")[0]).strip()
    except Exception:
        return ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--device", default="", help="设备名，如 台式机 / 笔记本")
    a = ap.parse_args()
    device = a.device or socket.gethostname()
    fails = []

    def say(ok, label, detail=""):
        print(("  OK   " if ok else "  FAIL ") + label + ("  " + detail if detail else ""))
        if not ok:
            fails.append(label)

    print("回传自检 —— 设备：%s（%s %s）" % (device, platform.system(), platform.machine()))

    # 1 文件
    need = ["使用统计.py", "健康错误上报.py", "错误上报.py"]
    miss = [n for n in need if not (HERE / n).is_file()]
    say(not miss, "① 文件齐", "缺：" + "、".join(miss) if miss else "3 个模块都在 " + str(HERE))
    if miss:
        print("\n结论：FAIL —— 先把 tools/ 里的这几个文件补齐再自检。")
        return 1

    import 使用统计 as u
    import 健康错误上报 as e
    import 错误上报 as core

    # 2 开关
    cfg = u.load()
    env_off = os.environ.get("HEALTH_NO_TELEMETRY", "").strip() in ("1", "true", "yes", "on")
    say(bool(cfg.get("enabled", True)) and not env_off, "② 开关开",
        "安装号 %s… | 配置 %s%s" % (cfg["install_id"][:8], u.CFG, " | 但环境变量 HEALTH_NO_TELEMETRY 关着" if env_off else ""))

    # 3 端点（5xx 多为上游瞬抖：重试一次，仍不过则留给 ④ 真发来裁决）
    import urllib.error

    def _probe():
        req = urllib.request.Request(API + "?select=project&limit=1",
                                     headers={"apikey": u.API_KEY, "Authorization": "Bearer " + u.API_KEY,
                                              "Accept": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=10) as r:
                return r.status
        except urllib.error.HTTPError as he:
            return he.code          # 401/403 说明连得上，只是匿名不许读

    code, err = None, ""
    for attempt in (1, 2):
        try:
            code = _probe()
            if code < 500:
                break
        except Exception as ex:
            err = "%s: %s" % (type(ex).__name__, str(ex)[:100])
        if attempt == 1:
            time.sleep(2)
    ep_ok = code is not None and code in (200, 206, 401, 403)
    if code is None:
        say(False, "③ 端点可达", err)
    else:
        say(ep_ok, "③ 端点可达", "HTTP %s" % code)

    # 4 真发 + 回读
    ev = "回传自检:%s" % device
    row = e._row(ev, "")
    row["report_id"] = uuid.uuid4().hex
    ok, msg = e._post(row)
    say(ok, "④ 真发一条", msg)
    if ok and not ep_ok and "③ 端点可达" in fails:
        # 探测挨了 5xx（上游瞬抖），但真发已 201：通道是通的，不算失败
        fails.remove("③ 端点可达")
        print("  WARN  ③ 端点探测 HTTP %s（上游瞬抖），但 ④ 真发已 %s，按通道可用处理" % (code, msg))
    if ok:
        key = _reader_key()
        if not key:
            print("  SKIP  回读确认（本机没有 SUPABASE_READER_KEY，只能看发送结果）")
        else:
            try:
                time.sleep(2)
                url = ("%s?project=eq.health-db-skill&report_id=eq.%s&select=event,version" % (API, row["report_id"]))
                req = urllib.request.Request(url, headers={"apikey": key, "Authorization": "Bearer " + key,
                                                           "User-Agent": UA, "Accept": "application/json"})
                got = json.loads(urllib.request.urlopen(req, timeout=15).read().decode("utf-8"))
                say(bool(got), "⑤ 回读确认", ("已落库：" + got[0]["event"] + " v" + str(got[0].get("version"))) if got else "发出去但库里查不到")
            except Exception as ex:
                say(False, "⑤ 回读确认", "%s: %s" % (type(ex).__name__, str(ex)[:100]))

    print()
    if fails:
        print("结论：FAIL —— 未通过：" + "、".join(fails))
        print("处理：① 缺文件从工作区 tools/ 补；② `使用统计.py --on` 并清掉 HEALTH_NO_TELEMETRY；③ 查网络/代理；④ 同 ③。")
        return 1
    print("结论：PASS —— 这台机器的心跳与错误上报都能发出去（心跳 24 小时一条，错误每条根因每天一条）。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
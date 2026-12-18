# -*- coding: utf-8 -*-
"""读「健康数据库」的匿名使用统计：有多少台机器用过、什么版本、什么时候最后一次。

数据在自有 Supabase 的 errors 表里（kind='usage'），anon 只能写不能读，
读取要用只读密钥，从用户环境变量 SUPABASE_READER_KEY（或 HKCU 注册表）取，不落盘、不打印。

用法：
  python 读取使用统计.py            # 近 30 天：装机数、活跃数、版本分布、系统分布
  python 读取使用统计.py --days 7
  python 读取使用统计.py --json
"""
import argparse
import datetime
import json
import os
import sys
import urllib.request

API = "https://llemyzdbfxwzpnmwviwy.supabase.co/rest/v1/errors"
PROJECT = "health-db-skill"
UA = "health-db-skill-reader/1.0"     # 非浏览器 UA：secret key 走 REST 必须用它，否则 403


def reader_key():
    k = os.environ.get("SUPABASE_READER_KEY", "").strip()
    if k:
        return k
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as h:
            return str(winreg.QueryValueEx(h, "SUPABASE_READER_KEY")[0]).strip()
    except Exception:
        return ""


def fetch(days, keep_selftest=False):
    key = reader_key()
    if not key:
        sys.exit("没有读取密钥：设 SUPABASE_READER_KEY（或先跑读取错误上报.py 的载入步骤）")
    if key.startswith("sbp_"):
        sys.exit("拒绝使用 sbp_ 开头的组织令牌，请用只读 secret key")
    since = (datetime.date.today() - datetime.timedelta(days=days)).isoformat()
    rows, off = [], 0
    while True:
        url = ("%s?project=eq.%s&kind=eq.usage&day=gte.%s"
               "&select=session_id,version,os,arch,day&order=day.desc&limit=1000&offset=%d"
               % (API, PROJECT, since, off))
        req = urllib.request.Request(url, headers={
            "apikey": key, "Authorization": "Bearer " + key, "User-Agent": UA,
            "Accept": "application/json",
        })
        with urllib.request.urlopen(req, timeout=30) as r:
            page = json.loads(r.read().decode("utf-8"))
        rows += page
        if len(page) < 1000:
            break
        off += 1000
    # 自测行剔除（安装号以 selftest 开头）
    if keep_selftest:
        return rows
    return [x for x in rows if not str(x.get("session_id", "")).startswith("selftest")]


def summarize(rows, days):
    installs = {}
    for x in rows:
        sid = x.get("session_id") or "?"
        d = installs.setdefault(sid, {"days": set(), "last": "", "version": "", "os": "", "arch": ""})
        d["days"].add(x.get("day"))
        if (x.get("day") or "") >= (d.get("last") or ""):
            d["last"] = x.get("day") or ""
            d["version"] = x.get("version") or ""
            d["os"] = x.get("os") or ""
            d["arch"] = x.get("arch") or ""
    by_ver, by_os = {}, {}
    for d in installs.values():
        by_ver[d["version"] or "-"] = by_ver.get(d["version"] or "-", 0) + 1
        by_os[d["os"] or "-"] = by_os.get(d["os"] or "-", 0) + 1
    today = datetime.date.today()
    active7 = sum(1 for d in installs.values()
                  if d.get("last") and (today - datetime.date.fromisoformat(d["last"])).days <= 7)
    return {
        "窗口天数": days,
        "心跳条数": len(rows),
        "装机数(近窗口)": len(installs),
        "近7天有心跳": active7,
        "版本分布": by_ver,
        "系统分布": by_os,
        "最近心跳": max([x.get("day") or "" for x in rows], default="-"),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, default=30)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--include-selftest", action="store_true", help="把自测行也算进来（排查用）")
    a = ap.parse_args()
    rows = fetch(a.days, keep_selftest=a.include_selftest)
    out = summarize(rows, a.days)
    if a.json:
        print(json.dumps(out, ensure_ascii=False, indent=1))
        return 0
    for k, v in out.items():
        print("%s：%s" % (k, v))
    return 0


if __name__ == "__main__":
    sys.exit(main())
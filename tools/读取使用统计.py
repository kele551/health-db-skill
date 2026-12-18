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


def fetch(days, keep_selftest=False, project=""):
    key = reader_key()
    if not key:
        sys.exit("没有读取密钥：设 SUPABASE_READER_KEY（或先跑读取错误上报.py 的载入步骤）")
    if key.startswith("sbp_"):
        sys.exit("拒绝使用 sbp_ 开头的组织令牌，请用只读 secret key")
    since = (datetime.date.today() - datetime.timedelta(days=days)).isoformat()
    cond = ("project=eq.%s&" % project) if project else ""
    rows, off = [], 0
    while True:
        url = ("%s?%skind=eq.usage&day=gte.%s"
               "&select=project,session_id,version,os,arch,day&order=day.desc&limit=1000&offset=%d"
               % (API, cond, since, off))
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


def fetch_errors(days, key, project=""):
    since = (datetime.date.today() - datetime.timedelta(days=days)).isoformat()
    cond = ("project=eq.%s&" % project) if project else ""
    url = ("%s?%skind=eq.error&day=gte.%s"
           "&select=project,event,exc_type,stack_tail,version,day,fingerprint,breadcrumbs,os"
           "&order=day.desc&limit=1000"
           % (API, cond, since))
    req = urllib.request.Request(url, headers={
        "apikey": key, "Authorization": "Bearer " + key, "User-Agent": UA,
        "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))


def _brief_loc(stack, n=2):
    """把 文件:行:函数>… 缩成最后 n 段，给一行视图用。"""
    s = str(stack or "").replace("\n", " ").strip()
    if not s:
        return "-"
    parts = [p for p in s.split(">") if p.strip()]
    return ">".join(parts[-n:])[:46]


def _shape_of(crumbs):
    """breadcrumbs = 消息结构 || 环境指纹；只取前半段。"""
    c = str(crumbs or "")
    return (c.split("||")[0].strip() or "-")[:34]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, default=30)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--errors", action="store_true", help="看错误回传（按根因分组）")
    ap.add_argument("--apps", action="store_true", help="按程序看总览：谁在跑、谁在报错（全部程序）")
    ap.add_argument("--project", default="", help="只统计某个程序（留空=全部程序）")
    ap.add_argument("--include-selftest", action="store_true", help="把自测行也算进来（排查用）")
    a = ap.parse_args()
    if a.apps:
        key = reader_key()
        if not key:
            sys.exit("没有读取密钥：设 SUPABASE_READER_KEY")
        since = (datetime.date.today() - datetime.timedelta(days=a.days)).isoformat()
        url = ("%s?kind=in.(usage,error)&day=gte.%s"
               "&select=project,kind,session_id,day&order=day.desc&limit=20000" % (API, since))
        req = urllib.request.Request(url, headers={
            "apikey": key, "Authorization": "Bearer " + key, "User-Agent": UA,
            "Accept": "application/json"})
        rows = json.loads(urllib.request.urlopen(req, timeout=40).read().decode("utf-8"))
        agg = {}
        for x in rows:
            p = str(x.get("project") or "?")
            sid = str(x.get("session_id") or "")
            if not a.include_selftest and sid.startswith("selftest"):
                continue
            if a.project and p != a.project:
                continue
            g = agg.setdefault(p, {"usage": 0, "error": 0, "设备": set(), "最近": "", "错误最近": ""})
            if x.get("kind") == "usage":
                g["usage"] += 1
                g["设备"].add(sid)
            else:
                g["error"] += 1
                if (x.get("day") or "") > g["错误最近"]:
                    g["错误最近"] = x.get("day") or ""
            if (x.get("day") or "") > g["最近"]:
                g["最近"] = x.get("day") or ""
        if a.json:
            print(json.dumps({k: {"心跳": v["usage"], "装机": len(v["设备"]), "错误": v["error"],
                                  "最近": v["最近"], "错误最近": v["错误最近"]} for k, v in agg.items()},
                             ensure_ascii=False, indent=1))
            return 0
        if not agg:
            print("近 %d 天没有任何程序上报。" % a.days)
            return 0
        print("近 %d 天各程序上报总览：" % a.days)
        print("%-24s %-6s %-6s %-6s %-12s %s" % ("程序", "心跳", "装机", "错误", "最近上报", "最近错误"))
        for k, v in sorted(agg.items(), key=lambda kv: -kv[1]["usage"]):
            print("%-24s %-6d %-6d %-6d %-12s %s" % (
                k[:22], v["usage"], len(v["设备"]), v["error"], v["最近"] or "-", v["错误最近"] or "-"))
        return 0
    if a.errors:
        key = reader_key()
        if not key:
            sys.exit("没有读取密钥：设 SUPABASE_READER_KEY")
        groups = {}
        for x in fetch_errors(a.days, key):
            ev = str(x.get("event") or "?")
            base, _, tag = ev.partition("@")          # 兼容旧格式 event@函数链
            stack = x.get("stack_tail") or tag
            loc = _brief_loc(stack)
            k = (base.split(" x")[0], x.get("exc_type") or "", loc)
            g = groups.setdefault(k, {"条数": 0, "最近": "", "版本": set(), "形态": "-", "系统": set()})
            g["条数"] += 1
            g["版本"].add(x.get("version") or "-")
            if x.get("os"):
                g["系统"].add(str(x["os"]))
            if (x.get("day") or "") >= g["最近"]:
                g["最近"] = x.get("day") or ""
                g["形态"] = _shape_of(x.get("breadcrumbs"))
        if a.json:
            print(json.dumps([{"事件": k[0], "异常": k[1], "位置": k[2], **{kk: (sorted(vv) if isinstance(vv, set) else vv) for kk, vv in v.items()}} for k, v in sorted(groups.items(), key=lambda kv: -kv[1]["条数"])], ensure_ascii=False, indent=1))
            return 0
        if not groups:
            print("近 %d 天没有错误回传。" % a.days)
            return 0
        print("近 %d 天错误（按根因分组，共 %d 组）：" % (a.days, len(groups)))
        print("%-4s %-10s %-24s %-14s %-44s %s" % ("次数", "最近", "事件", "异常", "位置（文件:行:函数）", "形态"))
        for k, v in sorted(groups.items(), key=lambda kv: -kv[1]["条数"]):
            print("%-4d %-10s %-24s %-14s %-44s %s" % (
                v["条数"], v["最近"], k[0][:22], (k[1] or "-")[:12], k[2], v["形态"]))
            extra = []
            if v["版本"] - {"-", "unknown"}:
                extra.append("版本 " + ",".join(sorted(v["版本"] - {"-", "unknown"})))
            if v["系统"]:
                extra.append("系统 " + ",".join(sorted(v["系统"])))
            if extra:
                print("%-4s %-10s %s" % ("", "", "↳ " + " | ".join(extra)))
        return 0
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
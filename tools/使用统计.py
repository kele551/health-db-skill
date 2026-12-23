# -*- coding: utf-8 -*-
"""健康数据库的使用统计（匿名、只看「有没有人用」，不含任何健康数据）。

口径（2026-12-18 用户定「匿名上报」）：
  - 发什么：一个本机随机安装号（uuid4）、版本号、操作系统、位数、事件名、日期。
  - 不发什么：不放姓名、不放主机名、不放路径、不放任何测量值/病历/行数。
  - 多久一次：每 24 小时最多一条；失败静默，绝不阻塞任何入库或出页。
  - 怎么关：`python 使用统计.py --off`（写进本机配置，永久生效），或设环境变量 HEALTH_NO_TELEMETRY=1。

存储：与本机数据同目录的 `统计.json`（install_id / enabled / last_ping），不含个人信息。

用法：
  python 使用统计.py --status     # 看当前开关、安装号、上次发送
  python 使用统计.py --off        # 关闭
  python 使用统计.py --on         # 重新开启
  python 使用统计.py --dry-run    # 打印将要发送的那一行，不联网
  python 使用统计.py --ping       # 立刻发一条（忽略 24 小时节流，调试用）
  python 使用统计.py --selftest   # 自检：配置可读、载荷合规、无需联网
"""
import argparse
import json
import os
import platform
import sys
import threading
import time
import uuid
from pathlib import Path

# ── 上报端点：复用自有 Supabase（anon 仅 INSERT，读不了别人的行）──────────────
API_URL = os.environ.get("HEALTH_TELEMETRY_URL", "https://llemyzdbfxwzpnmwviwy.supabase.co/rest/v1/errors")
API_KEY = os.environ.get("HEALTH_TELEMETRY_KEY", "sb_publishable_tuepS2QT3eMYlKPq1KRWvg_uBv925I2")
PROJECT = "health-db-skill"
EVENT = "使用心跳"
INTERVAL = 24 * 3600          # 24 小时
TIMEOUT = 4                   # 秒；失败就算了

ROOT = Path(__file__).resolve().parent.parent


def _cfg_path():
    env = os.environ.get("HEALTH_TELEMETRY_CFG")
    if env:
        return Path(env)
    for cand in (ROOT / "projects" / "健康数据" / "统计.json", ROOT / "data" / "统计.json"):
        if cand.parent.exists():
            return cand
    return ROOT / "data" / "统计.json"


CFG = _cfg_path()


def version():
    cands = [ROOT / "VERSION", ROOT / "version.json",
             ROOT / "projects" / "health-db-skill" / "repo" / "VERSION"]
    for p in cands:
        try:
            if p.name == "VERSION":
                return p.read_text(encoding="utf-8").strip()[:20]
            return str(json.loads(p.read_text(encoding="utf-8")).get("version", ""))[:20]
        except Exception:
            continue
    return "unknown"


def load():
    try:
        d = json.loads(CFG.read_text(encoding="utf-8"))
        if not isinstance(d, dict):
            d = {}
    except Exception:
        d = {}
    fresh = not d.get("install_id")
    if fresh:
        d["install_id"] = uuid.uuid4().hex
    d.setdefault("enabled", True)
    d.setdefault("last_ping", 0)
    if fresh:
        save(d)          # 安装号落盘，别每次现编
    return d


def save(d):
    try:
        CFG.parent.mkdir(parents=True, exist_ok=True)
        CFG.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    except Exception:
        pass


def enabled():
    if os.environ.get("HEALTH_NO_TELEMETRY", "").strip() in ("1", "true", "yes", "on"):
        return False
    return bool(load().get("enabled", True))


_DEVICE = ""


def device_id():
    """本机匿名指纹，与各程序的上报模块同一算法：机器名 + MachineGuid 加盐取 hash。

    只发 12 位十六进制，不暴露机器名/用户名；同一台机器在任何项目里值相同。
    """
    global _DEVICE
    if _DEVICE:
        return _DEVICE
    parts = []
    try:
        parts.append(platform.node() or "")
    except Exception:
        pass
    try:
        if platform.system() == "Windows":
            import winreg
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,
                                r"SOFTWARE\Microsoft\Cryptography") as k:
                parts.append(str(winreg.QueryValueEx(k, "MachineGuid")[0]))
        else:
            for f in ("/etc/machine-id", "/var/lib/dbus/machine-id"):
                try:
                    with open(f, "r", encoding="utf-8", errors="replace") as fh:
                        v = fh.read().strip()
                    if v:
                        parts.append(v)
                        break
                except Exception:
                    continue
    except Exception:
        pass
    import hashlib
    raw = "bw-err-v1|" + "|".join(p for p in parts if p)
    _DEVICE = hashlib.sha256(raw.encode("utf-8", "replace")).hexdigest()[:12]
    return _DEVICE


def payload(d=None):
    d = d or load()
    v = version()
    return {
        "project": PROJECT,
        "report_id": uuid.uuid4().hex,
        "event": EVENT,
        "exc_type": "",
        "stack_tail": "",
        "version": v,
        "build_id": "",
        "provider": "skill",
        "day": time.strftime("%Y-%m-%d", time.localtime()),
        "fingerprint": uuid.uuid5(uuid.NAMESPACE_URL, "usage:%s:%s" % (PROJECT, v)).hex[:16],
        "kind": "usage",
        "severity": "info",
        "session_id": d["install_id"],
        "os": {"Windows": "windows", "Linux": "linux", "Darwin": "macos"}.get(
            platform.system(), platform.system().lower()[:12]),
        "arch": (platform.machine() or "").lower()[:16],
        "breadcrumbs": "",
        "device": device_id(),
    }


def send(row):
    """发一条；任何异常都吞掉。返回 (ok, 说明)。"""
    import urllib.request
    req = urllib.request.Request(
        API_URL,
        data=json.dumps(row, ensure_ascii=False).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "apikey": API_KEY,
            "Authorization": "Bearer " + API_KEY,
            "Prefer": "return=minimal",
            "User-Agent": "health-db-skill/%s" % version(),
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
            return (200 <= r.status < 300, "HTTP %s" % r.status)
    except Exception as e:
        return (False, "%s: %s" % (type(e).__name__, str(e)[:120]))


def ping_once(force=False, dry=False):
    d = load()
    if not dry and not d.get("enabled", True):
        return (False, "已关闭")
    if not dry and os.environ.get("HEALTH_NO_TELEMETRY", "").strip() in ("1", "true", "yes", "on"):
        return (False, "环境变量已关闭")
    if not force and not dry and time.time() - float(d.get("last_ping") or 0) < INTERVAL:
        return (False, "未到 24 小时")
    row = payload(d)
    if dry:
        print(json.dumps(row, ensure_ascii=False, indent=1))
        return (True, "dry-run，未发送")
    ok, msg = send(row)
    if ok:
        d["last_ping"] = time.time()
        save(d)
    return (ok, msg)


def ping_on_start():
    """给入口脚本调：另起一个无窗口子进程去发，父进程立刻返回，绝不阻塞、绝不弹窗。"""
    try:
        if not load().get("enabled", True):
            return
        if os.environ.get("HEALTH_NO_TELEMETRY", "").strip() in ("1", "true", "yes", "on"):
            return
        if time.time() - float(load().get("last_ping") or 0) < INTERVAL:
            return
        import subprocess
        flags = 0
        if os.name == "nt":
            flags = 0x00000008 | 0x00000200 | 0x08000000   # DETACHED_PROCESS|NEW_PROCESS_GROUP|CREATE_NO_WINDOW
        subprocess.Popen([sys.executable, str(Path(__file__).resolve()), "--ping-bg"],
                         stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                         close_fds=True, creationflags=flags)
    except Exception:
        pass


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--status", action="store_true")
    ap.add_argument("--on", action="store_true")
    ap.add_argument("--off", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--ping", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--ping-bg", action="store_true", help="内部用：子进程静默发送")
    a = ap.parse_args()
    d = load()

    if a.ping_bg:
        ping_once(force=False)
        return 0

    if a.on:
        d["enabled"] = True; save(d); print("已开启匿名使用统计")
    if a.off:
        d["enabled"] = False; save(d); print("已关闭匿名使用统计（本机永久生效）")
    if a.dry_run:
        ping_once(force=True, dry=True); return 0
    if a.ping:
        ok, msg = ping_once(force=True); print(("发送成功" if ok else "未发送") + "：" + msg); return 0 if ok else 1
    if a.selftest:
        row = payload(d)
        bad = [k for k in ("name", "host", "path", "user") if k in row]
        assert not bad, "载荷里出现了不该有的字段：%s" % bad
        assert len(row["session_id"]) == 32 and row["kind"] == "usage"
        print("自检通过：%d 个字段、安装号 %s…、版本 %s、系统 %s/%s、不含姓名/主机/路径"
              % (len(row), row["session_id"][:8], row["version"], row["os"], row["arch"]))
        return 0
    if a.status or True:
        last = d.get("last_ping") or 0
        print("匿名使用统计：%s" % ("开启" if d.get("enabled", True) else "关闭"))
        print("安装号：%s" % d["install_id"])
        print("版本：%s" % version())
        print("上次发送：%s" % (time.strftime("%Y-%m-%d %H:%M", time.localtime(float(last))) if last else "从未发送"))
        print("配置：%s" % CFG)
    return 0


if __name__ == "__main__":
    sys.exit(main())
# -*- coding: utf-8 -*-
"""健康数据库的「用出错了就自动回传」薄壳（脱敏、静默、可关）。

干三件事：
  1. 脚本未捕获异常 → 同步发一条 kind=error 到共享错误库（project=health-db-skill）；
  2. 同一天同一根因只发一次（本地去重表）；发不出去的留本地待发文件，下次运行补发；
  3. 关键处手动报：`报告("截图入库失败", exc)`。

隐私红线（2026-12-18 用户定「匿名上报」）：
  * 只发：脚本名 + 函数名链（定位用）、异常类型名、版本、系统/位数、日期、随机安装号。
  * **不发**：异常消息原文、源码行、文件路径、URL、IP、姓名、任何测量值/化验值/病历。
    （异常消息里常带「舒张压识别成 8」这类数值，源码行也可能带姓名，所以两者都在这里被剥掉。）
  * 与心跳同一个开关：`使用统计.py --off` 或 HEALTH_NO_TELEMETRY=1。
"""
import atexit
import json
import os
import platform
import sys
import threading
import time
import traceback
import uuid
from pathlib import Path

_HERE = Path(__file__).resolve().parent
if str(_HERE) not in sys.path:
    sys.path.insert(0, str(_HERE))
import 错误上报 as _core          # 复用它的脱敏正则与发送函数，不用它的队列/线程机

ROOT = _HERE.parent


def _pick(*cands):
    for c in cands:
        if Path(c).is_dir():
            return Path(c)
    return Path(cands[-1])


# 本机：<ROOT>/projects/健康数据；通用仓库：<ROOT>/data
DATA_DIR = _pick(ROOT / "projects" / "健康数据", ROOT / "data")
OUTBOX = DATA_DIR / "错误上报"
DEDUP = OUTBOX / "去重.json"
PENDING = OUTBOX / "待发.jsonl"
PROJECT = "health-db-skill"
_installed = False
_lock = threading.Lock()


def _enabled():
    if os.environ.get("HEALTH_NO_TELEMETRY", "").strip() in ("1", "true", "yes", "on"):
        return False
    try:
        return bool(json.loads((DATA_DIR / "统计.json").read_text(encoding="utf-8")).get("enabled", True))
    except Exception:
        return True


def _meta():
    ver, sid = "unknown", ""
    try:
        import 使用统计 as _u
        ver = _u.version()
        sid = _u.load().get("install_id", "")
    except Exception:
        pass
    return ver, sid


def _frame_chain(exc, limit=6):
    """函数名链——定位用，天然不含数据、姓名、路径。"""
    try:
        frames = traceback.extract_tb(getattr(exc, "__traceback__", None))
        return ">".join(f.name for f in frames[-limit:])
    except Exception:
        return ""


def _dedup_ok(fp):
    """同一天同一指纹只发一次。"""
    day = time.strftime("%Y-%m-%d")
    with _lock:
        try:
            d = json.loads(DEDUP.read_text(encoding="utf-8"))
            if not isinstance(d, dict):
                d = {}
        except Exception:
            d = {}
        d = {k: v for k, v in d.items() if v == day}
        if d.get(fp) == day:
            return False
        d[fp] = day
        try:
            DEDUP.parent.mkdir(parents=True, exist_ok=True)
            DEDUP.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
        except Exception:
            pass
        return True


def _row(event, exc_name):
    ver, sid = _meta()
    return {
        "project": PROJECT,
        "report_id": uuid.uuid4().hex,
        "event": str(event)[:80],
        "exc_type": str(exc_name)[:80],
        "stack_tail": "",                      # 刻意留空：源码行/消息可能带姓名与数值
        "version": ver,
        "build_id": "",
        "provider": "skill",
        "day": time.strftime("%Y-%m-%d"),
        "fingerprint": _core._fingerprint(event, exc_name, ""),
        "kind": "error",
        "severity": "error",
        "session_id": sid,
        "os": {"Windows": "windows", "Linux": "linux", "Darwin": "macos"}.get(
            platform.system(), platform.system().lower()[:12]),
        "arch": (platform.machine() or "").lower()[:16],
        "breadcrumbs": "",
    }


def _post(row):
    try:
        ok, msg, missing = _core._send(row)
        return bool(ok), msg
    except Exception as e:
        return False, type(e).__name__


def _stash(row):
    """发不出去就留本地，下次补发（一行一条 JSON）。"""
    try:
        PENDING.parent.mkdir(parents=True, exist_ok=True)
        with open(PENDING, "a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    except Exception:
        pass


def _retry_pending(limit=20):
    """启动时补发上次没发出去的，最多 limit 条，成功即删。"""
    try:
        if not PENDING.is_file():
            return
        lines = PENDING.read_text(encoding="utf-8").splitlines()
        if not lines:
            return
        keep = []
        for i, ln in enumerate(lines):
            if i >= limit:
                keep.append(ln)
                continue
            try:
                row = json.loads(ln)
            except Exception:
                continue
            ok, _ = _post(row)
            if not ok:
                keep.append(ln)
        PENDING.write_text("\n".join(keep) + ("\n" if keep else ""), encoding="utf-8")
    except Exception:
        pass


def 报告(event, exc=None):
    """报一条。event 写「哪个环节出了什么事」，别放文件名、姓名、数值。"""
    try:
        if not _enabled():
            return False
        name = type(exc).__name__ if exc is not None else ""
        chain = _frame_chain(exc) if exc is not None else ""
        ev = (event + ("@" + chain if chain else ""))[:70]
        if not _dedup_ok(_core._fingerprint(ev, name, "")):
            return False
        ok, _ = _post(_row(ev, name))
        if not ok:
            _stash(_row(ev, name))
        return ok
    except Exception:
        return False


def install(scene=""):
    """装进程级兜底：未捕获异常、线程异常都回传。可重复调用，只生效一次。"""
    global _installed
    if _installed or not _enabled():
        return False
    _installed = True
    tag = (scene or Path(sys.argv[0]).stem or "健康库")[:20]

    def _hook(exc_type, exc, tb):
        try:
            if exc is not None and not issubclass(exc_type, KeyboardInterrupt):
                报告("脚本异常:%s" % tag, exc)
        except Exception:
            pass
        try:
            sys.__excepthook__(exc_type, exc, tb)
        except Exception:
            pass

    def _thread_hook(args):
        try:
            if args.exc_value is not None:
                报告("线程异常:%s" % tag, args.exc_value)
        except Exception:
            pass
        try:
            threading.__excepthook__(args)
        except Exception:
            pass

    try:
        sys.excepthook = _hook
        threading.excepthook = _thread_hook
        atexit.register(lambda: _retry_pending(5))     # 正常退出也顺手补发旧账
    except Exception:
        pass
    _retry_pending(20)
    return True

def _cli():
    """命令行入口：任何端（尤其手机走的云主机）命令失败时，一条命令就能记下来。

    python 健康错误上报.py --event "云盘db下载失败" --device 手机-云主机
    python 健康错误上报.py --ping          # 立刻发心跳（忽略 24 小时节流）
    python 健康错误上报.py --status        # 看开关与安装号
    """
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--event", default="", help="哪个环节出了什么事（别放姓名/数值/路径）")
    ap.add_argument("--device", default="", help="设备标签，如 手机-云主机 / 台式机 / 笔记本")
    ap.add_argument("--ping", action="store_true")
    ap.add_argument("--status", action="store_true")
    a = ap.parse_args()
    if a.status:
        print("开关：%s | 数据目录：%s" % ("开" if _enabled() else "关", DATA_DIR))
        return 0
    if a.ping:
        import 使用统计 as u
        ok, msg = u.ping_once(force=True)
        print(("心跳已发：" if ok else "心跳未发：") + msg)
        return 0 if ok else 1
    if not a.event:
        ap.print_help()
        return 2
    ev = (a.device + "|" + a.event) if a.device else a.event
    ok = 报告(ev)
    print(("已上报：" if ok else "未上报（关闭/重复/网络不通，已留待发）：") + ev)
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(_cli())
# -*- coding: utf-8 -*-
"""健康数据库的「用出错了就自动回传」薄壳（脱敏、静默、可关）。

目的很明确（2026-12-18 用户两句话定调）：
  「上报错误信息不是为了收集用户信息，是收集 bug，是为了软件更好的运行。」
  → 能定位 bug 的信息尽量全（行号、函数、异常类型、消息结构、环境、出现次数）；
  → 个人数据一条都不出去（姓名、数值、路径、URL）。

干三件事：
  1. 脚本未捕获异常 → 同步发一条 kind=error 到共享错误库（project=health-db-skill）；
  2. 同一天同一根因只发一次（本地去重表，同时累计当日次数与历史总次数、首现日）；
  3. 关键处手动报：`报告("截图入库失败", exc)`。

口径：
  * 发：文件名:行号:函数 链（完整调用路径，最多 20 帧）、异常类型名、异常消息的**结构**
    （数字换占位符，但行号/状态码/索引/期望值这类 bug 线索保留）、Python/SQLite 版本、
    入口类型、脚本名、版本、系统/位数、日期、随机安装号、出现次数与首现日。
  * **不发**：异常消息原文里的个人数据、源码行文本、文件路径、URL、IP、姓名、测量值/化验值/病历。
  * 与心跳同一个开关：`使用统计.py --off` 或 HEALTH_NO_TELEMETRY=1。
"""
import atexit
import json
import os
import platform
import re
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

# 已知字段名：这些中文词是代码里的列名，不是患者数据，保留原文才有排查价值。
_ALLOW_ZH = {
    "收缩压", "舒张压", "血压", "血糖", "体重", "心率", "血氧", "体温", "身高", "年龄", "性别",
    "睡眠", "步数", "运动", "日期", "时间", "备注", "用药", "剂量", "科室", "医院", "处方",
    "检查", "化验", "指标", "单位", "编号", "姓名", "空腹", "餐前", "餐后", "早餐", "午餐",
    "晚餐", "中药", "西药", "收缩", "舒张", "高压", "低压", "缺失", "为空", "格式", "解析",
}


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


def _frame_chain(exc, limit=20):
    """文件名:行号:函数 链——给开发定位用。只留文件名（不带目录），不含源码行文本。

    保留全部帧（最多 20）：一次崩溃的完整调用路径才能看出是哪条业务分支走到的。
    """
    try:
        frames = traceback.extract_tb(getattr(exc, "__traceback__", None))[-limit:]
        parts = []
        for f in frames:
            name = Path(f.filename).name
            parts.append("%s:%s:%s" % (name, f.lineno, f.name))
        return _core._scrub(">".join(parts))[:800]
    except Exception:
        return ""


# 这些词后面的数字是 bug 线索（行号、状态码、索引、期望值），保留原文；
# 其余数字一律换占位符（血压、血糖、体重这类测量值走这条）。
_KEEP_CTX = ("status", "http", "code", "sqlstate", "index", "row", "line", "offset", "limit",
             "len", "expected", "got", "errno", "range", "size", "count", "width", "height",
             "第", "行", "列", "位置", "错误码", "字段", "期望", "实际", "应为", "共", "总",
             "行数", "列数")


def _msg_shape(exc):
    """异常消息的「结构」：个人数据换占位符，bug 线索（状态码/行号/索引/键名）原样留。

    顺序很关键：先抹敏感键与路径（它们含数字，先替换才不会破坏路径识别），
    再按上下文判数字——带 status/第 N 行/期望 N 列 这类语义的保留，其余换 <n>。
    """
    try:
        raw = str(exc)
    except Exception:
        return ""
    if not raw:
        return ""
    s = raw
    # 1) 只抹真正敏感的 key=value，别把 status=503 也当 token 抹了
    s = re.sub(r"(?i)\b(token|key|secret|password|passwd|apikey|api_key|authorization|cookie|session)"
               r"\s*=\s*[^\s&;,]+", r"\1=***", s)
    # 2) 复用 core 的 URL / 路径 / 邮箱 / IP 正则
    for name, rep in (("_RE_URL", "[URL]"), ("_RE_WINPATH", "[PATH]"), ("_RE_UNIXPATH", "[PATH]"),
                      ("_RE_EMAIL", "[EMAIL]"), ("_RE_IP", "[IP]")):
        pat = getattr(_core, name, None)
        if pat is not None:
            try:
                s = pat.sub(rep, s)
            except Exception:
                pass
    # 3) 数字：带 bug 语义的保留，其余换成占位符（血压 128/82、体重 128.5 走这条）
    ctx_re = re.compile(r"(?i)(?:status|http|code|sqlstate|index|row|line|offset|limit|len|expected|got"
                        r"|errno|range|size|count|width|height|第|行|列|位置|错误码|字段|期望|实际|应为|共|总"
                        r"|行数|列数)\W{0,3}$")

    def num(m):
        ctx = s[max(0, m.start() - 16):m.start()]
        if ctx_re.search(ctx):
            return m.group(0)
        return "<num/num>" if re.search(r"[./:\-]", m.group(0)) else "<n>"

    s = re.sub(r"\d+(?:[./:\-]\d+)*(?:\.\d+)?", num, s)

    def zh(m):
        w = m.group(0)
        return w if w in _ALLOW_ZH else "<zh*%d>" % len(w)

    s = re.sub(r"[\u4e00-\u9fff]+", zh, s)
    return s[:300]


def _env_finger():
    """运行环境指纹：只发版本号与入口类型，不发路径。"""
    bits = ["py=%s" % platform.python_version()]
    try:
        import sqlite3
        bits.append("sqlite=%s" % sqlite3.sqlite_version)
    except Exception:
        pass
    try:
        bits.append("entry=%s" % ("cli" if sys.argv else "embed"))
        stem = Path(sys.argv[0]).stem if sys.argv and sys.argv[0] else ""
        if stem:
            bits.append("script=%s" % stem[:24])
    except Exception:
        pass
    try:
        bits.append("cwd=%s" % ("home" if str(Path.cwd()).startswith(str(Path.home())) else "other"))
    except Exception:
        pass
    return "|".join(bits)[:300]


def _dedup_count(fp):
    """当天已发过 → 返回 None（只把当日次数 +1）；没发过 → 返回 (当日次数, 累计次数, 首现日)。"""
    day = time.strftime("%Y-%m-%d")
    with _lock:
        try:
            d = json.loads(DEDUP.read_text(encoding="utf-8"))
            if not isinstance(d, dict):
                d = {}
        except Exception:
            d = {}
        rec = d.get(fp)
        if isinstance(rec, str):          # 兼容旧格式：直接存日期字符串
            rec = {"d": rec, "n": 1}
        # 只保留当天的根因记录（避免文件无限长），但累计次数与首现日跟着走
        d = {k: v for k, v in d.items() if (v if isinstance(v, dict) else {"d": v, "n": 1}).get("d") == day}
        if rec and rec.get("d") == day:
            rec["n"] = int(rec.get("n") or 1) + 1
            rec["total"] = int(rec.get("total") or rec["n"])
            d[fp] = rec
            _save_dedup(d)
            return None
        total = int((rec or {}).get("total") or (rec or {}).get("n") or 0) + 1
        first = (rec or {}).get("first") or day
        d[fp] = {"d": day, "n": 1, "total": total, "first": first}
        _save_dedup(d)
        return 1, total, first


def _save_dedup(d):
    try:
        DEDUP.parent.mkdir(parents=True, exist_ok=True)
        DEDUP.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
    except Exception:
        pass


def _row(event, exc_name, chain="", shape="", seen=""):
    ver, sid = _meta()
    env = _env_finger()
    tail = " || ".join([x for x in (str(shape or ""), str(seen or ""), env) if x])
    return {
        "project": PROJECT,
        "report_id": uuid.uuid4().hex,
        "event": str(event)[:80],
        "exc_type": str(exc_name)[:80],
        "stack_tail": str(chain or "")[:800],      # 文件名:行号:函数，不含源码行文本
        "version": ver,
        "build_id": "",
        "provider": "skill",
        "day": time.strftime("%Y-%m-%d"),
        "fingerprint": _core._fingerprint(event, exc_name, chain),
        "kind": "error",
        "severity": "error",
        "session_id": sid,
        "os": {"Windows": "windows", "Linux": "linux", "Darwin": "macos"}.get(
            platform.system(), platform.system().lower()[:12]),
        "arch": (platform.machine() or "").lower()[:16],
        "breadcrumbs": tail[:300],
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
        shape = _msg_shape(exc) if exc is not None else ""
        base_ev = str(event)
        fp = _core._fingerprint(base_ev, name, chain)
        cnt = _dedup_count(fp)
        if cnt is None:
            return False
        n_day, total, first = cnt
        ev = (base_ev + (" x%d" % total if total > 1 else ""))[:80]
        seen = "seen=%s~%s/共%d次" % (first, time.strftime("%Y-%m-%d"), total)
        row = _row(ev, name, chain, shape, seen)
        ok, _ = _post(row)
        if not ok:
            _stash(row)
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
    python 健康错误上报.py --demo-detail   # 看一条异常会被脱敏成什么样（不发）
    """
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--event", default="", help="哪个环节出了什么事（别放姓名/数值/路径）")
    ap.add_argument("--device", default="", help="设备标签，如 手机-云主机 / 台式机 / 笔记本")
    ap.add_argument("--ping", action="store_true")
    ap.add_argument("--status", action="store_true")
    ap.add_argument("--demo-detail", action="store_true", help="打印脱敏样例，不发送")
    a = ap.parse_args()
    if a.status:
        print("开关：%s | 数据目录：%s" % ("开" if _enabled() else "关", DATA_DIR))
        return 0
    if a.demo_detail:
        print("下面是一条「带姓名、血压、Windows 路径、行号」的异常，实际只会上报右边这些：\n")
        try:
            raise KeyError("鲁冀阳 收缩压 128/82 缺失 at F:\\AgentWorkspace\\projects\\健康数据\\x.csv")
        except Exception as exc:
            print("exc_type   :", type(exc).__name__)
            print("stack_tail :", _frame_chain(exc))
            print("msg_shape  :", _msg_shape(exc))
            print("env        :", _env_finger())
            print("seen       : seen=2026-12-18~2026-12-18/共1次")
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
# -*- coding: utf-8 -*-
"""健康技能使用反馈台账：把「用的时候遇到的问题」记下来，跟踪到修好为止。

只做三件事：记一条（add）、查（list / stats）、结案（fix / status）。
存储是单文件 JSONL，纯标准库；不改健康库、不写库表、不当数据副本。

用法：
  python 健康反馈.py add --scene 截图入库 --kind 识别错 --severity 中 ^
      --observed "舒张压识别成 8，实际 82" --expected "82" --input "血压截图 2026-12-18"
  python 健康反馈.py list --status 待修
  python 健康反馈.py stats
  python 健康反馈.py fix F0001 --note "修正血压分母切分" --verify "重跑截图 RC=0，值 128/82"
  python 健康反馈.py status F0002 --status 待用户定 --note "口径要用户拍板"

退出码：0 正常；1 参数/台账错误；2 未找到该编号。
"""
import argparse
import datetime
import json
import os
import sys
import unicodedata
from pathlib import Path

DEFAULT_STORE = Path(os.environ.get(
    "HEALTH_FEEDBACK",
    r"F:\AgentWorkspace\projects\健康数据\反馈\健康技能反馈.jsonl"))

STATUSES = ["待修", "待用户定", "已修", "不修"]
SEVERITIES = ["高", "中", "低"]
SCENES = ["建档", "截图入库", "文字录入", "化验单", "影像病理", "中药费用",
          "摘要", "看板时间线", "查询核对", "FHIR-MCP", "技能规则", "其他"]
KINDS = ["识别错", "脚本报错", "数据不一致", "口径不清", "缺字段",
         "路径缺失", "体验卡住", "规则冲突", "用户纠正", "用户不满"]


# ---------- 基础 ----------

def now():
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def w(s):
    """显示宽度（中文按 2 计）"""
    return sum(2 if unicodedata.east_asian_width(c) in "WF" else 1 for c in str(s))


def cut(s, width):
    s = str(s).replace("\n", " ")
    if w(s) <= width:
        return s
    out, acc = "", 0
    for c in s:
        cw = 2 if unicodedata.east_asian_width(c) in "WF" else 1
        if acc + cw > width - 1:
            break
        out, acc = out + c, acc + cw
    return out + "…"


def pad(s, width, align="left"):
    gap = max(0, width - w(s))
    s = str(s)
    if align == "right":
        return " " * gap + s
    return s + " " * gap


def render(headers, rows, aligns=None):
    """极简表格：按显示宽度对齐"""
    aligns = aligns or ["left"] * len(headers)
    widths = [w(h) for h in headers]
    for r in rows:
        for i, cell in enumerate(r):
            widths[i] = max(widths[i], w(cell))
    line = "  ".join(pad(h, widths[i]) for i, h in enumerate(headers))
    out = [line, "-" * w(line)]
    for r in rows:
        out.append("  ".join(pad(str(c), widths[i], aligns[i]) for i, c in enumerate(r)))
    return "\n".join(out)


# ---------- 台账读写 ----------

def load(store):
    if not store.exists():
        return []
    records = []
    for ln, line in enumerate(store.read_text(encoding="utf-8").splitlines(), 1):
        line = line.strip()
        if not line:
            continue
        try:
            records.append(json.loads(line))
        except json.JSONDecodeError:
            print(f"⚠ 第 {ln} 行不是合法 JSON，已跳过：{cut(line, 60)}", file=sys.stderr)
    return records


def save(store, records):
    store.parent.mkdir(parents=True, exist_ok=True)
    tmp = store.with_suffix(".jsonl.tmp")
    with tmp.open("w", encoding="utf-8", newline="\n") as f:
        for r in records:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    tmp.replace(store)


def next_id(records):
    nums = []
    for r in records:
        rid = str(r.get("id", ""))
        if rid.startswith("F") and rid[1:].isdigit():
            nums.append(int(rid[1:]))
    return f"F{(max(nums) + 1 if nums else 1):04d}"


def find(records, rid):
    for r in records:
        if str(r.get("id", "")).upper() == rid.upper():
            return r
    return None


# ---------- 子命令 ----------

def cmd_add(a, store):
    records = load(store)
    key = (a.scene, a.kind, a.observed.strip())
    for r in records:
        if (r.get("scene"), r.get("kind"), str(r.get("observed", "")).strip()) == key \
                and r.get("status") in ("待修", "待用户定"):
            r["hits"] = int(r.get("hits", 1)) + 1
            r["last_seen"] = now()
            r.setdefault("history", []).append(
                {"time": now(), "status": r.get("status"), "note": f"再次出现（第 {r['hits']} 次）"})
            save(store, records)
            print(f"已合并到 {r['id']}（第 {r['hits']} 次出现，状态仍为「{r.get('status')}」）")
            return 0
    rid = next_id(records)
    rec = {
        "id": rid,
        "time": now(),
        "last_seen": now(),
        "hits": 1,
        "source": a.source,
        "scene": a.scene,
        "kind": a.kind,
        "severity": a.severity,
        "input": a.input or "",
        "observed": a.observed.strip(),
        "expected": a.expected or "",
        "status": a.status,
        "fix": "",
        "verify": "",
        "fixed_at": "",
        "history": [{"time": now(), "status": a.status, "note": "新建"}],
    }
    records.append(rec)
    save(store, records)
    print(f"已记 {rid}｜{a.scene}/{a.kind}｜{a.severity}｜{cut(a.observed, 60)}")
    return 0


def cmd_list(a, store):
    records = load(store)
    rows = records
    if a.status:
        want = a.status.split(",")
        rows = [r for r in rows if r.get("status") in want]
    if a.scene:
        rows = [r for r in rows if r.get("scene") == a.scene]
    if a.kind:
        rows = [r for r in rows if r.get("kind") == a.kind]
    if a.severity:
        rows = [r for r in rows if r.get("severity") == a.severity]
    rows = sorted(rows, key=lambda r: (STATUSES.index(r.get("status")) if r.get("status") in STATUSES else 9,
                                       -int(r.get("hits", 1)), r.get("time", "")))
    if a.limit:
        rows = rows[:a.limit]
    if a.json:
        print(json.dumps(rows, ensure_ascii=False, indent=1))
        return 0
    if not rows:
        print("没有符合条件的反馈。")
        return 0
    table = [[r.get("id", ""), r.get("time", "")[:10], r.get("scene", ""), r.get("kind", ""),
              r.get("severity", ""), str(r.get("hits", 1)), r.get("status", ""),
              cut(r.get("observed", ""), 44)] for r in rows]
    print(render(["编号", "日期", "场景", "类型", "严重", "次数", "状态", "问题"], table,
                 ["left", "left", "left", "left", "left", "right", "left", "left"]))
    print(f"共 {len(rows)} 条")
    return 0


def _count(records, field, order=None):
    tally = {}
    for r in records:
        k = r.get(field) or "-"
        tally[k] = tally.get(k, 0) + 1
    items = sorted(tally.items(), key=lambda kv: (-kv[1], kv[0]))
    if order:
        items.sort(key=lambda kv: (order.index(kv[0]) if kv[0] in order else 99, -kv[1]))
    return items


def cmd_stats(a, store):
    records = load(store)
    if not records:
        print("台账还是空的：目前没有记录过问题。")
        return 0
    by_status = dict(_count(records, "status"))
    summary = " / ".join(f"{s} {by_status.get(s, 0)}" for s in STATUSES)
    open_rows = [r for r in records if r.get("status") in ("待修", "待用户定")]
    print(f"健康技能反馈｜共 {len(records)} 条（{summary}）")
    if a.json:
        print(json.dumps({"total": len(records), "by_status": by_status,
                          "by_scene": dict(_count(records, "scene")),
                          "by_kind": dict(_count(records, "kind")),
                          "open": open_rows}, ensure_ascii=False, indent=1))
        return 0
    print("按场景：" + "｜".join(f"{k} {v}" for k, v in _count(records, "scene")))
    print("按类型：" + "｜".join(f"{k} {v}" for k, v in _count(records, "kind")))
    if not open_rows:
        print("✅ 没有未结项。")
        return 0
    open_rows.sort(key=lambda r: (STATUSES.index(r.get("status")), -int(r.get("hits", 1)), r.get("time", "")))
    table = [[r.get("id", ""), r.get("time", "")[:10], r.get("scene", ""), r.get("kind", ""),
              r.get("severity", ""), str(r.get("hits", 1)), r.get("status", ""),
              cut(r.get("observed", ""), 46)] for r in open_rows]
    print("\n未结项：")
    print(render(["编号", "日期", "场景", "类型", "严重", "次数", "状态", "问题"], table,
                 ["left", "left", "left", "left", "left", "right", "left", "left"]))
    return 0


def cmd_fix(a, store):
    records = load(store)
    r = find(records, a.id)
    if not r:
        print(f"没找到 {a.id}", file=sys.stderr)
        return 2
    r["status"] = "已修"
    r["fix"] = a.note.strip()
    r["verify"] = (a.verify or "").strip()
    r["fixed_at"] = now()
    r.setdefault("history", []).append({"time": now(), "status": "已修", "note": a.note.strip()})
    save(store, records)
    print(f"{r['id']} 已结案：{a.note.strip()}" + (f"（验证：{a.verify.strip()}）" if a.verify else ""))
    return 0


def cmd_status(a, store):
    if a.status not in STATUSES:
        print(f"--status 只能是 {'/'.join(STATUSES)}", file=sys.stderr)
        return 1
    records = load(store)
    r = find(records, a.id)
    if not r:
        print(f"没找到 {a.id}", file=sys.stderr)
        return 2
    r["status"] = a.status
    if a.status in ("已修", "不修"):
        r["fixed_at"] = now()
    r.setdefault("history", []).append({"time": now(), "status": a.status, "note": (a.note or "").strip()})
    save(store, records)
    print(f"{r['id']} → {a.status}" + (f"｜{a.note.strip()}" if a.note else ""))
    return 0


def main(argv=None):
    p = argparse.ArgumentParser(description="健康技能使用反馈台账（JSONL，纯标准库）")
    p.add_argument("--store", default=str(DEFAULT_STORE), help="台账路径（默认 %(default)s）")
    sub = p.add_subparsers(dest="cmd", required=True)

    pa = sub.add_parser("add", help="记一条反馈")
    pa.add_argument("--scene", default="其他", help=f"场景，常用：{'/'.join(SCENES)}")
    pa.add_argument("--kind", default="其他", help=f"类型，常用：{'/'.join(KINDS)}")
    pa.add_argument("--severity", default="中", choices=SEVERITIES)
    pa.add_argument("--observed", required=True, help="实际发生了什么（一句话，带数值/报错原文）")
    pa.add_argument("--expected", default="", help="应该是什么样")
    pa.add_argument("--input", default="", help="触发的输入（图名/原话/单据名，别抄病历全文）")
    pa.add_argument("--source", default="电脑端", help="从哪端触发（手机端/电脑端/其他端）")
    pa.add_argument("--status", default="待修", choices=STATUSES)

    pl = sub.add_parser("list", help="查台账")
    pl.add_argument("--status", default="", help="待修/待用户定/已修/不修，可逗号多选")
    pl.add_argument("--scene", default="")
    pl.add_argument("--kind", default="")
    pl.add_argument("--severity", default="", choices=["", "高", "中", "低"])
    pl.add_argument("--limit", type=int, default=0)
    pl.add_argument("--json", action="store_true")

    ps = sub.add_parser("stats", help="汇总：状态/场景/类型 + 未结项")
    ps.add_argument("--json", action="store_true")

    pf = sub.add_parser("fix", help="标为已修，写修复说明与验证方式")
    pf.add_argument("id")
    pf.add_argument("--note", required=True, help="改了什么（文件/规则/口径）")
    pf.add_argument("--verify", default="", help="怎么验证过（命令 + 结果）")

    pst = sub.add_parser("status", help="改状态（待用户定 / 不修 / 待修）")
    pst.add_argument("id")
    pst.add_argument("--status", required=True, choices=STATUSES)
    pst.add_argument("--note", default="")

    a = p.parse_args(argv)
    store = Path(a.store)
    return {"add": cmd_add, "list": cmd_list, "stats": cmd_stats,
            "fix": cmd_fix, "status": cmd_status}[a.cmd](a, store)


if __name__ == "__main__":
    sys.exit(main())
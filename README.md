<div align="center">
<img src="docs/icon.png" alt="health-db 个人健康数据库" height="120" width="120">

<h1>health-db · 个人健康数据库技能</h1>

  <p>🔗 我的其他工具：<a href="https://kele551-apps.pages.dev/">工具合集</a> · <a href="https://github.com/kele551">作者主页</a></p>

<p>把散落在手机截图、化验单、处方里的健康数据，收进一个属于你自己的 SQLite 文件，<br>再变成能给医生看的离线看板与周报。数据不出本机。</p>

<a href="https://github.com/kele551/health-db-skill/releases"><img alt="Downloads" src="https://img.shields.io/github/downloads/kele551/health-db-skill/total?style=flat-square&label=downloads&color=blue" height="30"></a>
<a href="https://github.com/kele551/health-db-skill"><img alt="浏览量" src="https://hits.sh/github.com/kele551/health-db-skill.svg?label=%E6%B5%8F%E8%A7%88%E9%87%8F&color=2563eb&style=flat-square" height="30"></a>

<a href="https://github.com/kele551/health-db-skill/blob/main/LICENSE"><img alt="License" src="https://img.shields.io/badge/license-MIT-blue?style=flat-square"></a>
<img alt="Platform" src="https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-blue?style=flat-square">
<img alt="Version" src="https://img.shields.io/badge/%E7%89%88%E6%9C%AC-v1.1.1-blue?style=flat-square&labelColor=3d4552">
<img alt="Last Commit" src="https://img.shields.io/github/last-commit/kele551/health-db-skill?style=flat-square&label=last%20commit&color=blue">

<a href="https://github.com/kele551/health-db-skill/stargazers"><img alt="GitHub Star" src="https://img.shields.io/github/stars/kele551/health-db-skill?style=flat-square&logo=github&label=GitHub%20Star&color=gold"></a>
<a href="https://github.com/kele551/health-db-skill/network/members"><img alt="GitHub Fork" src="https://img.shields.io/github/forks/kele551/health-db-skill?style=flat-square&label=GitHub%20Fork&color=blue"></a>
<a href="https://github.com/kele551"><img alt="Follow Author" src="https://img.shields.io/github/followers/kele551?style=flat-square&logo=github&label=follow%20author&color=blue"></a>

<img alt="Category" src="https://img.shields.io/badge/%E5%88%86%E7%B1%BB-%E5%81%A5%E5%BA%B7%E6%95%B0%E6%8D%AE-blue?style=flat-square&labelColor=3d4552">
<img alt="Form" src="https://img.shields.io/badge/%E5%BD%A2%E6%80%81-%E5%BC%80%E6%BA%90%E6%8A%80%E8%83%BD%E5%8C%85-blue?style=flat-square&labelColor=3d4552">
<img alt="Free" src="https://img.shields.io/badge/%E8%B4%B9%E7%94%A8-%E5%85%8D%E8%B4%B9%E6%97%A0%E5%B9%BF%E5%91%8A-brightgreen?style=flat-square&labelColor=3d4552">
<img alt="No Tracking" src="https://img.shields.io/badge/%E7%94%A8%E6%88%B7%E6%95%B0%E6%8D%AE-%E4%B8%8D%E9%87%87%E9%9B%86%E4%B8%8D%E4%B8%8A%E4%BC%A0-green?style=flat-square&labelColor=3d4552">

<a href="https://github.com/kele551/health-db-skill/releases"><img alt="Download from GitHub" src="https://img.shields.io/badge/%F0%9F%93%A5%20%E4%B8%8B%E8%BD%BD-GitHub%E5%8F%91%E8%A1%8C-c71d24?style=flat-square&labelColor=3d4552&logo=github&logoColor=white"></a>
<a href="https://github.com/kele551/health-db-skill"><img alt="GitHub source" src="https://img.shields.io/badge/%F0%9F%90%99%20%E6%BA%90%E7%A0%81-GitHub%E4%B8%BB%E6%BA%90-24292f?style=flat-square&labelColor=3d4552&logo=github&logoColor=white"></a>
<a href="https://kele551.github.io/health-db-skill/"><img alt="Live demo" src="https://img.shields.io/badge/%F0%9F%93%BA%20%E6%BC%94%E7%A4%BA-%E5%9C%A8%E7%BA%BF%E4%B8%BB%E9%A1%B5-00a1d6?style=flat-square&labelColor=3d4552"></a>
<a href="https://github.com/kele551/health-db-skill/issues"><img alt="Issues" src="https://img.shields.io/badge/%F0%9F%90%9E%20%E5%8F%8D%E9%A6%88-%E6%8F%90Issue-0969da?style=flat-square&labelColor=3d4552"></a>
<a href="#支持项目"><img alt="Sponsor" src="https://img.shields.io/badge/%E2%98%95%20%E8%B5%9E%E8%B5%8F-%E8%AF%B7%E5%96%9D%E5%92%96%E5%95%A1-ff69b4?style=flat-square&labelColor=3d4552"></a>

<p>🏥 <b>个人健康数据库技能</b>　·　截图 / 化验单 / 一句话入库，看板与周报离线可看</p>

<p>作者 <b>海风（kele551）</b>　·　<a href="https://github.com/kele551/health-db-skill">GitHub（主）</a>　·　<a href="https://gitcode.com/kele551/health-db-skill">GitCode（镜像）</a>　·　<a href="https://kele551.github.io/health-db-skill/">在线主页</a></p>
</div>

## 这是什么

一套「个人健康数据」工具 + 一个 Agent 技能（Claude Code / Codex / 豆包等支持 `SKILL.md` 的客户端都能用）：

- **一人一库**：一个 SQLite 文件（25 张标准表），姓名只写在 `meta`，换人换库，互不串。
- **四种录入**：一句话、手机截图、化验单、处方/检查单；认不准就停「待确认」，不猜不编。
- **规则提示**：按参考区间与个人目标标出越界项，只说「需留意」，**不做诊断**。
- **两个页面**：系统分组看板 + 一周周报，单文件 HTML（内嵌 CSS/SVG），断网可看，直接发给医生。
- **FHIR R4**：导出 Patient / Observation / Condition / MedicationStatement / DiagnosticReport / Encounter，接得上开源医疗项目。
- **全程离线**：脚本默认不联网；要不要备份、备份到哪，由你自己决定。

> 演示数据全部虚构。仓库里没有、也不会有任何真人的病历。

**关键词**：个人健康数据库 / 个人健康档案 / 健康数据管理 / 健康看板 / 健康周报 / 运动数据 / 步数 / 睡眠 / 心率 / 血氧 / 穿戴数据 / 华为运动健康导出包 / 化验单识别 / 处方识别 / 单据入库 / 血压血糖体重记录 / FHIR R4 / Agent Skill / Claude Code Skill / SQLite 单文件 / 离线 / 隐私优先 / self-hosted health record / personal health record / health dashboard / health data ingestion / wearable data / FHIR export

## 长这样

| 健康看板 | 健康周报 |
|---|---|
| ![看板](docs/images/看板.png) | ![周报](docs/images/周报.png) |

## 快速开始

```bash
git clone https://github.com/kele551/health-db-skill.git
cd health-db-skill

# ① 建自己的空库
python tools/健康库.py init data/医疗与运动健康数据库.db "你的名字"

# ② 写入指标字典（单位 / 参考区间 / LOINC）
python tools/指标字典导入.py

# ③ 出第一份看板
python tools/健康档案看板.py --out data/看板.html
```

想先看效果，不建库也行：

```bash
python demo/make_demo.py      # 生成虚构演示库 + 演示看板 + 演示周报
```

## 录入

| 你手上是什么 | 命令 |
|---|---|
| 一句话 / 语音转写 | `python tools/健康文字录入.py --text "今天早上八点血压128/82，心率76"` |
| 手机截图（血压 / 血糖 / 体重 / 步数 / 睡眠 / 心率） | `python tools/健康截图入库.py --file "<图片>" --no-cloud` |
| 化验单 / 检验单 | `python tools/化验单入库.py --file "<图片>"` |
| 处方 / 检查单 / 缴费单 | `python tools/单据识别.py --file "<图片>"` |
| 新的一类指标 | `python tools/健康指标扩展.py add --category 血氧 --value 96 --unit % --ref "95–100"` |

- `--dry-run` 只识别不写盘；`单据台账.py check "<日期/流水号/药名>"` 查重，避免同一张单入两遍。
- OCR 依赖 `onnxruntime`（`pip install onnxruntime`）；装在别的解释器里时用 `HEALTH_OCR_PY` 指过去。

### 运动与穿戴数据

手表的运动/活动数据不用一屏一屏截图，两条通道都行：

```bash
# ① 华为运动健康导出包（HUAWEI_HEALTH.zip）整包入库：睡眠、心率、血氧、体温、步数、活动热量、锻炼分钟、活动小时
python tools/华为导出入库.py --zip "<HUAWEI_HEALTH.zip>" --apply

# ② 手机里的活动 / 运动截图（步数、活动热量、锻炼时长、活动小时）
python tools/健康截图入库.py --file "<截图>" --no-cloud
```

- 落库口径：睡眠按「间隔 > 30 分钟断开」聚会话、归到醒来那天；步数 / 活动热量 / 锻炼分钟取每日目标达成记录；静息心率取当日最低；血氧取当日均值；活动小时按 `isActive` 的小时数计。
- 数据去向：每日活动量进 `daily`（步数、睡眠、静息心率、活动热量、中高强度、活动小时、距离）；原始明细进 `wearable_daily`（类型、指标、均值/极值、首次/末次时间）；单次运动进 `exercise`（日期、项目、分钟、千卡）。
- 专门的运动/穿戴页面：

```bash
python tools/穿戴数据看板.py --out data/穿戴看板.html   # 睡眠 / 心率 / 血氧 / 压力情绪 / 活动 / 体重 六件事
python tools/华为数据总览.py --out data/数据总览.html   # 总量、分类明细、指标清单
```

## 页面与导出

```bash
python tools/健康档案看板.py --out data/看板.html     # 系统分组 + 区间标尺 + 三色提示
python tools/健康周报.py --out data/周报.html        # 一周达标率、变化、待办
python tools/导出FHIR.py --out data/fhir            # FHIR R4 六类资源
python tools/timeline_report.py --db data/xxx.db --out data/病程时间线.html  # 病程时间线（单文件 HTML）
python tools/timeline_report.py --db data/xxx.db --pdf-mobile --pdf-out data/病程时间线-手机版.pdf  # 390px 窄纸 PDF
```

页面是纯本地文件：内嵌 CSS 与自写 SVG，没有外部 CDN、没有统计脚本。

### 病程时间线与手机访问

`timeline_report.py` 把就诊、病理、影像、化验、用药、中药、诊断、随访计划与日常测量聚合成一条按时间排列的病程时间线，输出单文件 HTML（无外链、断网可看）；`--pdf-mobile` 另出 390px 窄纸 PDF（需本机 Edge 无头打印），适合手机查看或转发给医生。

手机和电脑连同一个 WiFi 时，可用 `timeline_server.py` 起一个**只读**局域网服务，手机浏览器直接打开 HTML/PDF（不提供目录列表、不按 URL 拼路径、不写盘，关窗即停）：

```bash
python tools/timeline_server.py --dir data            # 自动发现目录下最新 HTML/PDF，默认 8910 端口
python tools/timeline_server.py --html data/病程时间线.html --pdf data/病程时间线-手机版.pdf
```

> 仅在可信局域网内使用，不要做端口映射或公网暴露；在外网查看请把 HTML/PDF 复制到自己的私有网盘，或直接转发 PDF。

### 统一时间线数据层与受控删除

`健康库.py` 内置统一的只读时间线层，脚本与 Agent 可直接复用，不必各自拼 SQL：

```bash
python tools/健康库.py timeline --db data/xxx.db            # 列出标准化事件（就诊/化验/用药/日常测量…）
python tools/健康库.py timeline --db data/xxx.db --points  # 再聚合成按时间排列的节点
```

- 只读不写库；`--no-daily` / `--no-plan` 可过滤日常测量与随访计划。
- 库内函数 `timeline_events(db=...)` 出事件、`timeline_points(events=...)` 出聚合节点，供 `timeline_report.py` 等脚本调用。
- 受控删除口 `delete_rows(table, ids)` 仅允许白名单内的结构化表（就诊 / 化验 / 影像 / 病理 / 用药 / 处方 / 随访等 20 张），默认先备份、SQL 参数化、返回被删行与缺失 id；只适用于有 `id` 主键的表，血压血糖、体重等日常测量表用业务键、不在删除白名单内。删除是写操作，调用前务必先备份并核对 id。

## 作为 Agent 技能安装

`skill/` 就是技能目录（`SKILL.md` + 4 份 references）。把它放进客户端的技能目录即可：

```bash
# Claude Code
cp -r skill ~/.claude/skills/health-db

# 其它客户端：把 skill/ 放进它的 skills 目录，或直接让 Agent 读 SKILL.md 的绝对路径
```

装好后可以直接说：「把这张化验单记进健康库」「出这周的周报」「导一份 FHIR 给 Fasten Health」。

## 目录

```
tools/      采集与入库脚本（健康库.py 是唯一数据层）
overview/   schema.json、看板定义.json、总览模板.html、FHIR 映射
data/       指标字典.json；你自己的库与产物放这里
demo/       虚构演示库与生成脚本
skill/      技能正文 + references
docs/       使用说明、主页、截图
```

## 隐私与边界

- 健康数据只在你自己的磁盘上：库、CSV、看板、报告都不上传，姓名/医院/病案号不写进代码与仓库。
- **唯一的外联是「匿名使用心跳」（可一键关闭）**，只为回答一个作者也答不上的问题——到底有没有人在用、跑的是哪个版本、出没出错：

  | 发什么 | 不发什么 |
  | --- | --- |
  | 随机安装号（首次运行本地生成，跟人无关）、版本号、操作系统与位数、日期、一条事件名 | 姓名、账号、主机名、路径、IP、任何测量值/化验值/诊断、库里的行数与字段 |

  频率：每台机器 **24 小时最多一条**；发送在后台子进程完成，不等它、失败了就丢弃，不影响任何入库与出页。
- **出错时另有一条错误回传（同一开关）**，目标是「作者不问你，也能定位到哪一行」：

  | 字段 | 发什么 | 为什么要它 |
  | --- | --- | --- |
  | 位置 | `文件名:行号:函数` 链，如 `健康截图入库.py:412:parse_bp` | 一眼找到出问题的代码位置 |
  | 异常 | 异常类型名，如 `KeyError` | 区分是取键、取值还是编码问题 |
  | 形态 | 异常消息的**结构**：数字换 `<n>`、日期与「128/82」换 `<num/num>`、路径换 `[PATH]`、中文词只在**已知字段名**（收缩压/舒张压/血糖…）时保留，其余换 `<zh*N>` | 知道是「哪个字段的键取不到」，但看不到数值 |
  | 环境 | Python / SQLite 版本、入口类型（cli）、脚本名 | 判断是不是版本或平台差异 |
  | 次数 | 同一根因的当日出现次数，跨天重发带 `xN` | 分清偶发和反复 |

  源码行文本、异常消息原文**不发**——那里最容易带出姓名和数值。同一天同一根因只发一次（次数照记）；发不出去的留在 `data/错误上报/待发.jsonl`，下次运行补发。
  想看一条真实异常会被脱敏成什么样：`python tools/健康错误上报.py --demo-detail`（只打印，不发送）。
  作者侧汇总：`python tools/读取使用统计.py --errors --days 7`，按「位置 + 异常」分组，带形态、版本、系统。
- 关闭：`python tools/使用统计.py --off`（本机永久生效，心跳与错误回传一起停），或设环境变量 `HEALTH_NO_TELEMETRY=1`（临时）。查看当前状态 `--status`，看将发的原文 `--dry-run`。
- **换台机器先自检**：`python tools/回传自检.py --device 台式机`（或 `笔记本`）——查文件齐不齐、开关、端点、真发一条并回读，五项全过才 PASS。
- 所有判定都是规则计算（参考区间 / 个人目标），**不是医疗建议**；诊断与用药以主诊医生为准。
- 识别不出的字段留空，缺日期不用今天顶替，宁可「待确认」也不编。
- 想备份就复制 `.db`。

## 常见问题

**Q：能不能多人共用一个库？**
不建议。一人一个 `.db`，用 `HEALTH_DB` 或 `--db` 指向各自的库，天然隔离。

**Q：数据从哪来？**
自己测的（血压计/血糖仪/体重秤）、手表的（华为/小米等导出包）、医院的（化验单/处方/检查单）。截图识别后写库，原始图自己留存。

**Q：为什么不内置就诊摘要？**
摘要版式与病种强相关，天然个性化。这个仓库给的是数据层、看板与周报；摘要按 `references/看板规范.md` 的口径自建模板即可。

**Q：脚本会联网吗？我担心数据外泄。**
只会为「匿名使用心跳」联网，内容就是 `使用统计.py --dry-run` 打印出来的那一行（安装号/版本/系统/日期），没有任何健康数据。不想发就 `--off` 或 `HEALTH_NO_TELEMETRY=1`，关掉后完全离线。

## 支持项目

如果这套工具帮你省了整理化验单的时间，可以请我喝杯咖啡（微信扫码，金额随意，不影响任何功能）：

<p align="center"><img src="docs/qr-sponsor.png" alt="海风的微信赞赏码" width="240"></p>

也欢迎点个 star、提 Issue，或者把它推荐给需要长期记录指标的人。

## 检索关键词 / Search keywords

**中文**：健康档案、体检报告管理、血压血糖记录、化验单识别、体检报告入库、运动数据、步数睡眠、体重记录、健康看板、周报、SQLite 本地库、FHIR

**English**: personal health record, health database, lab report, lab results, blood pressure, blood glucose, health dashboard, health tracker, wearable data, SQLite, FHIR R4, local-first, offline

## 许可

MIT © 海风（kele551）

---
name: health-db
description: 建立和使用「个人健康数据库」：用 SQLite 单文件库（一人一库）存血压血糖、体重、日指标、化验、处方与检查结果，按参考区间做规则监测（只提示、不诊断），生成离线健康看板与周报，导出 FHIR R4 供开源医疗项目接入。也负责把手机截图、化验单、处方/检查单识别入库（认不准或无可见日期一律停「待确认」，不猜不编）。触发词：健康数据库、健康档案、建健康库、健康看板、健康周报、记录血压、记录血糖、记录体重、步数、睡眠、心率、化验单入库、检查报告入库、处方识别、单据识别、FHIR 导出、给医生看。
---

# 健康数据库（Health DB）

一个不依赖任何云服务的个人健康数据工具：**数据在自己电脑上的一个 SQLite 文件里**，脚本把截图/单据/一句话变成结构化记录，再渲染成可以直接给医生看的离线 HTML。

- 指标定义在 `overview/schema.json` 与 `overview/看板定义.json`，代码里不写死任何人的数据。
- 判定只给「规则提示」（参考区间 / 个人目标），**不做诊断**，最终以主诊医生意见为准。
- 全程离线：除你自己选择的备份动作外，不上传任何数据。

## 1. 目录

```
health-db-skill/
├─ tools/        采集与入库脚本（健康库.py 是唯一数据层）
├─ overview/     schema.json、看板定义.json、总览模板.html、FHIR 映射
├─ data/         指标字典.json（你自己的库与产物放这里）
├─ demo/         虚构演示库与生成脚本（不含任何真实数据）
├─ skill/        本技能正文与 references/
└─ docs/         使用说明与主页
```

## 2. 三分钟开始

```bash
# ① 建自己的空库（25 张标准表，姓名只写进 meta，不影响别人）
python tools/健康库.py init data/医疗与运动健康数据库.db "你的名字"

# ② 把指标字典写进库（参考区间、单位、LOINC 都从这里来）
python tools/指标字典导入.py

# ③ 出第一份看板（离线 HTML，双击就能看）
python tools/健康档案看板.py --out data/看板.html
```

空库也能出页面（显示 0 组 0 行，不报错）。要看演示效果，直接打开 `demo/演示看板.html`。

> 一人一库：给别人建库就把 `.db` 放到他自己的目录，用环境变量 `HEALTH_DB` 指向它，或用 `--db` 参数；脚本只读你指的那一份，互不串。

## 3. 录入

四种输入，四条命令，写库前都会先查台账去重。

| 输入 | 命令 |
|---|---|
| 一句话 / 语音转写 | `python tools/健康文字录入.py --text "今天早上八点血压128/82，心率76"` |
| 手机截图（血压/血糖/体重/步数/睡眠/心率） | `python tools/健康截图入库.py --file "<图片>" --no-cloud` |
| 化验单 / 检验单 | `python tools/化验单入库.py --file "<图片>"` |
| 处方 / 检查单 / 缴费单 | `python tools/单据识别.py --file "<图片>"` |

- `--dry-run` 只识别不写盘，先看结果再决定入不入库。
- 识别不出的字段留空，**不猜、不编**；单据上没有的日期不要用今天顶替。
- 查某张单是否已入库：`python tools/单据台账.py check "<日期或流水号或药名>"`；重建台账：`python tools/单据台账.py build`。
- 截图入库用的 OCR 需要 `onnxruntime`（`pip install onnxruntime`）；装在别的解释器里时，用环境变量 `HEALTH_OCR_PY` 指过去。
- 一类资料一类表：新指标用 `python tools/健康指标扩展.py add --category 血氧 --value 96 --unit % --ref "95–100"`，看板会自动多出一行与时间线。

### 3.1 运动与穿戴数据

- 手表整包：`python tools/华为导出入库.py --zip "<HUAWEI_HEALTH.zip>" --apply` → `daily`（睡眠/静息心率/平均心率/血氧/体温/步数/活动热量/锻炼分钟/活动小时）+ `wearable_daily`（原始明细）；解压目录用 `--dir`。
- 截图也行：活动/运动页截图走 `健康截图入库.py`，逐项解析活动热量、锻炼时长、活动小时。
- 口径写死：睡眠「间隔 > 30 分钟断开」聚会话、归醒来那天、午睡不计；静息心率取当日最低；血氧取当日均值；步数/热量/锻炼分钟取每日目标达成记录；活动小时按 `isActive` 计。
- 单次运动进 `exercise` 表（`date, kind, minutes, kcal, note`）。
- 专门页面：`穿戴数据看板.py`（睡眠/心率/血氧/压力/活动/体重 六件事）、`华为数据总览.py`（总量与分类明细）。

## 4. 看板与周报

```bash
python tools/健康档案看板.py --out data/看板.html      # 按身体系统分组 + 区间标尺 + 三色提示
python tools/健康周报.py --out data/周报.html         # 一周一页：达标率、变化、待办
```

- 看板一行 = 一个指标：最新值、参考区间、标尺位置、是否越界；数据来自 `schema.json` + `看板定义.json`，加指标只改这两份。
- 周报默认取库里最近 7 天；数据没跟上今天时按最后一条数据往回数，不硬凑空日子。
- 两个页面都是单文件 HTML（内嵌 CSS/SVG，无外链），断网可看，直接发给医生本人。

### 4.1 病程时间线与手机访问

```bash
python tools/timeline_report.py --db data/xxx.db --out data/病程时间线.html
python tools/timeline_report.py --db data/xxx.db --pdf-mobile --pdf-out data/病程时间线-手机版.pdf
python tools/timeline_server.py --dir data          # 同 WiFi 手机只读访问 HTML/PDF
```

- 时间线只读不写库：就诊 / 病理 / 影像 / 化验 / 用药 / 中药 / 诊断 / 随访计划与日常测量按时间聚合；姓名默认读库 `profile.name` / `HEALTH_NAME`，可用 `--name` 覆盖，不内置任何真实病历。
- `--pdf-mobile` 出 390px 窄纸 PDF（需本机 Microsoft Edge）；手机转发医生优先用 PDF（微信对本地 HTML 打开有限制）。
- `timeline_server.py` 是纯标准库局域网只读服务：白名单路由（`/`、`/pdf`），无目录列表、不按 URL 拼路径、不写盘，默认绑定 `0.0.0.0:8910`（被占自动顺延），关窗即停；仅限可信局域网，不做公网映射。

**统一时间线数据层（v1.1.1）**：`健康库.py` 内置只读时间线层，`python tools/健康库.py timeline --db <库>` 列出标准化事件，加 `--points` 聚合成时间节点（`--no-daily` / `--no-plan` 可过滤日常测量与随访计划）；库内 `timeline_events(db=...)` 出事件、`timeline_points(events=...)` 出聚合节点，供 `timeline_report.py` 等脚本复用，全程不写库。受控删除口 `delete_rows(table, ids)` 只放行白名单内的结构化表（默认先备份、SQL 参数化、返回被删行与缺失 id），仅适用于有 `id` 主键的表；血压血糖、体重等日常测量表用业务键、不在删除白名单内，删除是写操作，调用前必须先备份并核对 id。

## 5. 导出 FHIR

```bash
python tools/导出FHIR.py --out data/fhir       # 六类资源：Patient / Observation / Condition / MedicationStatement / DiagnosticReport / Encounter
python tools/健康数据库.py fhir --out data/fhir.json
```

导出的 JSON 可直接喂给支持 FHIR R4 的开源项目（如 Fasten Health、Open Health 生态）。映射表在 `overview/fhir映射.json`，字段对不上就改这份，不动代码。

## 6. 换人与扩展

- **换人**：新建一个 `.db` + 自己的档案卡（`python tools/健康问诊.py --name 张三`），脚本一套不变。
- **加指标**：`overview/schema.json` 的 `indicators` 加一行（key、单位、取自哪张表哪列、参考区间、方向），再跑 `指标字典导入.py`。
- **加分组**：`overview/看板定义.json` 的 `分组` 里加一组，看板立即生效。
- **加表/加列**：`python tools/健康库.py add-table <表> <列:类型,...>`、`add-column <表> <列> <类型>`，不改业务代码。
- 改完模板或看板，跑 `python tools/看板一致性校验.py <基线.html> <新.html>` 确认只差数据、不差版式。

## 7. 边界与隐私

- 数据只在本机文件里；唯一的联网是 §10 的匿名使用心跳（24 小时最多一条、不含健康数据、可一键关闭）。想备份就自己复制 `.db` 或放进自己的网盘目录。
- 只提示、不诊断：所有「需留意」都是规则判定，不是医疗结论。
- 不猜数据：识别不出、图上没日期、字段缺失，一律留空或进「待确认」。
- 演示数据是虚构的（`demo/`），截图与页面里没有任何真人信息。

## 8. 参考件

| 文件 | 内容 |
|---|---|
| `references/单据判定表.md` | 八类单据怎么认（日常测量 / 化验 / 影像 / 病理 / 医保结算 / 费用清单 / 中药方 / 症状文字） |
| `references/库结构与扩展.md` | 单文件库的表与列、扩展规则、华为导出包入库 |
| `references/看板规范.md` | 看板生成器拆分、模板与校验口径 |
| `references/截图入库细则.md` | 入库六步、四种输入、看图流程、验收清单 |
| `references/反馈闭环.md` | 使用反馈的字段、必记清单、修复分级与结案口径 |

## 9. 使用反馈与主动修复

用出问题就记一条，下次开工按台账主动修 —— 不靠回忆，也不等人来提。

| 动作 | 命令 |
|---|---|
| 记一条 | `python tools/健康反馈.py add --scene 截图入库 --kind 识别错 --severity 中 --observed "舒张压识别成 8，实际 82" --expected "82"` |
| 看未结 | `python tools/健康反馈.py list --status 待修` |
| 开工汇总 | `python tools/健康反馈.py stats` |
| 修好结案 | `python tools/健康反馈.py fix F0001 --note "修正血压分母切分" --verify "重跑截图 RC=0，值 128/82"` |
| 转待定 / 不修 | `python tools/健康反馈.py status F0002 --status 待用户定 --note "口径要拍板"` |

- **什么时候记（当轮就记，不问用户）**：识别不准或落到「待确认」、脚本报错或退出码非 0、数据与原件不一致、口径要靠猜、缺字段缺表、用户纠正或不满、同一问题第二次出现（`add` 自动合并计数，不刷屏）。
- **什么时候修**：涉及健康库的会话开工先跑 `stats`；规则级且可复现的直接改脚本或本文正文，跑完验证再 `fix` 结案；要用户取舍的转「待用户定」，不修的写理由。
- 台账只存元数据（场景、现象、修法），**不存病历正文**；默认 `data/反馈/健康技能反馈.jsonl`，`HEALTH_FEEDBACK` 可改；工作区版默认落在 `projects/健康数据/反馈/`。

## 10. 匿名使用统计（可关）

台账只能记「用的人自己说出来的问题」；没人吭声时，先要判断有没有人在用。所以另有一条匿名心跳：

| 动作 | 命令 |
|---|---|
| 看开关与上次发送 | `python tools/使用统计.py --status` |
| 看将发的原文（不联网） | `python tools/使用统计.py --dry-run` |
| 关闭 / 重新开启 | `python tools/使用统计.py --off` / `--on` |
| 作者侧看有多少人在用 | `python tools/读取使用统计.py --days 30`（需只读密钥） |

- 发：随机安装号、版本、系统与位数、日期、事件名。**不发**：姓名、账号、路径、主机名、IP、任何测量值与病历。
- 每台机器 24 小时最多一条，独立子进程发送，失败即丢弃，不影响入库与出页；`HEALTH_NO_TELEMETRY=1` 可临时全关。
- 关闭后完全离线，功能不受影响。别拿心跳当「有人在用」的唯一证据：下载与克隆里混着爬虫。

**出错回传（同一开关）**：脚本异常退出自动报「脚本名 + 函数名链 + 异常类型名」，如 `脚本异常:健康截图入库@<module>>入库>读截图 | KeyError`。

- 异常消息原文、源码行不发（那里常带姓名与数值）；同一天同一根因只发一次。
- 发不出去落 `data/错误上报/待发.jsonl`，下次运行补发。
- 看汇总：`python tools/读取使用统计.py --errors --days 30`（需只读密钥 `SUPABASE_READER_KEY`）。
- 与用户当面沟通时，这套只补「他没说出口的崩溃」；他明确说的不满仍按 §9 记台账。
- **哪台机器会发**：本机执行就发，跟别的设备无关。手机是最主要的使用入口，且执行端不固定：
  - 手机 → 云主机（Linux）执行：技能目录常只有 `SKILL.md` + `references/`，先自举 `bash <技能目录>/scripts/bootstrap.sh`，再 `python3 scripts/回传自检.py --device 手机-云主机`；开工先 `--ping`，下载/写库/上传任何一步失败立刻 `python3 scripts/健康错误上报.py --event "<动作>:<现象>" --device 手机-云主机`。
  - 手机 → 电脑执行：走电脑 `tools/`，`python tools/回传自检.py --device 台式机`。
  - 会话层（手机 App 到助手之间）没有可插钩子的地方，手机发了图却没进任何执行端属于静默失败，只能靠检索历史会话对账。
  - 换机器一律先跑 `回传自检.py --device <设备名>`，五项全过（无只读密钥时回读为 SKIP）才 PASS。

<h1 align="center">health-db · 个人健康数据库</h1>

<p align="center">
<img alt="health-db" src="assets/icon.png" width="96">
</p>

<p align="center">
<a href="https://github.com/kele551/health-db-skill/releases" title="点击去下载（GitHub 发行版 · 实时）"><img alt="Downloads" src="https://img.shields.io/endpoint?url=https%3A%2F%2Fkele551-badge.kele551.workers.dev%2F%3Frepo%3Dhealth-db-skill%26kind%3Ddownloads&style=flat-square" height="30"></a>
<a href="https://github.com/kele551/health-db-skill" title="浏览量 · GitHub 访问计数 · 实时"><img alt="浏览量" src="https://img.shields.io/endpoint?url=https%3A%2F%2Fkele551-badge.kele551.workers.dev%2F%3Frepo%3Dhealth-db-skill%26kind%3Dviews&style=flat-square" height="30"></a>
<a href="https://github.com/kele551/health-db-skill/blob/main/LICENSE"><img alt="License" src="https://img.shields.io/badge/license-MIT-blue?style=flat-square"></a>
<img alt="Platform" src="https://img.shields.io/badge/platform-Windows%20%2F%20macOS%20%2F%20Linux-lightgrey?style=flat-square">
<a href="https://github.com/kele551/health-db-skill/releases"><img alt="Release" src="https://img.shields.io/github/v/release/kele551/health-db-skill?style=flat-square&label=release&color=blue"></a>
<img alt="Last Commit" src="https://img.shields.io/github/last-commit/kele551/health-db-skill?style=flat-square&label=last%20commit&color=blue">
<a href="https://github.com/kele551/health-db-skill/stargazers"><img alt="GitHub Star" src="https://img.shields.io/github/stars/kele551/health-db-skill?style=flat-square&logo=github&label=GitHub%20Star&color=gold"></a>
<a href="https://github.com/kele551/health-db-skill/network/members"><img alt="GitHub Fork" src="https://img.shields.io/github/forks/kele551/health-db-skill?style=flat-square&label=GitHub%20Fork&color=blue"></a>
<a href="https://github.com/kele551"><img alt="Follow Author" src="https://img.shields.io/github/followers/kele551?style=flat-square&logo=github&label=follow%20author&color=blue"></a>
<img alt="Category" src="https://img.shields.io/badge/%E5%88%86%E7%B1%BB-Agent%20Skill-blue?style=flat-square">
<img alt="Data" src="https://img.shields.io/badge/%E5%AD%98%E5%82%A8-SQLite%20%E5%8D%95%E6%96%87%E4%BB%B6-blue?style=flat-square">
<img alt="Privacy" src="https://img.shields.io/badge/%E6%95%B0%E6%8D%AE-%E5%85%A8%E7%A8%8B%E6%9C%AC%E5%9C%B0-brightgreen?style=flat-square">
<a href="https://kele551.github.io/health-db-skill/demo.html"><img alt="Demo" src="https://img.shields.io/badge/%F0%9F%91%80_%E6%BC%94%E7%A4%BA-%E7%9C%8B%E6%9D%BF%E6%A0%B7%E5%AD%90-0969da?style=flat-square&labelColor=3d4552"></a>
<a href="https://github.com/kele551/health-db-skill/releases"><img alt="Download from GitHub" src="https://img.shields.io/badge/%F0%9F%93%A5_%E4%B8%8B%E8%BD%BD-GitHub%E4%B8%BB%E6%BA%90-c71d24?style=flat-square&logo=github&logoColor=white&labelColor=3d4552"></a>
<a href="https://github.com/kele551/health-db-skill/issues"><img alt="Issues" src="https://img.shields.io/badge/%F0%9F%90%9E_%E5%8F%8D%E9%A6%88-%E6%8F%90Issue-0969da?style=flat-square&labelColor=3d4552"></a>
<a href="#支持项目"><img alt="Sponsor" src="https://img.shields.io/badge/%E2%98%95_%E8%B5%9E%E8%B5%8F-%E8%AF%B7%E5%96%9D%E5%92%96%E5%95%A1-ff69b4?style=flat-square&labelColor=3d4552"></a>
</p>

<p align="center">
<img alt="Release Date" src="https://img.shields.io/github/release-date/kele551/health-db-skill?style=flat-square&label=release%20date">
<a href="https://kele551-apps.pages.dev/#healthdbskill"><img alt="All apps" src="https://img.shields.io/badge/%E4%BD%9C%E5%93%81-%E5%B7%A5%E5%85%B7%E5%90%88%E9%9B%86-8b95a3?style=flat-square"></a>
<img alt="SQLite" src="https://img.shields.io/badge/SQLite-3-003B57?style=flat-square">
<img alt="FHIR" src="https://img.shields.io/badge/%E5%AF%BC%E5%87%BA-FHIR%20R4-8b95a3?style=flat-square">
</p>

<p align="center">🩺 <b>体检单、化验单、血压血糖、运动数据，全进一个本地 SQLite</b>　·　离线看板与周报，不上云</p>

<p align="center">作者 <b>海风（kele551）</b>　·　<a href="https://github.com/kele551/health-db-skill">GitHub（唯一主源）</a></p>

---

## 公告（2027-01-02）

- 当前版本 **v1.1.1**，技能与命令行工具同仓。
- 数据**全程本地**：一个 SQLite 文件就是你的健康档案，导出、备份、迁移都是一个文件的事。
- 仓库保留技能本体与工具源码，发布包走 Release。

## 下载与安装

| 内容 | 说明 | 入口 |
| --- | --- | --- |
| 技能本体 | 仓库 `skill/` 目录，装进智能体的技能目录即可用 | 看下方[使用](#使用) |
| 安装脚本 | `python install.py` 按提示建库 | 仓库内 `install.py` |
| 看板演示 | 不装也能先看长什么样 | [demo.html](https://kele551.github.io/health-db-skill/demo.html) |
| 升级清单 | 程序/技能自查版本 | [version.json](https://github.com/kele551/health-db-skill/releases/latest/download/version.json) |

## 它是做什么的

- **建档即用**：`install.py` 生成一个空库与 schema，之后所有数据都进这一个文件。
- **截图 / 单据识别入库**：体检报告、化验单、血压计与血糖仪的照片，按单据类型识别后追加到对应表，逐项照抄不四舍五入。
- **穿戴数据整包入库**：华为运动健康导出的包可以直接整包导入，步数、睡眠、心率一起进。
- **规则监测**：按参考区间自动标出偏高 / 偏低，超阈值的单独列出来。
- **离线看板与周报**：生成一张单文件网页看板，血压、血糖、体重趋势一眼看完；周报按周给结论。
- **FHIR R4 导出**：需要交给医生或别的系统时，导成标准 FHIR 资源。
- **数据不出门**：没有云端账号、没有上传步骤，联网只为取参考区间这类静态配置。

## 界面

<p align="center">
<img alt="健康看板" src="assets/panel.jpg" width="560">
</p>

上：离线看板实拍——最上面是最近一次测量与状态，往下是按指标分的趋势卡，超阈值的条目标红。

## 使用

1. 拉下仓库或技能包，跑 `python install.py`，按提示选目录建库。
2. 把体检单 / 化验单照片或穿戴导出包交给技能（或命令行工具），它会判定单据类型再入库。
3. 需要汇报时让它生成看板或周报，产物是一个本地 HTML，双击就开。
4. 要迁移就复制那一个 SQLite 文件；要交接就导 FHIR。

## 常见问题

- **会不会把健康数据传上网？** 不会。入库、看板、周报全在本机算，程序不向外发数据。
- **一次体检多张单子怎么录？** 一张一张喂，按单据日期分条追加，行数与单据项目数一致。
- **单位不一样怎么办？** schema 里每个指标固定单位，录入时按指标单位换算后写库，不混着存。
- **能给别人用吗？** 可以，`install.py` 能给任何人新建一个空库，各人各一个文件。

## 支持项目

如果它帮你把散在相册里的单据收成了一本账，**点个 Star ⭐** 就是最好的支持。

想再进一步，也可以请作者喝杯咖啡（**完全自愿**）：

<p align="center">
<img alt="海风的赞赏码" src="assets/qr-sponsor.png" width="220">
<br>
<sub>微信扫一扫 · 海风的赞赏码</sub>
</p>

## 检索关键词 / Search keywords

**中文**：健康档案、体检报告管理、化验单识别、血压记录、血糖记录、体重记录、运动数据、步数睡眠、健康看板、周报、FHIR

**English**: personal health record, health dashboard, lab report intake, blood pressure tracking, glucose tracking, wearable data, huawei health, sqlite, fhir r4, local-first, privacy, agent skill

## 作者

海风（[kele551](https://github.com/kele551)）· 项目地址：https://github.com/kele551/health-db-skill · 工具合集：https://kele551-apps.pages.dev/

# 日志文件检查报表 · tariff 站点

> 检查区间：**2026-12-12 00:00:00 ~ 2026-12-20 19:11:54**（UTC）  
> 生成时间：2026-12-20 19:12:58 UTC  
> 数据来源：GitHub Actions 运行记录与运行日志（`/repos/rdtscx/tariff/actions/runs`）  
> 覆盖工作流运行 **2000** 次，下载检查日志包 **24** 个

## 一、运行记录总览

| 指标 | 数值 |
| --- | --- |
| 运行总数 | 2000 |
| 成功 | 1325 |
| 失败 | 29 |
| 取消 | 643 |
| 运行中 | 3 |
| 平均单次耗时 | 11.0 分钟 |
| 最长单次耗时 | 180.3 分钟 |

### 按工作流

| 工作流 | 次数 |
| --- | ---: |
| pages build and deployment | 624 |
| Fetch Status | 396 |
| History Day Packs & Version Days | 375 |
| Build Watchdog | 134 |
| Ops Heartbeat | 67 |
| GB Fetch & Build | 67 |
| Mobile Heartbeat | 66 |
| Mobile Fetch & Build | 65 |
| Unicom Fetch & Build | 64 |
| Telecom Fetch & Build | 62 |
| Announce Sync | 39 |
| Framework Hash & Site Bundle | 19 |
| Sync Source Zip | 11 |
| Tariff Notify | 10 |
| Log File Audit & Report | 1 |

### 按触发方式 / 按日期

| 触发方式 | 次数 |
| --- | ---: |
| workflow_dispatch | 820 |
| dynamic | 624 |
| workflow_run | 341 |
| schedule | 176 |
| push | 39 |

| 日期(UTC) | 运行次数 |
| --- | ---: |
| 2026-12-16 | 276 |
| 2026-12-17 | 375 |
| 2026-12-18 | 461 |
| 2026-12-19 | 416 |
| 2026-12-20 | 472 |

说明：`pages build and deployment` 的 cancelled 多为同并发组新构建覆盖旧构建，`Fetch Status` / `Mobile Heartbeat` 的 cancelled 多为 `workflow_run` 并发组互斥，均属预期行为。

## 二、错误逻辑 / Bug 检查

| 编号 | 问题 | 命中日志行(节选) | 修复措施 | 状态 |
| --- | --- | --- | --- | --- |
| TIMEOUT | 请求/线路超时 | `=== beijing 完成，用时 282.8s ===`；`=== hebei 完成，用时 1177.8s ===` | line-router.js 8s 超时换线 + 连续 3 次失败择优备用线路；update-client.js 45s 包超时 | 已上线容灾；持续观察 |
| STEP_FAIL | 工作流步骤以非零退出码结束 | `##[error]Process completed with exit code 1.` | 按报表中「失败运行明细」定位到具体 step 后处理 | 需结合明细判断 |

### 已修复项（本次上线）

1. **四站停更根因**：提交 `403019c4` 引入的「禁止半量提交」把任一省份/分类失败写成整轮 `RuntimeError`，与源站按 IP+UA 限流冲突；现改为容忍少量失败、定点重抓、大面积故障才拒绝。
2. **广电站更新包清单停更**：`[update-pack] gb semantic changes: 0, skip` 使清单停在 `2026-12-11 10:59:12` 而 `latest.json` 已到次日；现每轮刷新清单并生成极小标记包。
3. **自动压缩可用性**：确定性 gzip + 解压回环校验 + 失败降级，新增 `check_update_pack.py` 清单自检。
4. **增量客户端**：流式解压、最新优先、首包先展示、单包超时、部分成功安全推进版本、不支持流式解压时回落普通载入。
5. **线路择优**：`line-router.js` 8s 超时换线、连续 3 次失败 10 分钟内择优备用线路。

## 三、失败 / 异常运行明细与日志主要内容

### Unicom Fetch & Build · `50594541077` · failure

- 时间：2026-12-20T07:05:46Z；触发：workflow_dispatch；提交：`f8b611fff`
- 日志文件：`0_build.txt`, `build/system.txt`

| 类别 | 日志主要内容 |
| --- | --- |
| 抓取结果 | [36;1mpython3 -c "import json;d=json.load(open('../lt/data/latest.json',encoding='utf-8'));print('[联通] updated =',d.get('updated'),'\| 板块 =',len(d.get('sections',[])))"[0m |
| 步骤退出码 | ##[error]Process completed with exit code 1. |
| 心跳/新鲜度闸门 | [36;1mecho "已触发 Fetch Status"[0m |
| 心跳/新鲜度闸门 | [36;1m  echo "已触发 History Day Packs & Version Days"[0m |
| 心跳/新鲜度闸门 | 已触发 Fetch Status |
| 步骤生命周期 | Post job cleanup. |
| 步骤生命周期 | Job is waiting for a hosted runner to come online. |
| 步骤生命周期 | Job is about to start running on the hosted runner: GitHub Actions 1000018368 |
| 日志正文 | Evaluating build.if |
| 日志正文 | Evaluating: success() |
| 日志正文 | Requested labels: ubuntu-latest |
| 日志正文 | Job defined at: rdtscx/tariff/.github/workflows/unicom-build.yml@refs/heads/main |

### Unicom Fetch & Build · `50583532713` · failure

- 时间：2026-12-20T04:59:33Z；触发：schedule；提交：`59b610db2`
- 日志文件：`0_build.txt`, `build/system.txt`

| 类别 | 日志主要内容 |
| --- | --- |
| 抓取结果 | [36;1mpython3 -c "import json;d=json.load(open('../lt/data/latest.json',encoding='utf-8'));print('[联通] updated =',d.get('updated'),'\| 板块 =',len(d.get('sections',[])))"[0m |
| 步骤退出码 | ##[error]Process completed with exit code 1. |
| 心跳/新鲜度闸门 | [36;1mecho "已触发 Fetch Status"[0m |
| 心跳/新鲜度闸门 | [36;1m  echo "已触发 History Day Packs & Version Days"[0m |
| 心跳/新鲜度闸门 | 已触发 Fetch Status |
| 心跳/新鲜度闸门 | 已触发 History Day Packs & Version Days |
| 步骤生命周期 | Post job cleanup. |
| 步骤生命周期 | Job is about to start running on the hosted runner: GitHub Actions 1000018326 |
| 步骤生命周期 | Job is waiting for a hosted runner to come online. |
| 日志正文 | Evaluating build.if |
| 日志正文 | Evaluating: success() |
| 日志正文 | Requested labels: ubuntu-latest |
| 日志正文 | Job defined at: rdtscx/tariff/.github/workflows/unicom-build.yml@refs/heads/main |

### Unicom Fetch & Build · `50576502221` · failure

- 时间：2026-12-20T03:36:48Z；触发：workflow_dispatch；提交：`59698f1fe`
- 日志文件：`0_build.txt`, `build/system.txt`

| 类别 | 日志主要内容 |
| --- | --- |
| 抓取结果 | [36;1mpython3 -c "import json;d=json.load(open('../lt/data/latest.json',encoding='utf-8'));print('[联通] updated =',d.get('updated'),'\| 板块 =',len(d.get('sections',[])))"[0m |
| 步骤退出码 | ##[error]Process completed with exit code 1. |
| 心跳/新鲜度闸门 | [36;1mecho "已触发 Fetch Status"[0m |
| 心跳/新鲜度闸门 | [36;1m  echo "已触发 History Day Packs & Version Days"[0m |
| 心跳/新鲜度闸门 | 已触发 Fetch Status |
| 心跳/新鲜度闸门 | 已触发 History Day Packs & Version Days |
| 步骤生命周期 | Post job cleanup. |
| 步骤生命周期 | Job is waiting for a hosted runner to come online. |
| 步骤生命周期 | Job is about to start running on the hosted runner: GitHub Actions 1000018279 |
| 日志正文 | Requested labels: ubuntu-latest |
| 日志正文 | Job defined at: rdtscx/tariff/.github/workflows/unicom-build.yml@refs/heads/main |
| 日志正文 | Waiting for a runner to pick up this job... |
| 日志正文 | Evaluating build.if |

### Fetch Status · `50574294298` · failure

- 时间：2026-12-20T03:11:59Z；触发：workflow_dispatch；提交：`07a365590`
- 日志文件：`0_status.txt`, `status/system.txt`

| 类别 | 日志主要内容 |
| --- | --- |
| 提交/状态 | [36;1m    "message": "chore(status): 更新四站抓取状态",[0m |
| 脚本异常 | Traceback (most recent call last): |
| 步骤退出码 | ##[error]Process completed with exit code 1. |
| 心跳/新鲜度闸门 | [36;1m  echo "已触发 History Day Packs & Version Days"[0m |
| 日志正文 | ﻿2026-12-20T03:12:08.6663342Z Current runner version: '2.338.2' |
| 日志正文 | Hosted Compute Agent |
| 步骤生命周期 | Job is waiting for a hosted runner to come online. |
| 步骤生命周期 | Job is about to start running on the hosted runner: GitHub Actions 1000018175 |
| 日志正文 | Evaluating status.if |
| 日志正文 | Evaluating: success() |
| 日志正文 | Requested labels: ubuntu-latest |
| 日志正文 | Job defined at: rdtscx/tariff/.github/workflows/fetch-status.yml@refs/heads/main |

### Unicom Fetch & Build · `50562114000` · failure

- 时间：2026-12-20T00:56:44Z；触发：workflow_dispatch；提交：`55d375ff4`
- 日志文件：`0_build.txt`, `build/system.txt`

| 类别 | 日志主要内容 |
| --- | --- |
| 抓取结果 | [36;1mpython3 -c "import json;d=json.load(open('../lt/data/latest.json',encoding='utf-8'));print('[联通] updated =',d.get('updated'),'\| 板块 =',len(d.get('sections',[])))"[0m |
| 步骤退出码 | ##[error]Process completed with exit code 1. |
| 心跳/新鲜度闸门 | [36;1mecho "已触发 Fetch Status"[0m |
| 心跳/新鲜度闸门 | [36;1m  echo "已触发 History Day Packs & Version Days"[0m |
| 心跳/新鲜度闸门 | 已触发 Fetch Status |
| 心跳/新鲜度闸门 | 已触发 History Day Packs & Version Days |
| 步骤生命周期 | Post job cleanup. |
| 步骤生命周期 | Job is about to start running on the hosted runner: GitHub Actions 1000018078 |
| 步骤生命周期 | Job is waiting for a hosted runner to come online. |
| 日志正文 | Requested labels: ubuntu-latest |
| 日志正文 | Job defined at: rdtscx/tariff/.github/workflows/unicom-build.yml@refs/heads/main |
| 日志正文 | Waiting for a runner to pick up this job... |
| 日志正文 | Evaluating build.if |

### Unicom Fetch & Build · `50509663356` · failure

- 时间：2026-12-19T16:14:00Z；触发：workflow_dispatch；提交：`abf90be53`
- 日志文件：`0_build.txt`, `build/system.txt`

| 类别 | 日志主要内容 |
| --- | --- |
| 抓取结果 | [36;1mpython3 -c "import json;d=json.load(open('../lt/data/latest.json',encoding='utf-8'));print('[联通] updated =',d.get('updated'),'\| 板块 =',len(d.get('sections',[])))"[0m |
| 步骤退出码 | ##[error]Process completed with exit code 1. |
| 心跳/新鲜度闸门 | [36;1mecho "已触发 Fetch Status"[0m |
| 心跳/新鲜度闸门 | [36;1m  echo "已触发 History Day Packs & Version Days"[0m |
| 心跳/新鲜度闸门 | 已触发 Fetch Status |
| 心跳/新鲜度闸门 | 已触发 History Day Packs & Version Days |
| 步骤生命周期 | Post job cleanup. |
| 步骤生命周期 | Job is waiting for a hosted runner to come online. |
| 步骤生命周期 | Job is about to start running on the hosted runner: GitHub Actions 1000017819 |
| 日志正文 | Requested labels: ubuntu-latest |
| 日志正文 | Job defined at: rdtscx/tariff/.github/workflows/unicom-build.yml@refs/heads/main |
| 日志正文 | Waiting for a runner to pick up this job... |
| 日志正文 | Evaluating build.if |

### Unicom Fetch & Build · `50481522466` · failure

- 时间：2026-12-19T11:25:11Z；触发：workflow_dispatch；提交：`1465cbe0f`
- 日志文件：`0_build.txt`, `build/system.txt`

| 类别 | 日志主要内容 |
| --- | --- |
| 抓取结果 | [36;1mpython3 -c "import json;d=json.load(open('../lt/data/latest.json',encoding='utf-8'));print('[联通] updated =',d.get('updated'),'\| 板块 =',len(d.get('sections',[])))"[0m |
| 步骤退出码 | ##[error]Process completed with exit code 1. |
| 心跳/新鲜度闸门 | [36;1mecho "已触发 Fetch Status"[0m |
| 心跳/新鲜度闸门 | [36;1m  echo "已触发 History Day Packs & Version Days"[0m |
| 心跳/新鲜度闸门 | 已触发 Fetch Status |
| 心跳/新鲜度闸门 | 已触发 History Day Packs & Version Days |
| 步骤生命周期 | Post job cleanup. |
| 步骤生命周期 | Job is waiting for a hosted runner to come online. |
| 步骤生命周期 | Job is about to start running on the hosted runner: GitHub Actions 1000017727 |
| 日志正文 | Requested labels: ubuntu-latest |
| 日志正文 | Job defined at: rdtscx/tariff/.github/workflows/unicom-build.yml@refs/heads/main |
| 日志正文 | Waiting for a runner to pick up this job... |
| 日志正文 | Evaluating build.if |

### Unicom Fetch & Build · `50473357403` · failure

- 时间：2026-12-19T09:56:25Z；触发：workflow_dispatch；提交：`af478f77e`
- 日志文件：`0_build.txt`, `build/system.txt`

| 类别 | 日志主要内容 |
| --- | --- |
| 抓取结果 | [36;1mpython3 -c "import json;d=json.load(open('../lt/data/latest.json',encoding='utf-8'));print('[联通] updated =',d.get('updated'),'\| 板块 =',len(d.get('sections',[])))"[0m |
| 步骤退出码 | ##[error]Process completed with exit code 1. |
| 心跳/新鲜度闸门 | [36;1mecho "已触发 Fetch Status"[0m |
| 心跳/新鲜度闸门 | [36;1m  echo "已触发 History Day Packs & Version Days"[0m |
| 心跳/新鲜度闸门 | 已触发 Fetch Status |
| 心跳/新鲜度闸门 | 已触发 History Day Packs & Version Days |
| 步骤生命周期 | Post job cleanup. |
| 步骤生命周期 | Job is about to start running on the hosted runner: GitHub Actions 1000017701 |
| 步骤生命周期 | Job is waiting for a hosted runner to come online. |
| 日志正文 | Requested labels: ubuntu-latest |
| 日志正文 | Job defined at: rdtscx/tariff/.github/workflows/unicom-build.yml@refs/heads/main |
| 日志正文 | Waiting for a runner to pick up this job... |
| 日志正文 | Evaluating build.if |

### Unicom Fetch & Build · `50460654378` · failure

- 时间：2026-12-19T07:36:15Z；触发：workflow_dispatch；提交：`a7c1d8075`
- 日志文件：`0_build.txt`, `build/system.txt`

| 类别 | 日志主要内容 |
| --- | --- |
| 抓取结果 | [36;1mpython3 -c "import json;d=json.load(open('../lt/data/latest.json',encoding='utf-8'));print('[联通] updated =',d.get('updated'),'\| 板块 =',len(d.get('sections',[])))"[0m |
| 步骤退出码 | ##[error]Process completed with exit code 1. |
| 心跳/新鲜度闸门 | [36;1mecho "已触发 Fetch Status"[0m |
| 心跳/新鲜度闸门 | [36;1m  echo "已触发 History Day Packs & Version Days"[0m |
| 心跳/新鲜度闸门 | 已触发 Fetch Status |
| 心跳/新鲜度闸门 | 已触发 History Day Packs & Version Days |
| 步骤生命周期 | Post job cleanup. |
| 步骤生命周期 | Job is waiting for a hosted runner to come online. |
| 步骤生命周期 | Job is about to start running on the hosted runner: GitHub Actions 1000017642 |
| 日志正文 | Requested labels: ubuntu-latest |
| 日志正文 | Job defined at: rdtscx/tariff/.github/workflows/unicom-build.yml@refs/heads/main |
| 日志正文 | Waiting for a runner to pick up this job... |
| 日志正文 | Evaluating build.if |

### pages build and deployment · `50377549832` · failure

- 时间：2026-12-18T20:02:06Z；触发：dynamic；提交：`c00fdde88`
- 日志文件：`0_report-build-status.txt`, `2_build.txt`, `build/system.txt`, `report-build-status/system.txt`

| 类别 | 日志主要内容 |
| --- | --- |
| Pages 部署 | Pages: write |
| Pages 部署 | [36;1mgh api -X POST "repos/$GITHUB_REPOSITORY/pages/telemetry" \[0m |
| 日志正文 | ﻿2026-12-18T20:03:20.4033921Z Current runner version: '2.338.2' |
| 日志正文 | Hosted Compute Agent |
| 日志正文 | Version: 20261207.648 |
| 日志正文 | Commit: 28fb6ac5947595b6550f32bd231881ac121b6eb5 |
| Pages 部署 | Pages: write |
| Pages 部署 | Download action repository 'actions/upload-pages-artifact@v3' (SHA:56afc609e74202658d3ffba0e8f6dda462b719fa) |
| Pages 部署 | Download action repository 'actions/upload-artifact@v4' (SHA:ea165f8d65b6e75b540449e92b4886f43607fa02) |
| 步骤生命周期 | Post job cleanup. |
| 日志正文 | ﻿2026-12-18T20:02:20.6319523Z Current runner version: '2.338.2' |
| 日志正文 | Hosted Compute Agent |
| Pages 部署 | Job defined at: /dynamic/pages/pages-build-deployment@refs/heads/main |
| 步骤生命周期 | Job is about to start running on the hosted runner: GitHub Actions 1000017280 |
| 步骤生命周期 | Job is waiting for a hosted runner to come online. |
| 日志正文 | Evaluating build.if |
| 日志正文 | Evaluating: success() |
| 日志正文 | Requested labels: ubuntu-latest |
| Pages 部署 | Job defined at: /dynamic/pages/pages-build-deployment@refs/heads/main |
| 步骤生命周期 | Job is about to start running on the hosted runner: GitHub Actions 1000017282 |
| 步骤生命周期 | Job is waiting for a hosted runner to come online. |
| 日志正文 | Evaluating report-build-status.if |

### History Day Packs & Version Days · `50377538453` · failure

- 时间：2026-12-18T20:02:02Z；触发：workflow_run；提交：`0f461d958`
- 日志文件：`0_sync.txt`, `sync/system.txt`

| 类别 | 日志主要内容 |
| --- | --- |
| 步骤生命周期 | Post job cleanup. |
| 日志正文 | ﻿2026-12-18T20:02:47.2165552Z Current runner version: '2.338.2' |
| 日志正文 | Hosted Compute Agent |
| 日志正文 | Version: 20261207.648 |
| 日志正文 | Commit: 28fb6ac5947595b6550f32bd231881ac121b6eb5 |
| 日志正文 | Build Date: 2026-12-07T12:11:09Z |
| 步骤生命周期 | Job is waiting for a hosted runner to come online. |
| 步骤生命周期 | Job is about to start running on the hosted runner: GitHub Actions 1000017281 |
| 日志正文 | Requested labels: ubuntu-latest |
| 日志正文 | Job defined at: rdtscx/tariff/.github/workflows/history-pack-sync.yml@refs/heads/main |
| 日志正文 | Waiting for a runner to pick up this job... |
| 日志正文 | Evaluating sync.if |

### History Day Packs & Version Days · `50377524368` · failure

- 时间：2026-12-18T20:01:57Z；触发：workflow_dispatch；提交：`0f461d958`
- 日志文件：`0_sync.txt`, `sync/system.txt`

| 类别 | 日志主要内容 |
| --- | --- |
| 步骤生命周期 | Post job cleanup. |
| 日志正文 | ﻿2026-12-18T20:02:04.2189306Z Current runner version: '2.338.2' |
| 日志正文 | Hosted Compute Agent |
| 日志正文 | Version: 20261207.648 |
| 日志正文 | Commit: 28fb6ac5947595b6550f32bd231881ac121b6eb5 |
| 日志正文 | Build Date: 2026-12-07T12:11:09Z |
| 步骤生命周期 | Job is waiting for a hosted runner to come online. |
| 步骤生命周期 | Job is about to start running on the hosted runner: GitHub Actions 1000017277 |
| 日志正文 | Evaluating sync.if |
| 日志正文 | Evaluating: success() |
| 日志正文 | Requested labels: ubuntu-latest |
| 日志正文 | Job defined at: rdtscx/tariff/.github/workflows/history-pack-sync.yml@refs/heads/main |

### Mobile Fetch & Build · `50339841999` · failure

- 时间：2026-12-18T16:36:14Z；触发：workflow_dispatch；提交：`62a324d70`
- 日志文件：`0_subsites.txt`, `1_build.txt`, `build/system.txt`, `subsites/system.txt`

| 类别 | 日志主要内容 |
| --- | --- |
| 心跳/新鲜度闸门 | [36;1m  [ "$ok" = "1" ] \|\| echo "::warning::$wf 本轮未派发，由看门狗 / 心跳兜底"[0m |
| 日志正文 | ﻿2026-12-18T16:36:23.8122438Z Current runner version: '2.338.2' |
| 日志正文 | Hosted Compute Agent |
| 日志正文 | Version: 20261207.648 |
| 日志正文 | Commit: 28fb6ac5947595b6550f32bd231881ac121b6eb5 |
| 日志正文 | Build Date: 2026-12-07T12:11:09Z |
| 心跳/新鲜度闸门 | [36;1m# 手动选 default（或定时触发）时跟随仓库变量 SCRAPE_MODE / FOCUS_PROVS，[0m |
| 心跳/新鲜度闸门 | [36;1m# 也减少下轮定时前线上数据陈旧的概率。[0m |
| 工作流标注错误 | [36;1mif [ "$EC" -ne 0 ]; then echo "::error::移动抓取连续失败"; exit "$EC"; fi[0m |
| 心跳/新鲜度闸门 | [36;1mecho "已触发 Fetch Status"[0m |
| 心跳/新鲜度闸门 | [36;1m  echo "已触发 History Day Packs & Version Days"[0m |
| 心跳/新鲜度闸门 | 已触发 Fetch Status |
| 心跳/新鲜度闸门 | 已触发 History Day Packs & Version Days |
| 步骤生命周期 | Post job cleanup. |
| 步骤生命周期 | Job is about to start running on the hosted runner: GitHub Actions 1000017107 |
| 步骤生命周期 | Job is waiting for a hosted runner to come online. |
| 日志正文 | Evaluating build.if |
| 日志正文 | Evaluating: success() |
| 日志正文 | Requested labels: ubuntu-latest |
| 日志正文 | Job defined at: rdtscx/tariff/.github/workflows/mobile-build.yml@refs/heads/main |
| 步骤生命周期 | Job is waiting for a hosted runner to come online. |
| 步骤生命周期 | Job is about to start running on the hosted runner: GitHub Actions 1000017108 |

### Mobile Fetch & Build · `50319173267` · failure

- 时间：2026-12-18T14:47:48Z；触发：schedule；提交：`16a687bd7`
- 日志文件：`0_subsites.txt`, `1_build.txt`, `build/system.txt`, `subsites/system.txt`

| 类别 | 日志主要内容 |
| --- | --- |
| 心跳/新鲜度闸门 | [36;1m  [ "$ok" = "1" ] \|\| echo "::warning::$wf 本轮未派发，由看门狗 / 心跳兜底"[0m |
| 日志正文 | ﻿2026-12-18T15:24:43.9874549Z Current runner version: '2.338.2' |
| 日志正文 | Hosted Compute Agent |
| 日志正文 | Version: 20261207.648 |
| 日志正文 | Commit: 28fb6ac5947595b6550f32bd231881ac121b6eb5 |
| 日志正文 | Build Date: 2026-12-07T12:11:09Z |
| 心跳/新鲜度闸门 | [36;1m# 手动选 default（或定时触发）时跟随仓库变量 SCRAPE_MODE / FOCUS_PROVS，[0m |
| 心跳/新鲜度闸门 | [36;1m# 也减少下轮定时前线上数据陈旧的概率。[0m |
| 工作流标注错误 | [36;1mif [ "$EC" -ne 0 ]; then echo "::error::移动抓取连续失败"; exit "$EC"; fi[0m |
| 心跳/新鲜度闸门 | [36;1mecho "已触发 Fetch Status"[0m |
| 心跳/新鲜度闸门 | [36;1m  echo "已触发 History Day Packs & Version Days"[0m |
| 心跳/新鲜度闸门 | 已触发 Fetch Status |
| 心跳/新鲜度闸门 | 已触发 History Day Packs & Version Days |
| 步骤生命周期 | Post job cleanup. |
| 步骤生命周期 | Job is waiting for a hosted runner to come online. |
| 步骤生命周期 | Job is about to start running on the hosted runner: GitHub Actions 1000017073 |
| 日志正文 | Requested labels: ubuntu-latest |
| 日志正文 | Job defined at: rdtscx/tariff/.github/workflows/mobile-build.yml@refs/heads/main |
| 日志正文 | Waiting for a runner to pick up this job... |
| 日志正文 | Evaluating build.if |
| 步骤生命周期 | Job is waiting for a hosted runner to come online. |
| 步骤生命周期 | Job is about to start running on the hosted runner: GitHub Actions 1000017074 |

### Mobile Fetch & Build · `50312861650` · failure

- 时间：2026-12-18T14:13:22Z；触发：workflow_dispatch；提交：`62de0df76`
- 日志文件：`0_build.txt`, `1_subsites.txt`, `build/system.txt`, `subsites/system.txt`

| 类别 | 日志主要内容 |
| --- | --- |
| 心跳/新鲜度闸门 | [36;1m# 手动选 default（或定时触发）时跟随仓库变量 SCRAPE_MODE / FOCUS_PROVS，[0m |
| 心跳/新鲜度闸门 | [36;1m# 也减少下轮定时前线上数据陈旧的概率。[0m |
| 工作流标注错误 | [36;1mif [ "$EC" -ne 0 ]; then echo "::error::移动抓取连续失败"; exit "$EC"; fi[0m |
| 心跳/新鲜度闸门 | [36;1mecho "已触发 Fetch Status"[0m |
| 心跳/新鲜度闸门 | [36;1m  echo "已触发 History Day Packs & Version Days"[0m |
| 心跳/新鲜度闸门 | 已触发 Fetch Status |
| 心跳/新鲜度闸门 | 已触发 History Day Packs & Version Days |
| 步骤生命周期 | Post job cleanup. |
| 心跳/新鲜度闸门 | [36;1m  [ "$ok" = "1" ] \|\| echo "::warning::$wf 本轮未派发，由看门狗 / 心跳兜底"[0m |
| 日志正文 | ﻿2026-12-18T14:13:31.3787641Z Current runner version: '2.338.2' |
| 日志正文 | Hosted Compute Agent |
| 日志正文 | Version: 20261207.648 |
| 日志正文 | Commit: 28fb6ac5947595b6550f32bd231881ac121b6eb5 |
| 日志正文 | Build Date: 2026-12-07T12:11:09Z |
| 步骤生命周期 | Job is waiting for a hosted runner to come online. |
| 步骤生命周期 | Job is about to start running on the hosted runner: GitHub Actions 1000017036 |
| 日志正文 | Requested labels: ubuntu-latest |
| 日志正文 | Job defined at: rdtscx/tariff/.github/workflows/mobile-build.yml@refs/heads/main |
| 日志正文 | Waiting for a runner to pick up this job... |
| 日志正文 | Evaluating build.if |
| 步骤生命周期 | Job is waiting for a hosted runner to come online. |
| 步骤生命周期 | Job is about to start running on the hosted runner: GitHub Actions 1000017035 |

### Mobile Fetch & Build · `50292599421` · failure

- 时间：2026-12-18T12:11:35Z；触发：workflow_dispatch；提交：`62598995f`
- 日志文件：`0_build.txt`, `1_subsites.txt`, `build/system.txt`, `subsites/system.txt`

| 类别 | 日志主要内容 |
| --- | --- |
| 心跳/新鲜度闸门 | [36;1m# 手动选 default（或定时触发）时跟随仓库变量 SCRAPE_MODE / FOCUS_PROVS，[0m |
| 心跳/新鲜度闸门 | [36;1m# 也减少下轮定时前线上数据陈旧的概率。[0m |
| 工作流标注错误 | [36;1mif [ "$EC" -ne 0 ]; then echo "::error::移动抓取连续失败"; exit "$EC"; fi[0m |
| 心跳/新鲜度闸门 | [36;1mecho "已触发 Fetch Status"[0m |
| 心跳/新鲜度闸门 | [36;1m  echo "已触发 History Day Packs & Version Days"[0m |
| 心跳/新鲜度闸门 | 已触发 Fetch Status |
| 心跳/新鲜度闸门 | 已触发 History Day Packs & Version Days |
| 步骤生命周期 | Post job cleanup. |
| 心跳/新鲜度闸门 | [36;1m  [ "$ok" = "1" ] \|\| echo "::warning::$wf 本轮未派发，由看门狗 / 心跳兜底"[0m |
| 日志正文 | ﻿2026-12-18T12:11:42.2002118Z Current runner version: '2.338.2' |
| 日志正文 | Hosted Compute Agent |
| 日志正文 | Version: 20261207.648 |
| 日志正文 | Commit: 28fb6ac5947595b6550f32bd231881ac121b6eb5 |
| 日志正文 | Build Date: 2026-12-07T12:11:09Z |
| 步骤生命周期 | Job is about to start running on the hosted runner: GitHub Actions 1000017006 |
| 步骤生命周期 | Job is waiting for a hosted runner to come online. |
| 日志正文 | Evaluating build.if |
| 日志正文 | Evaluating: success() |
| 日志正文 | Requested labels: ubuntu-latest |
| 日志正文 | Job defined at: rdtscx/tariff/.github/workflows/mobile-build.yml@refs/heads/main |
| 步骤生命周期 | Job is waiting for a hosted runner to come online. |
| 步骤生命周期 | Job is about to start running on the hosted runner: GitHub Actions 1000017005 |

### Unicom Fetch & Build · `50274893926` · failure

- 时间：2026-12-18T10:20:04Z；触发：workflow_dispatch；提交：`1d5c8cc4b`
- 日志文件：`0_build.txt`, `build/system.txt`

| 类别 | 日志主要内容 |
| --- | --- |
| 抓取结果 | [36;1mpython3 -c "import json;d=json.load(open('../lt/data/latest.json',encoding='utf-8'));print('[联通] updated =',d.get('updated'),'\| 板块 =',len(d.get('sections',[])))"[0m |
| 步骤退出码 | ##[error]Process completed with exit code 1. |
| 心跳/新鲜度闸门 | [36;1mecho "已触发 Fetch Status"[0m |
| 心跳/新鲜度闸门 | [36;1m  echo "已触发 History Day Packs & Version Days"[0m |
| 心跳/新鲜度闸门 | 已触发 Fetch Status |
| 心跳/新鲜度闸门 | 已触发 History Day Packs & Version Days |
| 步骤生命周期 | Post job cleanup. |
| 步骤生命周期 | Job is about to start running on the hosted runner: GitHub Actions 1000016988 |
| 步骤生命周期 | Job is waiting for a hosted runner to come online. |
| 日志正文 | Requested labels: ubuntu-latest |
| 日志正文 | Job defined at: rdtscx/tariff/.github/workflows/unicom-build.yml@refs/heads/main |
| 日志正文 | Waiting for a runner to pick up this job... |
| 日志正文 | Evaluating build.if |

### Mobile Fetch & Build · `50273206247` · failure

- 时间：2026-12-18T10:09:50Z；触发：workflow_dispatch；提交：`75d8ba5ae`
- 日志文件：`0_subsites.txt`, `1_build.txt`, `build/system.txt`, `subsites/system.txt`

| 类别 | 日志主要内容 |
| --- | --- |
| 心跳/新鲜度闸门 | [36;1m  [ "$ok" = "1" ] \|\| echo "::warning::$wf 本轮未派发，由看门狗 / 心跳兜底"[0m |
| 日志正文 | ﻿2026-12-18T10:10:00.4721486Z Current runner version: '2.338.2' |
| 日志正文 | Hosted Compute Agent |
| 日志正文 | Version: 20261207.648 |
| 日志正文 | Commit: 28fb6ac5947595b6550f32bd231881ac121b6eb5 |
| 日志正文 | Build Date: 2026-12-07T12:11:09Z |
| 心跳/新鲜度闸门 | [36;1m# 手动选 default（或定时触发）时跟随仓库变量 SCRAPE_MODE / FOCUS_PROVS，[0m |
| 心跳/新鲜度闸门 | [36;1m# 也减少下轮定时前线上数据陈旧的概率。[0m |
| 工作流标注错误 | [36;1mif [ "$EC" -ne 0 ]; then echo "::error::移动抓取连续失败"; exit "$EC"; fi[0m |
| 心跳/新鲜度闸门 | [36;1mecho "已触发 Fetch Status"[0m |
| 心跳/新鲜度闸门 | [36;1m  echo "已触发 History Day Packs & Version Days"[0m |
| 心跳/新鲜度闸门 | 已触发 Fetch Status |
| 心跳/新鲜度闸门 | 已触发 History Day Packs & Version Days |
| 步骤生命周期 | Post job cleanup. |
| 步骤生命周期 | Job is about to start running on the hosted runner: GitHub Actions 1000016972 |
| 步骤生命周期 | Job is waiting for a hosted runner to come online. |
| 日志正文 | Requested labels: ubuntu-latest |
| 日志正文 | Job defined at: rdtscx/tariff/.github/workflows/mobile-build.yml@refs/heads/main |
| 日志正文 | Waiting for a runner to pick up this job... |
| 日志正文 | Evaluating build.if |
| 步骤生命周期 | Job is about to start running on the hosted runner: GitHub Actions 1000016973 |
| 步骤生命周期 | Job is waiting for a hosted runner to come online. |

### Unicom Fetch & Build · `50251859945` · failure

- 时间：2026-12-18T07:53:23Z；触发：workflow_dispatch；提交：`b46d57562`
- 日志文件：`0_build.txt`, `build/system.txt`

| 类别 | 日志主要内容 |
| --- | --- |
| 抓取结果 | [36;1mpython3 -c "import json;d=json.load(open('../lt/data/latest.json',encoding='utf-8'));print('[联通] updated =',d.get('updated'),'\| 板块 =',len(d.get('sections',[])))"[0m |
| 步骤退出码 | ##[error]Process completed with exit code 1. |
| 心跳/新鲜度闸门 | [36;1mecho "已触发 Fetch Status"[0m |
| 心跳/新鲜度闸门 | [36;1m  echo "已触发 History Day Packs & Version Days"[0m |
| 心跳/新鲜度闸门 | 已触发 Fetch Status |
| 心跳/新鲜度闸门 | 已触发 History Day Packs & Version Days |
| 步骤生命周期 | Post job cleanup. |
| 步骤生命周期 | Job is about to start running on the hosted runner: GitHub Actions 1000016925 |
| 步骤生命周期 | Job is waiting for a hosted runner to come online. |
| 日志正文 | Requested labels: ubuntu-latest |
| 日志正文 | Job defined at: rdtscx/tariff/.github/workflows/unicom-build.yml@refs/heads/main |
| 日志正文 | Waiting for a runner to pick up this job... |
| 日志正文 | Evaluating build.if |

### Unicom Fetch & Build · `50040044313` · failure

- 时间：2026-12-17T11:15:28Z；触发：workflow_dispatch；提交：`c3769156b`
- 日志文件：`0_build.txt`, `build/system.txt`

| 类别 | 日志主要内容 |
| --- | --- |
| 抓取结果 | [36;1mpython3 -c "import json;d=json.load(open('../lt/data/latest.json',encoding='utf-8'));print('[联通] updated =',d.get('updated'),'\| 板块 =',len(d.get('sections',[])))"[0m |
| 步骤退出码 | ##[error]Process completed with exit code 1. |
| 心跳/新鲜度闸门 | [36;1mecho "已触发 Fetch Status"[0m |
| 心跳/新鲜度闸门 | [36;1m  echo "已触发 History Day Packs & Version Days"[0m |
| 心跳/新鲜度闸门 | 已触发 Fetch Status |
| 步骤生命周期 | Post job cleanup. |
| 步骤生命周期 | Job is waiting for a hosted runner to come online. |
| 步骤生命周期 | Job is about to start running on the hosted runner: GitHub Actions 1000016409 |
| 日志正文 | Evaluating build.if |
| 日志正文 | Evaluating: success() |
| 日志正文 | Requested labels: ubuntu-latest |
| 日志正文 | Job defined at: rdtscx/tariff/.github/workflows/unicom-build.yml@refs/heads/main |

### Unicom Fetch & Build · `50010169258` · failure

- 时间：2026-12-17T08:27:04Z；触发：schedule；提交：`3f87ebad9`
- 日志文件：`0_build.txt`, `build/system.txt`

| 类别 | 日志主要内容 |
| --- | --- |
| 抓取结果 | [36;1mpython3 -c "import json;d=json.load(open('../lt/data/latest.json',encoding='utf-8'));print('[联通] updated =',d.get('updated'),'\| 板块 =',len(d.get('sections',[])))"[0m |
| 步骤退出码 | ##[error]Process completed with exit code 1. |
| 心跳/新鲜度闸门 | [36;1mecho "已触发 Fetch Status"[0m |
| 心跳/新鲜度闸门 | [36;1m  echo "已触发 History Day Packs & Version Days"[0m |
| 心跳/新鲜度闸门 | 已触发 Fetch Status |
| 心跳/新鲜度闸门 | 已触发 History Day Packs & Version Days |
| 步骤生命周期 | Post job cleanup. |
| 步骤生命周期 | Job is about to start running on the hosted runner: GitHub Actions 1000016380 |
| 步骤生命周期 | Job is waiting for a hosted runner to come online. |
| 日志正文 | Evaluating build.if |
| 日志正文 | Evaluating: success() |
| 日志正文 | Requested labels: ubuntu-latest |
| 日志正文 | Job defined at: rdtscx/tariff/.github/workflows/unicom-build.yml@refs/heads/main |

### Unicom Fetch & Build · `50009491271` · failure

- 时间：2026-12-17T08:23:01Z；触发：workflow_dispatch；提交：`3e89059bc`
- 日志文件：`0_build.txt`, `build/system.txt`

| 类别 | 日志主要内容 |
| --- | --- |
| 抓取结果 | [36;1mpython3 -c "import json;d=json.load(open('../lt/data/latest.json',encoding='utf-8'));print('[联通] updated =',d.get('updated'),'\| 板块 =',len(d.get('sections',[])))"[0m |
| 步骤退出码 | ##[error]Process completed with exit code 1. |
| 心跳/新鲜度闸门 | [36;1mecho "已触发 Fetch Status"[0m |
| 心跳/新鲜度闸门 | [36;1m  echo "已触发 History Day Packs & Version Days"[0m |
| 心跳/新鲜度闸门 | 已触发 Fetch Status |
| 心跳/新鲜度闸门 | 已触发 History Day Packs & Version Days |
| 步骤生命周期 | Post job cleanup. |
| 步骤生命周期 | Job is waiting for a hosted runner to come online. |
| 步骤生命周期 | Job is about to start running on the hosted runner: GitHub Actions 1000016338 |
| 日志正文 | Evaluating build.if |
| 日志正文 | Evaluating: success() |
| 日志正文 | Requested labels: ubuntu-latest |
| 日志正文 | Job defined at: rdtscx/tariff/.github/workflows/unicom-build.yml@refs/heads/main |

### Unicom Fetch & Build · `49995745985` · failure

- 时间：2026-12-17T06:52:52Z；触发：workflow_dispatch；提交：`3d36becb0`
- 日志文件：`0_build.txt`, `build/system.txt`

| 类别 | 日志主要内容 |
| --- | --- |
| 抓取结果 | [36;1mpython3 -c "import json;d=json.load(open('../lt/data/latest.json',encoding='utf-8'));print('[联通] updated =',d.get('updated'),'\| 板块 =',len(d.get('sections',[])))"[0m |
| 步骤退出码 | ##[error]Process completed with exit code 1. |
| 心跳/新鲜度闸门 | [36;1mecho "已触发 Fetch Status"[0m |
| 心跳/新鲜度闸门 | [36;1m  echo "已触发 History Day Packs & Version Days"[0m |
| 心跳/新鲜度闸门 | 已触发 Fetch Status |
| 心跳/新鲜度闸门 | 已触发 History Day Packs & Version Days |
| 步骤生命周期 | Post job cleanup. |
| 步骤生命周期 | Job is waiting for a hosted runner to come online. |
| 步骤生命周期 | Job is about to start running on the hosted runner: GitHub Actions 1000016321 |
| 日志正文 | Evaluating build.if |
| 日志正文 | Evaluating: success() |
| 日志正文 | Requested labels: ubuntu-latest |
| 日志正文 | Job defined at: rdtscx/tariff/.github/workflows/unicom-build.yml@refs/heads/main |

### Unicom Fetch & Build · `49972083490` · failure

- 时间：2026-12-17T03:59:55Z；触发：workflow_dispatch；提交：`32aebc2f4`
- 日志文件：`0_build.txt`, `build/system.txt`

| 类别 | 日志主要内容 |
| --- | --- |
| 抓取结果 | [36;1mpython3 -c "import json;d=json.load(open('../lt/data/latest.json',encoding='utf-8'));print('[联通] updated =',d.get('updated'),'\| 板块 =',len(d.get('sections',[])))"[0m |
| 步骤退出码 | ##[error]Process completed with exit code 1. |
| 心跳/新鲜度闸门 | [36;1mecho "已触发 Fetch Status"[0m |
| 心跳/新鲜度闸门 | [36;1m  echo "已触发 History Day Packs & Version Days"[0m |
| 心跳/新鲜度闸门 | 已触发 Fetch Status |
| 心跳/新鲜度闸门 | 已触发 History Day Packs & Version Days |
| 步骤生命周期 | Post job cleanup. |
| 步骤生命周期 | Job is about to start running on the hosted runner: GitHub Actions 1000016287 |
| 步骤生命周期 | Job is waiting for a hosted runner to come online. |
| 日志正文 | Evaluating build.if |
| 日志正文 | Evaluating: success() |
| 日志正文 | Requested labels: ubuntu-latest |
| 日志正文 | Job defined at: rdtscx/tariff/.github/workflows/unicom-build.yml@refs/heads/main |

## 四、结论与后续

- 区间内真实失败运行 **29** 次；取消运行以 Pages 构建并发覆盖与心跳/workflow_run 互斥为主，非故障。
- 已识别并修复的错误逻辑见第二节；剩余 `HTTP_ERR` / `TIMEOUT` 类由线路容灾与重试兜底，持续观察。
- 报表由 `scripts/log_audit.py` 生成，可由 `.github/workflows/log-report.yml` 定时重跑。
## 五、本次定时任务自动修复执行记录

- `mobile` 清单自检通过，无需修复
- `unicom` 清单自检通过，无需修复
- `telecom` 清单自检通过，无需修复
- `gb` 清单自检通过，无需修复

自动修复触发站点数：0 个（0 表示全部健康）


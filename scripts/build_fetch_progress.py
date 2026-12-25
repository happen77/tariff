#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成四站抓取进度快照 data/fetch_progress.json（抓取状态弹窗进度条数据源）。

兼容两套抓取链路：
  1) 分省分散抓取：按当前 2 小时节拍窗口内「分省抓取 · <运营商>」工作流的
     完成数 / 总数计算真实百分比；
  2) 整站全量抓取（当前主力）：按四站主抓取工作流的运行状态与最近平均耗时
     给出进行中百分比，完成后 100%。

各站「HH:MM:SS 完成抓取」单独取自 <site>/data/latest.json 的 updated
（归一化为北京时间），与抓取状态弹窗的时间口径完全一致。

由 ops-heartbeat.yml 常驻循环调用；内容无实质变化或距上次生成不足 90 秒
时不提交，避免高频写文件拖慢 Pages 部署。

用法：
  GITHUB_TOKEN=... python3 scripts/build_fetch_progress.py
"""
import argparse
import base64
import datetime
import glob
import json
import os
import sys
import time
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITES = [
    ("mobile", "移动", "mobile-build.yml", "data/latest.json", 8),
    ("unicom", "联通", "unicom-build.yml", "lt/data/latest.json", 0),
    ("telecom", "电信", "telecom-build.yml", "dx/data/latest.json", 0),
    ("gb", "广电", "gb-build.yml", "gd/data/latest.json", 0),
]
SLOT = 7200
MIN_INTERVAL = 90
ACTIVE = ("in_progress", "queued", "waiting")


def api_get(url, token, accept="application/vnd.github+json"):
    req = urllib.request.Request(url, headers={
        "Authorization": "Bearer " + token,
        "Accept": accept,
        "User-Agent": "fetch-progress",
    })
    with urllib.request.urlopen(req, timeout=40) as r:
        return json.loads(r.read().decode("utf-8"))


def api_put_json(path, obj, token, repo):
    url = "https://api.github.com/repos/%s/contents/%s" % (repo, path)
    body = json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
    for attempt in range(6):
        sha = None
        try:
            cur = api_get(url + "?ref=main", token)
            sha = cur.get("sha")
            if cur.get("encoding") == "base64":
                old = json.loads(base64.b64decode(cur["content"]).decode("utf-8"))
                if strip_time(old) == strip_time(obj):
                    print("[progress] 内容未变化，跳过提交")
                    return False
        except Exception as e:
            if "404" not in str(e):
                print("[warn] 读取旧文件失败: %s" % e)
        payload = {
            "message": "chore(status): 更新四站抓取进度",
            "content": base64.b64encode(body.encode("utf-8")).decode("ascii"),
            "branch": "main",
        }
        if sha:
            payload["sha"] = sha
        req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"),
                                     method="PUT", headers={
                                         "Authorization": "Bearer " + token,
                                         "Accept": "application/vnd.github+json",
                                         "Content-Type": "application/json",
                                         "User-Agent": "fetch-progress",
                                     })
        try:
            with urllib.request.urlopen(req, timeout=40) as r:
                r.read()
            return True
        except Exception as e:
            if "409" not in str(e) or attempt == 5:
                raise
            print("[warn] 409 写入冲突，重试 (%d/6)" % (attempt + 1))
            time.sleep(1 + attempt)
    return False


def strip_time(obj):
    if not isinstance(obj, dict):
        return obj
    return {k: v for k, v in obj.items() if k != "generated_at"}


def epoch(text):
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M:%SZ",
                "%Y-%m-%d %H:%M", "%Y-%m-%dT%H:%M:%S"):
        try:
            dt = datetime.datetime.strptime(str(text or "").strip(), fmt)
            return dt.replace(tzinfo=datetime.timezone.utc).timestamp()
        except ValueError:
            continue
    return None


def done_hms_of(prefix, now_utc):
    try:
        latest = json.load(open(os.path.join(ROOT, prefix), encoding="utf-8"))
    except Exception:
        return ""
    t = epoch(latest.get("updated"))
    if t is None:
        return ""
    if t > now_utc + 600:
        t -= 8 * 3600
    return datetime.datetime.fromtimestamp(
        t + 8 * 3600, datetime.timezone.utc).strftime("%H:%M:%S")


def total_of(key):
    return len(glob.glob(os.path.join(ROOT, ".github", "workflows", "prov-%s-*.yml" % key)))


def collect_prov_runs(repo, token, since_epoch):
    """检测分省任务是否在运行；活跃时返回每个 workflow 的最新一次运行。"""
    best = {}
    for page in (1, 2):
        url = "https://api.github.com/repos/%s/actions/runs?per_page=100&page=%d" % (repo, page)
        try:
            j = api_get(url, token)
        except Exception as e:
            print("[warn] 拉取 runs 第 %d 页失败: %s" % (page, e))
            break
        runs = j.get("workflow_runs") or []
        for r in runs:
            name = str(r.get("name") or "")
            if not name.startswith("分省抓取 · "):
                continue
            created = epoch(r.get("created_at"))
            if created is None or (created < since_epoch and r.get("status") != "in_progress"):
                continue
            wid = r.get("workflow_id")
            prev = best.get(wid)
            if prev is None or int(r.get("id") or 0) > int(prev.get("id") or 0):
                best[wid] = r
    return list(best.values())


def main_wf_info(repo, token, wf, now_utc):
    """取主抓取工作流最近一次运行 + 最近有效完成的平均耗时（秒）。"""
    url = "https://api.github.com/repos/%s/actions/workflows/%s/runs?per_page=8" % (repo, wf)
    try:
        runs = api_get(url, token).get("workflow_runs") or []
    except Exception as e:
        print("[warn] 读取 %s 失败: %s" % (wf, e))
        return None, 900
    latest = runs[0] if runs else None
    durations = []
    for r in runs:
        if r.get("status") != "completed" or r.get("conclusion") != "success":
            continue
        a, b = epoch(r.get("run_started_at") or r.get("created_at")), epoch(r.get("updated_at"))
        if a is not None and b is not None and 120 < b - a < 7200:
            durations.append(b - a)
    avg = sum(durations) / len(durations) if durations else 900
    return latest, avg


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--token", default=os.getenv("GITHUB_TOKEN") or "")
    ap.add_argument("--repo", default=os.getenv("GITHUB_REPOSITORY") or "rdtscx/tariff")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--local", action="store_true", help="只写本地文件，不提交到仓库")
    args = ap.parse_args()
    if not args.token:
        print("缺少 GITHUB_TOKEN", file=sys.stderr)
        return 2

    now = time.time()
    repo = args.repo
    path = "data/fetch_progress.json"
    if not args.force:
        try:
            cur = api_get("https://api.github.com/repos/%s/contents/%s?ref=main" % (repo, path),
                          args.token)
            old = json.loads(base64.b64decode(cur["content"]).decode("utf-8"))
            t = epoch(old.get("generated_at"))
            if t is not None and now - t < MIN_INTERVAL and strip_time(old).get("sites"):
                print("[progress] 距上次生成不足 %d 秒，跳过" % MIN_INTERVAL)
                return 0
        except Exception:
            pass

    slot_start = int(now // SLOT) * SLOT
    prov_runs = collect_prov_runs(repo, args.token, slot_start - 1800)
    counts = {k: {"done": 0, "active": 0} for k, _, _, _, _ in SITES}
    for r in prov_runs:
        name = str(r.get("name") or "")
        for key, label, _, _, _ in SITES:
            if (" · %s " % label) in name or (" · %s（" % label) in name:
                if r.get("status") == "completed":
                    counts[key]["done"] += 1
                elif r.get("status") in ACTIVE:
                    counts[key]["active"] += 1
                break
    use_prov = any(v["done"] or v["active"] for v in counts.values())

    sites = {}
    for key, label, wf, latest_path, _tz in SITES:
        done_hms = done_hms_of(latest_path, now)
        if use_prov:
            total = total_of(key) or 32
            done = min(counts[key]["done"], total)
            active = counts[key]["active"]
            state = "running" if active else "done"
            pct = min(99, round(done * 100 / total)) if active else round(done * 100 / total)
            mode = "prov"
        else:
            latest, avg = main_wf_info(repo, args.token, wf, now)
            active = bool(latest and latest.get("status") in ACTIVE)
            state = "running" if active else "done"
            if active:
                created = epoch(latest.get("run_started_at") or latest.get("created_at"))
                elapsed = max(0, now - created) if created is not None else 0
                pct = max(5, min(99, round(elapsed * 100 / max(avg, 120))))
            else:
                pct = 100
            mode = "main"
        sites[key] = {
            "state": state,
            "pct": pct,
            "done_hms": done_hms,
            "mode": mode,
        }

    bj = datetime.datetime.fromtimestamp(now + 8 * 3600, datetime.timezone.utc)
    payload = {
        "generated_at": bj.strftime("%Y-%m-%d %H:%M:%S"),
        "slot": datetime.datetime.fromtimestamp(
            slot_start + 8 * 3600, datetime.timezone.utc).strftime("%Y-%m-%d %H:%M:%S"),
        "sites": sites,
    }
    print(json.dumps(payload, ensure_ascii=False))
    if args.local:
        out = os.path.join(ROOT, path)
        tmp = out + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=1)
        os.replace(tmp, out)
    else:
        api_put_json(path, payload, args.token, repo)
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""计算主站与三子站「下一次成功抓取」的预计时间（北京时间，精确到秒）。

严格真实数据，无任何估算/捏造：
  1. 从主仓 git 历史读取四站 <prefix>data/latest.json 每个提交的 updated 字段；
     每次成功抓取的收尾都会写入该文件，因此提交历史就是真实的成功抓取记录。
  2. latest.json 的 updated 存在 UTC / 北京时间两种写入口径
     （见 scripts/merge_round_commit.py 与 .github/workflows/fetch-status.yml），
     用提交作者时间（UTC，唯一无歧义）作为锚点，在 UTC 与 UTC-8 两个候选中
     取距离提交时间更近者，归一化成 UTC epoch。
  3. 按 7200 秒（北京时间 0/2/4/…/22 点整）节拍窗口分组，每轮取该窗口内
     最大的归一化完成时刻，耗时 = 完成时刻 - 窗口起点，仅保留 0 <= 耗时 < 7200 的真实轮次。

计算口径（与产品要求一一对应）：
  - 基准窗口 BASELINE_DAYS = 14 天：递进平均的「起点」按近 14 天设定；
  - 数据范围 DATA_DAYS = 2 天：仅使用近两天真实成功的抓取轮次（当前仓库真实
    可用历史也恰好为近两天，绝不补造更早数据）；若日后历史变长，只需调大
    DATA_DAYS 即可自然过渡到完整 14 天基准；
  - 每成功抓取一次，依次递进，计算「从该轮到起点」所有轮次的累计平均耗时；
    以最近一次递进得到的平均耗时作为该站平均抓取速度；
  - 目标节拍：当前 2 小时窗口尚无成功记录时取当前窗口起点（如 04:00:00），
    否则取下一窗口起点；预计完成时间 = 目标节拍起点 + 平均耗时。

产物 data/fetch_eta.json 由本脚本提交到 main，供 index.html 抓取状态弹窗读取；
进度条仍完全由 data/fetch_progress.json 的真实进度驱动，本脚本不改动进度。

用法：
  GITHUB_TOKEN=... python3 scripts/build_fetch_eta.py
  python3 scripts/build_fetch_eta.py --local     # 仅写本地文件，不提交
"""
import argparse
import base64
import datetime
import json
import os
import sys
import time
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITES = [
    ("mobile", "中国移动", "data/latest.json"),
    ("unicom", "中国联通", "lt/data/latest.json"),
    ("telecom", "中国电信", "dx/data/latest.json"),
    ("gb", "中国广电", "gd/data/latest.json"),
]
SLOT = 7200
BASELINE_DAYS = 14
DATA_DAYS = 2
TZ_OFFSET = 8 * 3600
POLICY = "real-git-history-only"
OUT_PATH = "data/fetch_eta.json"
API = "https://api.github.com/repos/"


def api_get(url, token, raw=False):
    accept = "application/vnd.github.raw" if raw else "application/vnd.github+json"
    last = None
    for attempt in range(5):
        req = urllib.request.Request(url, headers={
            "Authorization": "Bearer " + token,
            "Accept": accept,
            "User-Agent": "fetch-eta",
        })
        try:
            with urllib.request.urlopen(req, timeout=40) as r:
                return r.read().decode("utf-8")
        except urllib.error.HTTPError as e:
            last = e
            if e.code in (403, 429, 500, 502, 503, 504):
                time.sleep(1 + attempt * 2)
                continue
            if e.code == 404:
                return None
            raise
        except Exception as e:
            last = e
            time.sleep(1 + attempt)
    raise last


def api_json(url, token):
    txt = api_get(url, token)
    return json.loads(txt) if txt else None


def put_json(path, obj, token, repo):
    url = API + repo + "/contents/" + path
    body = json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
    for attempt in range(8):
        sha = None
        try:
            cur = api_json(url + "?ref=main", token)
            sha = cur.get("sha")
            old = json.loads(base64.b64decode(cur["content"]).decode("utf-8")) if cur.get("encoding") == "base64" else None
            if old and {k: v for k, v in old.items() if k != "generated_at"} == {k: v for k, v in obj.items() if k != "generated_at"}:
                print("[eta] 内容未变化，跳过提交")
                return False
        except Exception as e:
            if "404" not in str(e):
                print("[warn] 读取旧文件失败: %s" % e)
        payload = {
            "message": "chore(status): 更新四站预计抓取完成时间（真实历史递进平均）",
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
                                         "User-Agent": "fetch-eta",
                                     })
        try:
            with urllib.request.urlopen(req, timeout=40) as r:
                r.read()
            return True
        except urllib.error.HTTPError as e:
            if e.code == 409 and attempt < 7:
                print("[warn] 409 写入冲突，重试 (%d/8)" % (attempt + 1))
                time.sleep(1 + attempt)
                continue
            raise
    return False


def parse_epoch(text):
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M:%SZ",
                "%Y-%m-%d %H:%M", "%Y-%m-%dT%H:%M:%S"):
        try:
            return datetime.datetime.strptime(str(text or "").strip(), fmt).replace(
                tzinfo=datetime.timezone.utc).timestamp()
        except ValueError:
            continue
    return None


def bj_str(epoch_s):
    return datetime.datetime.fromtimestamp(epoch_s + TZ_OFFSET, datetime.timezone.utc).strftime(
        "%Y-%m-%d %H:%M:%S")


def hms(epoch_s):
    return bj_str(epoch_s)[-8:]


def normalize_updated(updated, commit_epoch):
    """用提交时间消除 latest.updated 的 UTC/北京时间双口径歧义。"""
    t = parse_epoch(updated)
    if t is None:
        return None
    cands = (t, t - TZ_OFFSET)
    best = min(cands, key=lambda x: abs(x - commit_epoch))
    if abs(best - commit_epoch) > SLOT:
        return None
    return best


def commits_since(repo, path, since_str, token):
    out = []
    for page in range(1, 11):
        url = "%s%s/commits?path=%s&since=%s&per_page=100&page=%d" % (
            API, repo, path, since_str, page)
        batch = api_json(url, token)
        if not isinstance(batch, list) or not batch:
            break
        out.extend(batch)
        if len(batch) < 100:
            break
    return out


def latest_updated(repo, path, sha, token):
    url = "%s%s/contents/%s?ref=%s" % (API, repo, path, sha)
    txt = api_get(url, token, raw=True)
    try:
        return json.loads(txt).get("updated")
    except Exception:
        return None


def load_cache(local):
    p = os.path.join(ROOT, OUT_PATH)
    try:
        if local:
            if not os.path.exists(p):
                return None
            return json.load(open(p, encoding="utf-8"))
        txt = api_get(API + os.getenv("GITHUB_REPOSITORY", "rdtscx/tariff") +
                      "/contents/" + OUT_PATH + "?ref=main",
                      os.getenv("GITHUB_TOKEN", ""), raw=True)
        return json.loads(txt) if txt else None
    except Exception as e:
        print("[warn] 读取已有 ETA 缓存失败，将全量重算: %s" % e)
        return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--token", default=os.getenv("GITHUB_TOKEN") or "")
    ap.add_argument("--repo", default=os.getenv("GITHUB_REPOSITORY") or "rdtscx/tariff")
    ap.add_argument("--local", action="store_true")
    args = ap.parse_args()
    if not args.token and not args.local:
        print("缺少 GITHUB_TOKEN", file=sys.stderr)
        return 2

    now = time.time()
    data_start = now - DATA_DAYS * 86400
    cache = load_cache(args.local)
    commit_dates = dict((cache or {}).get("seen_commits") or {})
    seen = set(commit_dates.keys())
    cached_rounds = (cache or {}).get("rounds") or {}
    since_str = (cache or {}).get("last_commit_date") or ""
    if since_str:
        t = parse_epoch(since_str)
        if t is not None:
            since_str = datetime.datetime.fromtimestamp(
                t - 60, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        else:
            since_str = ""
    if not since_str:
        since_str = datetime.datetime.fromtimestamp(
            data_start, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    print("[eta] since=%s, cached_rounds=%d, seen_commits=%d" % (
        since_str, sum(len(v) for v in cached_rounds.values()), len(seen)))

    # 收集增量提交；同一提交可能同时更新四个 latest.json，blob 按 (sha,path) 去重
    points = {key: [] for key, _, _ in SITES}
    blob_cache = {}
    newest_commit = parse_epoch(since_str) or 0
    for key, _, path in SITES:
        cs = commits_since(args.repo, path, since_str, args.token)
        print("[eta] %s 新增提交 %d" % (key, len(cs)))
        for c in cs:
            sha = c.get("sha") or ""
            cdate = c.get("commit", {}).get("author", {}).get("date") or ""
            ct = parse_epoch(cdate)
            if ct is None:
                continue
            if ct > newest_commit:
                newest_commit = ct
            commit_dates[sha] = cdate
            if sha in seen:
                continue
            bkey = (sha, path)
            if bkey not in blob_cache:
                blob_cache[bkey] = latest_updated(args.repo, path, sha, args.token)
            updated = blob_cache[bkey]
            t = normalize_updated(updated, ct)
            if t is None:
                continue
            points[key].append({"slot": int(t // SLOT) * SLOT, "done_epoch": int(t),
                                "commit_sha": sha, "updated": updated})

    sites = {}
    all_rounds = {}
    for key, name, path in SITES:
        by_slot = {}
        for r in (cached_rounds.get(key) or []) + points[key]:
            slot = int(r.get("slot") or 0)
            if slot < int(data_start // SLOT) * SLOT:
                continue
            done = int(r.get("done_epoch") or 0)
            if done < slot or done - slot >= SLOT:
                continue
            prev = by_slot.get(slot)
            if prev is None or done > prev["done_epoch"]:
                by_slot[slot] = {"slot": slot, "done_epoch": done,
                                 "duration_s": done - slot,
                                 "commit_sha": r.get("commit_sha", ""),
                                 "updated": r.get("updated", "")}
        rounds = [by_slot[s] for s in sorted(by_slot)]
        all_rounds[key] = rounds
        # 每成功抓取一次即依次递进，计算从该轮到起点之内所有轮次的累计平均速度
        prog = []
        total = 0
        for i, r in enumerate(rounds, 1):
            total += r["duration_s"]
            prog.append({"slot_bj": bj_str(r["slot"]), "duration_s": r["duration_s"],
                         "avg_s": int(round(total / i))})
        if not prog:
            sites[key] = {"name": name, "eta_hms": "", "eta_bj": "", "target_slot_bj": "",
                          "avg_s": None, "rounds": 0, "progression": []}
            print("[eta] %s 无真实成功轮次，不输出估算值" % key)
            continue
        avg_s = prog[-1]["avg_s"]
        cur_slot = int(now // SLOT) * SLOT
        # 当前窗口尚无成功记录 -> 预计本轮完成；否则预计下一轮完成
        target_slot = cur_slot if cur_slot not in by_slot else cur_slot + SLOT
        eta_epoch = target_slot + avg_s
        sites[key] = {
            "name": name,
            "eta_hms": hms(eta_epoch),
            "eta_bj": bj_str(eta_epoch),
            "eta_epoch": eta_epoch,
            "target_slot_bj": bj_str(target_slot),
            "avg_s": avg_s,
            "rounds": len(rounds),
            "first_slot_bj": bj_str(rounds[0]["slot"]),
            "last_slot_bj": bj_str(rounds[-1]["slot"]),
            "progression": prog,
        }
        print("[eta] %s rounds=%d avg=%ds (%dm%02ds) target=%s eta=%s" % (
            key, len(rounds), avg_s, avg_s // 60, avg_s % 60,
            bj_str(target_slot), bj_str(eta_epoch)))

    cutoff_str = datetime.datetime.fromtimestamp(
        data_start, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    commit_dates = {s: d for s, d in commit_dates.items() if d >= cutoff_str}
    payload = {
        "policy": POLICY,
        "generated_at": bj_str(now),
        "timezone": "Asia/Shanghai",
        "baseline_days": BASELINE_DAYS,
        "data_days": DATA_DAYS,
        "slot_seconds": SLOT,
        "origin_bj": bj_str(now - BASELINE_DAYS * 86400),
        "data_start_bj": bj_str(data_start),
        "last_commit_date": datetime.datetime.fromtimestamp(
            newest_commit, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ") if newest_commit else "",
        "sources": [p for _, _, p in SITES],
        "sites": sites,
        "rounds": all_rounds,
        # 仅保留近 DATA_DAYS 天内扫描过的提交，避免缓存无限增长
        "seen_commits": commit_dates,
    }
    if args.local:
        out = os.path.join(ROOT, OUT_PATH)
        tmp = out + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=1)
        os.replace(tmp, out)
        print("[eta] 已写入本地 " + OUT_PATH)
    else:
        put_json(OUT_PATH, payload, args.token, args.repo)
        print("[eta] 已提交 " + OUT_PATH)
    return 0


if __name__ == "__main__":
    sys.exit(main())

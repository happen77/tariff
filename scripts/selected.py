"""Edit targets.json at the repo root. Empty arrays disable a carrier."""
import json, os, shutil, subprocess, sys, tempfile, traceback
from pathlib import Path

root = Path(__file__).resolve().parents[1]
os.chdir(root)
def read(p):
    return json.loads(Path(p).read_text(encoding="utf8"))
def run(*cmd, cwd=root, **env):
    subprocess.run(cmd, cwd=cwd, env={**os.environ, **env}, check=True)

sites = dict(mobile='data', unicom='lt/data', telecom='dx/data', gb='gd/data')
cfg = read('targets.json')
if not isinstance(cfg, dict) or cfg.keys() - sites.keys():
    raise ValueError('Use mobile, unicom, telecom, gb')
plans = {}
for site, names in cfg.items():
    if not isinstance(names, list):
        raise ValueError(site)
    if not names:
        continue
    directory = Path(sites[site])
    options = {p.stem:p.stem for p in directory.glob('*.json')
               if (root/'.github/original-workflows'/f'prov-{site}-{p.stem}.yml').exists()}
    for row in read(directory/'latest.json')['sections']:
        if row['section'] in options:
            options[row['name']] = row['section']
    if any(n not in options for n in names):
        raise ValueError((site, names, sorted(options)))
    plans[site] = list(dict.fromkeys(options[n] for n in names))
print('Selected:', plans)
failed = []
for site, keys in plans.items():
    dest = Path(sites[site])
    marker = Path('/tmp/prov_degraded')
    try:
        marker.unlink(missing_ok=True)
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            out = work/'data'
            out.mkdir()
            for f in dest.glob('*.json'):
                shutil.copy2(f, out)
            scopes = ','.join(keys)
            if site == 'mobile':
                mobile = root/'pipelines/mobile'
                snaps = mobile/'snapshots'
                for key in keys:
                    (snaps/(key+'.json')).unlink(missing_ok=True)
                run(sys.executable, '-u', 'main.py', '--once', cwd=mobile,
                    SCRAPE_SECTIONS=scopes, PROVINCE_WORKERS='1', FETCH_WORKERS='3',
                    SELF_NOTIFY='0', FETCH_DEADLINE_SECONDS='1200')
                for folder in ('snapshots','_prev','_site'):
                    if Path(folder).exists():
                        raise RuntimeError('Expected clean runner: '+folder)
                Path('snapshots').mkdir()
                for key in keys:
                    shutil.copy2(snaps/(key+'.json'), 'snapshots')
                shutil.copytree(out, '_prev')
                run(sys.executable, 'scripts/build_site.py')
                out = root/'_site/data'
            else:
                run(sys.executable, '-u', site+'_pipeline.py', '--prev-dir', str(dest.resolve()),
                    '--out-dir', str(out), '--scopes', scopes, cwd=root/'pipelines',
                    **{site.upper()+'_SCOPE_WORKERS':'1'})
            if marker.exists():
                raise RuntimeError(marker.read_text()[:200])
            latest = read(out/'latest.json')
            rows = {r['section']:r for r in latest['sections']}
            for k in keys:
                file = k+'.json'
                d = read(out/file)
                old = read(dest/file)
                if d.get('error') or d.get('failed_categories') or not rows[k]['total'] or str(d.get('timestamp') or '') <= str(old.get('timestamp') or ''):
                    raise RuntimeError('Missing or stale: '+site+' '+k)
                print(site, k, d['timestamp'], rows[k]['total'])
            latest['sections'] = [rows[k] for k in keys]
            latest['default'] = keys[0]
            latest['updated'] = max(read(out/(k+'.json'))['timestamp'] for k in keys)
            (out/'latest.json').write_text(json.dumps(latest,ensure_ascii=False),encoding='utf8')
            files = [out/(k+'.json') for k in keys]
            files += [out/f for f in ('latest.json','history.json','history_recent.json','_miss.json') if (out/f).exists()]
            files += list((out/'hist').glob('*.json'))
            for f in files:
                target = dest/f.relative_to(out)
                target.parent.mkdir(exist_ok=True,parents=True)
                shutil.copy2(f,target)
            run('git','add','--',str(dest))
            Path('.selected-ready').touch()
    except Exception:
        traceback.print_exc()
        failed.append(site)
if failed:
    sys.exit('Failed: '+str(failed))

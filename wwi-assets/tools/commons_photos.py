"""Patiently download detail photos from a Wikimedia Commons category (private modelling reference).
Usage: commons_photos.py <Category:Name> <outdir> <keyword-regex> <max>
Retries on 429 with long backoff; 3 s between downloads."""
import requests, time, json, sys, re, os
cat, outdir, kwarg, mx = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
by_index = bool(re.fullmatch(r'[0-9,]+', kwarg))
kw = None if by_index else re.compile(kwarg, re.I)
os.makedirs(outdir, exist_ok=True)
S = requests.Session(); S.headers['User-Agent'] = 'wwi-asset-research/1.0 (personal game modelling reference)'
def api(params):
    for i in range(12):
        try:
            r = S.get('https://commons.wikimedia.org/w/api.php', params=params, timeout=30)
            if r.status_code == 200: return r.json()
            print('429/err', r.status_code, 'wait', 120, flush=True)
        except requests.RequestException as e:
            print('net error', type(e).__name__, 'wait 120', flush=True)
        time.sleep(120)
    raise SystemExit('gave up: rate limited')
d = api(dict(action='query', list='categorymembers', cmtitle=cat, cmtype='file', cmlimit=300, format='json'))
titles = [m['title'] for m in d['query']['categorymembers']]
print(len(titles), 'files in category', flush=True)
json.dump(titles, open(os.path.join(outdir, 'all_titles.json'), 'w'), indent=1)
pick = [titles[int(i)] for i in kwarg.split(',')] if by_index else [t for t in titles if kw.search(t)][:mx]
src_path = os.path.join(outdir, 'sources.json')
old = json.load(open(src_path)) if os.path.exists(src_path) else []
have = {m['title'] for m in old}
pick = [t for t in pick if t not in have]
meta = old
for t in pick:
  try:
    info = api(dict(action='query', titles=t, prop='imageinfo', iiprop='url|extmetadata', iiurlwidth=1400, format='json'))
    page = next(iter(info['query']['pages'].values()))['imageinfo'][0]
    url = page.get('thumburl') or page['url']
    ok = False
    for i in range(6):
        try:
            r = S.get(url, timeout=60)
            if r.status_code == 200: ok = True; break
            print('img', r.status_code, flush=True)
        except requests.RequestException as e:
            print('img net error', type(e).__name__, flush=True)
        time.sleep(60)
    if not ok: continue
    fn = re.sub(r'[^A-Za-z0-9._-]+', '_', t.replace('File:', ''))
    open(os.path.join(outdir, fn), 'wb').write(r.content)
    em = page.get('extmetadata', {})
    meta.append(dict(file=fn, title=t, page='https://commons.wikimedia.org/wiki/' + t.replace(' ', '_'),
                     license=em.get('LicenseShortName', {}).get('value'), artist=re.sub('<[^>]+>', '', em.get('Artist', {}).get('value', ''))))
    print('saved', fn, flush=True)
    json.dump(meta, open(src_path, 'w'), indent=1)
    time.sleep(3)
  except Exception as e:
    print('skip', t[:60], type(e).__name__, flush=True)
print('done', len(meta))

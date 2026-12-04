"""List files in a Wikimedia Commons category (polite, with backoff). Usage: commons_list.py <Category:Name> <out.json>"""
import requests, time, json, sys
cat, out = sys.argv[1], sys.argv[2]
S = requests.Session()
S.headers['User-Agent'] = 'wwi-asset-research/1.0 (personal game modelling reference)'
def get(params):
    for i in range(6):
        r = S.get('https://commons.wikimedia.org/w/api.php', params=params, timeout=30)
        if r.status_code == 200:
            return r.json()
        print('retry', r.status_code, flush=True)
        time.sleep(30 * (i + 1))
    raise SystemExit('still rate limited')
d = get(dict(action='query', list='categorymembers', cmtitle=cat, cmtype='file', cmlimit=200, format='json'))
files = [m['title'] for m in d['query']['categorymembers']]
json.dump(files, open(out, 'w'), indent=1)
print(len(files), 'files'); print('\n'.join(files))

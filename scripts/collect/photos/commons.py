"""Wikimedia Commons API の小さなクライアント（429 のときは Retry-After を守って待つ）。"""
import json, time, urllib.request, urllib.parse, urllib.error
UA = {'User-Agent': 'manabinavi-research/1.0 (static site build; low volume)'}
API = 'https://commons.wikimedia.org/w/api.php?'
def get(params, tries=8):
    u = API + urllib.parse.urlencode(dict(params, format='json'))
    for i in range(tries):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60))
        except urllib.error.HTTPError as e:
            if e.code != 429: raise
            time.sleep(int(e.headers.get('retry-after') or 40) + 5)
    raise RuntimeError('rate limited: ' + u[:120])
def download(url, path, tries=8):
    for i in range(tries):
        try:
            b = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30).read()
            open(path, 'wb').write(b); return True
        except urllib.error.HTTPError as e:
            if e.code != 429: return False
            time.sleep(int(e.headers.get('retry-after') or 40) + 5)
    return False
def imageinfo(titles, width=960):
    """titles: ['File:...'] → {title: imageinfo dict}（50件ずつ）"""
    out = {}
    for i in range(0, len(titles), 50):
        r = get(dict(action='query', prop='imageinfo', iiprop='url|extmetadata|size', iiurlwidth=width,
                     titles='|'.join(titles[i:i+50])))
        norm = {n['to']: n['from'] for n in r['query'].get('normalized', [])}
        for p in r['query']['pages'].values():
            if 'imageinfo' in p:
                out[norm.get(p['title'], p['title'])] = p['imageinfo'][0]
        time.sleep(3)
    return out

"""wd_urls.json（学校コード→Wikidata QID）の各項目から 設立日・児童数・画像・Commonsカテゴリ・日本語ラベルを取得 → wd.json
使い方: python3 wikidata.py <wd_urls.json>"""
import json, sys, urllib.request, urllib.parse
d = json.load(open(sys.argv[1]))
vals = ' '.join('wd:' + v['qid'] for v in d.values() if v and v.get('qid'))
Q = f'''SELECT ?s ?inc ?stu ?stuT ?img ?cat ?label WHERE {{ VALUES ?s {{ {vals} }}
OPTIONAL {{?s wdt:P571 ?inc}}
OPTIONAL {{?s p:P2196 ?st. ?st ps:P2196 ?stu. OPTIONAL{{?st pq:P585 ?stuT}} }}
OPTIONAL {{?s wdt:P18 ?img}}
OPTIONAL {{?s wdt:P373 ?cat}}
OPTIONAL {{?s rdfs:label ?label FILTER(lang(?label)='ja')}} }}'''
r = urllib.request.Request('https://query.wikidata.org/sparql', data=urllib.parse.urlencode({'query': Q}).encode(),
                           headers={'Accept': 'application/sparql-results+json', 'User-Agent': 'manabinavi-research/1.0 (static site build)'})
res = json.load(urllib.request.urlopen(r, timeout=120))
json.dump(res, open('wd.json', 'w'), ensure_ascii=False)
print('bindings', len(res['results']['bindings']))

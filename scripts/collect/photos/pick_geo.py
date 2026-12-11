"""geosearch.py の候補（geo_cand.json）から、学校の写真らしいものを自動で選ぶ → geo_ok.json
条件: ファイル名・説明・カテゴリに学校名の固有部分（「大学」「学園」などを除いた2文字以上）が入っていること。
同じ場所でも別の施設の写真は名前が合わないので落ちる。"""
import json, re, csv, os, unicodedata, html
REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')
nz = lambda s: unicodedata.normalize('NFKC', html.unescape(re.sub(r'<[^>]+>', '', s or '')))
m = {r['school_code']: r['name'] for r in csv.DictReader(open(os.path.join(REPO, 'data', 'schools_master.csv'), encoding='utf-8'))}
GEN = r'学校法人|大学|教育学部|附属|付属|系属|学園|学院|小学校|小学部|初等部|初等学校|初等科|国際|女子|の'
OK = re.compile(r'^(CC0|Public domain|PD.*|CC BY(-SA)? \d\.\d.*|Copyrighted free use)$', re.I)
out = {}
for c, pages in json.load(open('geo_cand.json')).items():
    toks = [t for t in re.split(GEN, nz(m.get(c, ''))) if len(t) >= 2]
    best = None
    for p in pages:
        ii = (p.get('imageinfo') or [None])[0]
        if not ii or ii.get('width', 0) < 640: continue
        md = ii.get('extmetadata', {})
        if not OK.match(nz(md.get('LicenseShortName', {}).get('value', ''))): continue
        txt = nz(p['title'] + ' ' + md.get('ImageDescription', {}).get('value', '') + ' ' +
                 md.get('ObjectName', {}).get('value', '') + ' ' + ' '.join(x['title'] for x in p.get('categories', [])))
        # 近くの市立・町立校など別の学校の写真を拾わない（学校名に無い「○○市立」等が説明にあれば落とす）
        if re.search(r'(市|町|村|区|都|道|府|県)立', txt) and not re.search(r'(市|町|村|区|都|道|府|県)立', nz(m.get(c, ''))):
            continue
        # 説明が「高等学校・中学校の建物」だけで小学校に触れていない写真は使わない（併設校の別の校舎）
        desc = nz(md.get('ImageDescription', {}).get('value', '') + ' ' + p['title'])
        if re.search(r'高等学校|中学校|高校|High school|Junior high', desc, re.I) and not re.search(r'小学|初等|Elementary|Primary', desc, re.I):
            continue
        if toks and any(t in txt for t in toks) and re.search('小学|初等|Elementary|Primary', txt, re.I):
            best = best or (p['title'], ii)
    if best: out[c] = best
json.dump(out, open('geo_ok.json', 'w'), ensure_ascii=False)
print('geo photos', len(out))

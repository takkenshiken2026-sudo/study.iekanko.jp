# 作業ディレクトリ（データ置き場）で実行する。例: cd $WORK && python3 <repo>/scripts/collect/geo/aerial.py
# 必要なデータは README（scripts/collect/README.md の「位置・最寄り駅・航空写真」）参照
import os
REPO=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','..'))
import json,math,io,os,time,urllib.request
from PIL import Image,ImageDraw
pos=json.load(open('pos.json'))
OUT=os.path.join(REPO,'assets','aerial'); os.makedirs(OUT,exist_ok=True)
os.makedirs('tiles',exist_ok=True)
W,H=720,450
def tile(z,x,y):
    f=f'tiles/{z}_{x}_{y}.jpg'
    if not os.path.exists(f):
        try:
            b=urllib.request.urlopen(f'https://cyberjapandata.gsi.go.jp/xyz/seamlessphoto/{z}/{x}/{y}.jpg',timeout=20).read()
        except Exception: b=b''
        open(f,'wb').write(b); time.sleep(0.05)
    b=open(f,'rb').read()
    return Image.open(io.BytesIO(b)).convert('RGB') if b else None
def make(c,lon,lat,z):
    n=2**z; px=(lon+180)/360*n*256; py=(1-math.log(math.tan(math.radians(lat))+1/math.cos(math.radians(lat)))/math.pi)/2*n*256
    x0,y0=px-W/2,py-H/2
    img=Image.new('RGB',(W,H))
    for tx in range(int(x0//256),int((x0+W)//256)+1):
        for ty in range(int(y0//256),int((y0+H)//256)+1):
            t=tile(z,tx,ty)
            if t is None: return None
            img.paste(t,(int(tx*256-x0),int(ty*256-y0)))
    d=ImageDraw.Draw(img); cx,cy=W/2,H/2
    d.ellipse((cx-9,cy-9,cx+9,cy+9),outline=(255,255,255),width=3); d.ellipse((cx-4,cy-4,cx+4,cy+4),fill=(230,60,40))
    return img
done={}
for c,v in pos.items():
    if not v or v['conf']=='低': continue
    f=f'{OUT}/{c.lower()}.webp'
    if os.path.exists(f): done[c]=json.load(open('aerial_meta.json')).get(c,18) if os.path.exists('aerial_meta.json') else 18; continue
    for z in (18,17):
        img=make(c,v['lon'],v['lat'],z)
        if img: img.save(f,'WEBP',quality=68); done[c]=z; break
json.dump(done,open('aerial_meta.json','w'))
print(len(done),sum(1 for z in done.values() if z==17))

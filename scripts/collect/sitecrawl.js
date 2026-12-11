// 学校の公式サイトを巡回して本文テキストを保存する（クラッシュしても再実行で続きから）
// usage: node sitecrawl.js in.json outdir [並列数] [mode]
//   in.json : [{"code": 学校コード, "urls": [公式サイトURL, 入試ページURL, ...]}]
//   outdir  : <code>.json に {code, pages:[{url,title,text,pdfs}]} を書き出す
//   mode    : profile（学校生活・特色）/ fee（学費・募集要項）/ result（入試結果）/ basics（沿革・年間行事・学校概要）
//             gaiyo（学校概要・学校要覧・児童数・学級数。要覧PDFのリンクも pdfs に残る）
// 途中で落ちた学校は .tmp が残り、次の実行で「空の結果」として飛ばす。run.sh のように繰り返し実行する。
const {chromium}=require('playwright');const fs=require('fs');
const list=JSON.parse(fs.readFileSync(process.argv[2]));const OUT=process.argv[3];const N=+(process.argv[4]||6);const MODE=process.argv[5]||'profile';
const SUBS={
 profile:/概要|学校案内|学校紹介|本校について|特色|特長|教育方針|教育理念|建学|カリキュラム|教育内容|英語|学校生活|一日|1日|年間行事|給食|ランチ|制服|スクールバス|通学|アフタースクール|学童|放課後|学費|納入金|費用|よくある|FAQ|Q&A|Ｑ＆Ａ|進学|進路|卒業生|入試結果|入試データ|応募状況|志願者|about|outline|feature|curriculum|english|life|lunch|bus|after|fee|tuition|faq|qa|career|shingaku/i,
 fee:/学費|納付金|納入金|校納金|授業料|諸費|費用|募集要項|要項|入試|入学|受験|admission|entry|exam|fee|tuition|guideline/i,
 basics:/沿革|歴史|あゆみ|歩み|年表|history|行事|イベント|event|schedule|年間|一年|1年|学校概要|概要|学校案内|学校紹介|数字|データ|about|outline|profile/i,
 gaiyo:/学校概要|概要|要覧|学校案内|学校紹介|本校について|本校の紹介|基本情報|学校データ|数字で見る|データで見る|児童数|学級数|在籍|学校経営|学校運営|学校評価|about|outline|gaiyo|gaiyou|youran|profile|overview|data/i,
 result:/入試結果|入試状況|選考結果|応募状況|応募者|志願者|志願状況|出願状況|抽選|募集状況|入試情報|入試データ|お知らせ|ニュース|news|topics|result|admission|entry|exam/i};
const SUB=SUBS[MODE];const MAXP=MODE==='fee'?14:16;const DEPTH=MODE==='fee'?5:(MODE==='basics'?4:3);
(async()=>{const b=await chromium.launch({proxy:process.env.HTTPS_PROXY||process.env.https_proxy?{server:process.env.HTTPS_PROXY||process.env.https_proxy}:undefined});
 const ctx=await b.newContext({userAgent:'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36'});
 for(const x of list){if(fs.existsSync(`${OUT}/${x.code}.tmp`)&&!fs.existsSync(`${OUT}/${x.code}.json`)){fs.writeFileSync(`${OUT}/${x.code}.json`,JSON.stringify({code:x.code,pages:[],crashed:true}));}}
 const q=list.filter(x=>!fs.existsSync(`${OUT}/${x.code}.json`));let i=0;
 async function visit(p,u){await p.goto(u,{waitUntil:'domcontentloaded',timeout:20000});await p.waitForTimeout(900);
   return await p.evaluate(()=>({final:location.href,title:document.title,text:(document.body?document.body.innerText:'').slice(0,60000),
     pdfs:[...document.querySelectorAll('a[href]')].map(a=>[a.innerText.trim().slice(0,60),a.href]).filter(x=>/\.pdf/i.test(x[1])),
     links:[...document.querySelectorAll('a[href]')].map(a=>[a.innerText.trim().replace(/\s+/g,' ').slice(0,40),a.href])}));}
 async function worker(){while(i<q.length){const s=q[i++];fs.writeFileSync(`${OUT}/${s.code}.tmp`,'');const p=await ctx.newPage();const rec={code:s.code,pages:[]};const seen=new Set();let todo=[...s.urls];let n=0;
   while(todo.length&&n<MAXP){const u=todo.shift();if(!u||seen.has(u)||/\.(pdf|jpg|png|zip|docx?|xlsx?)($|\?)/i.test(u))continue;seen.add(u);n++;
     try{const r=await visit(p,u);rec.pages.push({url:r.final,title:r.title,text:r.text,pdfs:r.pdfs});
       if(n<=DEPTH){let host;try{host=new URL(r.final).host}catch(e){host=''}
         for(const [t,h] of r.links){try{if(new URL(h).host===host&&SUB.test(t+' '+h)&&!seen.has(h)&&!todo.includes(h)&&todo.length<30&&!/#/.test(h.replace(/#$/,'')))todo.push(h);}catch(e){}}}
     }catch(e){rec.pages.push({url:u,err:e.message.slice(0,60)})}}
   await p.close();fs.writeFileSync(`${OUT}/${s.code}.json`,JSON.stringify(rec));fs.unlinkSync(`${OUT}/${s.code}.tmp`);}}
 await Promise.all(Array.from({length:N},worker));await b.close();console.log('done');})();

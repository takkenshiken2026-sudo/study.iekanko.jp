// usage: node imgscan.js in.json out.jsonl [concurrency]
const {chromium}=require('playwright');const fs=require('fs');
const list=JSON.parse(fs.readFileSync(process.argv[2]));const out=process.argv[3];const N=+(process.argv[4]||4);
const done=new Set(fs.existsSync(out)?fs.readFileSync(out,'utf8').split('\n').filter(Boolean).map(l=>JSON.parse(l).code):[]);
async function scan(page,url){
  await page.goto(url,{waitUntil:'domcontentloaded',timeout:30000});
  await page.waitForTimeout(3500);
  await page.evaluate(()=>window.scrollTo(0,600));await page.waitForTimeout(800);await page.evaluate(()=>window.scrollTo(0,0));
  return await page.evaluate(()=>{
    const abs=u=>{try{return new URL(u,location.href).href}catch(e){return ''}};
    const meta=n=>{const m=document.querySelector(`meta[property="${n}"],meta[name="${n}"]`);return m?abs(m.content):''};
    const imgs=[...document.images].map(i=>{const r=i.getBoundingClientRect();const inHeader=!!i.closest('header,#header,.header,h1,.logo,#logo,.site-title,.site-logo');
      return {src:abs(i.currentSrc||i.src),alt:(i.alt||'').slice(0,80),cls:((i.className&&i.className.baseVal!==undefined?i.className.baseVal:i.className)||'')+' '+(i.id||'')+' '+((i.parentElement&&i.parentElement.className)||'').toString().slice(0,60),
        nw:i.naturalWidth,nh:i.naturalHeight,w:Math.round(r.width),h:Math.round(r.height),top:Math.round(r.top+scrollY),inHeader}}).filter(x=>x.src&&!x.src.startsWith('data:'));
    const bgs=[];for(const el of document.querySelectorAll('body *')){const r=el.getBoundingClientRect();if(r.width<500||r.height<250||r.top+scrollY>1500)continue;const b=getComputedStyle(el).backgroundImage;const m=b&&b.match(/url\(["']?([^"')]+)/);if(m&&!m[1].startsWith('data:'))bgs.push({src:abs(m[1]),w:Math.round(r.width),h:Math.round(r.height),top:Math.round(r.top+scrollY),cls:(el.className||'').toString().slice(0,60)});if(bgs.length>15)break;}
    const svgs=[...document.querySelectorAll('header svg, h1 svg, .logo svg, #logo svg')].length;
    const txt=document.body?document.body.innerText:'';
    const notice=(txt.match(/[^\n。]{0,40}(無断(転載|使用|複製|転用|利用)|転載を禁|複製を禁|転載・複製)[^\n。]{0,40}/g)||[]).slice(0,3);
    const links=[...document.querySelectorAll('a[href]')].filter(a=>/校章|学校概要|学校案内|学校紹介|沿革|建学|本校について|About|about/.test(a.innerText+a.getAttribute('href'))).map(a=>({t:a.innerText.trim().slice(0,20),h:abs(a.getAttribute('href'))})).filter(l=>l.h.startsWith('http')&&!/\.pdf$/i.test(l.h)).slice(0,6);
    const icon=[...document.querySelectorAll('link[rel*="icon"]')].map(l=>abs(l.href));
    return {final:location.href,title:document.title,og:meta('og:image'),tw:meta('twitter:image'),imgs:imgs.slice(0,120),bgs,svgs,notice,links,icon};
  });
}
(async()=>{const b=await chromium.launch({proxy:{server:process.env.HTTPS_PROXY||process.env.https_proxy}});
  const ctx=await b.newContext({userAgent:'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36',viewport:{width:1366,height:900}});
  const q=list.filter(x=>!done.has(x.code));let i=0;
  async function worker(){while(i<q.length){const s=q[i++];const page=await ctx.newPage();const rec={code:s.code,url:s.url};
    try{rec.top=await scan(page,s.url);
      const hasEmb=rec.top.imgs.some(x=>/校章|emblem|crest|kosho|kousyo|koushou|kosyo/i.test(x.alt+x.src+x.cls));
      if(!hasEmb){rec.sub=[];for(const l of rec.top.links.filter(l=>/校章|学校概要|沿革|建学|本校について/.test(l.t)).slice(0,2)){try{const r=await scan(page,l.h);rec.sub.push({page:l.h,imgs:r.imgs.filter(x=>/校章|emblem|crest|kosho|kousyo|koushou|kosyo|logo|ロゴ|mark/i.test(x.alt+x.src+x.cls)).slice(0,10),notice:r.notice});}catch(e){}}}
    }catch(e){rec.err=e.message.slice(0,100)}
    await page.close();fs.appendFileSync(out,JSON.stringify(rec)+'\n');}}
  await Promise.all(Array.from({length:N},worker));await b.close();})();

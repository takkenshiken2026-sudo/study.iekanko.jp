// usage: node imgscan2.js in.json out.jsonl [conc]   in: [{code,urls:[...],need:"ep"}]
const {chromium}=require('playwright');const fs=require('fs');
const list=JSON.parse(fs.readFileSync(process.argv[2]));const out=process.argv[3];const N=+(process.argv[4]||5);
const done=new Set(fs.existsSync(out)?fs.readFileSync(out,'utf8').split('\n').filter(Boolean).map(l=>JSON.parse(l).code):[]);
const SUB=/校章|学校概要|学校案内|学校紹介|沿革|建学|本校について|施設|校舎|キャンパス|環境|概要|about|gaiyo|gaiyou|outline|facility|facilities|campus|history|introduction|校長|教育方針/i;
async function scan(page,url){
  await page.goto(url,{waitUntil:'domcontentloaded',timeout:30000});await page.waitForTimeout(3000);
  for(const y of [700,1400,2100]){await page.evaluate(y=>window.scrollTo(0,y),y);await page.waitForTimeout(400);} await page.evaluate(()=>window.scrollTo(0,0));
  return await page.evaluate((SUBsrc)=>{const SUB=new RegExp(SUBsrc,'i');
    const abs=u=>{try{return new URL(u,location.href).href}catch(e){return ''}};
    const meta=n=>{const m=document.querySelector(`meta[property="${n}"],meta[name="${n}"]`);return m?abs(m.content):''};
    const near=el=>{let e=el;for(let k=0;k<3&&e;k++){e=e.parentElement;if(e&&e.innerText&&e.innerText.length<400&&/校章/.test(e.innerText))return true;}return false;};
    const imgs=[...document.images].map(i=>{const r=i.getBoundingClientRect();return {src:abs(i.currentSrc||i.src),alt:(i.alt||'').slice(0,80),cls:((i.className&&i.className.baseVal!==undefined?i.className.baseVal:i.className)||'')+' '+((i.parentElement&&i.parentElement.className)||'').toString().slice(0,60),
      nw:i.naturalWidth,nh:i.naturalHeight,w:Math.round(r.width),h:Math.round(r.height),top:Math.round(r.top+scrollY),inHeader:!!i.closest('header,#header,.header,h1,.logo,#logo,.site-title,.site-logo'),near:near(i)}}).filter(x=>x.src&&!x.src.startsWith('data:')&&(x.w>=40||x.nw>=80));
    const bgs=[];for(const el of document.querySelectorAll('body *')){const r=el.getBoundingClientRect();if(r.width<400||r.height<200||r.top+scrollY>3500)continue;const b=getComputedStyle(el).backgroundImage;const m=b&&b.match(/url\(["']?([^"')]+)/);if(m&&!m[1].startsWith('data:'))bgs.push({src:abs(m[1]),w:Math.round(r.width),h:Math.round(r.height),top:Math.round(r.top+scrollY),cls:(el.className||'').toString().slice(0,60)});if(bgs.length>20)break;}
    const txt=document.body?document.body.innerText:'';
    const notice=(txt.match(/[^\n。]{0,40}(無断(転載|使用|複製|転用|利用)|転載を禁|複製を禁|転載・複製)[^\n。]{0,40}/g)||[]).slice(0,3);
    const links=[...document.querySelectorAll('a[href]')].map(a=>({t:a.innerText.trim().replace(/\s+/g,' ').slice(0,30),h:abs(a.getAttribute('href'))})).filter(l=>l.h.startsWith('http')&&!/\.(pdf|jpg|png|zip)$/i.test(l.h)&&SUB.test(l.t+' '+l.h));
    const icon=[...document.querySelectorAll('link[rel*="icon"]')].map(l=>abs(l.href));
    return {final:location.href,title:document.title,og:meta('og:image'),imgs:imgs.slice(0,150),bgs,notice,links:links.slice(0,40),icon};
  },SUB.source);
}
(async()=>{const b=await chromium.launch({proxy:{server:process.env.HTTPS_PROXY||process.env.https_proxy}});
  const ctx=await b.newContext({userAgent:'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36',viewport:{width:1366,height:900}});
  const q=list.filter(x=>!done.has(x.code));let i=0;
  async function worker(){while(i<q.length){const s=q[i++];const page=await ctx.newPage();const rec={code:s.code,pages:[]};const seen=new Set();
    let todo=[...s.urls];let n=0;
    while(todo.length&&n<8){const u=todo.shift();if(!u||seen.has(u))continue;seen.add(u);n++;
      try{const r=await scan(page,u);r.url=u;rec.pages.push(r);
        if(n<=2){const host=new URL(r.final).host;const ls=r.links.filter(l=>{try{return new URL(l.h).host===host}catch(e){return false}});
          ls.sort((a,b)=>(/校章/.test(b.t+b.h)?2:/施設|校舎|キャンパス|campus|facilit/i.test(b.t+b.h)?1:0)-(/校章/.test(a.t+a.h)?2:/施設|校舎|キャンパス|campus|facilit/i.test(a.t+a.h)?1:0));
          for(const l of ls.slice(0,6))if(!seen.has(l.h))todo.push(l.h);}
      }catch(e){rec.pages.push({url:u,err:e.message.slice(0,80)})}}
    await page.close();fs.appendFileSync(out,JSON.stringify(rec)+'\n');}}
  await Promise.all(Array.from({length:N},worker));await b.close();console.log('done');})();

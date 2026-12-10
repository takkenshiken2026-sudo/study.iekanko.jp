// usage: node pastq_pw.js in.tsv out.jsonl   (tsv: code \t name \t url1 \t url2 ...)
const {chromium}=require('playwright');const fs=require('fs');
const KW=/過去問|過去の(?:入試|入学|考査)?問題|入試問題|入学試験問題|考査問題|出題例|問題例|例題|サンプル問題|入試問題集/;
const NAV=/入試|入学|募集|要項|考査|受験|説明会|admission|nyushi|boshu|entrance/i;
const rows=fs.readFileSync(process.argv[2],'utf8').trim().split('\n').map(l=>l.split('\t'));
const out=process.argv[3];const done=new Set(fs.existsSync(out)?fs.readFileSync(out,'utf8').trim().split('\n').filter(Boolean).map(l=>JSON.parse(l).code):[]);
(async()=>{const b=await chromium.launch({proxy:{server:process.env.HTTPS_PROXY||process.env.https_proxy}});
async function visit(ctx,u){const p=await ctx.newPage();try{await p.goto(u,{waitUntil:'domcontentloaded',timeout:25000});await p.waitForTimeout(1500);
 return await p.evaluate(()=>({t:document.body?document.body.innerText:'',l:[...document.querySelectorAll('a')].map(a=>[a.innerText.trim().replace(/\s+/g,' ').slice(0,60),a.href])}));}catch(e){return {t:'',l:[],err:e.message.slice(0,60)}}finally{await p.close();}}
const queue=rows.filter(r=>!done.has(r[0]));
async function worker(){const ctx=await b.newContext({userAgent:'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36'});
 while(queue.length){const [code,name,...urls]=queue.shift();const res={code,name,pages:[]};const seen=new Set();let todo=[...new Set(urls.filter(Boolean))];let n=0;
  while(todo.length&&n<7){const u=todo.shift();if(seen.has(u)||/\.pdf($|\?)/i.test(u))continue;seen.add(u);n++;const r=await visit(ctx,u);
   const t=r.t.replace(/\s+/g,' ');const hits=[];let m;const re=new RegExp(KW.source,'g');while((m=re.exec(t))&&hits.length<6){hits.push(t.slice(Math.max(0,m.index-70),m.index+80));}
   const kl=r.l.filter(([a,h])=>KW.test(a));if(hits.length||kl.length)res.pages.push({url:u,hits,links:kl.slice(0,8)});
   if(n<=2){const host=new URL(u).host;for(const [a,h] of r.l){try{if(new URL(h).host===host&&NAV.test(a+' '+h)&&!seen.has(h)&&todo.length<8)todo.push(h);}catch(e){}}}
   for(const [a,h] of kl)if(!seen.has(h))todo.unshift(h);}
  res.n=n;fs.appendFileSync(out,JSON.stringify(res)+'\n');}
 await ctx.close();}
await Promise.all([1,2,3,4,5,6].map(worker));await b.close();console.log('done');})();

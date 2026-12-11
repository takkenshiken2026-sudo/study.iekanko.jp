const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();
const [u,sel,out,w]=process.argv.slice(2);const p=await b.newPage({viewport:{width:+w||1000,height:800}});
await p.goto('http://127.0.0.1:8765'+u);const hs=await p.$$('h2');let y0=null,y1=null;
for(const h of hs){const t=await h.innerText();const bb=await h.boundingBox();if(y0===null&&t.startsWith(sel))y0=bb.y;else if(y0!==null&&y1===null&&!t.startsWith('入試結果')&&!t.startsWith('学費'))y1=bb.y;}
await p.screenshot({path:out,fullPage:true,clip:{x:0,y:y0-10,width:+w||1000,height:Math.min(1800,(y1||y0+1200)-y0)}});await b.close();})();

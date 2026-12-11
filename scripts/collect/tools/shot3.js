const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();
const pages=process.argv.slice(2);
for(const [i,u] of pages.entries()) for(const [w,t] of [[1000,'pc'],[390,'sp']]){const p=await b.newPage({viewport:{width:w,height:800}});await p.goto('http://127.0.0.1:8765'+u);await p.waitForTimeout(800);await p.screenshot({path:`${process.env.OUT||"."}/v${i}_${t}.png`,fullPage:true,clip:undefined});await p.close();}
await b.close();})();

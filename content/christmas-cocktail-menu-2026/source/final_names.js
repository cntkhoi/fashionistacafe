const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();
for (const [f,w,h,out] of [['menu_names.html',148,210,'fc-christmas-cocktails_A5_names'],['menu_names_bleed.html',154,216,'fc-christmas-cocktails_A5_names_bleed3mm']]){
const pxw=Math.round(w/25.4*96),pxh=Math.round(h/25.4*96);
const p=await b.newPage({viewport:{width:pxw,height:pxh},deviceScaleFactor:300/96});
await p.goto('file://'+process.cwd()+'/'+f);await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(400);
if(f==='menu_names.html') await p.screenshot({path:out+'.png'});
await p.pdf({path:out+'.pdf',width:w+'mm',height:h+'mm',printBackground:true,preferCSSPageSize:true});await p.close()}
await b.close()})();

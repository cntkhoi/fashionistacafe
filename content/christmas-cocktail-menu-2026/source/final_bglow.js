const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();
for (const [f,w,h,out,png] of [['menu_burgundyglow.html',148,210,'fc-christmas-cocktails_A5_burgundyglow',1],['menu_burgundyglow_bleed.html',154,216,'fc-christmas-cocktails_A5_burgundyglow_bleed3mm',0],['menu_names_burgundyglow.html',148,210,'fc-christmas-cocktails_A5_names_burgundyglow',1],['menu_names_burgundyglow_bleed.html',154,216,'fc-christmas-cocktails_A5_names_burgundyglow_bleed3mm',0]]){
const p=await b.newPage({viewport:{width:Math.round(w/25.4*96),height:Math.round(h/25.4*96)},deviceScaleFactor:300/96});
await p.goto('file://'+process.cwd()+'/'+f);await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(400);
if(png) await p.screenshot({path:out+'.png'});
await p.pdf({path:out+'.pdf',width:w+'mm',height:h+'mm',printBackground:true,preferCSSPageSize:true});await p.close()}
await b.close()})();

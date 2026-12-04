const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1040,height:1640}});
await p.goto('file://'+process.cwd()+'/lace.html');await p.waitForTimeout(500);await p.screenshot({path:'lace.png',omitBackground:true});
const q=await b.newPage({viewport:{width:480,height:480}});await q.goto('file://'+process.cwd()+'/holly.html');await q.waitForTimeout(300);await q.screenshot({path:'holly.png',omitBackground:true});
await b.close();})();

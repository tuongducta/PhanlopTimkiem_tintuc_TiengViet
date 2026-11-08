// Bổ sung cho probe_light.cjs: tổ tiên có nền của ô nhập, expander (sau khi phân loại), spinner/progress có mặt trong CSS.
const { chromium } = require('playwright');
const wait = async (p) => { await p.waitForTimeout(800);
  await p.waitForFunction(() => document.querySelector('.stApp')?.getAttribute('data-test-script-state') === 'notRunning' && !/Running/.test(document.body.innerText), null, {timeout: 180000}).catch(()=>{}); await p.waitForTimeout(1200); };
const nav = async (p,i)=>{ await p.locator('[data-testid="stSidebar"] label[data-testid="stRadioOption"]').nth(i).click(); await wait(p); };
const chain = (p,q)=>p.evaluate((q)=>{let e=document.querySelector(q); const o=[]; while(e&&o.length<8){const s=getComputedStyle(e); o.push([e.tagName,e.getAttribute('data-testid')||e.getAttribute('data-baseweb')||e.getAttribute('role')||'',s.backgroundColor,s.color]); e=e.parentElement} return o},q);
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1440,height:900}});
await p.goto('http://127.0.0.1:8501/');await p.waitForSelector('[data-testid="stSidebar"]',{state:'attached'});await wait(p);
await p.locator('[data-testid="stSidebar"] [data-testid="stSelectbox"] button').click();await p.waitForTimeout(500);
await p.locator('[role="listbox"] [role="option"]').filter({hasText:'Sáng'}).click();await wait(p);
const R={};
await nav(p,0);
R.textarea_chain=await chain(p,'[data-testid="stTextArea"] textarea');
R.select_chain=await chain(p,'[data-testid="stSelectbox"] input');
await p.locator('button',{hasText:'Thể thao'}).click(); await wait(p);
await p.locator('button',{hasText:'Phân loại ngay'}).click(); await wait(p);
R.pills_chain=await chain(p,'[data-testid="stButtonGroup"] button');
R.exp = await p.evaluate(()=>{const s=document.querySelector('[data-testid="stExpander"] summary'); if(!s) return 'MISSING'; const ic=s.querySelector('[data-testid="stIconMaterial"]'); const sv=s.querySelector('svg'); return {summary:[getComputedStyle(s).backgroundColor,getComputedStyle(s).color], icon: ic?getComputedStyle(ic).color:null, svg: sv?getComputedStyle(sv).color:null, details:getComputedStyle(s.parentElement).backgroundColor, iconText: ic?ic.innerText:null}});
await p.locator('[data-testid="stExpander"] summary').first().click(); await p.waitForTimeout(1500);
R.df = await p.evaluate(()=>{const d=document.querySelector('[data-testid="stDataFrame"]'); return d? {bg:getComputedStyle(d).backgroundColor, has:true}:null});
const v=p.viewportSize(); await p.setViewportSize({width:1440,height:3000}); await p.waitForTimeout(1000);
await p.locator('[data-testid="stExpander"]').first().screenshot({path:'b2-sang/expander-open-crop.png'});
console.log(JSON.stringify(R,null,1));
await b.close()})()

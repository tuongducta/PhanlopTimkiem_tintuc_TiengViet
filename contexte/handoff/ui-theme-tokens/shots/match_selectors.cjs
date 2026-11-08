// Đếm số phần tử khớp của từng bộ chọn trong SHARED_B2 + LIGHT_CSS (bảng Sáng) trên DOM thật.
const { chromium } = require('playwright'); const sels=require('./b2-light-selectors.json');
const wait = async (p) => { await p.waitForTimeout(800);
  await p.waitForFunction(() => document.querySelector('.stApp')?.getAttribute('data-test-script-state') === 'notRunning' && !/Running/.test(document.body.innerText), null, {timeout: 180000}).catch(()=>{}); await p.waitForTimeout(1200); };
const nav = async (p,i)=>{ await p.locator('[data-testid="stSidebar"] label[data-testid="stRadioOption"]').nth(i).click(); await wait(p); };
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1440,height:900}});
await p.goto('http://127.0.0.1:8501/');await p.waitForSelector('[data-testid="stSidebar"]',{state:'attached'});await wait(p);
await p.locator('[data-testid="stSidebar"] [data-testid="stSelectbox"] button').click();await p.waitForTimeout(400);
await p.locator('[role="listbox"] [role="option"]').filter({hasText:'Sáng'}).click();await wait(p);
const tot={}; const count=async(tag)=>{const r=await p.evaluate((s)=>s.map(q=>{try{return document.querySelectorAll(q.replace(/::placeholder/,'')).length}catch(e){return -1}}),sels); r.forEach((n,i)=>tot[sels[i]]=Math.max(tot[sels[i]]||0,n));};
await nav(p,0); await count('c0');
await p.locator('button',{hasText:'Thể thao'}).click(); await wait(p); await p.locator('button',{hasText:'Phân loại ngay'}).click(); await wait(p);
await p.locator('[data-testid="stExpander"] summary').first().click(); await p.waitForTimeout(1000); await count('c1');
await nav(p,1); await count('s0'); const q=p.locator('[data-testid="stTextInput"] input').first(); await q.fill('zzqxw'); await q.press('Enter'); await wait(p); await count('s1');
await p.locator('[data-testid="stSidebar"] [data-testid="stSelectbox"] button').click();await p.waitForTimeout(500); await count('open'); await p.keyboard.press('Escape');
for (const [s,n] of Object.entries(tot)) console.log(n===0?'0  KHÔNG KHỚP':String(n).padEnd(3),s);
await b.close()})()

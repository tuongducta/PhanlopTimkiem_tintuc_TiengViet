// Chiều cao vùng cuộn (stMain.scrollHeight) từng trang ở 4 bảng; đồng thời kiểm "giữ trang khi đổi bảng" và 1 khối style.
const { chromium } = require('playwright');
const names=['Tối cyan','Tối xanh lục','Tối cam','Sáng'];
const wait = async (p) => { await p.waitForTimeout(800);
  await p.waitForFunction(() => document.querySelector('.stApp')?.getAttribute('data-test-script-state') === 'notRunning' && !/Running/.test(document.body.innerText), null, {timeout: 180000}).catch(()=>{}); await p.waitForTimeout(1200); };
const nav = async (p,i)=>{ await p.locator('[data-testid="stSidebar"] label[data-testid="stRadioOption"]').nth(i).click(); await wait(p); };
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1440,height:900}});
await p.goto('http://127.0.0.1:8501/');await p.waitForSelector('[data-testid="stSidebar"]',{state:'attached'});await wait(p);
const out={};
// duyệt từng trang, trong mỗi trang đổi lần lượt 4 bảng (kiểm AC-8: trang không đổi)
for (const pg of [0,1,2,3]) { await nav(p,pg);
  for (const n of names) {
    await p.locator('[data-testid="stSidebar"] [data-testid="stSelectbox"] button').click();await p.waitForTimeout(400);
    await p.locator('[role="listbox"] [role="option"]').filter({hasText:n}).first().click();await wait(p);
    const r=await p.evaluate(()=>({h:document.querySelector('[data-testid="stMain"]').scrollHeight, bg:getComputedStyle(document.documentElement).getPropertyValue('--t2v-bg').trim(), styles:[...document.querySelectorAll('style')].filter(s=>s.textContent.includes('--t2v-bg:')).length, active:document.querySelector('[data-testid="stSidebar"] label[data-testid="stRadioOption"][data-checked="true"], [data-testid="stSidebar"] [role="radio"][aria-checked="true"]')?.innerText, h1:document.querySelector('.t2v-h1')?.innerText, sel:document.querySelector('[data-testid="stSidebar"] [data-testid="stSelectbox"] input').value}));
    (out[pg]=out[pg]||{})[n]=r; }
}
console.log(JSON.stringify(out,null,1)); await b.close()})()

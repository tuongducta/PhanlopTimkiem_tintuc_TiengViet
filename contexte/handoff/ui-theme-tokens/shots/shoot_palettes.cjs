// Chụp 4 trang + trạng thái phụ cho từng bảng màu; ghi số đo DOM ra JSON.
// Chạy: NODE_PATH=~/.npm/_npx/e41f203b7505f1fb/node_modules node shoot_palettes.cjs <thư mục shots> [tên bảng ...]
const { chromium } = require('playwright');
const fs = require('fs');
const base = process.argv[2];
const SLUG = {'Tối cyan':'toi-cyan','Tối xanh lục':'toi-xanh-luc','Tối cam':'toi-cam','Sáng':'sang'};
const names = process.argv.length > 3 ? process.argv.slice(3) : Object.keys(SLUG);
const wait = async (p) => { await p.waitForTimeout(800);
  await p.waitForFunction(() => document.querySelector('.stApp')?.getAttribute('data-test-script-state') === 'notRunning' && !/Running/.test(document.body.innerText), null, {timeout: 180000}).catch(()=>{});
  await p.waitForTimeout(1500); };
const tall = async (p, out, f) => { const v = p.viewportSize(); await p.setViewportSize({width:v.width,height:3000}); await p.waitForTimeout(1200); await p.screenshot({path:`${out}/${f}.png`}); await p.setViewportSize(v); await p.waitForTimeout(400); };
const nav = async (p,i)=>{ await p.locator('[data-testid="stSidebar"] label[data-testid="stRadioOption"]').nth(i).click(); await wait(p); };
const choose = async (p, name) => {
  await p.locator('[data-testid="stSidebar"] [data-testid="stSelectbox"] button').first().click(); await p.waitForTimeout(500);
  await p.locator('[role="listbox"] [role="option"]').filter({hasText:name}).first().click(); await wait(p); };
const metrics = (p) => p.evaluate(() => {
  const main = document.querySelector('[data-testid="stMain"]');
  const f = (q,pr)=>{const e=document.querySelector(q); return e?getComputedStyle(e)[pr]:null};
  return { h: document.body.scrollHeight, appH: document.querySelector('.stApp').scrollHeight,
    styles: [...document.querySelectorAll('style')].filter(s=>s.textContent.includes('--t2v-bg:')).length,
    bg: getComputedStyle(document.documentElement).getPropertyValue('--t2v-bg').trim(),
    h1font: f('.t2v-h1','fontFamily'), monofont: f('.t2v-mono','fontFamily'),
    secFs: f('.t2v-sec','fontSize'), flFs: f('.t2v-table .fl','fontSize'),
    path: (()=>{const e=document.querySelector('.fl.path'); if(!e) return null; const s=getComputedStyle(e); return [s.width,s.minWidth]})(),
    text: main ? main.innerText : '' }; });
(async () => {
  const b = await chromium.launch();
  for (const name of names) {
    const slug = SLUG[name]; const out = `${base}/b2-${slug}`; fs.mkdirSync(out,{recursive:true});
    const log = []; const L = (...a)=>{ const s=a.map(x=>typeof x==='string'?x:JSON.stringify(x)).join(' '); log.push(s); console.log(s); };
    const p = await b.newPage({ viewport: { width: 1440, height: 900 } });
    const errs=[]; p.on('pageerror',e=>errs.push(String(e)));
    await p.goto('http://127.0.0.1:8501/'); await p.waitForSelector('[data-testid="stSidebar"]',{state:'attached',timeout:90000}); await wait(p);
    L('initial select value', await p.locator('[data-testid="stSidebar"] [data-testid="stSelectbox"] input').first().inputValue());
    L('options', await (async()=>{ await p.locator('[data-testid="stSidebar"] [data-testid="stSelectbox"] button').first().click(); await p.waitForTimeout(500); const o = await p.locator('[role="listbox"] [role="option"]').allInnerTexts(); await p.keyboard.press('Escape'); await p.waitForTimeout(300); return o; })());
    await choose(p, name);
    const M = {};
    await nav(p,0);
    M.classifyEmpty = await metrics(p);
    await p.screenshot({path:`${out}/classify-empty.png`});
    L('palette', name, 'bg', M.classifyEmpty.bg, 'styles', M.classifyEmpty.styles);
    L('sec style', await p.evaluate(()=>{const e=document.querySelector('.t2v-sec'); const s=getComputedStyle(e); return [s.color,s.fontSize]}));
    await p.locator('button', {hasText:'Thể thao'}).click(); await wait(p);
    const go = p.locator('button', {hasText:'Phân loại ngay'});
    L('btn bg', await go.evaluate(e=>{const s=getComputedStyle(e); return [s.backgroundImage,s.color]}));
    await go.hover(); await p.waitForTimeout(500);
    await p.screenshot({path:`${out}/classify-btn-hover.png`});
    L('hover filter', await go.evaluate(e=>getComputedStyle(e).filter));
    L('hover color', await go.evaluate(e=>getComputedStyle(e).color));
    await go.click(); await wait(p);
    L('cfoot', await p.evaluate(()=>{const e=document.querySelector('.t2v-cfoot'); if(!e) return null; const s=getComputedStyle(e); return [s.color,s.fontSize]}));
    await tall(p,out,'classify-result'); M.classify = await metrics(p);
    await p.evaluate(()=>document.activeElement.blur());
    await go.focus(); await p.keyboard.press('Tab'); await p.keyboard.press('Shift+Tab'); await p.waitForTimeout(400);
    L('focus color', await go.evaluate(e=>getComputedStyle(e).color));
    await p.screenshot({path:`${out}/classify-btn-focus.png`});
    try { await p.locator('[data-testid="stExpander"] summary').first().click(); await p.waitForTimeout(1200); await tall(p,out,'classify-expander-open'); await p.locator('[data-testid="stExpander"] summary').first().click(); await p.evaluate(()=>window.scrollTo(0,0)); } catch(e){ L('expander err', String(e).slice(0,100)); }
    await nav(p,1);
    M.searchEmpty = await metrics(p);
    await p.screenshot({path:`${out}/search-empty.png`});
    await p.locator('button',{hasText:'giá vàng tăng mạnh'}).click(); await wait(p);
    L('fl/sc3', await p.evaluate(()=>['.t2v-table .fl','.t2v-sc3 small'].map(q=>{const e=document.querySelector(q); if(!e) return null; const s=getComputedStyle(e); return [q,s.color,s.fontSize,e.getBoundingClientRect().height]})));
    await tall(p,out,'search-result'); M.search = await metrics(p);
    const q = p.locator('[data-testid="stTextInput"] input').first();
    await q.fill('zzqxw'); await q.press('Enter'); await wait(p);
    await tall(p,out,'search-zzqxw');
    await nav(p,2); await tall(p,out,'data-eval'); M.data = await metrics(p);
    L('data cfoot', await p.evaluate(()=>document.querySelectorAll('.t2v-cfoot').length));
    await nav(p,3); await tall(p,out,'news-full'); M.news = await metrics(p);
    L('news', JSON.stringify(await p.evaluate(()=>({nan:/\bnan\b/i.test(document.body.innerText), tb:/Traceback|Exception/.test(document.body.innerText)}))));
    // đổi bảng khác rồi quay lại: giữ trang, 1 khối style
    L('errs', errs);
    fs.writeFileSync(`${out}/metrics.json`, JSON.stringify(M,null,1));
    fs.writeFileSync(`${base}/b2-${slug}.log`, log.join('\n')+'\n');
    await p.close();
  }
  await b.close();
})().catch(e=>{console.error(e);process.exit(1)});

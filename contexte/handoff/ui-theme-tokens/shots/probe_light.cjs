// Đo widget ở bảng Sáng trên DOM thật (getComputedStyle). Chạy: node probe_light.cjs [tên bảng]
const { chromium } = require('playwright');
const name = process.argv[2] || 'Sáng';
const wait = async (p) => { await p.waitForTimeout(800);
  await p.waitForFunction(() => document.querySelector('.stApp')?.getAttribute('data-test-script-state') === 'notRunning' && !/Running/.test(document.body.innerText), null, {timeout: 180000}).catch(()=>{}); await p.waitForTimeout(1200); };
const nav = async (p,i)=>{ await p.locator('[data-testid="stSidebar"] label[data-testid="stRadioOption"]').nth(i).click(); await wait(p); };
const cs = (p, q, props) => p.evaluate(([q,props])=>{const e=document.querySelector(q); if(!e) return 'MISSING'; const s=getComputedStyle(e); const o={}; props.forEach(k=>o[k]=s[k]); return o;},[q,props]);
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1440,height:900}});
await p.goto('http://127.0.0.1:8501/');await p.waitForSelector('[data-testid="stSidebar"]',{state:'attached'});await wait(p);
await p.locator('[data-testid="stSidebar"] [data-testid="stSelectbox"] button').click();await p.waitForTimeout(500);
await p.locator('[role="listbox"] [role="option"]').filter({hasText:name}).click();await wait(p);
const R={};
const BG=['backgroundColor','color'];
await nav(p,0);
R.textarea = await cs(p,'[data-testid="stTextArea"] textarea',BG);
R.textarea_wrap = await cs(p,'[data-testid="stTextArea"] [data-baseweb="textarea"]',BG);
R.textarea_placeholder = await cs(p,'[data-testid="stTextArea"] textarea::placeholder',BG);
R.textarea_ph_attr = await p.evaluate(()=>{const e=document.querySelector('[data-testid="stTextArea"] textarea'); return [e.placeholder, getComputedStyle(e,'::placeholder').color]});
R.sidebar_select_input = await cs(p,'[data-testid="stSidebar"] [data-testid="stSelectbox"] input',BG);
R.sidebar_select_group = await cs(p,'[data-testid="stSidebar"] [data-testid="stSelectbox"] [role="group"]',BG);
R.sidebar_select_svg = await cs(p,'[data-testid="stSidebar"] [data-testid="stSelectbox"] svg',['color','fill']);
R.pills_btn = await cs(p,'[data-testid="stPills"] button',BG);
R.pills_btn_all = await p.evaluate(()=>[...document.querySelectorAll('[data-testid="stPills"] button')].slice(0,3).map(e=>[e.tagName,e.getAttribute('data-testid'),getComputedStyle(e).backgroundColor,getComputedStyle(e).color]));
R.btn_all = await p.evaluate(()=>[...document.querySelectorAll('button')].map(e=>[e.getAttribute('data-testid'),e.innerText.slice(0,18),getComputedStyle(e).backgroundColor,getComputedStyle(e).color]).slice(0,40));
R.expander_icon = await cs(p,'[data-testid="stExpander"] summary [data-testid="stIconMaterial"]',['color']);
R.expander_svg = await cs(p,'[data-testid="stExpander"] summary svg',['color','fill']);
R.expander_summary = await cs(p,'[data-testid="stExpander"] summary',BG);
R.sidebar_collapse = await cs(p,'[data-testid="stSidebarCollapseButton"] [data-testid="stIconMaterial"]',['color']);
R.sidebar_radio_label = await cs(p,'[data-testid="stSidebar"] label[data-testid="stRadioOption"]',BG);
R.alert_info_classify = await p.evaluate(()=>[...document.querySelectorAll('[data-testid="stAlert"]')].length);
// danh sách thả xuống
await p.locator('[data-testid="stSidebar"] [data-testid="stSelectbox"] button').click();await p.waitForTimeout(600);
R.listbox = await cs(p,'[role="listbox"]',BG);
R.listbox_dd = await cs(p,'[data-testid="stSelectboxVirtualDropdown"]',['backgroundColor','color','borderTopColor']);
R.listbox_opts = await p.evaluate(()=>[...document.querySelectorAll('[role="listbox"] [role="option"]')].map(e=>[e.innerText,e.getAttribute('aria-selected'),getComputedStyle(e).backgroundColor,getComputedStyle(e).color, getComputedStyle(e.firstElementChild||e).color]));
await p.screenshot({path:`b2-listbox-${name==='Sáng'?'sang':'x'}.png`,clip:{x:0,y:500,width:400,height:400}});
await p.keyboard.press('Escape');await p.waitForTimeout(400);
// trang Tìm kiếm
await nav(p,1);
R.search_input = await cs(p,'[data-testid="stTextInput"] input',BG);
R.search_input_wrap = await cs(p,'[data-testid="stTextInput"] [data-baseweb="input"]',BG);
R.search_ph = await p.evaluate(()=>{const e=document.querySelector('[data-testid="stTextInput"] input'); return [e.placeholder, getComputedStyle(e,'::placeholder').color, getComputedStyle(e,'::placeholder').opacity]});
R.alert_info = await p.evaluate(()=>{const a=document.querySelector('[data-testid="stAlert"]'); if(!a) return null; const t=a.querySelector('p')||a; return {bg:getComputedStyle(a).backgroundColor, bd:getComputedStyle(a).borderTopColor, containerColor:getComputedStyle(a).color, pColor:getComputedStyle(t).color, svg:a.querySelector('svg')?getComputedStyle(a.querySelector('svg')).color:null, icon:a.querySelector('[data-testid="stIconMaterial"]')?getComputedStyle(a.querySelector('[data-testid="stIconMaterial"]')).color:null, inner:a.innerHTML.slice(0,300)}});
R.seg = await p.evaluate(()=>[...document.querySelectorAll('[data-testid="stButtonGroup"] button, [data-testid="stSegmentedControl"] button')].slice(0,4).map(e=>[e.getAttribute('aria-checked')||e.getAttribute('aria-pressed'),e.innerText.slice(0,12),getComputedStyle(e).backgroundColor,getComputedStyle(e).color]));
R.select_main = await cs(p,'[data-testid="stMain"] [data-testid="stSelectbox"] [role="group"]',BG);
R.select_main_input = await cs(p,'[data-testid="stMain"] [data-testid="stSelectbox"] input',BG);
// zzqxw
const q=p.locator('[data-testid="stTextInput"] input').first(); await q.fill('zzqxw'); await q.press('Enter'); await wait(p);
R.alert_warn = await p.evaluate(()=>{const a=document.querySelector('[data-testid="stAlert"]'); if(!a) return null; const t=a.querySelector('p')||a; return {bg:getComputedStyle(a).backgroundColor, bd:getComputedStyle(a).borderTopColor, pColor:getComputedStyle(t).color, svg:a.querySelector('svg')?getComputedStyle(a.querySelector('svg')).color:null, icon:a.querySelector('[data-testid="stIconMaterial"]')?getComputedStyle(a.querySelector('[data-testid="stIconMaterial"]')).color:null, testids:[...a.querySelectorAll('[data-testid]')].map(x=>x.getAttribute('data-testid'))}});
R.focus = await (async()=>{await q.focus(); await p.waitForTimeout(300); return cs(p,'[data-testid="stTextInput"] [data-baseweb="input"]',['borderTopColor','boxShadow'])})();
console.log(JSON.stringify(R,null,1));
await b.close()})()

"""Đo P1-P17 bằng hàm ratio() của contrast.py (ux-ui-agent-skills 2.10.0). Chạy từ thư mục gốc: .venv-exp/bin/python <file> [--md]"""
import sys, importlib.util
sys.path.insert(0, "src/system/app"); import theme
sp = importlib.util.spec_from_file_location("c", "/Users/ductuongta/.claude/plugins/cache/ux-ui-agent-skills/ux-ui-agent-skills/2.10.0/scripts/contrast.py")
C = importlib.util.module_from_spec(sp); sp.loader.exec_module(C)
def rgb(h): return list(C.parse_hex(h))
def trip(s): return [int(x) for x in s.split()]
def mix(fg, a, bg): return [round(a*f + (1-a)*b) for f, b in zip(fg, bg)]
def hx(c): return "#%02X%02X%02X" % tuple(c)
def R(fg, bg): return C.ratio(hx(fg), hx(bg))
def run(name):
    P = theme.PALETTES[name]; bg = rgb(P['bg']); out = []
    def add(pid, label, fg, bgc, thr):
        r = R(fg, bgc); out.append((pid, label, hx(fg), hx(bgc), r, thr, r >= thr))
    card = mix(trip(P['surface-rgb']), .72, bg); side = mix(trip(P['surface-rgb']), .92, bg)
    t = lambda k: rgb(P[k]); dim = mix(trip(P['surface-rgb']), .7, bg)  # ô kpi/mini/sc3
    for k in ('text','text-2','text-strong','text-em'): add('P1',f'{k} / thẻ',t(k),card,4.5); add('P1',f'{k} / thanh bên',t(k),side,4.5)
    add('P2','text-2 11px / ô kpi (bg .7)',t('text-2'),mix(trip(P['surface-rgb']),.7,bg),4.5)
    add('P2','text-2 11px / ô kpi trên bg trực tiếp (bg .7 = bg lớp)',t('text-2'),mix(bg,.7,bg),4.5)
    add('P3','text-input / ô nhập (bg .8)',t('text-input'),mix(bg,.8,card),4.5)
    add('P4','a1 / thẻ',t('a1'),card,4.5); add('P4','a1-text / thẻ',t('a1-text'),card,4.5)
    add('P4','a1-text / chip.hi',t('a1-text'),mix(trip(P['a1-deep-rgb']),.4,card),4.5)
    add('P5','a2-text / tag.i',t('a2-text'),mix(trip(P['a2-deep-rgb']),.4,card),4.5)
    add('P5','a2-text / badge.model',t('a2-text'),mix(t('a2'),.1,card),4.5)
    hl = mix(trip(P['a2-deep-rgb']),.3,card)
    add('P5','a2-text .85 / mrow.hl',mix(t('a2-text'),.85,hl),hl,4.5)
    add('P6','ok-text / st.ok',t('ok-text'),mix(trip(P['ok-500-rgb']),.15,card),4.5)
    add('P6','ok / thanh bên (10px)',t('ok'),side,4.5)
    add('P7','bad / thanh bên',t('bad'),side,4.5)
    add('P7','bad-text / st.bad',t('bad-text'),mix(trip(P['bad-500-rgb']),.15,card),4.5)
    ban = mix(trip(P['note-500-rgb']),.04,bg)
    add('P8','note-text / banner',t('note-text'),ban,4.5)
    add('P8','note-soft .9 / banner',mix(trip(P['note-soft-rgb']),.9,ban),ban,4.5)
    add('P8','note-fg (icon) / note-500 .1',t('note-fg'),mix(trip(P['note-500-rgb']),.1,ban),3)
    tx = mix(bg,.8,card); mk = mix(trip(P['mark-rgb']),.25,tx)
    add('P9','mark-fg / mark .25',t('mark-fg'),mk,4.5)
    add('P9','mark-fg / mark .4',t('mark-fg'),mix(trip(P['mark-rgb']),.4,tx),4.5)
    add('P10','score-text / thẻ stat',t('score-text'),card,4.5)
    add('P10','score-fg (icon) / score-deep .4',t('score-fg'),mix(trip(P['score-deep-rgb']),.4,card),3)
    g = P['btn-primary-bg']
    import re; ends = re.findall(r"#[0-9A-Fa-f]{6}", g)
    for e in ends: add('P11',f'btn-primary-fg / {e}',t('btn-primary-fg'),rgb(e),4.5)
    seg = re.findall(r"rgba?\(([^)]*)\)", P['seg-active-bg'])
    # seg-active-bg: chỉ có dạng rgba trực tiếp ở Sáng; ở bảng tối là công thức biến
    if 'var(' in P['seg-active-bg']:
        a2=trip(P['a2-600-rgb']) if 'a2-600-rgb' in P else rgb(P['a2-600']); a1=rgb(P['a1-500'])
        cols=[(a2,.4),(a1,.3)]
    else:
        cols=[(trip(s.split(')')[0].replace(',',' ').split('  ')[0]) if False else [int(x) for x in s.split(',')[:3]], float(s.split(',')[3])) for s in seg]
    for i,(c,a) in enumerate(cols): add('P12',f'a1-text / seg-active {["trái","phải"][i]}',t('a1-text'),mix(c,a,card),4.5)
    nav = rgb(P['a2-600']); add('P13','text-strong / nav-active đầu trái (a2-600 .3 sáng/.12)',t('text-strong'),mix(nav,.12 if P.get('light') else .30,side),4.5)
    add('P13','faint (icon) / thanh bên',t('faint'),side,3)
    for tone in ('cyan','sky','violet','amber','rose','emerald','indigo','lime','pink','blue','gray'):
        fg = P[f'cat-{tone}-fg']; bgv = P[f'cat-{tone}-bg']
        if bgv.startswith('rgba'):
            n=[float(x) for x in bgv[5:-1].split(',')]; b=mix(n[:3],n[3],card)
        else: b=mix(rgb(bgv),1,card)
        f=rgb(fg) if fg.startswith('#') else None
        add('P14',f'cat-{tone}',f,b,4.5)
    add('P15','selection-fg / neon',t('selection-fg'),t('neon'),4.5)
    h=P['heat']; hi=P['heat-text-hi']; lo=P['heat-text-lo']
    add('P17','heat-text-lo / heat[0] (ô nhỏ nhất)',rgb(lo),rgb(h[0]),4.5)
    add('P17','heat-text-hi / heat[1] (ô vừa > .5)',rgb(hi),rgb(h[1]),4.5)
    add('P17','heat-text-lo / heat[1] (ô vừa ≤ .5)',rgb(lo),rgb(h[1]),4.5)
    add('P17','heat-text-hi / heat[2] (ô lớn nhất)',rgb(hi),rgb(h[2]),4.5)
    if P.get('light'):
        add('P16','placeholder (text-2) / ô nhập sáng (bg .8 trên thẻ)',t('text-2'),mix(bg,.8,card),4.5)
        add('P16','listbox mục text / surface trắng',t('text'),[255,255,255],4.5)
        add('P16','listbox chọn a1-text / a1-deep .6 trên trắng',t('a1-text'),mix(trip(P['a1-deep-rgb']),.6,[255,255,255]),4.5)
        ib=mix(trip(P['note-500-rgb']),.08,bg); add('P16','st.info chữ note-text / nền .08',t('note-text'),ib,4.5)
        wb=mix(trip(P['warn-500-rgb']),.10,bg); add('P16','st.warning chữ warn-text / nền .10',t('warn-text'),wb,4.5)
        add('P16','st.info chữ thực đo (text #334155) / nền',rgb('#334155'),ib,4.5)
        add('P16','st.warning chữ thực đo (text #334155) / nền',rgb('#334155'),wb,4.5)
        add('P16','spinner/progress chữ text / bg',t('text'),bg,4.5)
    return out
if __name__ == "__main__":
    import json
    res = {n: run(n) for n in ('Tối xanh lục','Tối cam','Sáng')}
    for n,o in res.items():
        print("==",n)
        for pid,l,f,b,r,th,ok in o: print(f"{pid}\t{l}\t{f} / {b}\t{r:.2f}\t>={th}\t{'Đ' if ok else 'KHÔNG'}")
    json.dump({n:[list(x) for x in o] for n,o in res.items()}, open("/private/tmp/claude-501/contrast_b2.json","w"), ensure_ascii=False)

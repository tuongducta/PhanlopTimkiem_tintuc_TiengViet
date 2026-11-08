"""Kiểm B1: CSS sau khi giải biến phải bằng CSS cũ; không biến nào dùng mà chưa khai báo.
Chạy từ thư mục gốc: .venv-exp/bin/python contexte/handoff/ui-theme-tokens/logs/b1_equiv_check.py"""
import re, sys
sys.path.insert(0, 'src/system/app')
import theme
old = open('contexte/handoff/ui-theme-tokens/logs/streamlit_app.before_b1.py').read()
old = old.split('CSS = """', 1)[1].split('"""', 1)[0].replace('<style>', '').replace('</style>', '')
new = theme.css('Tối cyan')
root = re.match(r'<style>\s*:root\s*\{(.*?)\n?\s*\}', new, re.S)
vars_ = dict(re.findall(r'(--t2v-[\w-]+)\s*:\s*([^;]+);', root.group(1)))
body = new[root.end():].replace('</style>', '')
used = set(re.findall(r'var\((--t2v-[\w-]+)', new))
print('biến dùng mà chưa khai báo:', sorted(used - set(vars_)))
print('khóa shade-*:', sum(1 for k in vars_ if 'shade' in k), '| tổng biến:', len(vars_))
def res(s):
    for _ in range(8):
        s = re.sub(r'var\((--t2v-[\w-]+)\)', lambda m: vars_.get(m.group(1), 'UNDEF<%s>' % m.group(1)), s)
    return s
def norm(s):
    s = re.sub(r'rgba\((\d+),\s*(\d+),\s*(\d+),\s*([\d.]+)\)', lambda m: 'C(%s %s %s/%s)' % (m[1], m[2], m[3], float(m[4])), s)
    s = re.sub(r'rgb\((\d+) (\d+) (\d+) / ([\d.]+)\)', lambda m: 'C(%s %s %s/%s)' % (m[1], m[2], m[3], float(m[4])), s)
    s = re.sub(r'#([0-9a-fA-F]{6})\b', lambda m: 'H' + m[1].upper(), s)
    s = re.sub(r'#([0-9a-fA-F]{3})\b', lambda m: 'H' + ''.join(c * 2 for c in m[1]).upper(), s)
    return re.sub(r'\s+', '', s)
a, c = norm(old), norm(res(body))
print('độ dài', len(a), len(c), '| GIỐNG HỆT:', a == c)
if a != c:
    i = next(i for i, (x, y) in enumerate(zip(a, c)) if x != y)
    print('cũ :', a[max(0, i - 100):i + 100]); print('mới:', c[max(0, i - 100):i + 100])

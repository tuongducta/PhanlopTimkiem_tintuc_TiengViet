"""In TẤT CẢ quy tắc CSS lệch giữa cũ và mới (đã giải biến), kèm biến mới đã dùng. Chỉ đọc."""
import re, sys
sys.path.insert(0, 'src/system/app'); sys.path.insert(0, 'contexte/handoff/ui-theme-tokens/logs')
import theme, b1_equiv_check as q
def rules(s):
    return [r.strip() + '}' for r in s.split('}') if r.strip()]
ro = rules(q.old); rn = rules(q.res(q.body))
no = [q.norm(r) for r in ro]; nn = [q.norm(r) for r in rn]
print('số quy tắc', len(ro), len(rn))
n = 0
for i, (a, b) in enumerate(zip(no, nn)):
    if a != b:
        n += 1
        print('--- quy tắc #%d\n cũ     : %s\n mới    : %s\n nguồn mới: %s' % (i, ro[i][:230], rn[i][:230], re.sub(r'\s+', ' ', rules(q.body)[i])[:230]))
print('TỔNG LỆCH', n)

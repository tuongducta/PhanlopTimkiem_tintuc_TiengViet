"""Kiểm B2: Tối cyan còn giống CSS gốc (trừ SHARED_B2), 4 bảng cùng khóa, mọi biến dùng đều khai báo."""
import re, sys
sys.path.insert(0, "src/system/app")
import theme
P = theme.PALETTES
assert list(P) == ['Tối cyan','Tối xanh lục','Tối cam','Sáng'], list(P)
k = set(P['Tối cyan']); assert all(set(v) == k for v in P.values())
def declared(n):
    root = re.search(r":root\{(.*?)\}", theme.css(n), re.S).group(1)
    return set(re.findall(r"(--t2v-[\w-]+):", root))
for n in P:
    c = theme.css(n)
    used = set(re.findall(r"var\((--t2v-[\w-]+)", c))
    assert used <= declared(n), (n, sorted(used - declared(n)))
    assert c.count("--t2v-bg:") == 1
    assert (theme.LIGHT_CSS in c) == bool(P[n]['light']), n
    assert theme.SHARED_B2 in c
    for part in (theme.SKELETON, theme.SHARED_B2, theme.LIGHT_CSS):
        assert not re.search(r'#[0-9A-Fa-f]{3,8}\b|rgba\(|rgb\(\d', part)
print("declared counts", {n: len(declared(n)) for n in P})
base = theme.css('Tối cyan').replace(theme.SHARED_B2, "")
# so với CSS B1: dựng B1 từ theme.before_b2 để so sánh trực tiếp
import importlib.util
s = importlib.util.spec_from_file_location("tb", "contexte/handoff/ui-theme-tokens/logs/theme.before_b2.py"); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
b1 = m.css('Tối cyan')
print("Tối cyan == B1 (bỏ SHARED_B2):", base == b1)
if base != b1:
    import difflib
    for l in list(difflib.unified_diff(b1.split("}"), base.split("}"), lineterm=""))[:20]: print(l)
print("faint color uses:", (theme.SKELETON+theme.SHARED_B2+theme.LIGHT_CSS).count("color: var(--t2v-faint)"), "| XL faint", P['Tối xanh lục']['faint'])
C = P['Tối cam']; vals = [C[x] for x in ('note-fg','a1','warn','bad','a2')]; print("cam", vals); assert len(set(vals)) == 5
print("hover fg:", re.findall(r"[^}]*:hover[^}]*btn-primary-fg[^}]*", theme.SKELETON)[:2])
print("OK")

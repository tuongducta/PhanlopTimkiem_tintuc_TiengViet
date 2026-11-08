"""Kiểm thứ tự CSS, tính duy nhất biến, mức dùng palette và tương đương B1.
Chạy từ thư mục gốc để phát hiện sớm sai khác trước khi chuyển sang bước kế tiếp.
"""
import ast
import re
import sys
from pathlib import Path

sys.path.insert(0, "src/system/app")
import theme

old_source = Path("contexte/handoff/ui-theme-tokens/logs/streamlit_app.before_b1.py").read_text()
old_css = old_source.split('CSS = """', 1)[1].split('"""', 1)[0]
old_css = old_css.replace("<style>", "", 1).rsplit("</style>", 1)[0]
old_css = re.sub(r"@import[^\n]*\n", "", old_css)
new_css = theme.css("Tối cyan")

import_before_root = new_css.find("@import") != -1 and new_css.find("@import") < new_css.find(":root")
root_match = re.search(r":root\s*\{(.*?)\}", new_css, re.S)
root_body = root_match.group(1) if root_match else ""
declarations = re.findall(r"(--t2v-[\w-]+)\s*:\s*([^;]+);", root_body)
declaration_names = [name for name, _ in declarations]
unique_variables = len(declaration_names) == len(set(declaration_names))
variables = dict(declarations)

skeleton_vars = set(re.findall(r"var\((--t2v-[\w-]+)", theme.SKELETON))
app_source = Path("src/system/app/streamlit_app.py").read_text()
app_vars = set(re.findall(r"var\((--t2v-[\w-]+)", app_source))
palette_css_refs = set()
for palette in theme.PALETTES.values():
    for value in palette.values():
        if isinstance(value, str):
            palette_css_refs.update(re.findall(r"var\((--t2v-[\w-]+)", value))
used_variables = skeleton_vars | app_vars | palette_css_refs | {"--t2v-grid", "--t2v-text-2"}
palette_keys = set(theme.PALETTES[theme.DEFAULT])
RESERVED_B2 = {"warn", "warn-text", "warn-500-rgb", "warn-deep-rgb"}
# Mọi khóa màu hex tạo một biến gốc và biến -rgb; khóa -rgb tạo biến nguyên dạng.
generated_variables = set()
rgb_companions = theme.RGB_KEYS
for key, value in theme.PALETTES[theme.DEFAULT].items():
    if key.startswith("heat") or key == "light":
        continue
    generated_variables.add("--t2v-" + key)
    if key in rgb_companions:
        generated_variables.add("--t2v-" + key + "-rgb")
unused_palette_keys = sorted(
    key for key in palette_keys
    if not key.startswith("heat") and key != "light"
    and key not in RESERVED_B2
    # a2-700 được nhúng nguyên giá trị vào btn-primary-bg theo mục 3.4.
    and key != "a2-700"
    and "--t2v-" + key not in used_variables
    and not (key in rgb_companions and "--t2v-" + key + "-rgb" in used_variables)
)

body = new_css[root_match.end():].replace("</style>", "") if root_match else ""
def resolve_vars(css_text):
    for _ in range(12):
        css_text = re.sub(
            r"var\((--t2v-[\w-]+)\)",
            lambda match: variables.get(match.group(1), "UNDEF<" + match.group(1) + ">"),
            css_text,
        )
    return css_text

def normalize(css_text):
    css_text = re.sub(
        r"rgba\((\d+),\s*(\d+),\s*(\d+),\s*([\d.]+)\)",
        lambda m: "C(%s %s %s/%s)" % (m[1], m[2], m[3], float(m[4])), css_text,
    )
    css_text = re.sub(
        r"rgb\((\d+) (\d+) (\d+) / ([\d.]+)\)",
        lambda m: "C(%s %s %s/%s)" % (m[1], m[2], m[3], float(m[4])), css_text,
    )
    css_text = re.sub(r"#([0-9a-fA-F]{6})\b", lambda m: "H" + m[1].upper(), css_text)
    css_text = re.sub(r"#([0-9a-fA-F]{3})\b", lambda m: "H" + "".join(c * 2 for c in m[1]).upper(), css_text)
    return re.sub(r"\s+", "", css_text)

equivalent = normalize(old_css) == normalize(resolve_vars(body))
all_declared = not (set(re.findall(r"var\((--t2v-[\w-]+)", new_css)) - set(variables))
print("@import đứng trước :root:", import_before_root)
print("Mỗi biến CSS khai báo đúng một lần:", unique_variables)
print("Mọi biến dùng đều khai báo:", all_declared)
print("Khóa palette không được SKELETON/streamlit_app.py dùng:", unused_palette_keys)
print("CSS sau khi giải var() giống hệt CSS gốc:", equivalent)
print("Số biến:", len(variables), "| CSS chuẩn hóa:", len(normalize(old_css)), "/", len(normalize(resolve_vars(body))))
if not equivalent:
    left, right = normalize(old_css), normalize(resolve_vars(body))
    index = next((i for i, pair in enumerate(zip(left, right)) if pair[0] != pair[1]), min(len(left), len(right)))
    print("Khác biệt cũ/mới:", left[max(0, index - 100):index + 100], "|", right[max(0, index - 100):index + 100])

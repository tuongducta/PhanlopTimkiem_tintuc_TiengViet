# 03_trien_khai_b1fix · ui-theme-tokens

**Agent:** developer (Codex viết code) · **Ngày:** 26/10/2026 · **Vòng:** B1-fix

## Đầu vào
- File đã đọc: `04_review_b1.md`, `05_kiem_thu_b1.md`, `02_dac_ta.md` mục 3-4.1, `01_kien_truc.md` Q1-Q2.
- Phạm vi được duyệt: `src/system/app/theme.py`; `streamlit_app.py` chỉ dòng `import theme`; `logs/b1_equiv_check.py`.

## Quyết định / Nội dung chính
Codex chạy 1 lần (thoát 0, không bị từ chối). Prompt: `codex_prompt_b1fix.md`; tóm tắt cuối: `codex_last_b1fix.md` (chép từ sự kiện agent_message vì cờ `-o` ghi sai đường dẫn do chạy từ thư mục con; log: `logs/03_codex_events_b1fix.jsonl`).

| Phát hiện | Đã sửa |
|---|---|
| #1 | `FONTS_IMPORT` tách riêng, `css()` = style + FONTS_IMPORT + `_root` + SKELETON |
| #2, #14 | Bỏ `-rgb` viết tay trùng; mỗi biến khai báo 1 lần |
| #3-#6, #7 | SKELETON dùng khóa theo vai trò; 6 `cat-*-bg` về alpha .5; 11 nhãn dùng `cat-<tông>-*` |
| #8-#11 | Xóa khóa thừa (grep xác nhận 0 lần xuất hiện); `btn-primary-bd*` literal |
| #12, #13, #15, #16, #18 | SKELETON nhiều dòng, `import re` lên đầu, comment/docstring viết lại, `chart(c, name)`, `PALETTES.get(name, PALETTES[DEFAULT])` |
| #17 | `import theme  # noqa: E402` ở dòng 19 sau `sys.path.insert` |
| #19 | `b1_equiv_check.py` mở rộng |

## Tiêu chí nghiệm thu (AC)
| AC | Mô tả | Cách kiểm | Trạng thái |
|---|---|---|---|
| Equiv | CSS Tối cyan sau giải var() giống hệt gốc | `b1_equiv_check.py` | đạt (True) |
| @import | Đứng trước `:root` | script | đạt (True) |
| Trùng biến | Mỗi biến 1 lần | script | đạt (True) |
| Khóa thừa | Danh sách khóa không dùng rỗng | script | đạt (`[]`) |
| Phạm vi | Không file mới/ngoài danh sách | `git status --porcelain` so với `logs/status_before_b1fix.txt` | đạt (không khác biệt) |

## Đầu ra
- File Codex đã sửa: `src/system/app/theme.py`, `src/system/app/streamlit_app.py` (1 dòng), `contexte/handoff/ui-theme-tokens/logs/b1_equiv_check.py`. Diff: `logs/03_codex_b1fix.diff` (643 dòng).
- py_compile cả 3 file: đạt.
- Kết quả `b1_equiv_check.py`:
```
@import đứng trước :root: True
Mỗi biến CSS khai báo đúng một lần: True
Mọi biến dùng đều khai báo: True
Khóa palette không được SKELETON/streamlit_app.py dùng: []
CSS sau khi giải var() giống hệt CSS gốc: True
Số biến: 132 | CSS chuẩn hóa: 24429 / 24429
```
- Cần khởi động lại Streamlit khi chạy thử (sửa `streamlit_app.py`).

## Việc mở cho bước sau
- Reviewer rà lại vai trò khóa trong SKELETON; tester chụp lại ảnh B1-AC-4/5 và kiểm `document.fonts.check(...)`.
- Equiv check so sau khi chuẩn hóa khoảng trắng (24.429 ký tự, ít hơn 24.587 của vòng trước vì SKELETON nay nhiều dòng và bỏ biến thừa); reviewer nên xác nhận cách chuẩn hóa không che lệch giá trị.
- Cờ `-o` không ghi được file do đường dẫn tương đối; lần sau chạy từ thư mục gốc.

## Cách kiểm tra
- `.venv-exp/bin/python -m py_compile src/system/app/theme.py src/system/app/streamlit_app.py`
- `.venv-exp/bin/python contexte/handoff/ui-theme-tokens/logs/b1_equiv_check.py`

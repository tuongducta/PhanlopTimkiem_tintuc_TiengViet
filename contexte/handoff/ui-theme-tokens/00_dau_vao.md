# 00_dau_vao · ui-theme-tokens

**Yêu cầu (25/10/2026):** anh/chị đồng ý đề xuất 2 bước trong `contexte/plans/KE_HOACH_THEME.md`:
- **B1:** gom màu thành biến CSS; giao diện không đổi.
- **B2:** thêm bộ chọn 3 bảng màu: Tối cyan (mặc định, hiện tại), **Tối xanh lục** (thay Tối tím, chốt 25/10, xem mục cuối), Sáng.

**Số đo hiện trạng (điều phối đo ngày 25/10):**
- `src/system/app/streamlit_app.py`: 167 mã hex (29 màu khác nhau) và 182 giá trị `rgba(...)` trong CSS. Không có `var(--...)`.
- Màu dùng nhiều nhất: `#94A3B8` (43 lần), `#67E8F9` (24), `#22D3EE` (15), `#CBD5E1` (12), `#E2E8F0` (7), `#00F2FE` (7), `#6366F1` (6).
- `.streamlit/config.toml`: `base="dark"`, primary `#22D3EE`, background `#07090E`, secondaryBackground `#111622`, text `#CBD5E1`, border `#1E293B`.
- Hàm `dark()` của Altair ghi cứng `#94A3B8`, `#1E293B`. Heatmap dùng dải `#111622 → #4F46E5 → #22D3EE`.

**Ràng buộc:**
- Bố cục theo `sources/template_demo/` (chỉ đọc).
- Đã sửa tương phản trong task `ui-contrast-fix` (22/10): nút chính có gradient bắt đầu `#0E7490`, chữ phụ `#94A3B8` cỡ ≥ 11px. Không được làm hỏng các kết quả này.
- `streamlit_app.py` có thay đổi chưa commit từ trước. So bằng bản chụp trong `logs/`, không dùng `git diff`.
- Kiểm thử xong phải xóa các dòng `search_log` và `classify_log` do kiểm thử sinh ra.
- Rủi ro chính: bảng "Sáng" trong khi `config.toml` đặt `base="dark"`; xem Mục 3 của kế hoạch.

## Bảng màu "Tối xanh lục" do anh/chị cung cấp (25/10, mẫu HTML Tailwind, chỉ lấy màu, không lấy bố cục)

| Vai trò | Giá trị |
|---|---|
| Nền trang | `#060D0B` (forest-950); `#08100e` (forest-900) |
| Nền thẻ | `#0C1814` @ 80%; thanh bên `#0D1513` @ 90%; mặt phụ `#151D1B`, `#19211F`, `#242C29` |
| Viền | `rgba(16,185,129, .15–.25)` (emerald-500); khi rê chuột `rgba(52,211,153,.4–.6)` |
| Nhấn chính | emerald `#34D399` (400), `#6EE7B7` (300), `#10B981` (500); `primary #5AF0B3`, `primary-container #34D399` |
| Nhấn phụ | teal `#14B8A6`, `#2DD4BF`; `secondary #4FDBC8`; `tertiary #61EFB2` |
| Chữ | `#CBD5E1` (slate-300), phụ `#94A3B8` (slate-400); **không dùng `#64748B` cho chữ** |
| Ánh nền | radial `rgba(16,185,129,.12)`, `rgba(20,184,166,.09)`, `rgba(5,150,105,.08)` |
| Glow | `0 0 20px -3px rgba(16,185,129,.35)` |
| Cảnh báo / điểm | amber giữ nguyên (`#FCD34D`, `#FBBF24`) |
| Font mẫu | Space Grotesk / Space Mono. **Không đổi font**, ngoài phạm vi |

**Tương phản đo ngày 25/10 (`contrast.py`, đã trộn alpha):**
- Đạt: chữ `#CBD5E1`/nền 13,22; `#94A3B8`/thẻ 7,20; `#6EE7B7`/thẻ 12,11; `#34D399`/nền 10,21; segmented active 6,05.
- **Không đạt:** `#64748B`/thẻ 3,88 (chữ 10px); nhãn `emerald-500/70` 4,19; chữ trắng trên `#059669` 3,77. Nút chính phải dùng chữ `#060D0B` trên `#34D399` (10,21).

**Không lấy từ mẫu:** chuông, avatar, "v2.4", "Active Record", số liệu giả (F1 94,8%, nDCG 0,809…), emoji trong nhãn, nhãn chuyên mục đồng màu emerald (giữ màu riêng từng chuyên mục).

## Bảng màu thứ tư "Tối cam" (Cyber Ember) do anh/chị gửi thêm (25/10, mẫu HTML Tailwind, chỉ lấy màu)

**Chốt:** 4 bảng màu: Tối cyan (mặc định), Tối xanh lục, **Tối cam**, Sáng.

| Vai trò | Giá trị |
|---|---|
| Nền trang | `#0B090E`; mặt sâu `#0F0B15` (ô nhập, bảng, thanh tiến độ) |
| Nền thẻ | `#181220` @ 80%; thanh bên và topbar `#140F1B` @ 90% / 75%; surface `#151219`, `#221E26`, `#2C2830`, `#37333B` |
| Viền | `rgba(249,115,22, .15–.25)` (orange-500); khi rê chuột `rgba(251,146,60,.4–.6)` |
| Nhấn chính | orange `#FB923C` (400), `#FDBA74` (300), `#F97316` (500); `primary #FFB690`, `primary-container #F97316` |
| Nhấn phụ | rose `#E11D48` (600), `#FDA4AF` (300); `secondary #FFB3B6`; `tertiary #FFB783` |
| Chữ | `#CBD5E1`, phụ `#94A3B8`; tiêu đề trắng; chữ cam nhạt `#FED7AA` (orange-200) |
| Ánh nền | radial `rgba(249,115,22,.12)`, `rgba(225,29,72,.09)`, `rgba(194,65,12,.08)` |
| Glow | `0 0 20px -3px rgba(249,115,22,.35)` |
| Tô sáng từ khớp (`mark`) | nền `orange-500/25`, chữ `#FDBA74`, viền `orange-500/40` |

**Tương phản đo ngày 25/10:**
- Đạt: chữ/nền 13,35; chữ phụ/thẻ 7,29; orange-300/thẻ 11,09; orange-400/nền 8,76; nhãn "CHỨC NĂNG" orange-400/80 5,73; banner 11,46; segmented active 5,51; mark 7,95; rose-300/thẻ 9,89; amber-300/thẻ 12,97.
- **Không đạt:** `#64748B` chữ 10px / thẻ 3,93; **chữ trắng trên `#F97316` 2,80**. Nút chính phải dùng chữ tối `#0B090E` trên `#FB923C` (8,76).

**Rủi ro về nghĩa của màu (cần spec xử lý):**
- Nhấn chính (cam) trùng tông với màu "cảnh báo" (amber), "tô sáng từ khớp" và ô "Điểm cao nhất". Banner Ghi chú, nút chính và ô cảnh báo khó phân biệt.
- Nhấn phụ rose trùng tông với trạng thái lỗi (`.dot.r`, `.t2v-st.bad`, "Mất kết nối"). Cần giữ màu lỗi tách biệt, ví dụ rose đậm hơn kèm biểu tượng, hoặc giữ nguyên `#FB7185` và dùng nhấn phụ khác.

**Không lấy từ mẫu:** chuông, avatar, "v2.4", "Active Record", số liệu giả, emoji, nhãn chuyên mục đồng màu cam.

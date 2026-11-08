# 02_dac_ta · ui-theme-tokens

**Agent:** spec-writer · **Ngày:** 26/10/2026 · **Vòng:** 1

## Đầu vào
- File đã đọc:
  - `00_dau_vao.md`: số đo hiện trạng, hai bảng mẫu Tối xanh lục và Tối cam kèm số đo tương phản.
  - `01_kien_truc.md`: Q1–Q6 và 8 AC khung.
  - `contexte/decisions/ADR-0001-bang-mau-sang-css-ghi-de.md`: đã duyệt 26/10.
  - `src/system/app/streamlit_app.py` (chỉ đọc): CSS ở dòng 46–356, `dark()` ở dòng 413–419, heatmap ở dòng 881–889, style nội dòng ở dòng 774 và 778, thanh bên ở dòng 1076–1088, `st.info` và `st.warning` ở dòng 628, 737, 748, `st.spinner` ở dòng 1009 và 1015, `st.progress` ở dòng 1028, `st.dataframe` ở dòng 692.
  - `contexte/handoff/ui-contrast-fix/shots/shoot_ui.cjs`.
- Phạm vi được duyệt: phiếu duyệt bước spec-writer đã được duyệt. Có 4 bảng màu theo thứ tự "Tối cyan" (mặc định, đúng giao diện hiện tại), "Tối xanh lục", "Tối cam", "Sáng". Bảng Sáng dùng CSS ghi đè và giữ `base="dark"` (ADR-0001).
- Skill đã dùng: `ux-ui-agent-skills:design-component` (chỉ phần đặc tả, cho ô chọn ở mục 5). Bước này không chạy lệnh nên chưa chạy cổng kiểm của skill. Tester sẽ chạy.

## Quyết định / Nội dung chính

### 1. Hành vi mong muốn

| Tình huống | Hành vi |
|---|---|
| Mở ứng dụng (lần đầu hoặc tải lại trang) | Dùng bảng **Tối cyan**. Giao diện giống hệt trước task |
| Chọn bảng khác ở ô "Bảng màu" (cuối thanh bên) | Sau **một** lần chạy lại: toàn trang, thanh bên, biểu đồ Altair và heatmap đổi màu. Vẫn ở trang đang xem; ô nhập, truy vấn và kết quả giữ nguyên |
| Chuyển trang khi đang dùng bảng khác Tối cyan | Bảng màu được giữ trong cả phiên (`st.session_state["t2v_palette"]`) |
| Tải lại trình duyệt | Phiên mới, quay về Tối cyan. Không lưu qua `st.query_params` |
| CSDL mất kết nối | Thanh bên vẫn hiện "Mất kết nối" bằng biến `bad`. Ô chọn bảng màu vẫn dùng được, vì không phụ thuộc CSDL |
| Đang chạy (spinner, progress) | Chữ spinner và chữ, rãnh của progress theo bảng đang chọn. Icon spinner vẫn cyan ở cả 4 bảng (giới hạn, mục 4.3) |
| Rỗng (chưa nhập truy vấn, không có kết quả) | `st.info` và `st.warning` đọc được ở cả 4 bảng. Ở bảng Sáng, hai alert này được ghi đè (mục 4.2) |

**Dữ liệu vào:** tên bảng màu (`str`, một trong 4 khóa của `PALETTES`).
**Dữ liệu ra:** một khối `<style>` gồm `:root{--t2v-…}`, khung CSS và (với bảng Sáng) khối ghi đè. Cấu hình Altair cho biểu đồ, và dải màu cùng màu chữ cho heatmap.

### 2. Giao diện của module `src/system/app/theme.py`

| Tên | Kiểu | Hành vi |
|---|---|---|
| `PALETTES` | `dict[str, dict[str, str \| list]]` | B1 có 1 khóa "Tối cyan". B2 có 4 khóa theo đúng thứ tự trên. Các bảng tối viết dạng `{**DARK_CYAN, …}` |
| `DEFAULT` | `str` | `"Tối cyan"` |
| `SKELETON` | `str` (hằng) | Khung CSS chuyển nguyên từ dòng 48–354: giữ bộ chọn, thứ tự quy tắc và giá trị không phải màu. Mọi màu viết bằng `var(--t2v-…)` hoặc `rgb(var(--t2v-…-rgb) / a)`. Không chứa mã hex, `rgba(` hay `rgb(<số>` |
| `SHARED_B2` | `str` (hằng, chỉ có từ B2) | Ghi đè dùng chung cho cả 4 bảng (mục 4.3) |
| `LIGHT_CSS` | `str` (hằng, chỉ có từ B2) | Khối ghi đè riêng cho bảng Sáng (mục 4.2). Chỉ nối vào khi bảng có khóa `light` mang giá trị `True` |
| `css(name) -> str` | | Trả về `"<style>" + ":root{…}" + SKELETON [+ SHARED_B2] [+ LIGHT_CSS] + "</style>"`. **Không** dùng f-string hay `.format` trên CSS, vì CSS chứa dấu `{}` |
| `chart(c, name)` | | Thay `dark()`: background `transparent`, font như cũ. Nhãn, tiêu đề trục và chú giải dùng `text-2`. Domain, tick và lưới dùng `grid` |
| `heat(name) -> dict` | | Trả `{"range": [3 màu], "stroke": …, "text_hi": …, "text_lo": …}` (mục 3.5) |

**Quy tắc sinh `:root`:**
- Khóa có giá trị hex `#RRGGBB` sinh `--t2v-<khóa>`. Nếu khóa nằm trong danh sách "+rgb" ở mục 3, sinh thêm `--t2v-<khóa>-rgb: R G B`.
- Khóa kết thúc bằng `-rgb` mang sẵn chuỗi `"R G B"`.
- Khóa ghép và khóa nhãn chuyên mục mang nguyên giá trị CSS.
- Khóa bắt đầu bằng `heat` và khóa `light` chỉ dùng trong Python, không sinh ra `:root`.
- Mã hex viết đủ 6 ký tự, chữ in hoa (`#FFFFFF`, không viết `#fff`).
- Biến ghép được phép tham chiếu biến khác, ví dụ `linear-gradient(90deg, var(--t2v-a2), var(--t2v-a1))`, vì tất cả cùng khai báo ở `:root`.

### 3. Bảng giá trị biến ngữ nghĩa cho 4 bảng

**Ký hiệu cột "Đo":**
- **CY**: giá trị hiện tại của Tối cyan, B1 phải ra đúng giá trị này.
- **Đ x,xx**: số đã đo trong `00_dau_vao.md` (trên nền của mẫu HTML). Tester vẫn đo lại trên nền thật.
- **chưa đo**: giá trị mới do spec chọn. Tester phải đo bằng `contrast.py` và ghi số thật.
- **—**: không phải màu chữ hoặc nền dưới chữ, không cần đo.
- "=": giống cột Tối cyan.

Giá trị Tối cyan lấy đúng từ `streamlit_app.py` (đã đọc 26/10).

#### 3.1 Nền và chữ

| Biến | +rgb | Tối cyan | Tối xanh lục | Tối cam | Sáng | Đo (bảng mới) |
|---|---|---|---|---|---|---|
| `bg` | có | `#07090E` | `#060D0B` | `#0B090E` | `#F8FAFC` | XL, Cam: Đ (13,22; 13,35 là chữ thân trên nền). Sáng: chưa đo |
| `surface-rgb` | — | `12 15 23` | `12 24 20` | `24 18 32` | `255 255 255` | nền dưới chữ: đo qua các cặp ở mục 6 |
| `surface-2` | có | `#111622` | `#151D1B` | `#151219` | `#F1F5F9` | chưa đo |
| `track-rgb` | — | `15 23 42` | `21 29 27` | `34 30 38` | `226 232 240` | — |
| `ink-rgb` | — | `255 255 255` | `255 255 255` | `255 255 255` | `15 23 42` | — (lớp phủ viền, hover) |
| `grid` | không | `#1E293B` | `#242C29` | `#2C2830` | `#E2E8F0` | — |
| `text-strong` | không | `#FFFFFF` | = | = | `#0F172A` | Sáng: chưa đo |
| `text-input` | không | `#F1F5F9` | = | = | `#0F172A` | Sáng: chưa đo |
| `text-em` | không | `#E2E8F0` | = | = | `#1E293B` | Sáng: chưa đo |
| `text` | không | `#CBD5E1` | = | = | `#334155` | XL: Đ 13,22. Cam: Đ 13,35. Sáng: chưa đo |
| `text-2` | không | `#94A3B8` | = | = | `#475569` | XL: Đ 7,20 trên thẻ. Cam: Đ 7,29. Sáng: chưa đo |
| `faint` | không | `#64748B` | `#94A3B8` | `#64748B` | `#64748B` | **chỉ dùng cho icon và chấm** (ngưỡng 3:1). Cam: Đ 3,93 trên thẻ. XL, Sáng: chưa đo |
| `sep` | không | `#475569` | = | = | `#64748B` | ký tự trang trí. Riêng `.t2v-kpi .vl small` đang dùng `sep` làm màu chữ: xem Việc mở |
| `selection-fg` | không | `#000000` | = | = | `#FFFFFF` | chữ trên `neon`. Mọi bảng: chưa đo |
| `logo-fg` (mới) | không | `#FFFFFF` | = | = | = | chữ "T2V" trong logo, thuộc diện miễn trừ WCAG 1.4.3 (logotype). Chỉ ghi số, không chặn |

**Lý do thêm `logo-fg`:** `.t2v-logo` đang dùng `color:#fff`. Ở bảng Sáng, `text-strong` là màu tối, trong khi logo vẫn giữ gradient đậm nên chữ logo phải giữ màu trắng.

#### 3.2 Nhấn

| Biến | +rgb | Tối cyan | Tối xanh lục | Tối cam | Sáng | Đo (bảng mới) |
|---|---|---|---|---|---|---|
| `a1` | có | `#22D3EE` | `#34D399` | `#FB923C` | `#0E7490` | XL: Đ 10,21 trên nền. Cam: Đ 8,76 trên nền. Sáng: chưa đo. Biến này **có dùng làm màu chữ** (`.t2v-k.cy`, `.t2v-err .big`, `.t2v-kpi .vl.cyan`, `.t2v-tfoot`, `.t2v-arch .hd`, `.t2v-badge em`) |
| `a1-text` | không | `#67E8F9` | `#6EE7B7` | `#FDBA74` | `#0E7490` | XL: Đ 12,11 trên thẻ. Cam: Đ 11,09. Sáng: chưa đo |
| `a1-500` (đổi từ chỉ có `-rgb` sang hex) | có | `#06B6D4` | `#10B981` | `#F97316` | `#06B6D4` | — (viền, glow, đầu gradient `.t2v-emo`) |
| `a1-deep-rgb` | — | `8 51 68` | `2 44 34` | `67 20 7` | `207 250 254` | nền chip: đo qua cặp ở mục 6 |
| `neon` | có | `#00F2FE` | `#5AF0B3` | `#FFB690` | `#0891B2` | — (glow, vạch chọn). Là nền của vùng bôi đen: đo cặp `selection-fg` |
| `a2` | có | `#6366F1` | `#2DD4BF` | `#FFB783` | `#6366F1` | — (chấm, viền) |
| `a2-600` | có | `#4F46E5` | `#0D9488` | `#EA580C` | `#4F46E5` | — (gradient) |
| `a2-700` | không | `#4338CA` | `#0F766E` | `#C2410C` | `#4338CA` | — Ở XL và Cam, biến này **không** dùng trong nút chính. Giữ để đủ tập khóa |
| `a2-text` | có | `#A5B4FC` | `#5EEAD4` | `#FED7AA` | `#4338CA` | XL, Cam, Sáng: chưa đo |
| `a2-deep-rgb` | — | `30 27 75` | `4 47 46` | `67 20 7` | `224 231 255` | nền hàng chọn: đo qua cặp ở mục 6 |

- **Tối xanh lục:** `a1` (emerald) trùng tông với `ok`. Chấp nhận như kiến trúc đã ghi: cả hai mang nghĩa tích cực, và trạng thái "Trực tuyến" hay HTTP 200 luôn có chữ đi kèm. Không sửa.
- **Tối cam:** nhấn 2 là cam nhạt đơn sắc (`#FFB783`, `#FED7AA`) và **không dùng rose**. Rose chỉ xuất hiện trong `bg-glow`.

#### 3.3 Màu theo nghĩa (tách khỏi nhấn)

| Biến | +rgb | Tối cyan | Tối xanh lục | Tối cam | Sáng | Đo (bảng mới) |
|---|---|---|---|---|---|---|
| `ok` | có | `#34D399` | = | = | `#047857` | Sáng: chưa đo (chữ 10px ở `.t2v-arch .on`) |
| `ok-text` | không | `#6EE7B7` | = | = | `#047857` | Sáng: chưa đo |
| `ok-500-rgb` | — | `16 185 129` | = | = | = | — |
| `ok-deep-rgb` (mới) | — | `2 44 34` | = | = | `209 250 229` | — (nền `.ib.emerald`; dòng 275 đang dùng màu này) |
| `warn` | không | `#FBBF24` | = | = | `#B45309` | Sáng: chưa đo |
| `warn-text` | không | `#FCD34D` | = | = | `#92400E` | Cam: Đ 12,97 (amber-300 trên thẻ). Sáng: chưa đo |
| `warn-500-rgb` | — | `245 158 11` | = | = | = | — |
| `warn-deep-rgb` | — | `69 26 3` | = | = | `254 243 199` | — |
| `bad` | không | `#FB7185` | = | = | `#BE123C` | Sáng: chưa đo |
| `bad-text` | không | `#FDA4AF` | = | = | `#9F1239` | Cam: Đ 9,89 (rose-300 trên thẻ). Sáng: chưa đo |
| `bad-500-rgb` | — | `244 63 94` | = | = | = | — |
| `note-fg` (icon banner) | không | `#FBBF24` | = | `#38BDF8` | `#0369A1` | Cam, Sáng: chưa đo (ngưỡng 3:1) |
| `note-text` (`strong` trong banner) | không | `#FCD34D` | = | `#7DD3FC` | `#075985` | Cam, Sáng: chưa đo |
| `note-soft-rgb` (chữ thân banner, alpha 0,9) | — | `253 230 138` | = | `186 230 253` | `12 74 110` | Cam, Sáng: chưa đo |
| `note-500-rgb` (nền, viền banner) | — | `245 158 11` | = | `14 165 233` | `14 165 233` | — |
| `mark-fg` | không | `#FCD34D` | = | `#FDBA74` | `#92400E` | Cam: mẫu Đ 7,95 (cùng alpha 0,25 và 0,4), đo lại trên nền `.t2v-text`. Sáng: chưa đo |
| `mark-rgb` | — | `251 191 36` | = | `249 115 22` | `251 191 36` | — |
| `score-fg` (icon `.ib.amber`) | không | `#FBBF24` | = | `#FDBA74` | `#B45309` | Cam, Sáng: chưa đo (3:1) |
| `score-text` (`.vl.amber`) | không | `#FCD34D` | = | `#FED7AA` | `#B45309` | Cam, Sáng: chưa đo |
| `score-500-rgb` | — | `245 158 11` | = | `251 146 60` | `245 158 11` | — |
| `score-deep-rgb` | — | `69 26 3` | = | `67 20 7` | `254 243 199` | — |

- **Tối cam:** banner `note` dùng tông sky. Nhờ vậy banner, nút chính (cam) và `st.warning` (vàng mặc định của Streamlit) phân biệt được bằng màu. `bad` giữ rose `#FB7185`, khác `a2` (cam nhạt).
- **Sáng:** `note` (sky, dùng cho banner và `st.info`) tách khỏi `warn` (amber, dùng cho `st.warning`). Như vậy hai alert ở bảng Sáng không trùng màu.

#### 3.4 Biến ghép

Công thức chung cho 3 bảng tối: các bảng tối lấy theo `DARK_CYAN`. Công thức cho đúng giá trị Tối cyan hiện tại, vì `rgb(R G B / a)` cho ra cùng màu với `rgba(R,G,B,a)`.

| Biến | Tối cyan (công thức, ra đúng giá trị hiện tại) | Tối xanh lục | Tối cam | Sáng |
|---|---|---|---|---|
| `bg-glow` | `radial-gradient(at 0% 0%, rgba(99,102,241,.12) 0, transparent 50%), radial-gradient(at 100% 0%, rgba(0,242,254,.08) 0, transparent 40%), radial-gradient(at 50% 100%, rgba(139,92,246,.06) 0, transparent 60%)` | 3 lớp như cột Tối cyan, màu lần lượt `rgba(16,185,129,.12)`, `rgba(20,184,166,.09)`, `rgba(5,150,105,.08)` | `rgba(249,115,22,.12)`, `rgba(225,29,72,.09)`, `rgba(194,65,12,.08)` | `rgba(99,102,241,.06)`, `rgba(6,182,212,.05)`, `rgba(139,92,246,.04)` |
| `nav-active-bg` | `linear-gradient(90deg, rgb(var(--t2v-a2-600-rgb) / .30), rgb(var(--t2v-a2-rgb) / .20) 55%, transparent)` | = công thức | = công thức | `linear-gradient(90deg, rgb(var(--t2v-a2-600-rgb) / .12), rgb(var(--t2v-a2-rgb) / .06) 55%, transparent)` |
| `logo-bg` | `linear-gradient(45deg, var(--t2v-a2-600), var(--t2v-a2), var(--t2v-a1))` | = công thức | `linear-gradient(45deg, #C2410C, #EA580C, #FB923C)` | `linear-gradient(45deg, #4F46E5, #6366F1, #22D3EE)` (giống Tối cyan) |
| `emo-bg` | `linear-gradient(45deg, var(--t2v-a2-600), var(--t2v-a2), var(--t2v-a1-500))` | = công thức | = công thức | = công thức |
| `bar-fill` | `linear-gradient(90deg, var(--t2v-a2), var(--t2v-a1))` | = công thức | = công thức | = công thức |
| `btn-primary-bg` | `linear-gradient(90deg, #0E7490, #4F46E5 60%, #4338CA)` | `linear-gradient(90deg, #34D399, #2DD4BF)` | `linear-gradient(90deg, #FB923C, #FFB783)` | giống Tối cyan |
| `btn-primary-fg` | `#FFFFFF` | `#060D0B` | `#0B090E` | `#FFFFFF` |
| `btn-primary-bd` | `rgba(255,255,255,.2)` | = | = | = |
| `btn-primary-bd-hover` (mới) | `rgba(255,255,255,.35)` | = | = | = |
| `btn-primary-shadow` | `0 10px 15px -3px rgb(var(--t2v-a1-500-rgb) / .2)` | = công thức | = công thức | `0 10px 15px -3px rgba(6,182,212,.10)` |
| `btn-primary-shadow-hover` | `0 10px 20px -3px rgb(var(--t2v-a1-500-rgb) / .4)` | = công thức | = công thức | `0 10px 20px -3px rgba(6,182,212,.12)` |
| `seg-active-bg` | `linear-gradient(90deg, rgb(var(--t2v-a2-600-rgb) / .4), rgb(var(--t2v-a1-500-rgb) / .3))` | = công thức | = công thức | `linear-gradient(90deg, rgba(79,70,229,.10), rgba(6,182,212,.10))` |
| `shadow-lg` | `0 25px 50px -12px rgba(0,0,0,.8)` | = | = | `0 25px 50px -12px rgba(15,23,42,.12)` |
| `shadow-md` | `0 20px 25px -5px rgba(0,0,0,.5)` | = | = | `0 20px 25px -5px rgba(15,23,42,.08)` |
| `shadow-sm` | `0 10px 15px -3px rgba(0,0,0,.4)` | = | = | `0 10px 15px -3px rgba(15,23,42,.06)` |
| `shadow-inset` (mới, `.t2v-text`) | `inset 0 2px 4px rgba(0,0,0,.3)` | = | = | `inset 0 2px 4px rgba(15,23,42,.06)` |

**Cần đo, mọi cặp đều chưa đo:**
- Chữ nút chính trên **cả hai đầu** gradient:
  - XL: `#060D0B` trên `#34D399` đã đo 10,21; trên `#2DD4BF` chưa đo.
  - Cam: `#0B090E` trên `#FB923C` đã đo 8,76; trên `#FFB783` chưa đo.
- Chữ `a1-text` trên `seg-active-bg`, ở cả hai đầu gradient, cho cả 4 bảng.
- Chữ `text-strong` trên đầu trái của `nav-active-bg`.

**Không dùng `#F97316` trong nút Tối cam:** chữ trắng trên màu này chỉ đạt 2,80. Chữ tối trên màu này chưa đo.

#### 3.5 Nhãn chuyên mục và heatmap

**Nhãn `.t2v-cat.<tông>`** sinh 3 biến `--t2v-cat-<tông>-fg|bg|bd` cho mỗi tông, tổng cộng 11 tông × 3 = 33 biến.
- 3 bảng tối dùng chung **đúng giá trị hiện tại** ở dòng 258–268, ví dụ `cyan`: `#67E8F9`, `rgba(8,51,68,.5)`, `rgba(6,182,212,.3)`.
- Tông `gray` hiện tại dùng `#94A3B8`, `rgba(255,255,255,.04)`, `rgba(255,255,255,.1)`. Giữ nguyên.
- Bảng Sáng dùng chữ bậc 800, nền bậc 50, viền bậc 200. Tất cả **chưa đo**:

| Tông | fg | bg | bd |
|---|---|---|---|
| cyan | `#155E75` | `#ECFEFF` | `#A5F3FC` |
| sky | `#075985` | `#F0F9FF` | `#BAE6FD` |
| violet | `#5B21B6` | `#F5F3FF` | `#DDD6FE` |
| amber | `#92400E` | `#FFFBEB` | `#FDE68A` |
| rose | `#9F1239` | `#FFF1F2` | `#FECDD3` |
| emerald | `#065F46` | `#ECFDF5` | `#A7F3D0` |
| indigo | `#3730A3` | `#EEF2FF` | `#C7D2FE` |
| lime | `#3F6212` | `#F7FEE7` | `#D9F99D` |
| pink | `#9D174D` | `#FDF2F8` | `#FBCFE8` |
| blue | `#1E40AF` | `#EFF6FF` | `#BFDBFE` |
| gray | `#334155` | `#F8FAFC` | `#E2E8F0` |

Ở 3 bảng tối, nhãn giữ màu riêng từng chuyên mục. **Không** đổi sang cùng màu với nhấn.

**Heatmap** (khóa chỉ có trong Python):

| Khóa | Tối cyan (CY) | Tối xanh lục | Tối cam | Sáng |
|---|---|---|---|---|
| `heat` (3 màu) | `["#111622", "#4F46E5", "#22D3EE"]` | `["#151D1B", "#0F766E", "#34D399"]` | `["#151219", "#C2410C", "#FB923C"]` | `["#F1F5F9", "#6366F1", "#0E7490"]` |
| `heat-stroke` | `#07090E` | `#060D0B` | `#0B090E` | `#F8FAFC` |
| `heat-text-hi` (ô có tỉ lệ > 0,5) | `#07090E` | `#060D0B` | `#0B090E` | `#FFFFFF` |
| `heat-text-lo` | `#CBD5E1` | `#CBD5E1` | `#CBD5E1` | `#0F172A` |

**Đo heatmap (chưa đo):**
- Ô có tỉ lệ lớn nhất vẫn ≤ 0,5 (chữ `text-lo`).
- Ô có tỉ lệ nhỏ nhất vẫn > 0,5 (chữ `text-hi`).
- Nếu Tối cyan không đạt thì chỉ ghi số, không sửa: B1 phải giữ nguyên Tối cyan.

### 4. Danh sách bộ chọn CSS

#### 4.1 Đổi khung CSS sang biến (B1)
- Thay toàn bộ 167 mã hex và 182 `rgba(...)` ở dòng 48–354 theo bảng mục 3. Ví dụ:
  - `rgba(255,255,255,.05)` thành `rgb(var(--t2v-ink-rgb) / .05)`;
  - `rgba(7,9,14,.8)` thành `rgb(var(--t2v-bg-rgb) / .8)`;
  - `rgba(12,15,23,.72)` thành `rgb(var(--t2v-surface-rgb) / .72)`.
- `.stApp`: `background-color: var(--t2v-bg); background-image: var(--t2v-bg-glow)`.
- Nút chính:
  - `color` ở **cả** trạng thái thường và `:hover` dùng `var(--t2v-btn-primary-fg)`. Dòng 117 đang gõ thẳng `color:#fff` ở hover. Nếu bỏ sót, chữ nút Tối xanh lục và Tối cam sẽ thành trắng khi rê chuột.
  - Viền dùng `--t2v-btn-primary-bd` và `-bd-hover`.
- Banner (dòng 170–177): chỉ dùng `note-*` và `text-strong`. `mark` (dòng 254): chỉ dùng `mark-*`. `.t2v-stat .ib.amber` và `.vl.amber`: chỉ dùng `score-*`. `.dot.r`, `.t2v-arch .off`, `.t2v-st.bad`: chỉ dùng `bad-*`. `.dot.g`, `.t2v-arch .on`, `.t2v-tag.g`, `.t2v-done`, `.t2v-st.ok`, `.t2v-mini b.gr`, `.ib.emerald`: chỉ dùng `ok-*`.
- `color: var(--t2v-faint)` chỉ xuất hiện đúng 1 lần, ở icon radio thanh bên (dòng 76). `background: var(--t2v-faint)` chỉ xuất hiện ở `.dot.off`.
- Style nội dòng:
  - dòng 774 `color:#94A3B8` thành `color:var(--t2v-text-2)`;
  - dòng 778 `rgba(255,255,255,.1)` thành `rgb(var(--t2v-ink-rgb) / .1)`.
- Comment dòng 44 hiện có mã hex: sửa thành câu trỏ tới `theme.py`, không ghi mã màu.
- Altair:
  - dòng 889 `dark(…)` thành `theme.chart(…, name)`;
  - dòng 882–888 lấy `stroke`, `range`, `text_hi`, `text_lo` từ `theme.heat(name)`;
  - xóa hàm `dark()`.

#### 4.2 Ghi đè riêng cho bảng Sáng (B2, `LIGHT_CSS`)

Các `data-testid` và `data-baseweb` dưới đây là **gợi ý**. Developer phải xác minh trên DOM thật của Streamlit 1.66.0 (Playwright `evaluate`) trước khi dùng, rồi ghi bộ chọn thực dùng vào `03_trien_khai.md`.

| # | Đối tượng | Bộ chọn gợi ý | Thuộc tính |
|---|---|---|---|
| L1 | Chữ mặc định của app | `.stApp`, `[data-testid="stMarkdownContainer"]`, `[data-testid="stSidebar"]` | `color: var(--t2v-text)` |
| L2 | Placeholder | `[data-testid="stTextArea"] textarea::placeholder`, `[data-testid="stTextInput"] input::placeholder` | `color: var(--t2v-text-2); opacity: 1` |
| L3 | Giá trị trong ô selectbox | `[data-baseweb="select"] > div`, `[data-baseweb="select"] input` | `color: var(--t2v-text-input)` |
| L4 | Mũi tên selectbox | `[data-baseweb="select"] svg` | `color: var(--t2v-text-2); fill: currentColor` |
| L5 | Khung danh sách thả xuống | `[data-baseweb="popover"]:has(ul[role="listbox"]) > div`, `ul[role="listbox"]` | `background: rgb(var(--t2v-surface-rgb) / 1); border: 1px solid rgb(var(--t2v-ink-rgb) / .1); box-shadow: var(--t2v-shadow-sm)` |
| L6 | Mục trong danh sách | `ul[role="listbox"] li[role="option"]` | `color: var(--t2v-text)` |
| L7 | Mục hover hoặc đang trỏ | `ul[role="listbox"] li[role="option"]:hover` và mục đang trỏ bằng bàn phím (`[aria-selected]` hoặc lớp highlight, xác minh trên DOM) | `background: rgb(var(--t2v-ink-rgb) / .05)` |
| L8 | Mục đang chọn | `ul[role="listbox"] li[role="option"][aria-selected="true"]` | `background: rgb(var(--t2v-a1-deep-rgb) / .6); color: var(--t2v-a1-text)` |
| L9 | Icon mũi tên expander | `[data-testid="stExpander"] summary svg`, `[data-testid="stExpander"] summary [data-testid="stIconMaterial"]` | `color: var(--t2v-text-2)` |
| L10 | Chữ spinner | `[data-testid="stSpinner"]`, `[data-testid="stSpinner"] p` | `color: var(--t2v-text)` |
| L11 | Chữ progress | `[data-testid="stProgress"] p` | `color: var(--t2v-text)` |
| L12 | Rãnh progress | phần tử rãnh trong `[data-testid="stProgress"]` (xác minh trên DOM) | `background: rgb(var(--t2v-ink-rgb) / .08)` |
| L13 | `st.info` | `[data-testid="stAlert"]:has([data-testid="stAlertContentInfo"])` (khung) và phần chữ, icon bên trong | nền `rgb(var(--t2v-note-500-rgb) / .08)`, viền `rgb(var(--t2v-note-500-rgb) / .3)`, chữ `var(--t2v-note-text)`, icon `var(--t2v-note-fg)` |
| L14 | `st.warning` | `[data-testid="stAlert"]:has([data-testid="stAlertContentWarning"])` | nền `rgb(var(--t2v-warn-500-rgb) / .10)`, viền `rgb(var(--t2v-warn-500-rgb) / .3)`, chữ `var(--t2v-warn-text)`, icon `var(--t2v-warn)` |
| L15 | Nút thu gọn và mở thanh bên | `[data-testid="stSidebarCollapseButton"] [data-testid="stIconMaterial"]`, `[data-testid="stExpandSidebarButton"] [data-testid="stIconMaterial"]` (nếu có trong DOM) | `color: var(--t2v-text-2)` |

**Không ghi đè (giữ tối, đã duyệt trong ADR-0001):**
- `st.dataframe` "Bảng so sánh chi tiết";
- tooltip `help=` (3 nút ở trang Tin). L5 phải dùng `:has(ul[role="listbox"])` để **không** tác động vào tooltip;
- biểu tượng "đang chạy" ở góc phải trên.

#### 4.3 Ghi đè dùng chung cho cả 4 bảng (B2, `SHARED_B2`)

**Quyết định: có ghi đè** phần tô của `st.progress` và vòng focus của selectbox, cho cả 4 bảng.
- Lý do: nếu không ghi đè, hai điểm này vẫn là cyan (`#22D3EE` từ `config.toml`) ở Tối xanh lục, Tối cam và Sáng.
- Ở Tối cyan, giá trị qua biến bằng đúng màu primary hiện tại (`#22D3EE`) nên không đổi giao diện.

| # | Đối tượng | Bộ chọn gợi ý (xác minh DOM) | Thuộc tính |
|---|---|---|---|
| S1 | Phần tô progress | thanh tô bên trong `[data-testid="stProgress"]` | `background: var(--t2v-a1)` |
| S2 | Viền khi focus selectbox | `[data-baseweb="select"] > div:focus-within` | `border-color: var(--t2v-a1) !important` (không thêm `box-shadow`, để Tối cyan không đổi) |

**Không ghi đè (giới hạn, chấp nhận):** icon xoay của `st.spinner` vẫn cyan ở cả 4 bảng. Lý do: icon chỉ hiện trong lúc chờ, và cách vẽ icon phụ thuộc phiên bản Streamlit.

### 5. Ô chọn "Bảng màu" (B2)

Đặc tả rút gọn theo `design-component`. Widget là `st.selectbox` có sẵn, nên vai trò, bàn phím và trình đọc màn hình đã do Streamlit và BaseWeb lo.

| Mục | Đặc tả |
|---|---|
| Vị trí | Cuối thanh bên, ngay sau khối `.t2v-arch` "Kiến trúc hệ thống" |
| Lệnh | `st.selectbox("Bảng màu", list(theme.PALETTES), key="t2v_palette")`. Không truyền `index`, `help`, `placeholder`. Không dùng `st.radio`: CSS thanh bên biến mọi radiogroup thành menu |
| Nhãn (ux-writing) | "Bảng màu": danh từ ngắn, đúng thứ người dùng chọn. Bốn lựa chọn giữ đúng tên đã chốt: "Tối cyan", "Tối xanh lục", "Tối cam", "Sáng". Không thêm emoji, không thêm chú thích |
| Kiểu nhãn | Theo quy tắc sẵn có `[data-testid="stWidgetLabel"] p` (JetBrains Mono 600 12px, `var(--t2v-text)`) |
| Trạng thái | thường: nền `rgb(bg / .8)`, viền `rgb(ink / .12)`. hover: như mặc định của Streamlit. focus: viền `var(--t2v-a1)` (S2). mở: danh sách theo L5–L8 ở bảng Sáng, theo theme tối ở 3 bảng tối. Mục đang chọn: `aria-selected="true"`. disabled, error: không dùng. loading: lần chạy lại hiện biểu tượng "đang chạy" ở góc phải trên |
| Bàn phím | Tab để focus. Enter, Space hoặc ↓ để mở. ↑ ↓ để di chuyển. Enter để chọn. Esc để đóng |
| Luồng | Đầu script (trước mọi `st.html` khác): `name = st.session_state.get("t2v_palette", theme.DEFAULT)`, rồi `st.html(theme.css(name))` làm phần tử đầu tiên. `name` được truyền vào `theme.chart` và `theme.heat` ở trang Dữ liệu |

### 6. Cặp tương phản tester phải đo

Đo bằng `/Users/ductuongta/.claude/plugins/cache/ux-ui-agent-skills/ux-ui-agent-skills/2.10.0/scripts/contrast.py`.
- Trộn alpha trên nền thật theo thứ tự lớp: `bg`, rồi lớp thẻ, rồi lớp chip. Bỏ qua `bg-glow`.
- Ngưỡng: chữ ≥ 4,5; icon, chấm và thành phần không phải chữ ≥ 3.
- Đo cho Tối xanh lục, Tối cam và Sáng. Với Tối cyan, chỉ đo lại các cặp có trong ui-contrast-fix.

| # | Cặp (chữ / nền) |
|---|---|
| P1 | `text`, `text-2`, `text-strong`, `text-em` trên thẻ (`surface` .72 trên `bg`) và trên thanh bên (`surface` .92) |
| P2 | `text-2` cỡ 11px trên ô `.t2v-kpi`, `.t2v-mini`, `.t2v-sc3` (`bg` .7) |
| P3 | `text-input` trên ô nhập (`bg` .8) |
| P4 | `a1` và `a1-text` trên thẻ. `a1-text` trên `.t2v-chip.hi` (`a1-deep` .4) |
| P5 | `a2-text` trên `.t2v-tag.i` (`a2-deep` .4) và trên `.t2v-badge.model` (`a2` .1). `rgb(a2-text / .85)` trên `.t2v-mrow.hl` |
| P6 | `ok-text` trên `.t2v-st.ok` (`ok-500` .15). `ok` trên thanh bên (`.t2v-arch .on`, 10px) |
| P7 | `bad` trên thanh bên (`.off`). `bad-text` trên `.t2v-st.bad` (`bad-500` .15) |
| P8 | `note-text` và `rgb(note-soft / .9)` trên banner (`note-500` .04 trên `bg`). `note-fg` (icon, 3:1) trên `note-500` .1 |
| P9 | `mark-fg` trên `mark-rgb` .25 trên `.t2v-text` (`bg` .8) |
| P10 | `score-text` trên ô `.t2v-stat`. `score-fg` (icon, 3:1) trên `score-deep` .4 |
| P11 | `btn-primary-fg` trên **đầu và cuối** `btn-primary-bg` |
| P12 | `a1-text` trên hai đầu `seg-active-bg` |
| P13 | `text-strong` trên đầu trái `nav-active-bg`. `faint` (icon, 3:1) trên thanh bên |
| P14 | 11 nhãn chuyên mục: fg trên bg (bg trộn trên thẻ) |
| P15 | `selection-fg` trên `neon` |
| P16 | Chỉ ở bảng Sáng: placeholder (L2), mục và mục đang chọn của listbox (L6, L8), chữ của `st.info` và `st.warning` (L13, L14), chữ spinner và progress trên `bg` |
| P17 | Heatmap: hai ô biên ở mục 3.5 |

## Tiêu chí nghiệm thu (AC)

### B1: gom biến, chỉ có "Tối cyan", giao diện không đổi

**File được phép sửa ở B1:** `src/system/app/theme.py` (mới), `src/system/app/streamlit_app.py`. Mọi file khác giữ nguyên.

| AC | Mô tả | Cách kiểm | Trạng thái |
|---|---|---|---|
| B1-AC-1 | `theme.py` có `PALETTES` với đúng 1 khóa "Tối cyan", `DEFAULT == "Tối cyan"`, các hàm `css`, `chart`, `heat` và hằng `SKELETON`. Hai file biên dịch được | `.venv-exp/bin/python -m py_compile src/system/app/theme.py src/system/app/streamlit_app.py`. Sau đó, trong `src/system/app`: `../../../.venv-exp/bin/python -c "import theme; assert list(theme.PALETTES)==['Tối cyan'] and theme.DEFAULT=='Tối cyan'; theme.css('Tối cyan'); theme.heat('Tối cyan')"` | chưa làm |
| B1-AC-2 | Không còn màu gõ thẳng ngoài dict | `grep -nE '#[0-9A-Fa-f]{3,8}\b\|rgba\(\|rgb\([0-9]' src/system/app/streamlit_app.py` ra **0 dòng**. `python -c "import re,theme; assert not re.search(r'#[0-9A-Fa-f]{3,8}\b\|rgba\(\|rgb\(\d', theme.SKELETON)"` qua | chưa làm |
| B1-AC-3 | `:root` mang đúng giá trị cột Tối cyan ở mục 3 | Viết script so `PALETTES['Tối cyan']` với các bảng 3.1–3.5. Dùng Playwright đọc `getComputedStyle(document.documentElement).getPropertyValue(...)` của `--t2v-bg`, `--t2v-text-2`, `--t2v-a1`, `--t2v-ink-rgb`, `--t2v-btn-primary-bg`: khớp bảng (không phân biệt hoa thường) | chưa làm |
| B1-AC-4 | 4 trang trước và sau giống nhau | Chụp 8 ảnh bằng `shoot_ui.cjs` (mục "Cách kiểm tra"). Mỗi cặp ảnh có cùng kích thước. Tỉ lệ điểm ảnh lệch (một kênh lệch > 8/255) **≤ 0,1%** ngoài các vùng che (vùng thời gian "… ms" và vùng đếm lượt log). Ghi tỉ lệ từng ảnh vào `05_kiem_thu.md` | chưa làm |
| B1-AC-5 | Kết quả ui-contrast-fix giữ nguyên | Các dòng console `sec style`, `btn bg`, `hover filter`, `cfoot`, `fl/sc3` của `shoot_ui.cjs` trước và sau **giống hệt nhau**. `btn bg` bắt đầu bằng `linear-gradient(90deg, rgb(14, 116, 144)`. `errs []` | chưa làm |
| B1-AC-6 | Chỉ có 1 khối CSS theme, không cộng dồn | Sau khi chuyển qua 4 trang, `document.querySelectorAll('style')` có đúng **1** phần tử chứa `--t2v-bg:` | chưa làm |
| B1-AC-7 | Đúng phạm vi file | So với bản chụp `logs/streamlit_app.before*.py`: chỉ đổi khối CSS (chuyển đi), lệnh `st.html`, `dark()` và heatmap, 2 style nội dòng, `import theme`, comment dòng 44. `shasum .streamlit/config.toml` giống trước. `CAT_STYLE`, `ICONS` và các truy vấn SQL không đổi | chưa làm |
| B1-AC-8 | Xóa log kiểm thử | Ghi `MAX(id)` của `search_log` và `classify_log` **trước** lần chụp đầu. Kiểm xong thì xóa các dòng `id >` mốc. `COUNT(*)` sau khi xóa bằng trước khi chụp | chưa làm |

### B2: thêm 3 bảng, ô chọn và CSS ghi đè cho bảng Sáng

**File được phép sửa ở B2:**
- `src/system/app/theme.py`;
- `src/system/app/streamlit_app.py`, chỉ ở 3 chỗ: đọc `session_state` và gọi `theme.css(name)` ở đầu script; truyền `name` cho `theme.chart` và `theme.heat` ở heatmap; thêm `st.selectbox` cuối thanh bên.

| AC | Mô tả | Cách kiểm | Trạng thái |
|---|---|---|---|
| B2-AC-1 | Đủ 4 bảng, đúng thứ tự, cùng tập khóa | `python -c "import theme; P=theme.PALETTES; assert list(P)==['Tối cyan','Tối xanh lục','Tối cam','Sáng']; k=set(P['Tối cyan']); assert all(set(v)==k for v in P.values())"` | chưa làm |
| B2-AC-2 | Giá trị khớp mục 3 | Script so dict với các bảng 3.1–3.5. Mọi chỗ lệch phải được ghi lý do trong `03_trien_khai.md`, kèm số đo nếu đổi do tương phản | chưa làm |
| B2-AC-3 | Tối cyan không đổi so với B1 | 8 ảnh `shots/b2-toi-cyan/` so với `shots/b1-after/` theo tiêu chí của B1-AC-4. Console ui-contrast-fix giống B1-AC-5 | chưa làm |
| B2-AC-4 | Tương phản đạt ngưỡng | Mọi cặp P1–P17 ở mục 6, cho Tối xanh lục, Tối cam và Sáng: chữ ≥ 4,5, không phải chữ ≥ 3. Bảng số thật ghi ở `05_kiem_thu.md`. Mọi giá trị "chưa đo" ở mục 3 phải có số | chưa làm |
| B2-AC-5 | Nút chính Tối xanh lục và Tối cam dùng chữ tối, ở mọi trạng thái | Playwright: `color` của nút "Phân loại ngay" là `rgb(6, 13, 11)` (XL) hoặc `rgb(11, 9, 14)` (Cam) ở trạng thái thường, `:hover` và focus. P11 ≥ 4,5 ở cả hai đầu. Ở Tối cyan và Sáng, `backgroundImage` bắt đầu bằng `linear-gradient(90deg, rgb(14, 116, 144)` | chưa làm |
| B2-AC-6 | `--t2v-faint` không dùng cho chữ | `grep -c 'color: var(--t2v-faint)'` trên `SKELETON` + `SHARED_B2` + `LIGHT_CSS` cho **1** (icon radio thanh bên). `background: var(--t2v-faint)` chỉ có ở `.dot.off`. `PALETTES['Tối xanh lục']['faint'] == '#94A3B8'` | chưa làm |
| B2-AC-7 | Tách nghĩa màu | Đọc `SKELETON`: các quy tắc banner, `mark`, `.ib.amber`, `.vl.amber`, `.dot.r`, `.off`, `.t2v-st.bad` không chứa `--t2v-a1` hay `--t2v-a2`. Assert Tối cam: `note-fg`, `a1`, `warn`, `bad`, `a2` khác nhau từng đôi. Ảnh Tối cam trang Tìm kiếm ở 2 trạng thái: chưa nhập (banner [Ghi chú] và `st.info`) và truy vấn `zzqxw` (`st.warning`) | chưa làm |
| B2-AC-8 | Ô chọn hoạt động đúng | Ô nằm sau `.t2v-arch`, nhãn "Bảng màu", 4 lựa chọn đúng thứ tự, tải trang thì hiện "Tối cyan". Chọn lần lượt 4 bảng: sau mỗi lần chạy lại, `--t2v-bg` tính được bằng giá trị mục 3.1, trang đang xem không đổi, và số khối `style` chứa `--t2v-bg:` vẫn là **1** | chưa làm |
| B2-AC-9 | Heatmap đổi theo bảng | Ảnh trang Dữ liệu ở 4 bảng. Lấy màu một điểm ảnh ở ô có tỉ lệ cao nhất: mỗi kênh lệch ≤ 10/255 so với `heat[2]` của bảng đó. Chữ trục có `color` bằng `text-2` | chưa làm |
| B2-AC-10 | Widget đọc được ở bảng Sáng | Playwright ở bảng Sáng: placeholder có `color` = `text-2`. Mở ô "Bảng màu": nền listbox là `rgb(255, 255, 255)`, chữ mục = `text`, mục đang chọn theo L8. Icon expander = `text-2`. `st.info` và `st.warning` theo L13, L14. Spinner và progress: kiểm sự có mặt của L10–L12 và S1 trong `css('Sáng')`. Chỉ chụp trực tiếp nếu anh/chị cho phép bấm nút ở trang Tin (sẽ ghi vào `feed_item` và `classify_log`) | chưa làm |
| B2-AC-11 | Phần còn tối ở bảng Sáng đúng như ADR-0001 | Tester xem 4 ảnh Sáng và ảnh expander "Bảng so sánh chi tiết" đang mở. Liệt kê mọi vùng nền tối hoặc chữ sáng. Chỉ được còn: `st.dataframe`, tooltip `help=`, biểu tượng "đang chạy". Vùng khác thì **không đạt** | chưa làm |
| B2-AC-12 | Giữ nguyên bố cục, font, số liệu và các ràng buộc | (a) `document.body.scrollHeight` của mỗi trang ở 4 bảng lệch ≤ 2px. (b) `innerText` của vùng chính giống nhau giữa 4 bảng, trừ vùng "… ms" và vùng đếm lượt log. (c) `fontFamily` của `.t2v-h1` và `.t2v-mono` không đổi. (d) Ở cả 4 bảng: `.t2v-sec` và `.t2v-table .fl` có cỡ chữ ≥ 11px; `.fl.path` có `width: 0px` và `min-width` 100%. (e) `shasum .streamlit/config.toml` giống trước. (f) Chỉ `theme.py` và `streamlit_app.py` thay đổi | chưa làm |
| B2-AC-13 | Xóa log kiểm thử | Như B1-AC-8, với mốc ghi trước lần chụp đầu của B2 | chưa làm |

**Tổng cộng:** B1 có 8 AC, B2 có 13 AC.

### Ràng buộc giữ nguyên (cả hai lượt)
- Bố cục theo `sources/template_demo/`.
- Font Plus Jakarta Sans và JetBrains Mono. Giữ cỡ chữ, khoảng cách, bo góc.
- Mọi số liệu và truy vấn SQL. Không sửa `search.py`, `classify.py`, CSDL hay Manticore. Không có DDL nên không phải chạy lại benchmark.
- Kết quả ui-contrast-fix:
  - nút chính Tối cyan có gradient bắt đầu `#0E7490`;
  - chữ phụ `#94A3B8` cỡ ≥ 11px;
  - `.t2v-table .fl.path` giữ `width: 0; min-width: 100%`.
- **Không sửa `.streamlit/config.toml`** (`base="dark"`, primary `#22D3EE`).
- Không sửa `CAT_STYLE`, `ICONS`, `livrables/`, `sources/`. Không tạo lại ảnh `livrables/report_db/figures/fig_ui_*.png`: việc này ngoài phạm vi.
- Kiểm thử xong thì xóa các dòng `search_log` và `classify_log` do kiểm thử sinh ra.
- Không bấm "Đọc RSS" hay "Phân loại" ở trang Tin khi chưa có đồng ý của anh/chị.

### Ngoài phạm vi
- Lưu bảng màu qua `st.query_params` hoặc cookie.
- Thay `st.dataframe` bằng bảng HTML để có màu sáng.
- Rút gọn số biến sau B2.
- Đổi font theo các mẫu (Space Grotesk, Space Mono).
- Sửa tương phản đang có của Tối cyan (logo, heatmap, `.t2v-kpi .vl small`) nếu đo ra không đạt: chỉ ghi lại.
- Cập nhật `KE_HOACH_THEME.md`, `PLAN.md`, `MAP.md`: việc của điều phối.

## Đầu ra
- File đã tạo: `contexte/handoff/ui-theme-tokens/02_dac_ta.md`.

## Việc mở cho bước sau
- **Điều phối, trước B1:**
  - chụp `streamlit_app.py` vào `contexte/handoff/ui-theme-tokens/logs/`;
  - ghi `shasum .streamlit/config.toml` và `MAX(id)` của `search_log`, `classify_log`;
  - chạy `shoot_ui.cjs` với code **hiện tại** vào `shots/b1-before/`. Lần chụp này phải có trước khi Codex sửa code.
- **Developer:**
  - xác minh trên DOM thật các bộ chọn gợi ý ở L1–L15, S1, S2, rồi ghi bộ chọn thực dùng;
  - nếu một giá trị "chưa đo" không đạt khi tester đo, đổi sang bậc màu gần nhất đạt ngưỡng và ghi lý do (B2-AC-2).
- **Tester:**
  - viết `contexte/handoff/ui-theme-tokens/shots/shoot_palettes.cjs`: chọn bảng ở ô "Bảng màu" rồi chạy lại các bước của `shoot_ui.cjs` cho từng bảng, ghi vào `shots/b2-<toi-cyan|toi-xanh-luc|toi-cam|sang>/`;
  - đo P1–P17.
- **Anh/chị:**
  - `.t2v-kpi .vl small` đang dùng màu `sep` (`#475569`) làm màu chữ ở Tối cyan, nên có thể không đạt 4,5. Task này chỉ ghi số đo; nếu cần sửa thì mở task riêng.
  - Cho biết có đồng ý để tester bấm nút ở trang Tin (B2-AC-10) để chụp spinner và progress hay không.

## Cách kiểm tra

Bước này chỉ đọc và viết đặc tả: không chạy lệnh, không sửa `src/`.

**Cách kiểm B1 "không đổi"** (lệnh chạy từ thư mục gốc; chạy `shoot_ui.cjs` theo cách đã dùng ở `contexte/handoff/ui-contrast-fix/05_kiem_thu*.md`):
1. **Trước:** Streamlit chạy bằng code hiện tại (`scripts/run-app.sh`). Chạy `node contexte/handoff/ui-contrast-fix/shots/shoot_ui.cjs contexte/handoff/ui-theme-tokens/shots/b1-before > contexte/handoff/ui-theme-tokens/shots/b1-before.log`.
2. **Sau:** áp dụng B1, **khởi động lại** Streamlit (có module mới), chạy lại lệnh trên với `b1-after`.
3. Script dùng khung nhìn 1440×900; ảnh "tall" được chụp ở 1440×3000. Kịch bản cố định:
   - Phân loại: `classify-empty`; bấm ví dụ "Thể thao" rồi chụp `classify-btn-hover`; bấm "Phân loại ngay" rồi chụp `classify-result` và `classify-btn-focus`.
   - Tìm kiếm: truy vấn mẫu "giá vàng tăng mạnh", chụp `search-result`.
   - Dữ liệu và đánh giá: `data-eval`.
   - Tin mới nhất: `news-full`, `news-null-summary-card`.
4. Vùng che khi so điểm ảnh:
   - dòng "Hoàn tất (… ms)" ở trang Phân loại;
   - dòng phụ "… ms" của ô "Kết quả" ở trang Tìm kiếm;
   - dòng đếm "tìm kiếm … lượt · phân loại … lượt" ở trang Dữ liệu, vì chính lần chụp làm tăng số đếm.

   Giữa hai lần chụp không đọc RSS, để trang Tin giữ nguyên dữ liệu.
5. So bằng Pillow trong `.venv-exp` (`ImageChops.difference`). Ghi tỉ lệ điểm ảnh lệch cho từng ảnh. So `b1-before.log` với `b1-after.log`.

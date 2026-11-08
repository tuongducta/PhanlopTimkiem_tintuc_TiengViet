# 01_kien_truc · ui-theme-tokens

**Agent:** architect · **Ngày:** 25/10/2026 · **Vòng:** 1 (có bổ sung bảng thứ tư "Tối cam" theo tin điều phối cùng ngày)

## Đầu vào
- File đã đọc: `00_dau_vao.md` (gồm mục "Bảng màu thứ tư"), `contexte/plans/KE_HOACH_THEME.md`, `src/system/app/streamlit_app.py` (1.090 dòng, CSS ở dòng 46–356, `dark()` ở dòng 413, heatmap ở dòng 881–889, thanh bên ở dòng 1076–1088), `.streamlit/config.toml`, mã Streamlit 1.66.0 trong `.venv-exp` (chỉ đọc `streamlit/config.py` và `streamlit/runtime/context.py`).
- Phạm vi được duyệt: tổ chức biến màu; cơ chế đổi bảng màu; xử lý bảng Sáng khi `base="dark"`; chia lượt Codex; ADR. **Bổ sung (điều phối):** 4 bảng màu: Tối cyan (mặc định), Tối xanh lục, Tối cam, Sáng. Cần biến ngữ nghĩa riêng cho cảnh báo, lỗi và tô sáng từ khớp. Nút chính của Tối cam dùng chữ tối.

## Phạm vi

| Bị ảnh hưởng | Không đổi |
|---|---|
| Khối `CSS` và các `style="…"` nội dòng có màu trong `streamlit_app.py` (dòng 774, 778) | Bố cục, font (Plus Jakarta Sans, JetBrains Mono), cỡ chữ, khoảng cách, bo góc |
| `dark()` và màu heatmap Altair | Số liệu, truy vấn SQL, `search.py`, `classify.py`, CSDL, Manticore. Không có DDL nên không phải chạy lại benchmark |
| Thanh bên: thêm 1 ô chọn bảng màu (B2) | `.streamlit/config.toml`: **giữ nguyên** (`base="dark"`, primary `#22D3EE`) |
| Module mới `src/system/app/theme.py` | `CAT_STYLE` (emoji, tên tông), `ICONS`, `livrables/`, `sources/template_demo/` |

## Quyết định / Nội dung chính

### Q1. Tổ chức biến màu

**Ba tầng, khai báo một lần trong Python:**
1. **Biến ngữ nghĩa** `--t2v-<vai trò>`, mỗi bảng màu một bộ giá trị.
2. **Biến ghép** (gradient, box-shadow, glow) mang nguyên giá trị CSS, vì bảng Sáng cần bóng nhẹ hơn và gradient khác hẳn, không chỉ đổi màu.
3. **Nhóm nhãn chuyên mục** `--t2v-cat-<tông>-fg|bg|bd`: một bộ dùng chung cho cả 3 bảng tối, một bộ riêng cho bảng Sáng. Giữ màu riêng từng chuyên mục, không đồng màu với nhấn.

**Cách biểu diễn alpha: biến kênh.** Mỗi màu có alpha sinh 2 biến: `--t2v-a1: #22D3EE` và `--t2v-a1-rgb: 34 211 238`. CSS dùng `var(--t2v-a1)` cho màu đặc và `rgb(var(--t2v-a1-rgb) / .3)` cho màu trong suốt.

| Phương án | Đánh giá |
|---|---|
| **A. Biến kênh `rgb(var(--x-rgb) / a)`** (chọn) | Ra đúng giá trị `rgba` cũ nên B1 giữ được ảnh giống từng điểm ảnh. Chrome và Safari đều hỗ trợ. Python sinh cả 2 biến từ một mã hex nên không lệch nhau |
| B. `color-mix(in srgb, var(--x) 30%, transparent)` | Trên lý thuyết cho cùng kết quả, nhưng làm tròn có thể khác `rgba` nên khó đạt "giống từng điểm ảnh" ở B1. Viết cũng dài hơn |
| C. Mỗi mức alpha một biến (`--x-30`) | Bùng số biến: 182 giá trị `rgba` với khoảng 10 mức alpha |

**Danh sách biến ngữ nghĩa** (cột Tối cyan = giá trị hiện tại; B1 phải ra đúng các giá trị này):

| Nhóm | Biến | Tối cyan (hiện tại) | Vai trò |
|---|---|---|---|
| Nền | `--t2v-bg` (+`-rgb`) | `#07090E` | nền trang; ô nhập, bảng, thanh tiến độ dùng `rgb(bg / .6–.9)` |
| | `--t2v-surface-rgb` | `12 15 23` | thẻ, thanh bên, expander |
| | `--t2v-surface-2` (+`-rgb`) | `#111622` | mặt phụ, chip FI, khung kiến trúc, điểm đầu heatmap |
| | `--t2v-track-rgb` | `15 23 42` | rãnh thanh cuộn |
| | `--t2v-ink-rgb` | `255 255 255` | **lớp phủ** cho viền và nền hover (`rgba(255,255,255,.03–.35)`). Bảng Sáng đổi sang `15 23 42`. Đây là biến quan trọng nhất cho bảng Sáng |
| | `--t2v-grid` | `#1E293B` | lưới, trục Altair |
| Chữ | `--t2v-text-strong` | `#FFFFFF` | tiêu đề, giá trị lớn |
| | `--t2v-text-input` | `#F1F5F9` | chữ trong text_area, text_input |
| | `--t2v-text-em` | `#E2E8F0` | chữ nhấn phụ (`b`, `.tt`, `.sc`) |
| | `--t2v-text` | `#CBD5E1` | chữ thân |
| | `--t2v-text-2` | `#94A3B8` | chữ phụ, cỡ ≥ 11px (kết quả ui-contrast-fix) |
| | `--t2v-faint` | `#64748B` | **chỉ dùng cho thứ không phải chữ** (icon menu thanh bên, `.dot.off`) |
| | `--t2v-sep` | `#475569` | ký tự phân cách trang trí (`/`, `·`), thanh `.lo` |
| | `--t2v-selection-fg` | `#000000` | chữ trong vùng bôi đen |
| Nhấn 1 | `--t2v-a1` (+`-rgb`) | `#22D3EE` | icon, chấm, giá trị nhấn |
| | `--t2v-a1-text` | `#67E8F9` | chữ nhấn trên thẻ |
| | `--t2v-a1-500-rgb` | `6 182 212` | viền và glow nhấn |
| | `--t2v-a1-deep-rgb` | `8 51 68` | nền chip, ô thống kê |
| | `--t2v-neon` (+`-rgb`) | `#00F2FE` | glow, vạch chọn, nền vùng bôi đen |
| Nhấn 2 | `--t2v-a2` (+`-rgb`) | `#6366F1` | chấm phụ, viền hàng chọn |
| | `--t2v-a2-600` (+`-rgb`) | `#4F46E5` | gradient logo, nút, heatmap |
| | `--t2v-a2-700` | `#4338CA` | điểm cuối gradient nút chính |
| | `--t2v-a2-text` (+`-rgb`) | `#A5B4FC` | chữ nhãn mô hình, `.t2v-tag.i` |
| | `--t2v-a2-deep-rgb` | `30 27 75` | nền hàng chọn và hàng tô sáng |
| Ngữ nghĩa | `--t2v-ok`, `--t2v-ok-text`, `--t2v-ok-500-rgb` | `#34D399`, `#6EE7B7`, `16 185 129` | thành công, "Trực tuyến", HTTP 200 |
| | `--t2v-warn`, `--t2v-warn-text`, `--t2v-warn-500-rgb`, `--t2v-warn-deep-rgb` | `#FBBF24`, `#FCD34D`, `245 158 11`, `69 26 3` | cảnh báo (ô "Điểm cao nhất" hiện dùng tông amber) |
| | `--t2v-bad`, `--t2v-bad-text`, `--t2v-bad-500-rgb` | `#FB7185`, `#FDA4AF`, `244 63 94` | lỗi, "Mất kết nối", HTTP lỗi |
| | `--t2v-note-*` (fg, text, soft-rgb, 500-rgb) | amber như banner hiện tại (`#FBBF24`, `#FCD34D`, `253 230 138`, `245 158 11`) | banner "[Ghi chú]". **Tách khỏi `warn`** |
| | `--t2v-mark-fg`, `--t2v-mark-rgb` | `#FCD34D`, `251 191 36` | `<mark>` tô sáng từ khớp. **Tách khỏi `warn` và khỏi nhấn** |
| | `--t2v-score-*` | amber (như ô "Điểm cao nhất" hiện tại) | ô "Điểm cao nhất", lớp `.ib.amber` và `.vl.amber` của `stat_cards` |

**Biến ghép:** `--t2v-bg-glow` (3 radial của `.stApp`), `--t2v-nav-active-bg` (mục đang chọn ở thanh bên), `--t2v-logo-bg`, `--t2v-emo-bg`, `--t2v-bar-fill`, `--t2v-btn-primary-bg`, `--t2v-btn-primary-fg`, `--t2v-btn-primary-bd`, `--t2v-btn-primary-shadow` (+ `-hover`), `--t2v-shadow-lg` (`0 25px 50px -12px rgba(0,0,0,.8)`), `--t2v-shadow-md` (`0 20px 25px -5px …`), `--t2v-shadow-sm` (`0 10px 15px -3px …`), `--t2v-seg-active-bg` (pills và segmented đang chọn).

**Vì sao không gom còn 10–14 biến như kế hoạch:** B1 yêu cầu ảnh giống từng điểm ảnh. File hiện có 29 mã hex khác nhau, và nhiều màu chỉ khác nhau một bậc Tailwind (`#E2E8F0` và `#F1F5F9`). Gộp các màu này sẽ đổi giao diện. Bộ biến trên có khoảng 35 biến ngữ nghĩa, 15 biến ghép và 33 biến nhãn. Có thể rút gọn sau B2, nhưng việc đó nằm ngoài task này.

**Tách nghĩa của màu (bổ sung theo bảng Tối cam):**
- Cảnh báo (`warn`), ghi chú (`note`), tô sáng từ khớp (`mark`), điểm cao nhất (`score`) và lỗi (`bad`) là **các nhóm biến riêng**. Không có quy tắc CSS nào được dùng `--t2v-a1*` hay `--t2v-a2*` cho các vai trò này. Ở Tối cyan, các nhóm này mang đúng giá trị hiện tại nên B1 không đổi giao diện.
- **Tối cam:** nhấn 1 = cam (`#FB923C`, `#FDBA74`, `#F97316`).
  - `note` (banner) chuyển sang tông lạnh trung tính, ví dụ sky-300 `#7DD3FC` và nền sky-500 mờ. Như vậy banner không lẫn với nút chính.
  - `warn` giữ amber `#FCD34D`.
  - `mark` và `score` là phần nhấn, không phải cảnh báo, nên theo cam như mẫu (mark đã đo 7,95).
  - Spec-writer chốt mã màu cụ thể của `note` và đo tương phản.
- **Tối cam, nhấn 2:** **không dùng rose.** Nhấn 2 là cam nhạt đơn sắc (`#FFB783`, `#FED7AA`), hoặc một tông trung tính do spec chọn. `bad` giữ `#FB7185` và `#FDA4AF` như hiện tại.
  - Mọi trạng thái lỗi đã có chữ đi kèm ("Mất kết nối", "HTTP …") nên không chỉ dựa vào màu.
  - Rose `rgba(225,29,72,.09)` chỉ được dùng trong `--t2v-bg-glow` (ánh nền, không mang nghĩa).
- **Tối xanh lục:** nhấn 1 (emerald) trùng tông với `ok`. Có thể chấp nhận, vì cả hai đều mang nghĩa tích cực và trạng thái "ok" luôn có chữ đi kèm. Spec chỉ cần ghi lại điều này, không phải sửa.

**Altair:** `theme.py` cung cấp hàm `chart(chart, pal)` thay cho `dark()`. Hàm lấy `text-2`, `grid` từ cùng dict bảng màu. Heatmap lấy dải màu, viền ô và màu chữ ô từ các khóa chỉ có trong Python: `heat` (3 màu; Tối cyan = `[surface-2, a2-600, a1]`), `heat-stroke` (= `bg`), `heat-text-hi` (= `bg`), `heat-text-lo` (= `text`). Không đọc biến CSS từ Altair.

### Q2. Cơ chế đổi bảng màu lúc chạy

- **Nơi khai báo:** module mới `src/system/app/theme.py`. Module có giao diện nhỏ:
  - `PALETTES: dict[str, dict]` gồm 4 khóa theo thứ tự "Tối cyan", "Tối xanh lục", "Tối cam", "Sáng"; `DEFAULT = "Tối cyan"`.
  - `css(name) -> str`: trả `<style>` gồm khối `:root{…}` sinh từ dict, rồi đến khung CSS dùng `var()`. Mỗi hex sinh cả biến `-rgb`.
  - `chart(chart, name)`: thay `dark()`. `heat(name) -> dict` trả dải màu và màu chữ của heatmap.
  - Bảng tối khác chỉ ghi phần khác so với Tối cyan: `{**DARK_CYAN, ...}`. Cách này giữ đủ khóa, và một kiểm tra đơn giản (`set(keys)` bằng nhau) sẽ bắt được bảng thiếu biến.
- **Lý do tách module:**
  - `streamlit_app.py` đã dài 1.090 dòng và còn nhiều thay đổi chưa commit.
  - Toàn bộ "giao diện trông thế nào" (bảng màu, CSS, cấu hình biểu đồ) nằm sau 3 hàm, nên file trang không phải biết mã màu nào.
  - Tester có thể đo tương phản trực tiếp từ `PALETTES` mà không phải phân tích CSS.
  - Khung CSS (dòng 46–356) chuyển nguyên sang `theme.py`. Chỉ thay giá trị màu, không đổi bộ chọn hay thứ tự quy tắc.
- **Khối `:root`:** khai báo ở `:root`, không ở `.stApp`. Danh sách thả xuống của selectbox và tooltip được gắn vào `body` qua portal, nằm ngoài `.stApp`, nên chỉ `:root` mới cho chúng thấy biến.
- **Ô chọn:** đặt ở cuối thanh bên, sau khối "Kiến trúc hệ thống". Dùng `st.selectbox("Bảng màu", list(PALETTES), key="t2v_palette")`.
  - Không dùng `st.radio`, vì CSS hiện tại biến mọi radiogroup trong thanh bên thành menu điều hướng.
  - Không dùng segmented_control, vì 4 nhãn không vừa bề rộng thanh bên.
- **Luồng một lần chạy lại:** đầu script đọc `st.session_state.get("t2v_palette", DEFAULT)`. Khi người dùng đổi ô chọn, giá trị mới đã có trong `session_state` trước lần chạy lại. Sau đó gọi `st.html(theme.css(name))` như **phần tử đầu tiên** của trang, để Streamlit thay đúng phần tử đó ở mỗi lần chạy thay vì cộng dồn. Không ghép CSS bằng f-string, vì CSS chứa dấu `{}`.
- Lựa chọn chỉ nhớ trong phiên. Tải lại trang thì về Tối cyan. Lưu qua `st.query_params` nằm ngoài phạm vi.
- Màu nội dòng trong Python (dòng 774 `color:#94A3B8`, dòng 778 `rgba(255,255,255,.1)`) đổi sang `var(--t2v-text-2)` và `rgb(var(--t2v-ink-rgb) / .1)`. `st.html` vẫn giữ thuộc tính `style` có `var()`.

### Q3. Bảng "Sáng" khi `config.toml` đặt `base="dark"`

**Đã kiểm tra trong mã Streamlit 1.66.0:**
- Có các mục `[theme.light]` và `[theme.dark]` (`config.py`, dòng 1441–1473). Người xem chỉ chuyển được giữa hai mục này qua menu Settings.
- Python **không có** hàm đặt theme: không có `set_theme` trong `streamlit/__init__.py`. `st.context.theme` chỉ đọc, và chỉ đoán sáng/tối từ màu nền.
- Docstring ghi rõ giá trị có thể sai khi trang vừa nạp và khi người xem đổi theme (`context.py`, dòng 262–274).
- `toolbarMode = "minimal"` ẩn menu này.

| Phương án | Ưu | Nhược |
|---|---|---|
| **A. Giữ `base="dark"`, bảng Sáng ghi đè CSS các widget chính, chấp nhận và liệt kê phần còn tối** (chọn) | Một cơ chế duy nhất cho cả 4 bảng; ô chọn nằm ở thanh bên đúng kế hoạch; không đụng `config.toml`; đổi tức thì | `st.dataframe` vẽ bằng canvas nên không ghi đè được; phải bám `data-testid` và `data-baseweb`, dễ gãy khi nâng Streamlit |
| B. `[theme.light]`/`[theme.dark]` trong `config.toml` + menu Settings, Python đọc `st.context.theme.type` để chọn CSS | Widget sẵn có (kể cả dataframe) đổi theo đúng cách | Phải bỏ `toolbarMode="minimal"` (hiện menu ⋮, khác template); người dùng đổi ở 2 chỗ (Settings cho sáng/tối, thanh bên cho bảng tối); `context.theme` sai ở lần nạp đầu nên CSS lệch theme |
| C. Bỏ bảng Sáng, chỉ giữ 3 bảng tối | Không rủi ro | Trái quyết định anh/chị đã chốt (25/10) |

**Chọn A.** Lý do:
- Đây là cách duy nhất có ô chọn trong ứng dụng và đổi được từ Python.
- Giới hạn của A chỉ nằm ở một bảng dữ liệu, bảng đó nằm trong expander đóng sẵn.
- B làm hỏng bố cục theo template và hoạt động không ổn định theo chính tài liệu Streamlit.
- Ghi ở `contexte/decisions/ADR-0001-bang-mau-sang-css-ghi-de.md`.

**Widget bị ảnh hưởng khi chọn Sáng** (có trong code hiện tại):

| Widget (chỗ dùng) | Hiện tại | Ở bảng Sáng |
|---|---|---|
| `st.text_area`, `st.text_input` (Phân loại, Tìm kiếm, Tin) | CSS đã ghi đè nền và chữ | Đổi qua biến. **Thêm:** màu placeholder |
| `st.selectbox` (Tìm kiếm ×3, ma trận nhầm lẫn, Tin ×2, ô chọn bảng màu) | CSS ghi đè ô điều khiển; danh sách thả xuống chưa được ghi đè | **Thêm** CSS cho `[data-baseweb="popover"]` và `ul[role="listbox"]`: nền, chữ, mục hover và mục đang chọn; chữ giá trị và mũi tên trong ô |
| `st.pills`, `st.segmented_control` | CSS đã ghi đè | Đổi qua biến |
| `st.button` primary và secondary | CSS đã ghi đè | Đổi qua biến |
| `st.expander` | CSS ghi đè nền và tiêu đề | **Thêm:** màu icon mũi tên |
| `st.radio` thanh bên | CSS ghi đè | Đổi qua biến |
| `st.spinner` (Tin) | Chữ theo theme tối (`#CBD5E1`) | **Thêm** ghi đè màu chữ, nếu không sẽ thiếu tương phản trên nền sáng |
| `st.progress` (Tin) | Màu primary cyan, chữ theo theme | **Thêm** ghi đè màu chữ và rãnh |
| `st.info`, `st.warning` (Tìm kiếm, Phân loại) | Màu alert của theme tối, chữ nhạt | **Thêm** ghi đè `[data-testid="stAlert"]` dùng `note` và `warn` |
| Tooltip `help=` (3 nút trang Tin) | Tối | **Giữ tối**: tooltip tối trên nền sáng vẫn đọc được |
| `st.dataframe` ("Bảng so sánh chi tiết", expander trang Phân loại) | Canvas Glide, màu lấy từ theme JS | **Giữ tối**: giới hạn được chấp nhận |
| Biểu tượng "đang chạy" góc phải trên, thanh cuộn của canvas | Theo theme | **Giữ tối**: nhỏ, chấp nhận |
| `st.altair_chart` (`theme=None`) | Hàm `dark()` | Đổi qua `theme.chart(…, name)` |
| `st.toast`, `st.popover` | Không dùng trong app | Không cần xử lý |

**Ở 3 bảng tối:** màu primary trong `config.toml` (`#22D3EE`) vẫn quyết định các điểm nhấn sẵn có chưa được ghi đè: vòng focus của selectbox, phần tô của `st.progress`, icon spinner.
- Ở Tối xanh lục và Tối cam, các điểm này vẫn **cyan**.
- Spec nên ghi đè phần tô của `st.progress` và vòng focus selectbox qua biến. Phần không ghi đè được thì liệt kê là giới hạn.

### Q4. Ràng buộc tương phản

Ngưỡng: chữ ≥ 4,5:1 (WCAG AA). Nút chính ≥ 4,5:1 ở **cả hai đầu** gradient. Icon và thành phần không phải chữ ≥ 3:1. Đo bằng `contrast.py`, có trộn alpha trên nền thật.

| Bảng | Nút chính | Ràng buộc riêng |
|---|---|---|
| Tối cyan | Giữ nguyên: `linear-gradient(90deg, #0E7490, #4F46E5 60%, #4338CA)`, chữ `#FFFFFF` (kết quả ui-contrast-fix) | Không đổi gì |
| Tối xanh lục | Chữ `#060D0B` trên emerald (`#34D399` đã đo 10,21). Gradient đề xuất `#34D399 → #2DD4BF`; phải đo đầu cuối | Không dùng `#64748B` cho chữ: `--t2v-faint` chỉ cho icon và chấm, ở bảng này nên đặt `#94A3B8`. Không dùng chữ emerald pha alpha (`emerald-500/70` = 4,19): mọi chữ nhấn dùng `a1-text` đặc. Không dùng chữ trắng trên `#059669` (3,77) |
| Tối cam | Chữ `#0B090E` trên `#FB923C` (đã đo 8,76). Nếu gradient có `#F97316` thì phải đo riêng (chữ trắng trên `#F97316` = 2,80, không đạt) | `--t2v-faint` không dùng cho chữ (`#64748B` = 3,93). `note`, `mark`, `bad` theo mục "Tách nghĩa của màu" |
| Sáng | Dùng lại gradient của Tối cyan với chữ trắng (`#0E7490` đầu gradient đã đạt ở ui-contrast-fix) | `ink-rgb = 15 23 42`. Chữ thân và chữ phụ dùng slate đậm (đề xuất `#0F172A`, `#334155`, `#475569`). Nhấn chữ dùng bậc 700 (`#0E7490`, `#4338CA`) thay cho bậc 300. Nhãn chuyên mục: chữ bậc 700–800 trên nền bậc 50–100. Bóng đổ nhẹ (alpha ≤ 0,12). Mọi giá trị là **đề xuất, phải đo**, chưa có số đo |

Mọi giá trị chưa có trong `00_dau_vao.md` đều phải được tester đo và ghi số thật. Kiến trúc không đưa ra số tương phản ước đoán.

### Q5. Chia lượt Codex

| Lượt | Nội dung | File được sửa | Kiểm |
|---|---|---|---|
| **B1** (riêng) | Tạo `theme.py` gồm `PALETTES` (chỉ có "Tối cyan"), `css()`, `chart()`, `heat()`. Chuyển khung CSS sang, thay mọi hex và `rgba` bằng biến. Đổi 2 style nội dòng, `dark()` và heatmap. `streamlit_app.py` gọi `st.html(theme.css(theme.DEFAULT))` | `src/system/app/theme.py` (mới), `src/system/app/streamlit_app.py` | Ảnh chụp 4 trang trước/sau ở cùng kích thước khung nhìn, cùng dữ liệu, dùng lại `contexte/handoff/ui-contrast-fix/shots/shoot_ui.cjs`; sai khác chỉ ở mức khử răng cưa. `grep` trong khung CSS: 0 mã hex và 0 `rgba(` ngoài khối `:root` sinh ra |
| **B2** | Thêm 3 bảng (Tối xanh lục, Tối cam, Sáng), các biến ngữ nghĩa `note`/`mark`/`score`, CSS ghi đè cho bảng Sáng (bảng Q3), ô chọn ở thanh bên | `src/system/app/theme.py`, `src/system/app/streamlit_app.py` (chỉ phần thanh bên và đọc `session_state`) | Ảnh chụp 4 trang × 4 bảng; `contrast.py` trên mọi cặp ở Q4; Tối cyan vẫn giống ảnh B1 |

Không sửa `.streamlit/config.toml` ở cả hai lượt. Trước mỗi lượt, điều phối chụp bản sao `streamlit_app.py` vào `logs/`. Sau mỗi lượt, khởi động lại Streamlit vì có module mới.

### Q6. Quy ước trong CLAUDE.md
`CLAUDE.md` ghi "Giao diện Streamlit (nền tối) bám template…". Nếu giữ bảng Sáng thì quy ước cần sửa thành "mặc định nền tối". Đây là **việc mở cho điều phối và anh/chị**; architect không tự sửa. `KE_HOACH_THEME.md` cũng cần cập nhật từ "3 bộ" thành 4 bảng màu.

## Tiêu chí nghiệm thu (AC)
| AC | Mô tả | Cách kiểm | Trạng thái |
|---|---|---|---|
| AC-1 | B1: giao diện Tối cyan không đổi trên 4 trang | Ảnh chụp trước/sau, so điểm ảnh | chưa làm |
| AC-2 | B1: khung CSS không còn hex hoặc `rgba(` gõ thẳng; Altair không còn hex | `grep` trong `theme.py` (ngoài dict) và `streamlit_app.py` | chưa làm |
| AC-3 | 4 bảng có cùng tập khóa | So `set(keys)` của `PALETTES` | chưa làm |
| AC-4 | Mọi cặp chữ/nền ≥ 4,5; nút chính ≥ 4,5 ở cả hai đầu gradient; Tối cyan giữ `#0E7490` | `contrast.py`, ghi số thật | chưa làm |
| AC-5 | Tối xanh lục và Tối cam: chữ nút chính tối; không chữ nào dùng `#64748B` | `contrast.py` + `grep` theo biến `--t2v-faint` | chưa làm |
| AC-6 | `warn`, `note`, `mark`, `score`, `bad` là biến riêng; ở Tối cam, banner, nút chính và ô cảnh báo phân biệt được, lỗi không trùng nhấn 2 | Đọc `PALETTES` + ảnh chụp Tối cam | chưa làm |
| AC-7 | Đổi bảng ở thanh bên thì cả trang và heatmap đổi ngay; selectbox, popover, spinner, alert ở bảng Sáng đọc được | Ảnh chụp; danh sách widget còn tối đúng như bảng Q3 | chưa làm |
| AC-8 | Xóa các dòng `search_log` và `classify_log` do kiểm thử sinh ra | Truy vấn đếm trước và sau | chưa làm |

## Đầu ra
- File đã tạo: `contexte/handoff/ui-theme-tokens/01_kien_truc.md`, `contexte/decisions/ADR-0001-bang-mau-sang-css-ghi-de.md`.

## Việc mở cho bước sau
- **Spec-writer:**
  - Chốt mã màu cụ thể cho bảng Sáng, cho `note` của Tối cam, cho nhấn 2 của Tối cam và cho gradient nút chính của Tối xanh lục và Tối cam.
  - Lập danh sách bộ chọn CSS cho phần ghi đè ở bảng Sáng.
  - Quyết định có ghi đè phần tô `st.progress` và vòng focus ở các bảng không phải cyan hay không.
- **Điều phối và anh/chị:**
  - Sửa `CLAUDE.md` thành "mặc định nền tối".
  - Cập nhật `KE_HOACH_THEME.md` thành 4 bảng.
  - Xác nhận chấp nhận việc `st.dataframe` còn tối ở bảng Sáng. Nếu không chấp nhận, có thể thay bằng bảng HTML, nhưng đó là việc ngoài phạm vi.
- **Tester:** chưa tìm thấy file `contrast.py` trong dự án; điều phối cần cho biết đường dẫn.

## Cách kiểm tra
- Bước này chỉ đọc: không chạy lệnh, không sửa `src/`.
- Đã xác minh tính năng theme của Streamlit 1.66.0 bằng cách đọc `streamlit/config.py` và `streamlit/runtime/context.py` trong `.venv-exp`.

# 05_kiem_thu_b2 · ui-theme-tokens (lượt B2)

**Tester** · 26/10/2026 · **Có khởi động lại Streamlit:** có (PID 22063 dừng, `scripts/run-app.sh` chạy nền, PID 28189, HTTP 200). Ô "Bảng màu" có ở cuối thanh bên, 4 lựa chọn đúng thứ tự: Tối cyan, Tối xanh lục, Tối cam, Sáng.

**Kết quả: 9/13 B2-AC đạt.** Không đạt: B2-AC-4, B2-AC-10, B2-AC-11. Chưa kiểm đủ: B2-AC-2 (không tính vào 9).

## Phát hiện chính (chặn nghiệm thu)
Streamlit 1.66.0 vẽ selectbox bằng **react-aria ComboBox**, không phải BaseWeb. DOM thật:
- selectbox: `[data-testid="stSelectbox"] [role="group"]` chứa `input[role="combobox"]` và `button` có `svg`;
- danh sách thả: `[data-testid="stSelectboxVirtualDropdown"] > [role="listbox"]` (là `div`) chứa `div[role="option"]`, không có `ul`, `li`, `[data-baseweb]`;
- ô nhập: nền nằm ở `[data-testid="stTextAreaRootElement"]` (textarea) và tương tự ở text_input, không phải `[data-baseweb="textarea"|"input"]`;
- pills và segmented: `button[role="radio"]` trong `[data-testid="stButtonGroup"]`.

Bằng chứng khớp bộ chọn: `shots/b2-selector-match.txt` (29 bộ chọn của SHARED_B2 + LIGHT_CSS; 17 bộ chọn khớp 0 phần tử, gồm toàn bộ L3-L8, S2, S1 lúc nghỉ, L10-L12 lúc nghỉ, `svg` của alert, `stExpandSidebarButton`). Hệ quả ở bảng Sáng: ô nhập, selectbox, danh sách thả, pills và segmented **vẫn nền tối**; ở ô nhập, chữ người dùng gõ là `rgb(15,23,42)` trên nền `rgb(17,22,34)` (tỉ lệ khoảng 1,1, không đọc được).

## Bảng AC

| AC | Cách kiểm | Kết quả | Bằng chứng |
|---|---|---|---|
| B2-AC-1 | `logs/b2_check.py` | Đạt | In `OK`: 4 khóa đúng thứ tự, cùng tập khóa, 104 biến mỗi bảng; `py_compile` theme.py, streamlit_app.py OK |
| B2-AC-2 | Đọc `--t2v-bg` tính được ở 4 bảng; màu nút; heat[2] trên ảnh | Chưa kiểm đủ (một phần) | `--t2v-bg` = #07090E, #060D0B, #0B090E, #F8FAFC (khớp mục 3.1); màu nút XL/Cam/Sáng khớp; heat[2] khớp từng điểm ảnh. Chưa có script so toàn bộ các ô mục 3 |
| B2-AC-3 | `shoot_palettes.cjs` (Tối cyan) so `b1fix-after`, lệch kênh > 8/255, che vùng ô "Bảng màu" (ô mới thêm, y 660-760, x < 300) | Đạt | classify-empty 0,0000%; btn-hover 0,0000%; btn-focus 0,0028%; classify-result 0,0008% (vùng "… ms"/% xác suất); data-eval 0,0000% (1 điểm); news-full 0,0000%; search-result vùng tĩnh y 300-850 **0,0000%**, toàn ảnh 3,18% do kết quả hybrid vốn đổi giữa các lần chạy (B1fix đã ghi 2,4%). Chưa che: ô Bảng màu gây 0,745% (nội dung thêm có chủ đích). Console: `sec style`, `btn bg`, `hover filter`, `cfoot`, `fl/sc3`, `data cfoot`, `errs []` giống hệt `b1fix-after.log`. S1/S2: không có thanh progress trong 7 ảnh nên không đổi |
| B2-AC-4 | `shots/measure_contrast.py` (dùng `ratio()` của contrast.py), bảng P1-P17 bên dưới | **Không đạt** | P15 Sáng: `selection-fg` #FFFFFF trên `neon` #0891B2 = **3,68** (< 4,5). Ngoài ra P3 đo trên DOM thật ở Sáng không đạt (xem B2-AC-10). Mọi cặp khác của XL, Cam, Sáng đạt. P17 ô thật (dữ liệu Trans2Vec-CAT): XL 4,85, Cam 4,77, Sáng 4,81 đạt (xem ghi chú sau bảng) |
| B2-AC-5 | Playwright: `color` nút "Phân loại ngay" thường, :hover, focus | Đạt | XL: `rgb(6, 13, 11)` ở cả 3 trạng thái; Cam: `rgb(11, 9, 14)` ở cả 3; P11: XL 10,21 và 10,54; Cam 8,76 và 11,66. Tối cyan và Sáng: `backgroundImage` bắt đầu `linear-gradient(90deg, rgb(14, 116, 144)`. Log `shots/b2-<bảng>.log` |
| B2-AC-6 | grep trong `theme.py` + `b2_check.py` | Đạt | `color: var(--t2v-faint)` đúng 1 lần (dòng 197, icon radio); `background: var(--t2v-faint)` chỉ ở `.dot.off` (dòng 270); `faint` XL = #94A3B8 |
| B2-AC-7 | Quét SKELETON bằng regex + ảnh Tối cam | Đạt | Quy tắc banner, mark, `.ib.amber`, `.vl.amber`, `.dot.r`, `.off`, `.t2v-st.bad` không chứa `--t2v-a1`/`a2`; Cam: note-fg #38BDF8, a1 #FB923C, warn #FBBF24, bad #FB7185, a2 #FFB783 đôi một khác nhau. Ảnh `b2-toi-cam/search-empty.png` (st.info xanh dương, nút/nav cam) và `search-zzqxw.png` (st.warning vàng olive) đã xem: phân biệt được. Banner [Ghi chú] chỉ ở trang Phân loại và Dữ liệu |
| B2-AC-8 | Playwright: chọn lần lượt 4 bảng ở từng trang | Đạt | `shots/b2-height-switch.json`: ở mỗi trang (4 trang) và mỗi bảng, `--t2v-bg` đúng, số khối style chứa `--t2v-bg:` = **1**, tiêu đề trang không đổi, ô hiện đúng bảng đã chọn; tải trang thì hiện "Tối cyan" |
| B2-AC-9 | Lấy màu điểm ảnh ô đậm nhất trang Dữ liệu | Đạt | Màu phổ biến gần `heat[2]` nhất: Tối cyan (34,211,238), XL (52,211,153), Cam (251,146,60), Sáng (14,116,144): lệch 0/255 mọi kênh. Heatmap đổi theo bảng (xem ảnh `data-eval.png`). Chữ trục: chỉ xem ảnh, chưa đo số `color` |
| B2-AC-10 | getComputedStyle trên DOM thật ở Sáng (`shots/probe_light.cjs`, `probe_light2.cjs`; JSON `b2-sang-widgets*.json`) | **Không đạt** | Đạt: placeholder `rgb(71,85,105)` = text-2; icon expander `rgb(71,85,105)`; nút thu gọn thanh bên `rgb(71,85,105)`; `st.info` nền rgba(14,165,233,.08), viền rgba(…,.3), `st.warning` nền rgba(245,158,11,.1); chữ thân alert `rgb(51,65,85)` đọc được (9,14 và 9,22) nhưng **không** dùng note-text/warn-text như L13/L14 (L1 đè); radio thanh bên `rgb(203,213,225)` (chữ sáng, xem ghi chú). **Không đạt:** danh sách thả nền `rgb(17,22,34)`, chữ mục `rgb(203,213,225)`, mục chọn không có nền/ chữ L8 (`aria-selected` nằm trên `div`, không khớp `li`); selectbox nền `rgb(17,22,34)`; ô nhập nền `rgb(17,22,34)`; pills/segmented nền `rgb(7,9,14)`. Spinner/progress: chưa chụp trực tiếp (không bấm nút ghi CSDL); chỉ biết selector S1 `[role="progressbar"] > div` và L10-L12 khớp 0 lúc nghỉ, chưa xác minh |
| B2-AC-11 | Xem `b2-sang/{classify-result,search-result,data-eval,news-full,classify-expander-open}.png`, `b2-listbox-sang.png` | **Không đạt** | Ngoài phần ADR cho phép (st.dataframe, tooltip, icon đang chạy), còn tối: ô nhập (text_area, text_input), mọi selectbox (thanh bên và trang Tìm kiếm), danh sách thả xuống, pills "Đoạn ví dụ"/"Truy vấn mẫu", segmented "Chế độ tìm kiếm", nền và tiêu đề của expander khi mở (tiêu đề "Bảng so sánh chi tiết" mờ trên nền tối). Chi tiết ở danh sách dưới |
| B2-AC-12 | `measure_height.cjs`, `metrics.json`, so `innerText` | Đạt (có giới hạn) | (a) `stMain.scrollHeight` đo ở 4 bảng: Phân loại rỗng 900/900/900/900, Tìm kiếm rỗng 900 ×4, Dữ liệu 4447 ×4, Tin 3572 ×4 (lệch 0px); trang kết quả phân loại/tìm kiếm chưa đo chiều cao riêng, chỉ có ảnh. (b) innerText giống nhau giữa 4 bảng trừ "… ms", xác suất mô hình (92,7 vs 94,4%), kết quả hybrid và số lượt log. (c) `.t2v-h1` Plus Jakarta Sans, `.t2v-mono` JetBrains Mono ở cả 4. (d) `.t2v-sec`, `.fl` 11px ở cả 4; `.fl.path` computed `width: 165.656px`, `min-width: 100%` giống nhau ở cả 4 bảng (spec ghi 0px: giá trị computed khác với khai báo; không khác biệt giữa bảng). (e) sha256 `.streamlit/config.toml` = e1a61c88… giống mốc. (f) `git status` src/ khớp trạng thái trước B2 (theme.py, streamlit_app.py) |
| B2-AC-13 | `MAX/COUNT` trước và sau | Đạt | Mốc trước: search_log MAX 9 / 2 dòng; classify_log MAX 104 / 72 dòng. Trước khi xóa: search 57/20, classify 118/82. Đã xóa **18** dòng `search_log` và **10** dòng `classify_log` (id > mốc). Sau: search 9/2, classify 104/72 |

## Bảng tương phản P1-P17 (Đ = đạt)
Đo bằng hàm `ratio()` của contrast.py; trộn alpha theo lớp bg, thẻ (surface .72), chip; thanh bên surface .92. Mã đo: `shots/measure_contrast.py`. P16 chỉ có ở Sáng. P17 `heat[1]` là cận xấu nhất lý thuyết (màu giữa thang); dòng này không phản ánh ô thật.

| Cặp | Ngưỡng | Tối xanh lục | Tối cam | Sáng |
|---|---|---|---|---|
| P1 text / thẻ | 4,5 | 12,54 Đ | 12,70 Đ | 10,25 Đ |
| P1 text / thanh bên | 4,5 | 12,33 Đ | 12,45 Đ | 10,34 Đ |
| P1 text-2 / thẻ | 4,5 | 7,26 Đ | 7,35 Đ | 7,50 Đ |
| P1 text-2 / thanh bên | 4,5 | 7,14 Đ | 7,21 Đ | 7,56 Đ |
| P1 text-strong / thẻ | 4,5 | 18,61 Đ | 18,85 Đ | 17,67 Đ |
| P1 text-strong / thanh bên | 4,5 | 18,30 Đ | 18,48 Đ | 17,82 Đ |
| P1 text-em / thẻ | 4,5 | 15,10 Đ | 15,29 Đ | 14,48 Đ |
| P1 text-em / thanh bên | 4,5 | 14,84 Đ | 14,99 Đ | 14,60 Đ |
| P2 text-2 11px / ô kpi (bg .7) | 4,5 | 7,26 Đ | 7,35 Đ | 7,50 Đ |
| P2 text-2 11px / ô kpi trên bg trực tiếp (bg .7 = bg lớp) | 4,5 | 7,65 Đ | 7,73 Đ | 7,24 Đ |
| P3 text-input / ô nhập (bg .8) | 4,5 | 17,71 Đ | 17,94 Đ | 17,20 Đ |
| P4 a1 / thẻ | 4,5 | 9,68 Đ | 8,33 Đ | 5,30 Đ |
| P4 a1-text / thẻ | 4,5 | 12,21 Đ | 11,18 Đ | 5,30 Đ |
| P4 a1-text / chip.hi | 4,5 | 11,41 Đ | 10,59 Đ | 5,07 Đ |
| P5 a2-text / tag.i | 4,5 | 11,60 Đ | 13,19 Đ | 7,24 Đ |
| P5 a2-text / badge.model | 4,5 | 10,55 Đ | 11,57 Đ | 6,92 Đ |
| P5 a2-text .85 / mrow.hl | 4,5 | 8,81 Đ | 9,92 Đ | 5,28 Đ |
| P6 ok-text / st.ok | 4,5 | 9,65 Đ | 10,10 Đ | 4,72 Đ |
| P6 ok / thanh bên (10px) | 4,5 | 9,52 Đ | 9,61 Đ | 5,47 Đ |
| P7 bad / thanh bên | 4,5 | 6,80 Đ | 6,87 Đ | 6,27 Đ |
| P7 bad-text / st.bad | 4,5 | 8,64 Đ | 8,55 Đ | 6,51 Đ |
| P8 note-text / banner | 4,5 | 13,00 Đ | 11,50 Đ | 6,98 Đ |
| P8 note-soft .9 / banner | 4,5 | 12,27 Đ | 11,72 Đ | 6,77 Đ |
| P8 note-fg (icon) / note-500 .1 | 3 | 9,61 Đ | 7,93 Đ | 4,98 Đ |
| P9 mark-fg / mark .25 | 4,5 | 7,75 Đ | 8,10 Đ | 6,04 Đ |
| P9 mark-fg / mark .4 | 4,5 | 5,00 Đ | 5,86 Đ | 5,61 Đ |
| P10 score-text / thẻ stat | 4,5 | 12,91 Đ | 13,93 Đ | 4,97 Đ |
| P10 score-fg (icon) / score-deep .4 | 3 | 10,52 Đ | 10,59 Đ | 4,79 Đ |
| P11 btn-primary-fg / #34D399 | 4,5 | 10,21 Đ | – | – |
| P11 btn-primary-fg / #2DD4BF | 4,5 | 10,54 Đ | – | – |
| P12 a1-text / seg-active trái | 4,5 | 6,83 Đ | 6,28 Đ | 4,58 Đ |
| P12 a1-text / seg-active phải | 4,5 | 7,10 Đ | 6,86 Đ | 4,84 Đ |
| P13 text-strong / nav-active đầu trái (a2-600 .3 sáng/.12) | 4,5 | 12,24 Đ | 12,45 Đ | 14,90 Đ |
| P13 faint (icon) / thanh bên | 3 | 7,14 Đ | 3,88 Đ | 4,75 Đ |
| P14 cat-cyan | 4,5 | 11,17 Đ | 11,33 Đ | 6,99 Đ |
| P14 cat-sky | 4,5 | 9,01 Đ | 9,13 Đ | 7,09 Đ |
| P14 cat-violet | 4,5 | 9,54 Đ | 9,52 Đ | 8,19 Đ |
| P14 cat-amber | 4,5 | 11,89 Đ | 12,00 Đ | 6,84 Đ |
| P14 cat-rose | 4,5 | 9,48 Đ | 9,38 Đ | 7,30 Đ |
| P14 cat-emerald | 4,5 | 11,21 Đ | 11,30 Đ | 7,29 Đ |
| P14 cat-indigo | 4,5 | 8,78 Đ | 8,80 Đ | 8,88 Đ |
| P14 cat-lime | 4,5 | 12,76 Đ | 13,07 Đ | 6,84 Đ |
| P14 cat-pink | 4,5 | 9,74 Đ | 9,61 Đ | 7,22 Đ |
| P14 cat-blue | 4,5 | 9,36 Đ | 9,40 Đ | 8,01 Đ |
| P14 cat-gray | 4,5 | 6,65 Đ | 6,73 Đ | 9,90 Đ |
| P15 selection-fg / neon | 4,5 | 14,55 Đ | 12,35 Đ | 3,68 **KHÔNG** |
| P17 heat-text-lo / heat[0] (ô nhỏ nhất) | 4,5 | 11,56 Đ | 12,49 Đ | 16,30 Đ |
| P17 heat-text-hi / heat[1] (ô vừa > .5) | 4,5 | 3,59 **KHÔNG** | 3,83 **KHÔNG** | 4,47 **KHÔNG** |
| P17 heat-text-lo / heat[1] (ô vừa ≤ .5) | 4,5 | 3,69 **KHÔNG** | 3,49 **KHÔNG** | 4,00 **KHÔNG** |
| P17 heat-text-hi / heat[2] (ô lớn nhất) | 4,5 | 10,21 Đ | 8,76 Đ | 5,36 Đ |
| P11 btn-primary-fg / #FB923C | 4,5 | – | 8,76 Đ | – |
| P11 btn-primary-fg / #FFB783 | 4,5 | – | 11,66 Đ | – |
| P11 btn-primary-fg / #0E7490 | 4,5 | – | – | 5,36 Đ |
| P11 btn-primary-fg / #4F46E5 | 4,5 | – | – | 6,29 Đ |
| P11 btn-primary-fg / #4338CA | 4,5 | – | – | 7,90 Đ |
| P16 placeholder (text-2) / ô nhập sáng (bg .8 trên thẻ) | 4,5 | – | – | 7,30 Đ |
| P16 listbox mục text / surface trắng | 4,5 | – | – | 10,35 Đ |
| P16 listbox chọn a1-text / a1-deep .6 trên trắng | 4,5 | – | – | 5,00 Đ |
| P16 st.info chữ note-text / nền .08 | 4,5 | – | – | 6,67 Đ |
| P16 st.warning chữ warn-text / nền .10 | 4,5 | – | – | 6,31 Đ |
| P16 st.info chữ thực đo (text #334155) / nền | 4,5 | – | – | 9,14 Đ |
| P16 st.warning chữ thực đo (text #334155) / nền | 4,5 | – | – | 9,22 Đ |
| P16 spinner/progress chữ text / bg | 4,5 | – | – | 9,90 Đ |

**P17 trên ô thật** (Trans2Vec-CAT, thang tuyến tính qua 3 màu, miền tỉ lệ 0,0004-0,9763; ô > 0,5 nhỏ nhất là 0,616; ô ≤ 0,5 lớn nhất có chữ là 0,128): Tối xanh lục chữ hi 4,85 / lo 9,05; Tối cam 4,77 / 9,90; Sáng 4,81 / 11,84, đều đạt. Tham khảo Tối cyan (không sửa): 4,26 / 9,85 (hi < 4,5, đã có từ B1, không thuộc B2).

## Đo trên DOM thật ở bảng Sáng (sau khi trộn)
| Widget | Nền | Chữ | Nhận xét |
|---|---|---|---|
| text_area (người dùng gõ) | rgb(17,22,34) | rgb(15,23,42) | tỉ lệ ~1,1: không đọc được |
| text_input | nền tối (ảnh) | rgb(15,23,42) | như trên |
| placeholder | | rgb(71,85,105) | Đạt 7,30 trên nền sáng; trên nền tối thực tế còn đọc được nhưng nền sai |
| selectbox | rgb(17,22,34) | input rgb(203,213,225) | đọc được nhưng tối |
| listbox | rgb(17,22,34) | rgb(203,213,225) | tối |
| pills, segmented | rgb(7,9,14) | rgb(203,213,225) | tối; mục đang chọn rgb(34,211,238) trên nền trong suốt cyan |
| nút chính khi vô hiệu (chưa có nội dung) | trong suốt | rgba(203,213,225,.4) | gần như không thấy trên nền sáng (ảnh `classify-empty`) |
| radio thanh bên | trong suốt | rgb(203,213,225) trên thanh bên sáng | nhãn chưa chọn rất nhạt trên nền trắng; ảnh cho thấy đọc được ở mức mờ (cần kiểm đo riêng) |

## Danh sách widget còn tối ở bảng Sáng (so với ADR-0001)
Được chấp nhận (ADR): `st.dataframe` "Bảng so sánh chi tiết" (nền đen, xem `b2-sang/classify-expander-open.png`); tooltip `help=` (không kiểm, không bấm nút trang Tin); icon "đang chạy".
**Ngoài ADR, vẫn tối (không đạt):**
1. text_area "Nội dung bài báo" (trang Phân loại) và text_input "Từ khóa" (trang Tìm kiếm), chữ gõ tối trên nền tối.
2. selectbox "Bảng màu" (thanh bên), "Chuyên mục", "Số kết quả", "Chi tiết bài viết", "Biểu diễn" (Dữ liệu).
3. Danh sách thả xuống của selectbox (`b2-listbox-sang.png`).
4. Pills "Đoạn ví dụ nhanh", "Truy vấn mẫu" và segmented "Chế độ tìm kiếm".
5. Expander khi mở: thanh tiêu đề và nền tối, chữ tiêu đề mờ.
Nguyên nhân gốc: bộ chọn viết cho BaiWeb/`ul`/`li`, trong khi Streamlit 1.66.0 dùng react-aria (xem đầu file). Đề xuất cho developer: viết lại L2-L8 và S2 theo `[data-testid="stSelectbox"] [role="group"]`, `[data-testid="stSelectboxVirtualDropdown"]`, `[role="listbox"] [role="option"]`, `[data-testid="stTextAreaRootElement"]`, `[data-testid="stTextInputRootElement"]` (xác minh trên DOM), `[data-testid="stButtonGroup"] button`; đổi `selection-fg` Sáng sang màu đạt ≥ 4,5 trên neon (ví dụ đổi `neon` Sáng thành #0E7490 hoặc dùng chữ tối); xác minh S1 trong lúc `st.progress` chạy.

## Ảnh đã xem
`b2-sang/classify-result.png`, `b2-sang/search-result.png`, `b2-sang/classify-expander-open.png`, `b2-sang/data-eval.png`, `b2-toi-xanh-luc/classify-result.png`, `b2-toi-cam/search-empty.png`, `b2-toi-cam/search-zzqxw.png`, `b2-toi-cyan/classify-btn-focus.png`, `b2-listbox-sang.png`. Ảnh Tối cyan/XL/Cam: nền, nhấn, nút chính đúng bảng, không thấy lỗi bố cục; ghi chú ở Tối cam: viền focus text_input vẫn cyan (S2 chỉ nhắm selectbox, không khớp DOM).

## Tập tin
Ảnh và log: `shots/b2-toi-cyan|toi-xanh-luc|toi-cam|sang/`, `shots/b2-*.log`. Script: `shots/shoot_palettes.cjs`, `probe_light.cjs`, `probe_light2.cjs`, `measure_height.cjs`, `match_selectors.cjs`, `measure_contrast.py`. Dữ liệu: `shots/b2-sang-widgets*.json`, `b2-height-switch.json`, `b2-selector-match.txt`.

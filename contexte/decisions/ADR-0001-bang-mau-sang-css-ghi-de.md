# ADR-0001 · Bảng màu "Sáng" bằng CSS ghi đè khi `config.toml` giữ `base="dark"`

**Trạng thái:** **đã duyệt 26/10** (anh/chị chấp nhận dataframe, icon đang chạy, tooltip còn tối) · **Ngày:** 25/10/2026 · **Task:** ui-theme-tokens · **Nguồn:** `contexte/handoff/ui-theme-tokens/01_kien_truc.md`, mục Q3

## Bối cảnh
- Ứng dụng Streamlit có 4 bảng màu: Tối cyan (mặc định), Tối xanh lục, Tối cam, Sáng. Người dùng chọn bảng ở thanh bên, lựa chọn lưu trong `st.session_state`.
- `.streamlit/config.toml` đặt `base="dark"` và `toolbarMode="minimal"`.
- Đã đọc mã Streamlit 1.66.0 trong `.venv-exp`:
  - Có các mục `[theme.light]` và `[theme.dark]` (`streamlit/config.py`, dòng 1441–1473). Người xem chỉ chuyển giữa hai mục này được qua menu Settings.
  - Python không có hàm đặt theme.
  - `st.context.theme` chỉ đọc. Docstring của nó ghi rằng giá trị có thể sai khi trang vừa nạp và khi người xem đổi theme (`streamlit/runtime/context.py`, dòng 262–274).
  - `toolbarMode="minimal"` ẩn menu Settings.

## Các phương án
| | Phương án | Ưu | Nhược |
|---|---|---|---|
| A | Giữ `base="dark"`. Bảng Sáng ghi đè bằng CSS các widget chính; phần không ghi đè được thì liệt kê | Một cơ chế cho cả 4 bảng; ô chọn nằm ở thanh bên; không sửa `config.toml`; đổi bảng tức thì | `st.dataframe` vẽ bằng canvas nên không ghi đè được; CSS bám `data-testid` và `data-baseweb` |
| B | Khai báo `[theme.light]` và `[theme.dark]` trong `config.toml`, người xem đổi ở menu Settings; Python đọc `st.context.theme.type` để chọn CSS | Mọi widget sẵn có, kể cả dataframe, đổi đúng theme | Phải bỏ `toolbarMode="minimal"`, khác template; người dùng đổi ở 2 chỗ; `context.theme` sai ở lần nạp đầu nên CSS lệch theme |
| C | Bỏ bảng Sáng | Không rủi ro | Trái quyết định anh/chị đã chốt ngày 25/10 |

## Quyết định
Chọn **A**. Lý do:
- Đây là cách duy nhất vừa có ô chọn trong ứng dụng vừa đổi được bảng từ Python.
- Phần còn tối sau khi ghi đè nhỏ và nằm ở chỗ ít thấy.
- B làm lệch bố cục theo template và hoạt động không ổn định, theo chính tài liệu của Streamlit.

## Hệ quả
- **Phải ghi đè bằng CSS khi chọn bảng Sáng:**
  - placeholder của `text_area` và `text_input`;
  - danh sách thả xuống của selectbox (`[data-baseweb="popover"]`, `ul[role="listbox"]`), chữ giá trị và mũi tên trong ô;
  - icon mũi tên của expander;
  - chữ của `st.spinner`;
  - chữ và rãnh của `st.progress`;
  - `st.info` và `st.warning` (`[data-testid="stAlert"]`).
- **Phần còn tối, chấp nhận:**
  - `st.dataframe` (bảng "Bảng so sánh chi tiết", trong expander của trang Phân loại);
  - tooltip `help=`;
  - biểu tượng "đang chạy" ở góc phải trên.
- **Ở 3 bảng tối:** màu primary `#22D3EE` trong `config.toml` vẫn quyết định các điểm nhấn sẵn có chưa được ghi đè, gồm vòng focus của selectbox, phần tô của `st.progress` và icon spinner.
- **Nâng phiên bản Streamlit:** bộ chọn `data-testid` và `data-baseweb` có thể đổi tên. Sau mỗi lần nâng phải chụp lại 4 trang ở bảng Sáng.
- **Quy ước:** `CLAUDE.md` cần sửa "Giao diện Streamlit (nền tối)" thành "mặc định nền tối". Việc này để điều phối và anh/chị làm.

Đã hoàn tất trong hai file được phép:

- [theme.py](/Users/ductuongta/Documents/Sau_dai_hoc_Hutech/Tri-thuc-du-lieu/TriThucDuLieu_BaiTap2.nosync/src/system/app/theme.py): thêm ba bảng màu, CSS dùng chung và CSS cho bảng Sáng; giữ thứ tự bốn bảng và đồng bộ token giữa các bảng.
- [streamlit_app.py](/Users/ductuongta/Documents/Sau_dai_hoc_Hutech/Tri-thuc-du-lieu/TriThucDuLieu_BaiTap2.nosync/src/system/app/streamlit_app.py): đọc bảng màu trước CSS đầu tiên, truyền bảng màu cho biểu đồ và heatmap, thêm ô chọn cuối thanh bên.

`py_compile` thành công. `b1_equiv_check.py` báo CSS không còn tương đương tuyệt đối vì có thêm các quy tắc `SHARED_B2` cho progress và selectbox; các kiểm tra còn lại đạt. Tôi chưa xác minh DOM frontend đóng gói tĩnh; đã ghi chú trong `theme.py` để tester kiểm tra các bộ chọn L1–L15, S1 và S2, đặc biệt là progress, alert và listbox.
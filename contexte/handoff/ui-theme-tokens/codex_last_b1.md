Đã sửa [theme.py](/Users/ductuongta/Documents/Sau_dai_hoc_Hutech/Tri-thuc-du-lieu/TriThucDuLieu_BaiTap2.nosync/src/system/app/theme.py): dựng lại CSS từ bản gốc bằng tra cứu giá trị màu, dùng khóa ngữ nghĩa và biến ghép theo đặc tả. `streamlit_app.py` được giữ nguyên trong lượt sửa này.

Đã chạy `b1_rule_diff.py`: **0 quy tắc lệch**. Pycompile hai file và các lệnh tự kiểm B1 đều qua. Palette có **155 khóa**; `:root` có **167 biến**.

Kết quả `b1_equiv_check.py`:

```text
biến dùng mà chưa khai báo: []
khóa shade-*: 0 | tổng biến: 167
độ dài 24587 24587 | GIỐNG HỆT: True
```
## 4. Thảo luận

**Kết quả tổng thể.** Ghép ba góc nhìn có lợi, nhưng mức tăng nhỏ. CAT hơn JOI 0,008 Macro-F1 trên tập test và 0,011 trên CV. Chênh lệch này chưa được kiểm định thống kê. Phần lớn mức tăng so với Trans2Vec gốc (+0,033) đến từ hai nguồn: giao thức suy luận nhất quán cùng bộ phân loại logistic (JOI đã hơn bản gốc 0,026), và phép ghép (thêm 0,008). FI đứng riêng thì yếu nhất (0,826). Tuy vậy, khi được ghép với IT và JOI, FI vẫn góp phần thông tin mà hai vector kia không có.

**Ảnh hưởng của giao thức đánh giá.** Chúng tôi giữ nguyên mô hình JOI và LinearSVC với C = 1, chỉ đổi cách sinh vector train. Lấy vector train trực tiếp từ mô hình cho Macro-F1 0,766 (trung bình 3 seed). Suy luận lại vector train như vector test cho 0,842. Mức chênh 7–8 điểm này lớn hơn mọi khác biệt giữa các biến thể. Giao thức không nhất quán còn gây hai hệ quả phụ:

- CV trên train chọn C quá lớn (10–100), trong khi điểm test lại giảm;
- xuất hiện những "cải thiện nhờ FI" giả, lên tới +4 điểm, và chúng gần như biến mất khi đánh giá nhất quán.

Bản gốc chạy transductive đạt 0,823. Nó tránh được lệch phân phối vì vector test được học cùng lúc với vector train. Đổi lại, bản này phải thấy văn bản test khi huấn luyện, nên không dùng được cho bài mới đến. Khuyến nghị của chúng tôi: với mọi mô hình họ PV-DBOW, vector train và vector test phải được sinh bằng cùng một quy trình.

**Ảnh hưởng theo chuyên mục.** Bảng 4 cho thấy độ khó của các chuyên mục giống nhau ở cả hai mô hình. Thể thao dễ nhất nhờ từ vựng đặc thù. Đời sống và Khoa học khó nhất. Đây là hai chuyên mục nhỏ nhất của tập test và có nội dung "lai". CAT cải thiện so với bản gốc nhiều nhất chính ở hai chuyên mục này (+0,063 và +0,052 F1).

**Bảng 4.** F1 theo chuyên mục trên tập test.

| Chuyên mục | Trans2Vec gốc | CAT | Chênh lệch |
|---|---|---|---|
| DS | 0,567 | 0,630 | +0,063 |
| KH | 0,690 | 0,742 | +0,052 |
| XH | 0,774 | 0,825 | +0,051 |
| KD | 0,820 | 0,860 | +0,040 |
| PL | 0,852 | 0,872 | +0,020 |
| SK | 0,876 | 0,903 | +0,027 |
| VH | 0,880 | 0,913 | +0,033 |
| VT | 0,902 | 0,923 | +0,021 |
| TG | 0,908 | 0,923 | +0,015 |
| TT | 0,965 | 0,974 | +0,009 |

CAT sai 5.925 bài. Năm cặp chuyên mục hay nhầm nhất chiếm 39% số lỗi. Ba cặp đứng đầu giống nhau ở cả CAT và bản gốc: Kinh doanh và Xã hội (bài bất động sản, đô thị), Pháp luật và Xã hội (bài án hình sự), Đời sống và Văn hóa (bài văn nghệ, giải trí). Điều này gợi ý rằng phần lớn lỗi đến từ ranh giới mờ giữa các chuyên mục của VNTC, không phải do một biến thể cụ thể. Ngoài ra, 553 bài test trùng nội dung với một bài khác nhưng mang nhãn khác. Do đó, ít nhất 4,3% số lỗi của CAT là không thể tránh. Theo độ dài bài, tỉ lệ lỗi có hình chữ U: bài dưới 150 từ sai 14,5%, bài 150–600 từ sai 10,6%, bài từ 1.200 từ trở lên sai 17,8%.

**Chi phí và khả năng giải thích.** Toàn bộ quy trình CAT, từ khai phá FI, huấn luyện ba mô hình, suy luận 84.132 bài đến huấn luyện bộ phân loại, mất 226 giây trên CPU. Vector CAT có 384 chiều, vẫn là vector dày và nhỏ. Xác suất của CAT khá đáng tin. Nếu chỉ tự động gán nhãn khi xác suất lớn nhất từ 0,9 trở lên, mô hình phủ 62,1% số bài với độ chính xác 0,983. Trong các bài bị gán sai, nhãn đúng đứng thứ hai ở 71,9% trường hợp. Ngoài ra, FI của mỗi chuyên mục là các cụm từ đọc được, nên có thể dùng để giải thích vì sao một bài được xếp vào một chuyên mục.

**Kết luận rút ra.** Trans2Vec-CAT là mô hình tốt nhất trong họ Trans2Vec trên tin tức tiếng Việt. Mô hình chỉ cần CPU và vài phút huấn luyện. Phần lớn mức tăng so với bản gốc đến từ giao thức suy luận nhất quán cùng bộ phân loại logistic; phép ghép thêm một phần nhỏ, thấy được trên cả CV lẫn tập test. CAT phù hợp khi tài nguyên tính toán hạn chế hoặc khi cần giải thích kết quả. Hạn chế còn lại của cả họ Trans2Vec là biểu diễn dạng tập hợp, bỏ qua tần suất từ trong bài.

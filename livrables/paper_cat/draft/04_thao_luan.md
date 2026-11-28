## 4. Thảo luận

### 4.1 Giao thức suy luận nhất quán: tính tổng quát và điều kiện áp dụng

Để cô lập ảnh hưởng của quy trình sinh vector, chúng tôi giữ nguyên mô hình đã huấn luyện và bộ phân loại, chỉ thay đổi cách lấy vector của tập train: (a) **không nhất quán**, lấy trực tiếp vector học được trong lúc huấn luyện (`model.dv`), còn vector test được suy luận; (b) **nhất quán**, suy luận lại vector train bằng đúng quy trình áp dụng cho tập test. Phép so sánh được lặp trên ba biến thể Trans2Vec, trên PV-DBOW thường (không có FI), với ba số chiều, ba seed và hai bộ phân loại (hồi quy logistic C = 1 và LinearSVC C = 1 trên vector chuẩn hóa L2). Để kiểm tra trên văn bản ngắn, chúng tôi lặp lại phép so sánh cho PV-DBOW trên bộ tiêu đề tin UIT-ViON [@uitvion]: 13 chuyên mục, lấy mẫu phân tầng 50.000 tiêu đề train và giữ nguyên 26.000 tiêu đề test (tiêu đề trung bình 7,7 từ, quá ngắn để khai phá FI có nghĩa nên không chạy biến thể có FI). Kết quả ở Bảng 5.

<!-- docx:section-end cols=2 -->

**Bảng 5.** Ảnh hưởng của giao thức sinh vector train (Macro-F1 test, trung bình 3 seed; độ lệch chuẩn của mức chênh đều ≤ 0,004). Hai cột cuối đo độ lệch giữa vector học được và vector suy luận lại của cùng một bài train: cosine trung bình, và độ chính xác của một bộ phân loại tuyến tính khi phân biệt hai loại vector (0,5 nghĩa là không phân biệt được).

| Biểu diễn | Dữ liệu | $d$ | LR: không nhất quán → nhất quán | LinearSVC: chênh | cos | Phân biệt được |
|-----------------|----------|----|---------------------------|----------|-------|---------|
| TRANS-IT | VNTC-10 | 128 | 0,809 → 0,848 (+0,039) | +0,071 | 0,933 | 0,974 |
| TRANS-FI | VNTC-10 | 128 | 0,797 → 0,827 (+0,029) | +0,062 | 0,921 | 0,870 |
| Trans2Vec-JOI | VNTC-10 | 64 | 0,815 → 0,843 (+0,028) | +0,062 | 0,945 | 0,927 |
| Trans2Vec-JOI | VNTC-10 | 128 | 0,814 → 0,849 (+0,035) | +0,078 | 0,938 | 0,944 |
| Trans2Vec-JOI | VNTC-10 | 256 | 0,810 → 0,851 (+0,041) | +0,086 | 0,936 | 0,949 |
| PV-DBOW toàn văn | VNTC-10 | 64 | 0,847 → 0,857 (+0,010) | +0,009 | 0,984 | 0,575 |
| PV-DBOW toàn văn | VNTC-10 | 128 | 0,850 → 0,862 (+0,012) | +0,012 | 0,977 | 0,601 |
| PV-DBOW toàn văn | VNTC-10 | 256 | 0,848 → 0,864 (+0,015) | +0,019 | 0,961 | 0,650 |
| PV-DBOW tiêu đề | UIT-ViON | 128 | 0,406 → 0,497 (+0,091) | +0,095 | 0,937 | 0,928 |

<!-- docx:section-end cols=1 -->

**Tính tổng quát.** Giao thức nhất quán cho kết quả tốt hơn ở **cả 69 phép so sánh** (24 cấu hình biến thể × số chiều × seed trên VNTC-10 và 3 seed trên UIT-ViON, mỗi cấu hình với hai hoặc ba bộ phân loại). Không có trường hợp nào đổi chiều. Với LinearSVC trên vector không chuẩn hóa như mã gốc của Trans2Vec, mức chênh cũng tương tự (+0,059 đến +0,073 ở ba biến thể Trans2Vec, +0,013 ở PV-DBOW toàn văn, +0,062 ở UIT-ViON). Phép so sánh JOI + LinearSVC (0,766 → 0,844) lặp lại đúng mức 7–8 điểm đã quan sát trong các thực nghiệm ban đầu. Tuy vậy, **độ lớn** của hiệu ứng thay đổi nhiều: 3–4 điểm với hồi quy logistic và 6–9 điểm với LinearSVC ở các biến thể Trans2Vec, chỉ 1–2 điểm với PV-DBOW trên toàn văn, và lên tới 9 điểm trên tiêu đề tin ngắn.

**Cơ chế.** Hai cột cuối của Bảng 5 cho thấy lý do. Với biểu diễn dạng tập token (IT, FI, JOI) và với tiêu đề ngắn, vector học được và vector suy luận lại của cùng một bài khác nhau một cách có hệ thống: một bộ phân loại tuyến tính phân biệt được hai loại vector với độ chính xác 87–97%, và độ dài của vector học được chỉ bằng 0,70–0,76 lần vector suy luận. Như vậy, bộ phân loại được huấn luyện trên một phân phối nhưng được chấm trên một phân phối khác. Với toàn văn, hai loại vector gần nhau hơn nhiều (cosine 0,96–0,98, chỉ phân biệt được 58–65%), nên mức chênh nhỏ. Một cách giải thích hợp lý là: khi mỗi văn bản chỉ có vài chục token khác nhau, không lặp lại, vector văn bản bị ràng buộc yếu, nên vị trí cuối cùng của nó phụ thuộc nhiều vào quá trình tối ưu (học đồng thời với vector từ hay học riêng khi suy luận). Ngược lại, khi giao thức đã nhất quán, vector suy luận của train và của test gần như không phân biệt được (độ chính xác 0,50 trên UIT-ViON; 0,57 trên VNTC-10, phần dư phản ánh đúng sự khác biệt phân bố chuyên mục giữa hai tập ở Bảng 1).

**Số epoch suy luận.** Với JOI ($d=128$, seed 1), tăng số epoch suy luận làm vector suy luận rời xa vector học được (cosine 0,981 → 0,938 → 0,847 với 5, 20, 50 epoch) và mức chênh tăng theo (+0,013 → +0,034 → +0,078). Với PV-DBOW toàn văn, mức chênh gần như không đổi (+0,012; +0,011; +0,013). Vì vậy, khi dùng giao thức không nhất quán, kết quả còn phụ thuộc vào một siêu tham số thường không được báo cáo.

**Hệ quả lên việc chọn siêu tham số.** Giao thức không nhất quán làm CV trên tập train mất tác dụng. Với JOI ($d=128$), khi vector train lấy từ `model.dv`, Macro-F1 CV (seed 1) tăng đều theo C (0,837; 0,858; 0,869; 0,870 với C = 0,1; 1; 10; 100) nên CV chọn C = 100 ở cả 3 seed. Trong khi đó, Macro-F1 test lại giảm đều (0,823; 0,815; 0,773; 0,733). Nghĩa là CV chọn đúng cấu hình xấu nhất trên tập test: bộ phân loại khớp rất tốt với phân phối của `model.dv` nhưng không tổng quát hóa sang vector suy luận. Khi giao thức nhất quán, CV chọn C = 10 ở cả 3 seed và Macro-F1 test đạt 0,852 ± 0,001. Ngoài ra, các thực nghiệm ban đầu của chúng tôi với giao thức không nhất quán từng cho những mức "cải thiện nhờ FI" lên tới +4 điểm; các mức này gần như biến mất khi đánh giá nhất quán.

**So với học transductive.** Trans2Vec gốc tránh được lệch phân phối bằng cách học vector test cùng lúc với vector train. Chúng tôi học lại JOI theo cách này trên train + test (không dùng nhãn) với cùng hồi quy logistic: Macro-F1 đạt 0,850, ngang với giao thức nhất quán dạng quy nạp (0,849). Như vậy, giao thức nhất quán đạt được mức của học transductive mà không cần thấy dữ liệu test trước, nên dùng được cho luồng tin mới.

**Điều kiện áp dụng.** Từ các kết quả trên, chúng tôi rút ra ba điều kiện:

- Giao thức cần áp dụng cho **mọi** mô hình họ PV-DBOW dùng theo kiểu quy nạp, tức khi vector test phải suy luận. Chi phí thêm chỉ là suy luận lại tập train (33.759 trên 84.132 bài, khoảng 40% thời gian suy luận). Với học transductive thì không cần, nhưng cách đó không dùng được cho bài mới.
- Hiệu ứng **lớn** khi văn bản được biểu diễn bằng tập token ngắn, không lặp (như Trans2Vec, hoặc tiêu đề), khi số epoch suy luận lớn, khi số chiều lớn và khi dùng LinearSVC. Hiệu ứng **nhỏ** (1–2 điểm) với PV-DBOW trên toàn văn dài.
- Có thể kiểm tra nhanh trên dữ liệu của mình mà không cần nhãn: nếu một bộ phân loại tuyến tính phân biệt được vector học và vector suy luận của cùng các bài train rõ hơn nhiều so với mức 0,5, thì kết quả theo giao thức không nhất quán sẽ bị kéo xuống.

### 4.2 Phân tích hiệu năng và lỗi theo chuyên mục

Bảng 6 cho thấy mức độ phân biệt của từng chuyên mục có sự tương đồng cao giữa hai mô hình. Chuyên mục Thể thao (TT) đạt điểm F1 cao nhất nhờ hệ thống từ vựng đặc thù và ít trùng lặp. Ngược lại, Đời sống (DS) và Khoa học (KH) là hai chuyên mục khó phân loại nhất. Đây là hai chuyên mục nhỏ nhất của tập test và có nội dung thường mang tính giao thoa với nhiều lĩnh vực khác. Chính tại hai chuyên mục này, Trans2Vec-CAT ghi nhận mức cải thiện lớn nhất so với mô hình gốc (lần lượt +0,063 và +0,052 điểm F1).

**Bảng 6.** F1 theo chuyên mục trên tập test.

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

Trên tổng số 50.373 bài kiểm thử, Trans2Vec-CAT phân loại nhầm 5.925 trường hợp, trong đó 5 cặp chuyên mục dễ nhầm lẫn nhất chiếm tới 39% tổng số lỗi. Ba cặp đứng đầu giống nhau ở cả CAT lẫn Trans2Vec gốc, bao gồm: Kinh doanh – Xã hội (các bài về bất động sản, quy hoạch đô thị), Pháp luật – Xã hội (các bài tin án hình sự) và Đời sống – Văn hóa (các bài văn nghệ, giải trí). Điều này cho thấy phần lớn sai số xuất phát từ ranh giới ngữ nghĩa mờ nhạt giữa các chuyên mục trong bộ dữ liệu VNTC hơn là hạn chế riêng của một biến thể. Bên cạnh đó, khảo sát dữ liệu phát hiện có 553 bài test trùng lặp nội dung với bài khác nhưng lại được gán nhãn chuyên mục khác nhau; do đó, một phần lỗi dự đoán bắt nguồn từ nhiễu nhãn của tập dữ liệu và không thể khắc phục chỉ bằng việc cải tiến mô hình. Xét theo độ dài văn bản, tỷ lệ lỗi phân bố theo dạng đường cong chữ U: các bài ngắn dưới 150 từ có tỷ lệ sai 14,5%, nhóm bài độ dài trung bình (150–600 từ) có tỷ lệ sai thấp nhất ở mức 10,6%, trong khi các bài dài từ 1.200 từ trở lên có tỷ lệ sai tăng lên 17,8%.

### 4.3 Khả năng giải thích: FI đóng góp vào quyết định như thế nào

Vì bộ phân loại là tuyến tính, hiệu điểm giữa hai chuyên mục $a$ và $b$ của một bài tách đúng thành tổng ba phần theo khối cộng với hiệu hệ số chặn:

$$s_a-s_b=\sum_{k\in\{\mathrm{IT},\mathrm{FI},\mathrm{JOI}\}}\big(\mathbf{w}^{k}_a-\mathbf{w}^{k}_b\big)^{\top}\tilde{\mathbf{v}}^{k}+(b_a-b_b).$$

Chúng tôi dùng phân rã này ở ba mức: toàn tập test, một bài cụ thể và từng chuyên mục.

**Trên toàn tập test.** Với $a$ là chuyên mục được chọn và $b$ là chuyên mục đứng thứ hai, khối FI chiếm trung bình 24,5% tổng độ lớn của ba phần (IT 37,8%, JOI 37,7%). Ở 4.111 bài (8,2% tập test), khối FI là **quyết định**: bỏ phần của khối FI thì thứ tự giữa $a$ và $b$ đảo ngược. Đây là các bài khó (CAT đúng 61,9% trong nhóm này, so với 88,2% trên toàn tập). Khi so với IT+JOI học lại không có FI, CAT đúng thêm 689 bài và sai thêm 555 bài (McNemar $p=0{,}0002$), khớp với mức +0,002 ở Mục 3.3.

**Một bài cụ thể.** Để tránh chọn ví dụ theo ý muốn, chúng tôi đặt trước quy tắc chọn: trong các bài test mà CAT đúng, IT+JOI sai, khối FI là quyết định và bài có ít nhất 3 FI nhiều từ (222 bài), lấy bài có phần đóng góp của khối FI lớn nhất. Đóng góp của từng FI được đo bằng cách bỏ lần lượt từng FI khỏi bài, suy luận lại vector FI và JOI (trung bình 10 lần suy luận với seed cố định), rồi đo hiệu điểm giảm bao nhiêu. Bảng 7 trình bày bài đứng thứ hai theo quy tắc này. Bài đứng thứ nhất ("Đề nghị cung cấp hồ sơ điện kế điện tử Linkton") có hiệu điểm cuối cùng chỉ 0,002, tức hai chuyên mục gần như ngang nhau, nên ít giá trị minh họa.

**Bảng 7.** Phân rã quyết định của CAT cho bài "Tiếp tục phanh phui các sinh viên 'rởm'" (VnExpress, nhãn đúng XH).

| Mục | Giá trị |
|------------|------------------------------|
| Dự đoán | CAT: XH (xác suất 0,713); IT+JOI: PL (CAT cho PL xác suất 0,258) |
| Số FI của bài | 34 FI, trong đó 8 FI nhiều từ |
| Hiệu điểm XH − PL theo khối | IT −2,00; **FI +3,45**; JOI −1,49; hệ số chặn +1,05; tổng +1,02 |
| FI kéo về XH (giảm hiệu điểm khi bỏ) | {mùa} +0,21; {ưu_tiên} +0,19; {dễ_dàng} +0,19; {thi} +0,09; {công_tác} +0,06 |
| FI kéo về PL | {giả} −0,23; {phát_hiện} −0,14; {sinh_viên} −0,07 |

Bài là cuộc trao đổi với Chánh thanh tra Bộ GD&ĐT về các thí sinh làm giả giấy chứng nhận kết quả thi để trúng tuyển đại học trong mùa tuyển sinh. Khối IT và JOI nghiêng về Pháp luật, phù hợp với các từ như "giả", "phát hiện". Khối FI kéo bài về Xã hội nhờ ngữ cảnh tuyển sinh ("mùa", "thi", "ưu tiên"), vốn thuộc mảng giáo dục của chuyên mục XH trong VNTC (xem các FI {gd, đt}, {thi, đh} ở Bảng 8). Cần lưu ý hai điểm. Thứ nhất, các FI đóng góp nhiều nhất ở bài này đều là FI một từ; FI nhiều từ không chiếm ưu thế. Thứ hai, đóng góp được đo bằng cách bỏ từng FI nên không cộng dồn chính xác thành phần của cả khối; phép đo này cho biết FI nào quan trọng, không phải một phân rã cộng tính.

**Theo từng chuyên mục.** Để biết mô hình "dùng" FI nào cho mỗi chuyên mục, chúng tôi xếp hạng các FI nhiều từ theo $\mathbf{u}_p^{\top}\mathbf{w}^{\mathrm{FI}}_c$, trong đó $\mathbf{u}_p$ là vector đầu ra của FI $p$ trong mô hình FI và $\mathbf{w}^{\mathrm{FI}}_c$ là trọng số khối FI của chuyên mục $c$. Bảng 8 liệt kê ba FI đứng đầu và tỉ lệ bài train chứa FI đó thuộc đúng chuyên mục.

**Bảng 8.** Ba FI nhiều từ có trọng số cao nhất của mỗi chuyên mục (trong ngoặc: tỉ lệ bài train chứa FI thuộc chuyên mục đó).

| Chuyên mục | FI có trọng số cao nhất |
|----------|---------------------------------|
| TT | {giải, đội} (99%); {giải, vô_địch} (99%); {vô_địch, đội} (99%) |
| VH | {khán_giả, tôi} (96%); {ca_sĩ, hát} (96%); {hát, tôi} (95%) |
| SK | {bệnh, thuốc} (93%); {bệnh, điều_trị} (94%); {dùng, thuốc} (95%) |
| PL | {vụ, án} (91%); {công_an, vụ} (94%); {công_an, điều_tra} (93%) |
| XH | {gd, đt} (96%); {thi, thí_sinh} (61%); {thi, đh} (88%) |
| VT | {dịch_vụ, mạng} (84%); {cung_cấp, dịch_vụ} (78%); {dịch_vụ, internet} (86%) |
| DS | {bạn, hãy} (62%); {món, ăn} (77%); {bạn, đừng} (77%) |
| KD | {doanh_nghiệp, đầu_tư} (70%); {công_ty, doanh_nghiệp} (57%); {công_ty, đầu_tư} (53%) |
| TG | {vụ, điều_tra} (9%); {cảnh_sát, vụ} (41%); {iraq, mỹ} (95%) |
| KH | {bạn, hãy} (7%); {bạn, ấy} (8%); {phụ_nữ, đàn_ông} (26%) |

Ở tám chuyên mục, FI có trọng số cao là các cụm từ đặc trưng, đọc được và phần lớn bài chứa chúng thuộc đúng chuyên mục. Ở TG và KH thì không: phần lớn bài chứa các FI đứng đầu của KH không thuộc KH (chỉ 7–8%; riêng {bạn, hãy} có 62% thuộc DS), và FI đứng đầu của TG là {vụ, điều_tra}, chỉ 9% thuộc TG. Trọng số cao ở đây cho thấy FI đó giúp **tách** chuyên mục khỏi các chuyên mục gần nó trong không gian vector, chứ không phải là FI đặc trưng của chuyên mục. Đây cũng là hai chuyên mục mà lời giải thích bằng FI kém thuyết phục nhất, và KH thuộc nhóm chuyên mục khó nhất ở Bảng 6.

**Chi phí vận hành và độ tin cậy của xác suất.** Toàn bộ chuỗi xử lý của Trans2Vec-CAT, từ khai phá tập phổ biến, huấn luyện ba không gian embedding, suy luận biểu diễn cho 84.132 văn bản đến huấn luyện bộ phân loại, chỉ tiêu tốn 226 giây trên CPU. Xác suất dự đoán của mô hình có độ tin cậy cao: nếu chỉ tự động gán nhãn khi xác suất lớn nhất đạt từ 0,9 trở lên, hệ thống có thể xử lý tự động 62,1% lượng bài báo với độ chính xác 0,983. Trong những trường hợp bị phân loại sai, nhãn đúng vẫn nằm ở vị trí thứ hai trong 71,9% số bài.

### 4.4 Nhận định tổng kết

Ba câu hỏi đặt ra cho nghiên cứu có câu trả lời như sau.

- **Giao thức suy luận nhất quán** là phát hiện vững nhất của bài: đúng ở mọi biến thể, số chiều, seed và bộ phân loại đã thử, trên cả tin tức dài lẫn tiêu đề ngắn, và đạt được mức của học transductive mà vẫn dùng được cho bài mới. Độ lớn của hiệu ứng phụ thuộc vào loại biểu diễn, từ 1–2 điểm với PV-DBOW toàn văn đến 3–9 điểm với biểu diễn dạng tập token.
- **Phép ghép ba góc nhìn** cho kết quả tốt nhất trong họ Trans2Vec, ổn định qua 10 seed. Tuy nhiên, phần lớn mức tăng không đặc thù cho ba góc nhìn: ghép ba mô hình JOI học với seed khác nhau, hoặc một mô hình 384 chiều được chọn C bằng CV, đạt mức tương đương hoặc cao hơn. Phần đóng góp riêng của FI nhỏ (+0,002) và chỉ có ý nghĩa thống kê ở C = 1.
- **Khả năng giải thích** là ưu điểm thật của CAT so với các đối chứng cùng độ chính xác: mỗi khối gắn với một loại đơn vị đọc được, nên quyết định có thể phân rã theo khối và theo từng FI. Lời giải thích bằng FI rõ ở tám trên mười chuyên mục, nhưng yếu ở KH và TG.

Do đó, chúng tôi khuyến nghị dùng Trans2Vec-CAT khi cần một mô hình chạy trên CPU và cần giải thích quyết định bằng cụm từ. Nếu chỉ cần độ chính xác cao nhất, PV-DBOW trên toàn văn với giao thức nhất quán (0,862) là lựa chọn tốt hơn trong các mô hình gọn nhẹ đã thử. Hạn chế cố hữu của toàn bộ họ Trans2Vec là cách biểu diễn dựa trên tập hợp (set-based), bỏ qua thứ tự và tần suất xuất hiện của từ trong từng văn bản; mốc PV-DBOW toàn văn cho thấy thông tin này đáng giá khoảng 0,005 Macro-F1 trên VNTC-10.

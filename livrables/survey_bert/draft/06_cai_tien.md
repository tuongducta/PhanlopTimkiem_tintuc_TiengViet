## 6. Cải tiến: vượt mọi biến thể

Mục này trả lời CH3. Ba cách được thử, không cách nào huấn luyện thêm mô hình lớn. Mọi lựa chọn (biến thể nào, trọng số, số bước) đều dựa trên kiểm định chéo hoặc xác suất ngoài fold (OOF) trên train. Tập test chỉ dùng để chấm.

### 6.1 Ba cách

- **C1. Lấy đầu và đuôi bài.** Với bài dài hơn giới hạn, giữ 128 token đầu và 382 token cuối thay vì chỉ lấy phần đầu (với PhoBERT là 64 và 190). Cách này theo gợi ý của Sun và cộng sự [@sun2019]. Áp dụng cho hai biến thể có điểm CV cao nhất là PhoBERT và viBERT.
- **C2. TF-IDF + một biến thể.** Lấy trung bình hình học xác suất của hai mô hình LR, trọng số w của TF-IDF chọn trong {0; 0,05; …; 1} theo Macro-F1 trên xác suất OOF. Biến thể để ghép cũng được chọn theo OOF.
- **C3. Ghép nhiều mô hình.** Dùng chọn tổ hợp tham lam [@caruana2004]: bắt đầu từ rỗng, mỗi bước thêm (cho phép lặp) mô hình làm Macro-F1 OOF tăng nhiều nhất, tối đa 15 bước. Số lần một mô hình được chọn là trọng số của nó.

### 6.2 Kết quả

**Bảng 6.1.** Kết quả các cách cải tiến.

| Cách | Cấu hình được chọn | Macro-F1 OOF/CV | Macro-F1 test |
|---|---|---|---|
| C1 | PhoBERT đầu+đuôi | 0,914 | 0,884 (từ 0,882) |
| C1 | viBERT đầu+đuôi | 0,906 | 0,878 (từ 0,876) |
| C2 | TF-IDF + BamiBERT, w = 0,65 | 0,929 | 0,914 |
| C3 | TF-IDF ×6, PhoBERT đầu+đuôi ×4, BamiBERT ×2, PhoBERT ×1, viBERT đầu+đuôi ×1, vELECTRA ×1 | 0,932 | **0,914** |

C2 với từng biến thể trên test: mBERT 0,913; DistilmBERT 0,912; XLM-R 0,911; PhoBERT 0,912; viBERT 0,914; vELECTRA 0,913; BamiBERT 0,914.

**Bảng 6.2.** So sánh cấu hình C3 (bootstrap 1.000 lần).

| So với | Hiệu Macro-F1 | CI 95% |
|---|---|---|
| Biến thể đơn tốt nhất (PhoBERT đầu+đuôi) | **+0,031** | [+0,028; +0,033] |
| mBERT (BERT gốc) | +0,053 | [+0,049; +0,056] |
| TF-IDF | +0,008 | [+0,006; +0,010] |

C3 đạt Accuracy 0,933, Precision macro 0,924, Recall macro 0,908.

### 6.3 Vì sao ghép với TF-IDF hiệu quả

Bảng 6.3 đo mức trùng lỗi giữa các cặp mô hình. Jaccard lỗi là số bài cả hai cùng sai chia cho số bài có ít nhất một mô hình sai. Cột "trần" là Accuracy nếu luôn chọn được mô hình đúng trong hai mô hình.

**Bảng 6.3.** Mức trùng lỗi giữa các cặp mô hình.

| Cặp | Jaccard lỗi | Accuracy trần |
|---|---|---|
| BERT với BERT (giữa PhoBERT, BamiBERT, viBERT, mBERT) | 0,446–0,529 | 0,934–0,937 |
| BERT với TF-IDF | **0,331–0,372** | **0,953–0,956** |

- Hai mô hình BERT sai trùng nhau khoảng một nửa số bài, nên ghép với nhau lợi ít.
- BERT và TF-IDF chỉ sai trùng khoảng một phần ba. Hai nguồn bổ sung cho nhau: TF-IDF giữ tần suất từ trên toàn bài, BERT giữ ngữ cảnh ở phần đầu bài.
- Cả bảy BERT cùng sai 1.515 bài (3,0% tập test). Tính thêm TF-IDF thì còn 1.082 bài (2,1%) mà mọi mô hình đều sai. Phần này nhiều khả năng do nhãn nhiễu hoặc bài thuộc nhiều chuyên mục.

### 6.4 Nhận xét

1. **Có vượt được mọi biến thể** (+0,031, có ý nghĩa thống kê). Nhưng phần lớn mức tăng đến từ TF-IDF: ghép TF-IDF với chính mBERT đã đạt 0,913, cao hơn mọi BERT đơn.
2. **Chọn biến thể nào để ghép không quan trọng lắm:** bảy cấu hình C2 chỉ chênh nhau 0,004 (0,911–0,914).
3. **Ghép nhiều mô hình không đáng chi phí:** C3 cao hơn C2 trên OOF (0,932 so với 0,929) nhưng trên test gần như bằng (0,9144 so với 0,9141), trong khi phải chạy bốn mô hình BERT thay vì một.
4. **Lấy đầu và đuôi tăng ít** (khoảng 0,002, chưa kiểm định riêng) nhưng gần như không tốn thêm chi phí, nên dùng khi gần một nửa số bài dài hơn giới hạn.
5. **Ghép không giúp ở chuyên mục DS:** F1 của C3 ở DS là 0,733, không hơn TF-IDF (0,738). Đây là chuyên mục duy nhất như vậy.

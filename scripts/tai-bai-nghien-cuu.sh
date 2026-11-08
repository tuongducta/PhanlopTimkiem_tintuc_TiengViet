#!/bin/zsh
# Tải các bài nghiên cứu truy cập mở cho đề tài Trans2Vec rồi nén thành ZIP (bản macOS của tai_bai_nghien_cuu.ps1).
# Chạy:  scripts/tai-bai-nghien-cuu.sh [thư_mục_đích]
# Mặc định lưu vào ~/Downloads, không lưu vào repo: sources/ là vùng chỉ đọc, và PDF tải về chưa được kiểm tra.
# Chạy lại được: file đã tải hợp lệ thì bỏ qua, chỉ tải các file còn thiếu hoặc lỗi.

DEST_ROOT="${1:-$HOME/Downloads}"
DIR="$DEST_ROOT/BaiNghienCuu_Trans2Vec"
ZIP="$DEST_ROOT/BaiNghienCuu_Trans2Vec.zip"
mkdir -p "$DIR"

# tên file | URL
FILES=(
  "05_Learning_Behavioral_Representations_of_Human_Mobility.pdf|https://arxiv.org/pdf/2009.04719"
  "06_Reference_Based_Sequence_Classification.pdf|https://arxiv.org/pdf/1905.07188"
  "08_Trans2Vec_m_ngu_n_ch_nh_th_c_GitHub.zip|https://github.com/nphdang/Trans2Vec/archive/refs/heads/main.zip"
  "10_Sqn2Vec_Learning_Sequence_Representation_via_Sequential_Patterns_with.zip|https://github.com/nphdang/Sqn2Vec/archive/refs/heads/master.zip"
  "13_Research_on_Application_of_Frequent_Sets_and_Association_Rules_to_Sema.pdf|https://std.vnuhcmjournal.com.vn/index.php/std/article/download/2880/3206"
  "15_An_Empirical_Evaluation_of_doc2vec_with_Practical_Insights_into_Docume.pdf|https://arxiv.org/pdf/1607.05368"
  "16_Distributed_Representations_of_Sentences_and_Documents_Doc2Vec.pdf|https://arxiv.org/pdf/1405.4053"
  "17_Efficient_Estimation_of_Word_Representations_in_Vector_Space_Word2Vec.pdf|https://arxiv.org/pdf/1301.3781"
  "18_BamiBERT_A_New_BERT_based_Language_Model_for_Vietnamese.pdf|https://arxiv.org/pdf/2607.02259"
  "19_VN_MTEB_Vietnamese_Massive_Text_Embedding_Benchmark.pdf|https://arxiv.org/pdf/2507.21500"
  "20_Advancing_Vietnamese_Information_Retrieval_with_Learning_Objective_and.pdf|https://arxiv.org/pdf/2503.07470"
  "21_VMLU_Benchmarks_A_comprehensive_benchmark_toolkit_for_Vietnamese_LLMs.pdf|https://aclanthology.org/2025.acl-long.563.pdf"
  "22_VLUE_A_New_Benchmark_and_Multi_task_Knowledge_Transfer_Learning_for_Vi.pdf|https://aclanthology.org/2024.findings-naacl.15.pdf"
  "23_Towards_Comprehensive_Vietnamese_Retrieval_Augmented_Generation_and_La.pdf|https://arxiv.org/pdf/2403.01616"
  "24_ViSoBERT_A_Pre_Trained_Language_Model_for_Vietnamese_Social_Media_Text.pdf|https://arxiv.org/pdf/2310.11166"
  "25_ViDeBERTa_A_powerful_pre_trained_language_model_for_Vietnamese.pdf|https://arxiv.org/pdf/2301.10439"
  "26_ViT5_Pretrained_Text_to_Text_Transformer_for_Vietnamese_Language_Gener.pdf|https://aclanthology.org/2022.naacl-srw.18.pdf"
  "27_PhoBERT_Pre_trained_language_models_for_Vietnamese.pdf|https://arxiv.org/pdf/2003.00744"
  "28_ViHateT5_with_LoRA_efficient_Vietnamese_toxic_news_classification_on_s.pdf|https://zenodo.org/records/20265021/files/13%2045388%20NEW.pdf?download=1"
  "29_How_Well_Do_Decision_Models_Transfer_to_Vietnamese_An_Empirical_Study.pdf|https://arxiv.org/pdf/2610.31422"
  "30_VietJobs_A_Vietnamese_Job_Advertisement_Dataset.pdf|https://arxiv.org/pdf/2603.05262"
  "32_A_Vietnamese_Dataset_for_Text_Segmentation_and_Multiple_Choices_Readin.pdf|https://arxiv.org/pdf/2506.15978"
  "33_VietBinoculars_A_Zero_Shot_Approach_for_Detecting_Vietnamese_LLM_Gener.pdf|https://arxiv.org/pdf/2509.26189"
  "35_Vietnamese_AI_Generated_Text_Detection.pdf|https://arxiv.org/pdf/2405.03206"
  "37_Detecting_Vietnamese_fake_news.pdf|https://ctujs.ctu.edu.vn/index.php/ctujs/article/download/680/650/4103"
  "39_SMTCE_A_Social_Media_Text_Classification_Evaluation_Benchmark_and_BERT.pdf|https://arxiv.org/pdf/2209.10482"
  "43_Vietnamese_News_Articles_Classification_Using_Neural_Networks.pdf|https://www.jait.us/uploadfile/2021/1029/20211029035100618.pdf"
  "44_Vietnamese_Text_Classification_with_TextRank_and_Jaccard_Similarity_Co.pdf|https://www.astesj.com/?sdm_process_download=1&download_id=18947"
  "47_A_Simple_and_Efficient_Ensemble_Classifier_Combining_Multiple_Neural_N.pdf|https://arxiv.org/pdf/2009.13060"
  "48_A_Comparative_Study_of_Neural_Network_Models_for_Sentence_Classificati.pdf|https://arxiv.org/pdf/1810.01656"
  "49_Implicit_Feedback_Mechanism_to_Manage_User_Profile_Applied_in_Vietname.pdf|https://eprints.uet.vnu.edu.vn/eprints/id/eprint/1747/1/2016.01.pdf"
  "50_Automatic_Classification_for_Vietnamese_News.pdf|https://www.acsij.org/index.php/acsij/article/download/87/83"
  "51_Vietnamese_Sentiment_Analysis_Based_on_Term_Feature_Selection_Approach.pdf|https://webpages.csus.edu/s.tran/files/KICSS2015.pdf"
  "52_Classification_of_Vietnamese_Web_Document.pdf|https://vjs.ac.vn/jst/article/download/11629/381205"
  "53_Research_and_development_of_a_multi_source_Vietnamese_news_synthesis_a.pdf|https://repository.ictu.edu.vn/wp-content/uploads/2026/05/23040.pdf"
  "54_Research_on_some_NLP_techniques_and_application_of_Vietnamese_text_cla.pdf|https://repository.ictu.edu.vn/wp-content/uploads/2026/05/217.pdf"
  "56_Fine_tuned_PhoBERT_for_sentiment_analysis_of_Vietnamese_phone_reviews.pdf|https://ctujs.ctu.edu.vn/index.php/ctujs/article/download/1146/726/6716"
)

# Một số trang trả về HTML (trang đăng nhập, captcha) thay vì file; kiểm tra chữ ký đầu file để không đếm nhầm là tải được.
is_valid() {
  local f="$1" head
  [[ -s "$f" ]] || return 1
  head=$(head -c 4 "$f" | xxd -p)
  case "$f" in
    *.pdf) [[ "$head" == "25504446" ]] ;;   # %PDF
    *.zip) [[ "$head" == "504b0304" ]] ;;   # PK..
    *) return 0 ;;
  esac
}

ok=0; skip=0; fail=()
total=${#FILES[@]}; i=0
for entry in "${FILES[@]}"; do
  i=$((i + 1))
  name="${entry%%|*}"; url="${entry#*|}"; out="$DIR/$name"
  if is_valid "$out"; then
    echo "[$i/$total] ĐÃ CÓ  $name"; skip=$((skip + 1)); continue
  fi
  if curl -fL --retry 2 --connect-timeout 20 --max-time 180 -A "Mozilla/5.0" -o "$out.part" "$url" 2>/dev/null \
     && mv "$out.part" "$out" && is_valid "$out"; then
    echo "[$i/$total] OK     $name"; ok=$((ok + 1))
  else
    # Giữ lại phần tải được dưới đuôi .loi để xem thử máy chủ trả về gì
    [[ -f "$out.part" ]] && mv "$out.part" "$out.loi"
    [[ -f "$out" ]] && ! is_valid "$out" && mv "$out" "$out.loi"
    echo "[$i/$total] LỖI    $name"; fail+=("$name  ->  $url")
  fi
  sleep 2   # tránh bị máy chủ chặn vì tải dồn dập
done

rm -f "$ZIP"
(cd "$DIR" && zip -q -r "$ZIP" . -x '*.loi' -x '*.part')

echo
echo "Tải mới: $ok · Đã có từ trước: $skip · Lỗi: ${#fail[@]} / $total"
echo "Thư mục: $DIR"
echo "File ZIP: $ZIP"
if (( ${#fail[@]} )); then
  echo "Không tải được, cần mở thủ công trên trình duyệt:"
  printf '  %s\n' "${fail[@]}"
fi

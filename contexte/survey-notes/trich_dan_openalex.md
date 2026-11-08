# Danh sách trích dẫn Trans2Vec và cùng hướng (OpenAlex, 25/10/2026)

> **Nguồn:** API OpenAlex `filter=cites:<id>`, truy vấn ngày 25/10/2026. Số liệu là metadata của OpenAlex, **chưa** xác minh qua Crossref và **chưa đọc** nội dung. Phân loại "kế thừa trực tiếp" dựa trên tiêu đề. Google Scholar thường đếm nhiều hơn.

## 1. Kế thừa trực tiếp hướng "mẫu phổ biến → embedding" (đọc theo tiêu đề)

| Năm | Bài | Tác giả đầu | Nơi công bố | Trích dẫn | DOI |
|---|---|---|---|---|---|
| 2026 | Learning Transaction Embedding From Multi-Level High Utility ItemSets | Le V. Nguyen, Loan T. T. Nguyen, Trinh D. D. Nguyen | IEEE TKDE | Trans2Vec, Sqn2Vec, Con2Vec | 10.1109/tkde.2026.3718935 |
| 2026 | Pattern-Augmented Transaction Embeddings With Attention and Meta Information | Damla Oğuz | IEEE Access | Trans2Vec | 10.1109/access.2026.3738033 |
| 2025 | Supervised graph embedding for classification using discriminating frequent patterns | Md. Tanvir Alam *et al.* | Int. J. Data Sci. Anal. | GE-FSG | 10.1007/s41060-025-00717-y |
| 2022 | Hui2Vec: Learning Transaction Embedding Through High Utility Itemsets | Khaled Belghith, Philippe Fournier-Viger *et al.* | LNCS | Trans2Vec | 10.1007/978-3-031-24094-2_15 |
| 2022 | PETSC: pattern-based embedding for time series classification | Len Feremans, Boris Čule, Bart Goethals | Data Min. Knowl. Discov. | Sqn2Vec | 10.1007/s10618-022-00822-7 |
| 2021 | Con2Vec: Learning embedding representations for contrast sets | Dang Nguyen, Wei Luo, Bay Vo | Knowledge-Based Systems | Trans2Vec, Sqn2Vec | 10.1016/j.knosys.2021.107382 |
| 2019 | Transaction Item Embedding by Maximizing A Joint Probability | Yutaro Ueno, Masaomi Kimura | IEEE CCOMS | Trans2Vec | 10.1109/ccoms.2019.8821745 |
| 2018 | Evaluation Measures for Frequent Itemsets Based on Distributed Representations | Tomonobu Ozaki | CANDAR | Trans2Vec | 10.1109/candar.2018.00028 |

**Liên quan văn bản:** P. Pham, L. T. T. Nguyen, W. Pedrycz *et al.*, "Deep learning, graph-based text representation and classification: a survey, perspectives and challenges", *Artif. Intell. Rev.*, 2022, doi 10.1007/s10462-022-10265-7. Bài này trích dẫn Sqn2Vec và GE-FSG.

**Nhận xét:** theo tiêu đề, chưa bài nào trong danh sách áp dụng Trans2Vec cho **văn bản hay tin tức**. Các hướng dùng lại chủ yếu là giao dịch (high-utility itemsets), phát hiện lừa đảo Ethereum, chuỗi, đồ thị. Điều này củng cố khoảng trống nghiên cứu đã nêu ở survey (K05, K06).

## Bài trích dẫn Trans2Vec (PAKDD 2018): 22 bài (OpenAlex `W2808005652`)

| Năm | Bài | Tác giả | Nơi công bố | DOI |
|---|---|---|---|---|
| 2026 | Learning Transaction Embedding From Multi-Level High Utility ItemSets | Le V. Nguyen, Loan T. T. Nguyen, Trinh D. D. Nguyen *et al.* | IEEE Transactions on Knowledge and Data Engineering | 10.1109/tkde.2026.3718935 |
| 2026 | Unmasking the Hidden Threat: A Hierarchical Multi-Scale Graph Convolutional Network for Detecting Ethereum Phishing | Hojun Kang, Silvana Trimi, Sang Gun Lee | SSRN Electronic Journal | 10.2139/ssrn.6216530 |
| 2026 | Pattern-Augmented Transaction Embeddings With Attention and Meta Information | Damla Oğuz | IEEE Access | 10.1109/access.2026.3738033 |
| 2025 | SandwichSketch: A More Accurate Sketch for Frequent Object Mining in Data Streams | Zhuochen Fan, Ruixin Wang, Zihan Jiang *et al.* | IEEE Transactions on Knowledge and Data Engineering | 10.1109/tkde.2025.3607691 |
| 2025 | Know Your Account: Double Graph Inference-Based Account De-Anonymization on Ethereum | Shuyi Miao, Wangjie Qiu, Hongwei Zheng *et al.* | Proceedings - International Conference on Data Engineering | 10.1109/icde65448.2025.00102 |
| 2024 | BiLSTM4DPS: An attention-based BiLSTM approach for detecting phishing scams in ethereum | Mingdong Tang, Mingshun Ye, Weili Chen *et al.* | Expert Systems with Applications | 10.1016/j.eswa.2024.124941 |
| 2023 | BILAM: A BiLSTM-Based Model for Detecting Phishing Scams in Ethereum | Mingshun Ye, Mingdong Tang, Weili Chen |  | 10.1109/ispa-bdcloud-socialcom-sustaincom59178.2023.00181 |
| 2023 | A Phishing Account Detection Model via Network Embedding for Ethereum | Jintao Luo, Jiwei Qin, Ruijin Wang *et al.* | IEEE Transactions on Circuits & Systems II Express Briefs | 10.1109/tcsii.2023.3267822 |
| 2023 | DualTaxoVec: Web user embedding and taxonomy generation | Qinpei Zhao, Lingjun Fan, Yinjia Zhang *et al.* | Knowledge-Based Systems | 10.1016/j.knosys.2023.110565 |
| 2023 | Federated deep active learning for attention-based transaction classification | Usman Ahmed, Jerry Chun‐Wei Lin, Philippe Fournier‐Viger | Applied Intelligence | 10.1007/s10489-022-04388-1 |
| 2022 | Category tree distance: a taxonomy-based transaction distance for web user analysis | Yinjia Zhang, Qinpei Zhao, Yang Shi *et al.* | Data Mining and Knowledge Discovery | 10.1007/s10618-022-00874-9 |
| 2022 | A novel hybrid feature fusion model for detecting phishing scam on Ethereum using deep neural network | Tingke Wen, Yuanxing Xiao, Anqi Wang *et al.* | Expert Systems with Applications | 10.1016/j.eswa.2022.118463 |
| 2022 | Hui2Vec: Learning Transaction Embedding Through High Utility Itemsets | Khaled Belghith, Philippe Fournier‐Viger, Jassem Jawadi | Lecture notes in computer science | 10.1007/978-3-031-24094-2_15 |
| 2021 | Con2Vec: Learning embedding representations for contrast sets | Dang Nguyen, Wei Luo, Bay Vo *et al.* | Knowledge-Based Systems | 10.1016/j.knosys.2021.107382 |
| 2021 | A Federated Learning Approach to Frequent Itemset Mining in Cyber-Physical Systems | Usman Ahmed, Gautam Srivastava, Jerry Chun‐Wei Lin | Journal of Network and Systems Management | 10.1007/s10922-021-09609-5 |
| 2021 | A Transaction Classification Model of Federated Learning | Usman Ahmed, Jerry Chun‐Wei Lin, Gautam Srivastava *et al.* | Lecture notes in computer science | 10.1007/978-3-030-79457-6_43 |
| 2020 | Embedding for Anomaly Detection on Health Insurance Claims | Jiaqi Lü, Benjamin C. M. Fung, William K. Cheung | IEEE International Conference on Data Science and Advanced Analytics (DSAA) | 10.1109/dsaa49011.2020.00060 |
| 2020 | Succinct contrast sets via false positive controlling with an application in clinical process redesign | Dang Nguyen, Wei Luo, Bay Vo *et al.* | Expert Systems with Applications | 10.1016/j.eswa.2020.113670 |
| 2019 | Transaction Item Embedding by Maximizing A Joint Probability | Yutaro Ueno, Masaomi Kimura | IEEE International Conference on Computer and Communication Systems (ICCCS) | 10.1109/ccoms.2019.8821745 |
| 2018 | Evaluation Measures for Frequent Itemsets Based on Distributed Representations | Tomonobu Ozaki | International Symposium on Computing and Networking | 10.1109/candar.2018.00028 |
| 2018 | Generating Realistic Sequences of Customer-Level Transactions for Retail Datasets | Thang Doan, Neil Veira, Brian Keng | IEEE ... International Conference on Data Mining workshops | 10.1109/icdmw.2018.00122 |
| 2018 | Effective Identification of Similar Patients Through Sequential Matching over ICD Code Embedding | Dang Nguyen, Wei Luo, Svetha Venkatesh *et al.* | Journal of Medical Systems | 10.1007/s10916-018-0951-4 |

## Bài trích dẫn Sqn2Vec (ECML PKDD 2018; OpenAlex ghi 2019): 28 bài (OpenAlex `W2912116129`)

| Năm | Bài | Tác giả | Nơi công bố | DOI |
|---|---|---|---|---|
| 2026 | Learning Transaction Embedding From Multi-Level High Utility ItemSets | Le V. Nguyen, Loan T. T. Nguyen, Trinh D. D. Nguyen *et al.* | IEEE Transactions on Knowledge and Data Engineering | 10.1109/tkde.2026.3718935 |
| 2026 | Interpretable Sequence Classification via Decision Set | Pengju Li, Junjie Dong, Mudi Jiang *et al.* | IEEE Transactions on Knowledge and Data Engineering | 10.1109/tkde.2026.3665720 |
| 2025 | Hamming encoder: mining discriminative k-mers for discrete sequence classification | Junjie Dong, Jiang Mudi, Hu Lianyu *et al.* | Data Mining and Knowledge Discovery | 10.1007/s10618-025-01113-7 |
| 2025 | Missing value replacement in strings and applications | Giulia Bernardini, Chang Liu, Grigorios Loukides *et al.* | Data Mining and Knowledge Discovery | 10.1007/s10618-024-01074-3 |
| 2024 | A Universal Sketch for Estimating Heavy Hitters and Per-Element Frequency Moments in Data Streams with Bounded Deletions | Liang Zheng, Qingjun Xiao, Xuyuan Cai | Proceedings of the ACM on Management of Data | 10.1145/3698799 |
| 2024 | Clustering of timed sequences – Application to the analysis of care pathways | Thomas Guyet, Pierre Pinson, Enoal Gesny | Data & Knowledge Engineering | 10.1016/j.datak.2024.102401 |
| 2024 | Phoneme-by-Phoneme Speech Recognition as a Classification of Series on a Set of Sequences of Elements of Complex Objects Using an Improved Trie-Tree | Галина Владимировна Дорохина | Informatics and Automation | 10.15622/ia.23.6.8 |
| 2024 | Sequence Data Classification using Decision Trees with Novel Data Splitting Techniques | Cheruku Sudarsana Reddy, O. Nagaraju | International Journal of Scientific Research in Computer Science Engineering and Information Technology | 10.32628/cseit24102145 |
| 2024 | Random subsequence forests | Zengyou He, Jiaqi Wang, Mudi Jiang *et al.* | Information Sciences | 10.1016/j.ins.2024.120478 |
| 2022 | Classification Event Sequences via Compact Big Sequence | Mosab Hassaan | Kafr El-Sheikh Journal of Information Sciences | 10.21608/kjis.2022.181419.1012 |
| 2022 | Deep learning, graph-based text representation and classification: a survey, perspectives and challenges | Phu Pham, Loan T. T. Nguyen, Witold Pedrycz *et al.* | Artificial Intelligence Review | 10.1007/s10462-022-10265-7 |
| 2022 | Contexts Embedding for Sequential Service Recommendation | Benjamin Amankwata, Kenneth Kofi Fletcher | IEEE Annual Computers, Software, and Applications Conference (COMPSAC) | 10.1109/compsac54236.2022.00170 |
| 2022 | PETSC: pattern-based embedding for time series classification | Len Feremans, Boris Čule, Bart Goethals | Data Mining and Knowledge Discovery | 10.1007/s10618-022-00822-7 |
| 2022 | Mining sequential patterns with flexible constraints from MOOC data | Wei Guo Song, Wei Ye, Philippe Fournier‐Viger | Applied Intelligence | 10.1007/s10489-021-03122-7 |
| 2022 | Efficient Classification with Counterfactual Reasoning and Active Learning | Azhar Mohammed, Dang Nguyen, Bao Duong *et al.* | Lecture notes in computer science | 10.1007/978-3-031-21743-2_3 |
| 2022 | Mining Twitter Multi-word Product Opinions with Most Frequent Sequences of Aspect Terms | Christie I. Ezeife, Ritu Chaturvedi, Mahreen Nasir *et al.* | Lecture notes in computer science | 10.1007/978-3-031-21047-1_12 |
| 2021 | Con2Vec: Learning embedding representations for contrast sets | Dang Nguyen, Wei Luo, Bay Vo *et al.* | Knowledge-Based Systems | 10.1016/j.knosys.2021.107382 |
| 2021 | A Neural Model of RNA Splicing: Learning Motif Distances with Self-Attention and Toeplitz Max Pooling | Thomas P. Quinn, Dang Nguyen, Sunil Gupta *et al.* | bioRxiv (Cold Spring Harbor Laboratory) | 10.1101/2021.05.24.445518 |
| 2021 | Self-Supervised Prototype Representation Learning for Event-Based Corporate Profiling | Zixuan Yuan, Hao Liu, Renjun Hu *et al.* | Proceedings of the AAAI Conference on Artificial Intelligence | 10.1609/aaai.v35i5.16594 |
| 2021 | Session stitching using sequence fingerprinting for web page visits | Johannes De Smedt, Ewelina Lacka, Spyro Nita *et al.* | Decision Support Systems | 10.1016/j.dss.2021.113579 |
| 2021 | Decision Tree for Sequences | Zengyou He, Ziyao Wu, Guangyao Xu *et al.* | IEEE Transactions on Knowledge and Data Engineering | 10.1109/tkde.2021.3075023 |
| 2020 | Learning Behavioral Representations of Human Mobility | Maria Luisa Damiani, Andrea Acquaviva, Fatima Hachem *et al.* | ACM SIGSPATIAL International Conference on Advances in Geographic Information Systems (SIGSPATIAL GIS) | 10.1145/3397536.3422255 |
| 2020 | Rule discovery in labeled sequential data : Application to game analytics | Romain Mathonat |  | 10.70675/206d69d9za2baz4833za7b5z9edbed0ac97f |
| 2020 | Learning Distance-Dependent Motif Interactions: An Explicitly Interpretable Neural Model of Genomic Events | Thomas P. Quinn, Dang Nguyen, Phuoc Nguyen *et al.* | bioRxiv (Cold Spring Harbor Laboratory) | 10.1101/2020.08.27.270967 |
| 2020 | Succinct contrast sets via false positive controlling with an application in clinical process redesign | Dang Nguyen, Wei Luo, Bay Vo *et al.* | Expert Systems with Applications | 10.1016/j.eswa.2020.113670 |
| 2020 | Reference-Based Sequence Classification | Zengyou He, Guangyao Xu, Chaohua Sheng *et al.* | IEEE Access | 10.1109/access.2020.3042757 |
| 2020 | Representing EHRs with Temporal Tree and Sequential Pattern Mining for Similarity Computing | Suresh Pokharel, Guido Zuccon, Xue Li | Lecture notes in computer science | 10.1007/978-3-030-65390-3_18 |
| 2019 | Rethinking travel behavior modeling representations through embeddings | Francisco C. Pereira | RePEc: Research Papers in Economics | 10.48550/arxiv.1909.00154 |

## Bài trích dẫn GE-FSG (SDM 2018): 43 bài (OpenAlex `W4249444195`)

| Năm | Bài | Tác giả | Nơi công bố | DOI |
|---|---|---|---|---|
| 2025 | Intelligent Sampling for Predicting the Performance of Hub-based Swarms | Puneet Kumar Jain, Chaitanya Dwivedi, Michael A. Goodrich | IEEE International Conference on Robot and Human Interactive Communication (RO-MAN) | 10.1109/ro-man63969.2025.11217597 |
| 2025 | AdvSGM: Differentially Private Graph Learning via Adversarial Skip-Gram Model | Sen Zhang, Qingqing Ye, Haibo Hu *et al.* | Proceedings - International Conference on Data Engineering | 10.1109/icde65448.2025.00261 |
| 2025 | Missing value replacement in strings and applications | Giulia Bernardini, Chang Liu, Grigorios Loukides *et al.* | Data Mining and Knowledge Discovery | 10.1007/s10618-024-01074-3 |
| 2025 | Supervised graph embedding for classification using discriminating frequent patterns | Md. Tanvir Alam, Chowdhury Farhan Ahmed, Md. Samiullah *et al.* | International Journal of Data Science and Analytics | 10.1007/s41060-025-00717-y |
| 2024 | State of the Art and Potentialities of Graph-level Learning | Zhenyu Yang, Ge Zhang, Jia Xin Wu *et al.* | ACM Computing Surveys | 10.1145/3695863 |
| 2024 | Graph classification using high-difference-frequency subgraph embedding | Tianchong Gao, Yixin Xu | Neurocomputing | 10.1016/j.neucom.2024.128369 |
| 2024 | Edge Deletion based Subgraph Hiding | Leyla Tekin, Belgin Ergenç Bostanoğlu | WSEAS Transactions on Information Science and Applications archive | 10.37394/23209.2024.21.32 |
| 2024 | Graph-based substructure pattern mining with edge-weight | Md. Ashraful Islam, Chowdhury Farhan Ahmed, Md. Tanvir Alam *et al.* | Applied Intelligence | 10.1007/s10489-024-05356-7 |
| 2024 | Metric Distribution to Vector: Constructing Data Representation via Broad-Scale Discrepancies | Xue Liu, Dan Sun, Xiaobo Cao *et al.* | IEEE Transactions on Knowledge and Data Engineering | 10.1109/tkde.2024.3366589 |
| 2023 | Temporal Feature Mining in Dynamic Graph of Brain Connectivity Data | Tao Liu, Ming Jing, Guangwei Zhang *et al.* | Conference proceedings/Conference proceedings - IEEE International Conference on Systems, Man, and Cybernetics | 10.1109/smc53992.2023.10393863 |
| 2023 | Discovering Interesting Patterns from Hypergraphs | Md. Tanvir Alam, Chowdhury Farhan Ahmed, Md. Samiullah *et al.* | ACM Transactions on Knowledge Discovery from Data | 10.1145/3622940 |
| 2023 | Benchmarking Whole Knowledge Graph Embedding Techniques | Pieter Bonte, Sander Vanden Hautte, Filip De Turck *et al.* | International Journal of Software Engineering and Knowledge Engineering | 10.1142/s0218194023500481 |
| 2023 | Self-paced multi-view positive and unlabeled graph learning with auxiliary information | Bo Liu, Tiantian Peng, Yanshan Xiao *et al.* | Information Sciences | 10.1016/j.ins.2023.119146 |
| 2023 | A multi-scale graph embedding method via multiple corpora | Zhigang Sun, Zhigang Sun, Li-e Wang *et al.* | Neurocomputing | 10.1016/j.neucom.2023.03.053 |
| 2023 | A Vertex-extension based Algorithm for Frequent Pattern Mining from Graph Databases | Md. Tanvir Alam, Chowdhury Farhan Ahmed, Md. Samiullah | Dhaka University Journal of Applied Science and Engineering | 10.3329/dujase.v7i1.62887 |
| 2022 | Deep learning, graph-based text representation and classification: a survey, perspectives and challenges | Phu Pham, Loan T. T. Nguyen, Witold Pedrycz *et al.* | Artificial Intelligence Review | 10.1007/s10462-022-10265-7 |
| 2022 | Learning Graph Representation Based on Single Graph Frequent Pattern Mining | Tingchang Yu, Song Feng, Jinsheng Deng *et al.* | International Conference on Big Data and Information Analytics (BigDIA) | 10.1109/bigdia56350.2022.9874026 |
| 2022 | Graph representation learning | Xinyi Zhang |  | 10.32657/10356/155039 |
| 2022 | HG-Meta: Graph Meta-learning over Heterogeneous Graphs | Qiannan Zhang, Xiaodong Wu, Qiang Yang *et al.* | Society for Industrial and Applied Mathematics eBooks | 10.1137/1.9781611977172.45 |
| 2022 | Efficient Classification with Counterfactual Reasoning and Active Learning | Azhar Mohammed, Dang Nguyen, Bao Duong *et al.* | Lecture notes in computer science | 10.1007/978-3-031-21743-2_3 |
| 2022 | SubGraph Networks Based Entity Alignment for Cross-Lingual Knowledge Graph | Shanqing Yu, Shihan Zhang, Jianlin Zhang *et al.* | Communications in computer and information science | 10.1007/978-981-19-7532-5_7 |
| 2021 | Non-Local Feature Aggregation on Graphs via Latent Fixed Data Structures | Mostafa Rahmani, Rasoul Shafipour, Ping Li | 2018 52nd Asilomar Conference on Signals, Systems, and Computers | 10.1109/ieeeconf53345.2021.9723410 |
| 2021 | Sampling Subgraph Network With Application to Graph Classification | Jinhuan Wang, Pengtao Chen, Bin Ma *et al.* | IEEE Transactions on Network Science and Engineering | 10.1109/tnse.2021.3115104 |
| 2021 | Netpro2vec: A Graph Embedding Framework for Biomedical Applications | Ichcha Manipur, Mario Manzo, Ilaria Granata *et al.* | IEEE Transactions on Computational Biology and Bioinformatics | 10.1109/tcbb.2021.3078089 |
| 2021 | A Layout-Based Classification Method for Visualizing Time-Varying Graphs | Yunzhe Wang, George Baciu, Chenhui Li | ACM Transactions on Knowledge Discovery from Data | 10.1145/3441301 |
| 2021 | Discriminating Frequent Pattern Based Supervised Graph Embedding for Classification | Md. Tanvir Alam, Chowdhury Farhan Ahmed, Md. Samiullah *et al.* | Lecture notes in computer science | 10.1007/978-3-030-75765-6_2 |
| 2021 | Broad Learning Based on Subgraph Networks for Graph Classification | Jinhuan Wang, Pengtao Chen, Yunyi Xie *et al.* | Big data management | 10.1007/978-981-16-2609-8_3 |
| 2021 | A ranking based multi-view learning method for positive and unlabeled graph classification | Bo Liu, Zhiyong Che, Haowen Zhong *et al.* | IEEE Transactions on Knowledge and Data Engineering | 10.1109/tkde.2021.3119626 |
| 2021 | Graph Data Mining |  | Big data management | 10.1007/978-981-16-2609-8 |
| 2020 | Succinct contrast sets via false positive controlling with an application in clinical process redesign | Dang Nguyen, Wei Luo, Bay Vo *et al.* | Expert Systems with Applications | 10.1016/j.eswa.2020.113670 |
| 2020 | Design of multi-view graph embedding using multiple kernel learning | Asif Salim, S. S. Shiju, S. Sumitra | Engineering Applications of Artificial Intelligence | 10.1016/j.engappai.2020.103534 |
| 2020 | MODEL: Motif-Based Deep Feature Learning for Link Prediction | Lei Wang, Jing Fei Ren, Bo Xu *et al.* | IEEE Transactions on Computational Social Systems | 10.1109/tcss.2019.2962819 |
| 2020 | Dynamic Network Change Detection via Dynamic Network Representation Learning | Hao Feng, Yan Liu, Ziqiao Zhou *et al.* | Lecture notes of the Institute for Computer Sciences, Social Informatics and Telecommunications Engineering | 10.1007/978-3-030-41114-5_48 |
| 2020 | Graph Embedding Based on Characteristic of Rooted Subgraph Structure | Yan Liu, Xiaokun Zhang, Lian Liu *et al.* | Lecture notes in computer science | 10.1007/978-3-030-55130-8_3 |
| 2019 | Subgraph Networks With Application to Structural Feature Space Expansion | Qi Xuan, Jinhuan Wang, Minghao Zhao *et al.* | IEEE Transactions on Knowledge and Data Engineering | 10.1109/tkde.2019.2957755 |
| 2019 | Mining weighted subgraphs in a single large graph | Ngoc-Thao Le, Bay Vo, Lam B. Q. Nguyen *et al.* | Information Sciences | 10.1016/j.ins.2019.12.010 |
| 2019 | Structural Graph Representations based on Multiscale Local Network Topologies | Felix Borutta, Julian Busch, Evgeniy Faerman *et al.* | IEEE/WIC/ACM International Conference on Web Intelligence | 10.1145/3350546.3352505 |
| 2019 | Learning Distributed Representation of Recipe Flow Graphs via Frequent Subgraphs | Akari Ninomiya, Tomonobu Ozaki |  | 10.1145/3326458.3326931 |
| 2019 | Sqn2Vec: Learning Sequence Representation via Sequential Patterns with a Gap Constraint | Dang Nguyen, Wei Luo, Tu Dinh Nguyen *et al.* | Lecture notes in computer science | 10.1007/978-3-030-10928-8_34 |
| 2019 | Program analysis and machine learning techniques for mobile security | Charlie Zhan Yi Soh |  | 10.32657/10220/47894 |
| 2019 | TKG: Efficient Mining of Top-K Frequent Subgraphs | Philippe Fournier‐Viger, Chao Cheng, Jerry Chun‐Wei Lin *et al.* | Lecture notes in computer science | 10.1007/978-3-030-37188-3_13 |
| 2018 | Apk2vec: Semi-Supervised Multi-view Representation Learning for Profiling Android Applications | A. Sankara Narayanan, Charlie Soh, Lihui Chen *et al.* | Proceedings | 10.1109/icdm.2018.00051 |
| 2018 | Effective Identification of Similar Patients Through Sequential Matching over ICD Code Embedding | Dang Nguyen, Wei Luo, Svetha Venkatesh *et al.* | Journal of Medical Systems | 10.1007/s10916-018-0951-4 |

## Bài trích dẫn Con2Vec (KBS 2021): 9 bài (OpenAlex `W3193852816`)

| Năm | Bài | Tác giả | Nơi công bố | DOI |
|---|---|---|---|---|
| 2026 | Learning Transaction Embedding From Multi-Level High Utility ItemSets | Le V. Nguyen, Loan T. T. Nguyen, Trinh D. D. Nguyen *et al.* | IEEE Transactions on Knowledge and Data Engineering | 10.1109/tkde.2026.3718935 |
| 2026 | A Hybrid Machine Learning Framework for Telecom Churn Prediction and Plan Recommendation | Amit Kumar Tiwari, Rohit Mishra, Kushagra Dwivedi *et al.* | Lecture notes in networks and systems | 10.1007/978-3-032-25955-4_22 |
| 2025 | Neighborhood Deviation Attack Against In-Context Learning | Dai Hou, Zhenkai Yang, Lei Zheng *et al.* | Applied Sciences | 10.3390/app15084177 |
| 2025 | A community-aware graph neural network applied to geographical location-based representation learning and clustering within GIS | Phu Pham, Loan T. T. Nguyen, Hoai Thuong Sarah *et al.* | Expert Systems with Applications | 10.1016/j.eswa.2025.127252 |
| 2025 | Efficient mining top-k high utility itemsets in incremental databases based on threshold raising strategies and pre-large concept | N. T. Tung, Loan T. T. Nguyen, Trinh D. D. Nguyen *et al.* | Knowledge-Based Systems | 10.1016/j.knosys.2025.113273 |
| 2025 | Usage of Contrast Set Mining and Contrast Pattern Mining Methods: A Scoping Review | Missael Hernández-Rosado, Lisbeth Rodríguez-Mazahua, José Antonio Palet-Guzmán *et al.* | Communications in computer and information science | 10.1007/978-3-031-97913-2_26 |
| 2023 | New approaches for mining high utility itemsets with multiple utility thresholds | Bao Huynh, N. T. Tung, Trinh D. D. Nguyen *et al.* | Applied Intelligence | 10.1007/s10489-023-05145-8 |
| 2022 | An Explainable Mental Health Fuzzy Deep Active Learning Technique | Usman Ahmed, Jerry Chun‐Wei Lin, Stefania Tomasiello *et al.* | Proceedings of ... IEEE International Conference on Fuzzy Systems | 10.1109/fuzz-ieee55066.2022.9882622 |
| 2022 | Fuzzy Contrast Set Based Deep Attention Network for Lexical Analysis and Mental Health Treatment | Usman Ahmed, Jerry Chun‐Wei Lin, Gautam Srivastava | ACM Transactions on Asian and Low-Resource Language Information Processing | 10.1145/3506701 |

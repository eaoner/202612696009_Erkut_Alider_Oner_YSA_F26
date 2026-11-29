# Yapay Sinir Ağları F26 Dönem Ödevi - Rapor 1 (Öğrenme ve Zorunlu Adımlar Raporu)
**Öğrenci:** Erkut Alider Öner  
**Öğrenci No:** 202612696009  

## 1. Veri Seti Tanıtımı ve Problem Tanımı

Bu çalışmada, ağ trafiği kayıtları üzerinden Dağıtık Hizmet Reddi (DDoS - Distributed Denial of Service) saldırılarını otomatik olarak tespit edebilen makine öğrenmesi ve yapay sinir ağı modelleri geliştirilmiştir. Çalışmada CIC-IDS2017 veri setinin **`Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv`** alt kümesi kullanılmıştır.

Veri seti Python ortamında `pandas` kütüphanesi ile ilk kez yüklendiğinde şu temel yapısal bulgular elde edilmiştir:
- **Toplam Gözlem (Satır) Sayısı:** 225.745 adet ağ akışı (bağlantı kaydı).
- **Toplam Sütun Sayısı:** 79 sütun. Bunların **78 tanesi** ağ trafiğine ait sayısal ölçümleri içeren girdi özellikleridir (ör. hedef port numarası, akış süresi, ileri/geri paket sayıları). Son sütun ise tahmin edilecek hedef etikettir.
- **Problem Türü:** Hedef sütunda yalnızca **`BENIGN`** (normal ağ trafiği) ve **`DDoS`** (saldırı trafiği) olmak üzere 2 benzersiz sınıf yer almaktadır. Bu nedenle problem, bir **ikili sınıflandırma (binary classification)** problemidir.
- **İlk Veri Kalitesi Gözlemi:** Sütun isimleri incelendiğinde, hedef sütunun `' Label'` ve birçok özellik sütununun `' Destination Port'`, `' Flow Duration'` şeklinde başında gereksiz boşluk karakteri barındırdığı; buna karşın `'Total Length of Fwd Packets'` gibi bazı sütunlarda başında boşluk bulunmadığı tespit edilmiştir. Bu tutarsızlık, kodlama hatalarını önlemek amacıyla bir sonraki veri temizleme aşamasında standartlaştırılacaktır.

### Çalışma Ortamı ve Yazılım Sürümleri
Tüm kodlama ve analizler **Windows 11** işletim sistemi üzerinde, **VS Code** geliştirme ortamında ve projeye özel yalıtılmış Python sanal ortamı (`venv`) içinde yürütülmüştür:
- Python: 3.15.0
- pandas: 3.1.1
- numpy: 2.5.5
- scikit-learn: 1.9.1

## 2. Keşifsel Veri Analizi (EDA) ve Veri Kalitesi Bulguları

Ham veri seti üzerinde gerçekleştirilen detaylı keşifsel veri analizi sonucunda, model eğitimine geçmeden önce mutlaka çözülmesi gereken yapısal sorunlar tespit edilmiştir:

- **Sütun Adlandırma Temizliği:** Tüm sütun adlarının başındaki ve sonundaki gereksiz boşluklar (`str.strip()`) temizlenmiştir. Temizlik sonrasında 78 girdi özelliğinin tamamının sayısal (`int` veya `float`), yalnızca `Label` hedef sütununun metin türünde olduğu doğrulanmıştır.
- **Sınıf Dağılımı ve Dengesizlik Durumu:** Veri setindeki 225.745 ağ akışının **128.027 adedi (%56,71)** `DDoS` saldırı trafiği, **97.718 adedi (%43,29)** ise `BENIGN` normal trafiktir (Bkz. **Şekil 1:** `outputs/sekil1_sinif_dagilimi.png`). Sınıflar birebir %50-%50 eşit olmadığı için değerlendirme aşamasında yalnızca `Accuracy` metriğine güvenilmeyip `Precision`, `Recall`, `F1-Score` ve `ROC-AUC` metriklerinin birlikte raporlanmasına karar verilmiştir.
- **Eksik (`NaN`) ve Sonsuz (`Infinity`) Değerler:** Ağ akış süresinin (`Flow Duration`) 0 olarak kaydedildiği durumlarda yapılan sıfıra bölme işlemleri nedeniyle `Flow Bytes/s` sütununda **4 adet `NaN`** ve **30 adet `Infinity`**, `Flow Packets/s` sütununda ise **34 adet `Infinity`** değeri saptanmıştır. Yapılan satır bazlı kontrolde, toplam 68 bozuk hücrenin tamamının **birebir aynı 34 satırda** (tüm verinin %0,015'inde) toplandığı belirlenmiştir.
- **Sabit (Sıfır Varyanslı) Sütunlar:** Tüm satırlarda tek bir sabit değer alan ve sınıflar arasında hiçbir ayrım gücü taşımayan **10 adet sütun** (`Bwd PSH Flags`, `Fwd URG Flags`, `Bwd URG Flags`, `CWE Flag Count`, `Fwd Avg Bytes/Bulk`, `Fwd Avg Packets/Bulk`, `Fwd Avg Bulk Rate`, `Bwd Avg Bytes/Bulk`, `Bwd Avg Packets/Bulk`, `Bwd Avg Bulk Rate`) tespit edilmiştir. Bu 10 sabit sütun çıkarıldığında modele anlamlı bilgi sunacak **68 adet aktif girdi özelliği** kalmaktadır.
- **Tekrar Eden Gözlemler:** Veri setinde tüm sütun değerleri birebir aynı olan **2.633 adet** tekrar eden (duplicate) satır bulunduğu kayıt altına alınmıştır.

### Tablo 1. CIC-IDS2017 DDoS Veri Seti Keşifsel Veri Analizi (EDA) Özeti
| İncelenen Özellik / Kriter | Tespit Edilen Değer | Oran / Açıklama |
| :--- | :---: | :--- |
| Toplam Gözlem (Satır) Sayısı | 225.745 | Ağ akışı (flow) kaydı |
| Ham Özellik (Sütun) Sayısı | 78 | Tamamı sayısal öznitelik (+1 `Label` sütunu) |
| `DDoS` Sınıfı Gözlem Sayısı | 128.027 | %56,71 (Saldırı trafiği) |
| `BENIGN` Sınıfı Gözlem Sayısı | 97.718 | %43,29 (Normal ağ trafiği) |
| Eksik (`NaN`) Değer Sayısı | 4 hücre | Yalnızca `Flow Bytes/s` sütununda |
| Sonsuz (`Infinity`) Değer Sayısı | 64 hücre | `Flow Bytes/s` (30) ve `Flow Packets/s` (34) |
| Bozuk (`NaN` / `Infinity`) Satır Sayısı | 34 satır | %0,015 (Tüm bozuk hücreler aynı 34 satırda) |
| Birebir Tekrar Eden (Duplicate) Satır | 2.633 satır | %1,17 |
| Sabit (Sıfır Varyanslı) Sütun Sayısı | 10 sütun | Ayrım gücü sıfır; temizlik sonrası 68 özellik kalır |

## 3. Train / Validation / Test Ayrımı ve Veri Sızıntısı (Data Leakage) Önlemi

Makine öğrenmesi modellerinin eğitim sürecinde test verisinden herhangi bir istatistiksel ipucu sızmasını (Data Leakage) kesin olarak engellemek amacıyla iki katmanlı bir koruma mimarisi uygulanmıştır (Bkz. **Şekil 2:** `outputs/sekil2_pipeline_mimarisi.png`):

1. **Fiziksel İzolasyon ve Katmanlı Bölme (Stratified Split):** Herhangi bir ortalama, medyan veya ölçekleme hesabı yapılmadan önce veri seti sınıf oranları (`%56,71 DDoS`, `%43,29 BENIGN`) korunarak (`stratify=y`, `random_state=42`) üç fiziksel parçaya ayrılmıştır:
   - **Eğitim Seti (`data/splits/train.csv` - %70):** 158.021 satır (`DDoS` oranı: %56,71)
   - **Doğrulama Seti (`data/splits/val.csv` - %15):** 33.862 satır (`DDoS` oranı: %56,71)
   - **Kilitli Test Kasası (`data/locked_test/` - %15):** 33.862 satır (`DDoS` oranı: %56,71). Model geliştirme ve hiperparametre ayarlama aşamalarında yanlışlıkla erişimi engellemek için test özellikleri (`test_X.csv`) ve test etiketleri (`test_y.csv`) ayrı dosyalara mühürlenmiştir.

2. **Scikit-learn `Pipeline` Mimarisi:** Tüm ön işleme adımları tek bir kapalı `Pipeline` yapısı içine alınmış ve öğrenme (`.fit()`) işlemi **yalnızca Eğitim (`X_train`) kümesi** üzerinde gerçekleştirilmiştir:
   - `VarianceThreshold(threshold=0.0)`: Tüm satırlarda sabit değer alan 10 sıfır varyanslı sütun elenerek özellik sayısı **78'den 68'e** indirilmiştir.
   - `SimpleImputer(strategy="median")`: Sonsuz değerlerin `NaN` biçimine dönüştürülmesinin ardından oluşan 34 sorunlu satırdaki eksik hücreler, yalnızca eğitim sütunlarının ortanca (medyan) değerleriyle doldurulmuştur.
   - `StandardScaler()`: Farklı ölçü birimlerine sahip 68 özelliğin tamamı, eğitim setinden öğrenilen ortalama ve standart sapma değerleriyle standartlaştırılmıştır (dönüşüm sonrası eğitim seti ortalaması `0.0000`, standart sapması `1.0000` ve kalan `NaN/Inf` sayısı `0` olarak doğrulanmıştır).

   ## 4. İlk 4 Algoritma Ailesinin Doğrulama Performansı ve Veri Sızıntısı Denetimi

Aynı sızıntısız ön işleme `Pipeline` yapısı kullanılarak 4 farklı algoritma ailesi yalnızca Eğitim (`train.csv`) seti üzerinde eğitilmiş ve Doğrulama (`val.csv` - 33.862 satır) seti üzerinde karşılaştırılmıştır:

| Algoritma Ailesi | Accuracy | Precision | Recall | F1-Score | ROC-AUC | Eğitim Süresi (sn) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Logistic Regression | 0.9989 | 0.9990 | 0.9991 | 0.9990 | 0.9998 | 1.9870 |
| Gaussian Naive Bayes | 0.9887 | 0.9816 | 0.9989 | 0.9902 | 0.9873 | 0.9175 |
| Decision Tree | 0.9999 | 0.9999 | 0.9998 | 0.9999 | 0.9999 | 1.7007 |
| Random Forest | 1.0000 | 1.0000 | 0.9999 | 1.0000 | 1.0000 | 2.5626 |

### Yüksek Skorların Kök Neden ve Veri Sızıntısı Kontrolü
Doğrulama skorlarının %99,9 - %100 bandında çıkması üzerine olası bir veri sızıntısına karşı dört aşamalı bilimsel denetim uygulanmıştır:
1. Girdi öznitelik matrisi (`X`) içinde `Label` hedef sütununun kesinlikle bulunmadığı (`False`) doğrulanmıştır.
2. Doğrulama setindeki 33.862 satırın 547 adedinin eğitim setiyle birebir aynı (duplicate) olduğu, **33.315 satırın ise daha önce hiç görülmemiş benzersiz ağ akışları** olduğu tespit edilmiştir.
3. Random Forest modeli yalnızca bu **33.315 benzersiz satır** üzerinde test edildiğinde bile F1-Skorunun **1.0000** olarak korunduğu görülmüştür. Bu sonuç, başarının veri sızıntısından kaynaklanmadığını kanıtlamıştır.
4. Öznitelik önem (`feature_importances_`) analizi, modellerin özellikle ileri yönlü paket boyutu ve TCP pencere boyutu metriklerine (`Avg Fwd Segment Size`: 0.1227, `Fwd Packet Length Mean`: 0.1006, `Init_Win_bytes_forward`: 0.0846, `Subflow Fwd Bytes`: 0.0659, `Fwd Packet Length Max`: 0.0607) dayanarak DDoS akışlarını normal trafikten keskin biçimde ayırt edebildiğini göstermiştir.

## 5. Yapay Sinir Ağı (ANN - MLPClassifier) Deneyleri ve Mimari Seçimi

Aynı sızıntısız ön işleme `Pipeline` yapısı kullanılarak 3 farklı Yapay Sinir Ağı (`MLPClassifier`) mimarisi yalnızca Eğitim (`train.csv`) seti üzerinde eğitilmiş ve Doğrulama (`val.csv`) seti üzerinde karşılaştırılmıştır. Tüm mimarilerde aşırı öğrenmeyi (overfitting) önlemek amacıyla `early_stopping=True` ve `validation_fraction=0.1` ayarları aktif tutulmuştur (Bkz. **Şekil 3:** `outputs/sekil3_ann_egitim_egrileri.png`):

### Tablo 2. Doğrulama Seti (val.csv) Üzerinde ANN Mimari ve Hiperparametre Karşılaştırması
| ANN Mimarisi | Gizli Katman / Aktivasyon / Alpha | Accuracy | Precision | Recall | F1-Score | ROC-AUC | Epoch | Eğitim Süresi (sn) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **ANN-1** | `(64,)` / `ReLU` / `0.0001` | 0.9995 | 0.9996 | 0.9996 | 0.9996 | 1.0000 | 20 | 5.6022 |
| **ANN-2** | `(128, 64)` / `ReLU` / `0.0001` | 0.9997 | 0.9997 | 0.9998 | 0.9997 | 1.0000 | 21 | 12.3344 |
| **ANN-3** | `(64, 32)` / `Tanh` / `0.001` | 0.9998 | 0.9998 | 0.9998 | 0.9998 | 1.0000 | 30 | 12.6101 |

### Öğrenme Eğrileri ve Mimari Değerlendirmesi
- **Yakınsama Hızı:** Eğitim kaybı eğrileri incelendiğinde her üç mimarinin de ilk epoch turlarında kaybı hızla düşürdüğü görülmüştür (`ANN-1`: 0.0512'den 0.0021'e; `ANN-2`: 0.0287'den 0.0014'e; `ANN-3`: 0.0274'ten 0.0020'ye).
- **Mimari Kararı:** `ANN-1` tek katmanlı yapısıyla en hızlı eğitilen model (5.6022 sn) olurken, iki gizli katmanlı ve L2 düzenlileştirmesi güçlendirilmiş (`alpha=0.001`) **`ANN-3 (64-32 | Tanh)`** mimarisi doğrulama setinde **0.9998 F1-Score** ve **0.9999 iç doğrulama** başarısına ulaşarak en yüksek genelleme gücünü göstermiştir.

## 6. Kilitli Test Kümesi (locked_test) Final Değerlendirmesi ve Hata Analizi

Model geliştirme ve mimari seçimi tamamen tamamlandıktan sonra, eğitim sürecinde mühürlenen modeller (`models/*.joblib`) yüklenmiş ve daha önce hiç kullanılmamış **33.862 gözlemlik kilitli test kümesi** (`14.658 BENIGN`, `19.204 DDoS`) üzerinde tek seferlik final değerlendirmesi gerçekleştirilmiştir (Bkz. **Şekil 4:** `outputs/sekil4_karmasiklik_matrisleri.png` ve **Şekil 5:** `outputs/sekil5_roc_egrileri.png`):

### Tablo 3. Kilitli Test Kümesi (33.862 Akış) Üzerinde 5 Model Ailesinin Kesin Performans Karşılaştırması
| Model Ailesi | Accuracy | Precision | Recall | F1-Score | ROC-AUC | Eğitim Süresi (sn) | Test / Çıkarım Süresi (sn) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Logistic Regression | 0.9985 | 0.9983 | 0.9990 | 0.9987 | 0.9998 | 1.9856 | 0.0444 |
| Gaussian Naive Bayes | 0.9867 | 0.9784 | 0.9986 | 0.9884 | 0.9854 | 0.9468 | 0.0531 |
| Decision Tree | 0.9999 | 0.9998 | 0.9999 | 0.9999 | 0.9998 | 1.8310 | 0.0327 |
| Random Forest | 1.0000 | 0.9999 | 1.0000 | 1.0000 | 1.0000 | 2.6894 | 0.0744 |
| **ANN-3 (64-32 \| Tanh)** | **0.9997** | **0.9996** | **0.9998** | **0.9997** | **1.0000** | **12.7426** | **0.0573** |

### Karmaşıklık Matrisi (Confusion Matrix) Hata Dökümü
- **Random Forest:** `TN = 14.657`, `FP (Yanlış Alarm) = 1`, `FN (Kaçan Saldırı) = 0`, `TP = 19.204`
- **Decision Tree:** `TN = 14.655`, `FP (Yanlış Alarm) = 3`, `FN (Kaçan Saldırı) = 2`, `TP = 19.202`
- **ANN-3 (64-32 | Tanh):** `TN = 14.651`, `FP (Yanlış Alarm) = 7`, `FN (Kaçan Saldırı) = 4`, `TP = 19.200`
- **Logistic Regression:** `TN = 14.626`, `FP (Yanlış Alarm) = 32`, `FN (Kaçan Saldırı) = 19`, `TP = 19.185`
- **Gaussian Naive Bayes:** `TN = 14.235`, `FP (Yanlış Alarm) = 423`, `FN (Kaçan Saldırı) = 27`, `TP = 19.177`

## 7. Genel Değerlendirme ve Sonuç
Bu çalışmada CIC-IDS2017 DDoS veri seti üzerinde sıfır veri sızıntısı (Zero Data Leakage) ilkesiyle uçtan uca bir saldırı tespit hattı kurulmuştur. Doğrulama ve kilitli test sonuçlarının neredeyse birebir örtüşmesi, modellerin ezberleme (overfitting) yapmadan yüksek genelleme başarısına ulaştığını kanıtlamıştır. Ağaç tabanlı topluluk modeli olan **Random Forest** `1.0000` F1-Skoru ve sıfır kaçan saldırı (`FN = 0`) ile en yüksek genel sınıflandırma başarımını sunarken; önerilen **ANN-3 (64-32 | Tanh)** mimarisi `0.9997` F1-Skoru, `1.0000` ROC-AUC değeri ve **0.0573 saniyelik** çıkarım hızıyla (Random Forest'tan daha hızlı test süresi) gerçek zamanlı ağ güvenliği sistemleri için güçlü ve ölçeklenebilir bir alternatif olduğunu göstermiştir.
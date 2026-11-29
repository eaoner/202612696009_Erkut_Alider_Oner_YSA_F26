# Ağ Trafiğinde DDoS Saldırılarının Yapay Sinir Ağları ve Makine Öğrenmesi Algoritmaları ile Karşılaştırmalı Tespiti

**Yazar:** Erkut Alider Öner (202612696009)

---

## Özet / Abstract
*(Bu bölüm tüm deneysel bulgular tamamlandıktan sonra 150-250 kelime aralığında yazılacaktır.)*

## 1. Giriş
*(Bu bölüm Faz 7'de literatür kaynaklarıyla desteklenerek 500-800 kelime aralığında yazılacaktır.)*

## 2. Literatür Taraması
*(Bu bölüm Faz 7'de en az 20 gerçek akademik kaynakla 700-1.000 kelime aralığında yazılacaktır.)*

## 3. Materyal ve Yöntem

### 3.1. Problem Tanımı ve Veri Setinin Yapısı
Modern bilgisayar ağlarında hizmet sürekliliğini tehdit eden en kritik siber saldırı türlerinden biri Dağıtık Hizmet Reddi (DDoS) saldırılarıdır. Bu çalışmada ele alınan problem, ağ akışı (network flow) düzeyinde elde edilen istatistiksel trafik öznitelikleri kullanılarak her bir bağlantının normal trafik (`BENIGN`) veya saldırı trafiği (`DDoS`) olarak sınıflandırılmasıdır. Hedef değişkenin iki ayrık sınıftan oluşması nedeniyle çalışma bir ikili sınıflandırma (binary classification) problemi olarak modellenmiştir.

Deneysel değerlendirmelerde, güncel ağ trafiği saldırı senaryolarını barındıran CIC-IDS2017 veri setinin **`Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv`** bölümü kullanılmıştır. Ham veri seti üzerinde gerçekleştirilen ilk yapısal incelemede dosyanın toplam **225.745 gözlem (satır)** ve **79 sütundan** oluştuğu belirlenmiştir. Bu sütunların **78 adedi** akış süresi, hedef port, ileri ve geri yönlü paket istatistikleri gibi bağımsız girdi özniteliklerini; son sütun ise sınıf etiketini temsil etmektedir. İlk yapısal kontrolde sütun adlandırmalarında tutarsız başlangıç boşlukları (ör. `' Label'`, `' Destination Port'`) bulunduğu saptanmış olup bu durumun ön işleme hattında giderilmesi planlanmıştır.

### 3.2. Deneysel Yazılım Ortamı
Deneylerin tamamen tekrarlanabilir olmasını sağlamak ve kütüphane sürüm çakışmalarını önlemek amacıyla tüm geliştirme süreçleri Windows 11 işletim sistemi üzerinde, Visual Studio Code ortamında oluşturulan yalıtılmış bir Python sanal ortamında (`venv`) yürütülmüştür. Veri okuma, sayısal hesaplama ve makine öğrenmesi süreçlerinde Python 3.15.0, pandas 3.1.1, numpy 2.5.5 ve scikit-learn 1.9.1 sürümleri kullanılmıştır.

### 3.3. Keşifsel Veri Analizi (EDA) ve Veri Kalitesi Bulguları
Modelleme aşamasına geçilmeden önce ham veri seti üzerinde kapsamlı bir keşifsel veri analizi (EDA) uygulanmıştır. Öncelikle tüm öznitelik adlarındaki başlangıç ve bitiş boşlukları temizlenmiş (`str.strip()`), ardından veri tipleri incelenerek 78 bağımsız özniteliğin tamamının sayısal yapıda olduğu doğrulanmıştır.

Hedef değişken dağılımı incelendiğinde veri setinin **128.027 (%56,71)** `DDoS` ve **97.718 (%43,29)** `BENIGN` kaydından oluştuğu görülmüştür (**Şekil 1**). Sınıflar arasında hafif bir dengesizlik bulunması nedeniyle performans değerlendirmesinde doğruluk (Accuracy) metriğinin yanı sıra kesinlik (Precision), duyarlılık (Recall), F1-Skoru ve ROC-AUC metriklerinin kullanılması benimsenmiştir.

Veri kalitesi kontrollerinde iki kritik teknik bulguya ulaşılmıştır. İlk olarak, akış süresinin sıfır olduğu kayıtlardaki sıfıra bölme hataları nedeniyle `Flow Bytes/s` özniteliğinde 4 eksik (`NaN`) ve 30 sonsuz (`Infinity`), `Flow Packets/s` özniteliğinde ise 34 sonsuz değer belirlenmiştir; bu 68 hatalı hücrenin tamamının yalnızca **34 gözlem satırında** (%0,015) kümelendiği saptanmıştır. İkinci olarak, tüm gözlemlerde tek bir sabit değer alan ve sınıflar arası ayrım gücü bulunmayan **10 adet sıfır varyanslı öznitelik** (`Bwd PSH Flags`, `Fwd URG Flags`, `Bwd URG Flags`, `CWE Flag Count`, `Fwd Avg Bytes/Bulk`, `Fwd Avg Packets/Bulk`, `Fwd Avg Bulk Rate`, `Bwd Avg Bytes/Bulk`, `Bwd Avg Packets/Bulk`, `Bwd Avg Bulk Rate`) tespit edilmiş olup bu özniteliklerin çıkarılmasıyla 68 bilgilendirici öznitelik elde edilmiştir. Ayrıca veri setinde 2.633 adet (%1,17) tekrar eden kayıt bulunduğu belirlenmiştir. Veri setine ilişkin tüm EDA bulguları **Tablo 1**'de özetlenmiştir.

**Tablo 1.** CIC-IDS2017 (`Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv`) Veri Seti Keşifsel Veri Analizi Özeti

| Veri Seti Kriteri | Değer / Adet | Oran / Teknik Not |
| :--- | :---: | :--- |
| Toplam Gözlem Sayısı | 225.745 | Ağ bağlantısı (flow) kaydı |
| Bağımsız Öznitelik Sayısı (Ham) | 78 | Tamamı sayısal öznitelik |
| `DDoS` Sınıfı (Pozitif Sınıf) | 128.027 | %56,71 |
| `BENIGN` Sınıfı (Negatif Sınıf) | 97.718 | %43,29 |
| Eksik (`NaN`) Hücre Sayısı | 4 | `Flow Bytes/s` özniteliğinde |
| Sonsuz (`Infinity`) Hücre Sayısı | 64 | `Flow Bytes/s` (30) ve `Flow Packets/s` (34) |
| `NaN` veya `Infinity` İçeren Satır | 34 | %0,015 (Tamamı aynı 34 satırda) |
| Tekrar Eden (Duplicate) Gözlem | 2.633 | %1,17 |
| Sıfır Varyanslı (Sabit) Öznitelik | 10 | Ayrım gücü sıfır; kalan aktif öznitelik sayısı: 68 |

*(Not: Şekil 1 yüksek çözünürlüklü 600 DPI görseli `outputs/sekil1_sinif_dagilimi.png` dosyasında yer almaktadır.)*

### 3.4. Veri Bölümleme Stratejisi ve Veri Sızıntısını Önleme Mimarisi
Deneysel değerlendirmenin güvenilirliğini sağlamak ve ön işleme adımlarından kaynaklanabilecek veri sızıntısını (data leakage) önlemek amacıyla sıkı bir fiziksel izolasyon ve boru hattı (pipeline) yaklaşımı uygulanmıştır (**Şekil 2**). Öncelikle ham veri setindeki sonsuz değerler (`+inf`, `-inf`) herhangi bir istatistiksel parametre hesaplanmaksızın eksik değer (`NaN`) olarak işaretlenmiştir. Ardından veri seti, hedef sınıf dağılımını her alt kümede birebir koruyan katmanlı örnekleme (stratified sampling, `random_state=42`) yöntemiyle üç ayrık kümeye bölünmüştür:
- **Eğitim Kümesi (%70):** 158.021 gözlem (`%56,71 DDoS`)
- **Doğrulama Kümesi (%15):** 33.862 gözlem (`%56,71 DDoS`)
- **Kilitli Test Kümesi (%15):** 33.862 gözlem (`%56,71 DDoS`)

Model seçimi ve hiperparametre optimizasyonu boyunca test verisine kazara erişimi önlemek amacıyla test öznitelik matrisi (`test_X.csv`) ve gerçek sınıf etiketleri (`test_y.csv`) ayrı bir dizinde izole edilmiştir. Tüm ön işleme dönüşümleri Scikit-learn `Pipeline` mimarisi altında birleştirilmiştir. Sırasıyla sıfır varyanslı 10 özniteliğin elenmesi (`VarianceThreshold`), eksik gözlemlerin ortanca değerle tamamlanması (`SimpleImputer(strategy="median")`) ve öznitelik ölçeklendirme (`StandardScaler`) adımlarının parametreleri (`.fit()`) **yalnızca eğitim kümesi** üzerinden öğrenilmiş; doğrulama ve test kümelerine ise sadece bu öğrenilmiş parametrelerle dönüşüm (`.transform()`) uygulanmıştır. Dönüşüm sonrasında öznitelik boyutu 78'den 68'e düşürülmüş, eğitim ve doğrulama kümelerinde kalan eksik veya sonsuz değer sayısının sıfır olduğu doğrulanmıştır.

*(Not: Şekil 2 yüksek çözünürlüklü 600 DPI mimari diyagramı `outputs/sekil2_pipeline_mimarisi.png` dosyasında yer almaktadır.)*

### 3.5. Karşılaştırılan Geleneksel Makine Öğrenmesi Algoritmaları
Yapay sinir ağı modelinin başarımını nesnel biçimde kıyaslamak amacıyla, farklı öğrenme paradigmalarını temsil eden dört geleneksel sınıflandırma ailesi aynı ön işleme boru hattı (`Pipeline`) ile eğitilmiştir:
- **Logistic Regression:** Özniteliklerin doğrusal birleşimini lojistik (sigmoid) fonksiyonu ile olasılık uzayına eşleyen doğrusal sınıflandırıcı (`max_iter=1000`, `random_state=42`).
- **Gaussian Naive Bayes:** Özniteliklerin koşullu bağımsızlığı ve normal dağılım varsayımı altında Bayes teoremini uygulayan olasılıksal sınıflandırıcı.
- **Decision Tree:** Öznitelik eşik değerlerine göre özyinelemeli bölünmelerle karar kuralları üreten ağaç tabanlı sınıflandırıcı (`random_state=42`).
- **Random Forest:** Çok sayıda karar ağacının tahminlerini birleştirerek varyansı düşüren ve genelleme yeteneğini artıran topluluk (bagging) öğrenmesi modeli (`n_estimators=100`, `random_state=42`).

## 4. Bulgular

### 4.1. Geleneksel Makine Öğrenmesi Modellerinin Doğrulama Sonuçları ve Sızıntı Denetimi
Dört geleneksel algoritma ailesinin doğrulama kümesi (`val.csv`, $n = 33.862$) üzerindeki karşılaştırmalı başarım sonuçları aşağıda sunulmuştur:

- **Logistic Regression:** Accuracy = 0.9989, Precision = 0.9990, Recall = 0.9991, F1-Score = 0.9990, ROC-AUC = 0.9998 (Eğitim süresi: 1.9870 sn).
- **Gaussian Naive Bayes:** Accuracy = 0.9887, Precision = 0.9816, Recall = 0.9989, F1-Score = 0.9902, ROC-AUC = 0.9873 (Eğitim süresi: 0.9175 sn).
- **Decision Tree:** Accuracy = 0.9999, Precision = 0.9999, Recall = 0.9998, F1-Score = 0.9999, ROC-AUC = 0.9999 (Eğitim süresi: 1.7007 sn).
- **Random Forest:** Accuracy = 1.0000, Precision = 1.0000, Recall = 0.9999, F1-Score = 1.0000, ROC-AUC = 1.0000 (Eğitim süresi: 2.5626 sn).

Elde edilen yüksek başarım değerlerinin olası bir veri sızıntısından veya tekrar eden kayıtlardan kaynaklanıp kaynaklanmadığını doğrulamak amacıyla ek bir bütünlük denetimi gerçekleştirilmiştir. Doğrulama kümesindeki 33.862 kaydın 547 adedinin eğitim kümesiyle birebir örtüştüğü, **33.315 kaydın ise tamamen benzersiz gözlemlerden** oluştuğu saptanmıştır. Random Forest modeli yalnızca bu 33.315 benzersiz kayıt üzerinde değerlendirildiğinde dahi **1.0000 F1-Skoru** elde etmiştir. Ayrıca öznitelik önem analizi, sınıflandırma kararında en belirleyici beş özniteliğin sırasıyla `Avg Fwd Segment Size` (0.1227), `Fwd Packet Length Mean` (0.1006), `Init_Win_bytes_forward` (0.0846), `Subflow Fwd Bytes` (0.0659) ve `Fwd Packet Length Max` (0.0607) olduğunu ortaya koymuştur. Bu bulgu, CIC-IDS2017 veri setindeki DDoS saldırı paketlerinin boyutsal imzasının normal ağ trafiğinden yüksek düzeyde ayrışabildiğini göstermektedir.

### 3.6. Yapay Sinir Ağı (MLPClassifier) Mimari Tasarımı
Önerilen yapay sinir ağı yaklaşımında, ileri beslemeli Çok Katmanlı Algılayıcı (`MLPClassifier`) mimarisi kullanılmıştır. Giriş katmanında ön işleme hattından çıkan 68 standartlaştırılmış ağ özniteliği yer alırken, çıktı katmanında ikili sınıflandırma (`DDoS` ve `BENIGN`) gerçekleştirilmiştir. Aşırı öğrenmeyi (overfitting) engellemek amacıyla tüm deneylerde erken durdurma mekanizması (`early_stopping=True`, `validation_fraction=0.1`, `max_iter=50`, `random_state=42`) uygulanmıştır. En uygun ağ topolojisini belirlemek üzere gizli katman derinliği, aktivasyon fonksiyonu ve L2 düzenlileştirme katsayısı (`alpha`) değiştirilerek üç farklı yapı incelenmiştir:
1. **ANN-1:** Tek gizli katmanlı `(64,)`, `ReLU` aktivasyonlu ve `alpha=0.0001` düzenlileştirmeli temel mimari.
2. **ANN-2:** İki gizli katmanlı `(128, 64)`, `ReLU` aktivasyonlu ve `alpha=0.0001` düzenlileştirmeli derin mimari.
3. **ANN-3:** İki gizli katmanlı `(64, 32)`, `tanh` aktivasyonlu ve `alpha=0.001` düzenlileştirmeli dengeli mimari.

### 4.2. Yapay Sinir Ağı Mimarilerinin Doğrulama Performansı
Üç farklı MLP mimarisinin doğrulama kümesi (`val.csv`, $n = 33.862$) üzerindeki karşılaştırmalı deney sonuçları **Tablo 2**'de sunulmuştur.

**Tablo 2.** Doğrulama Kümesi (`val.csv`) Üzerinde Yapay Sinir Ağı (ANN) Mimarilerinin Performans Karşılaştırması

| Mimari Kodu | Topoloji ve Hiperparametreler | Accuracy | Precision | Recall | F1-Score | ROC-AUC | Durma Epoch'u | Süre (sn) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **ANN-1** | `(64,)`, `ReLU`, `alpha=0.0001` | 0.9995 | 0.9996 | 0.9996 | 0.9996 | 1.0000 | 20 | 5.6022 |
| **ANN-2** | `(128, 64)`, `ReLU`, `alpha=0.0001` | 0.9997 | 0.9997 | 0.9998 | 0.9997 | 1.0000 | 21 | 12.3344 |
| **ANN-3** | `(64, 32)`, `tanh`, `alpha=0.001` | 0.9998 | 0.9998 | 0.9998 | 0.9998 | 1.0000 | 30 | 12.6101 |

Eğitim süreci boyunca elde edilen kayıp ve iç doğrulama eğrileri (**Şekil 3**), her üç modelin de erken turlarda hızlı bir yakınsama sergilediğini ortaya koymaktadır. Eğitim kaybı `ANN-1` için 0.0512'den 0.0021'e, `ANN-2` için 0.0287'den 0.0014'e ve `ANN-3` için 0.0274'ten 0.0020'ye gerilemiştir. Tüm modeller `max_iter=50` sınırına ulaşmadan erken durdurma mekanizmasıyla sonlanmıştır. Doğrulama kümesinde en yüksek F1-Skorunu (`0.9998`) ve en yüksek iç doğrulama başarımını (`0.9999`) sağlayan **ANN-3** mimarisi, nihai test değerlendirmesi için en güçlü yapay sinir ağı adayı olarak belirlenmiştir.

*(Not: Şekil 3 yüksek çözünürlüklü 600 DPI öğrenme eğrileri `outputs/sekil3_ann_egitim_egrileri.png` dosyasında yer almaktadır.)*

### 4.3. Kilitli Test Kümesi Üzerinde Nihai Karşılaştırmalı Değerlendirme
Doğrulama aşamasında seçilen **ANN-3 (64-32 | Tanh)** mimarisi ile dört geleneksel makine öğrenmesi modeli, eğitim aşamasından fiziksel olarak izole edilen ve daha önce hiç kullanılmamış **33.862 gözlemlik bağımsız test kümesi** (`14.658 BENIGN`, `19.204 DDoS`) üzerinde tek geçişli (single-pass) olarak değerlendirilmiştir. Elde edilen kesin başarım metrikleri, eğitim süreleri ve çıkarım (test) süreleri **Tablo 3**'te sunulmuştur.

**Tablo 3.** Bağımsız Kilitli Test Kümesi ($n = 33.862$) Üzerinde Modellerin Nihai Performans Karşılaştırması

| Model | Accuracy | Precision | Recall | F1-Score | ROC-AUC | Eğitim (sn) | Çıkarım (sn) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Logistic Regression | 0.9985 | 0.9983 | 0.9990 | 0.9987 | 0.9998 | 1.9856 | 0.0444 |
| Gaussian Naive Bayes | 0.9867 | 0.9784 | 0.9986 | 0.9884 | 0.9854 | 0.9468 | 0.0531 |
| Decision Tree | 0.9999 | 0.9998 | 0.9999 | 0.9999 | 0.9998 | 1.8310 | 0.0327 |
| Random Forest | 1.0000 | 0.9999 | 1.0000 | 1.0000 | 1.0000 | 2.6894 | 0.0744 |
| **ANN-3 (64-32 \| Tanh)** | **0.9997** | **0.9996** | **0.9998** | **0.9997** | **1.0000** | **12.7426** | **0.0573** |

Sınıf bazlı hata dağılımını ortaya koyan karmaşıklık matrisleri (**Şekil 4**) ve farklı karar eşiklerindeki ayırt ediciliği gösteren ROC eğrileri (**Şekil 5**) incelendiğinde; Random Forest modelinin 19.204 DDoS saldırısının tamamını yakaladığı (`FN = 0`) ve yalnızca 1 yanlış alarm (`FP = 1`) ürettiği görülmüştür. Önerilen **ANN-3** mimarisi ise yalnızca 4 saldırıyı kaçırmış (`FN = 4`, `Recall = 0.9998`) ve 7 masum akışı yanlış alarm olarak işaretlemiştir (`FP = 7`, `Precision = 0.9996`). Özellikler arası koşullu bağımsızlık varsayımı nedeniyle Gaussian Naive Bayes modeli 423 yanlış alarm (`FP = 423`) ile diğer modellere kıyasla daha düşük kesinlik (`0.9784`) sergilemiştir.

*(Not: Şekil 4 ve Şekil 5 yüksek çözünürlüklü 600 DPI görselleri sırasıyla `outputs/sekil4_karmasiklik_matrisleri.png` ve `outputs/sekil5_roc_egrileri.png` dosyalarında yer almaktadır.)*

## 5. Tartışma ve Sonuç
Bu çalışmada, ağ tabanlı DDoS saldırılarının tespitinde veri sızıntısından arındırılmış bir ön işleme boru hattı (`Pipeline`) ile Çok Katmanlı Algılayıcı (`MLPClassifier`) ve dört geleneksel sınıflandırma algoritması sistematik biçimde karşılaştırılmıştır. Doğrulama ve kilitli test kümeleri arasında gözlenen metrik tutarlılığı (örneğin `ANN-3` için doğrulama F1-Skoru `0.9998`, test F1-Skoru `0.9997`), uygulanan katmanlı bölümleme ve erken durdurma (`early_stopping`) stratejilerinin aşırı öğrenmeyi başarıyla engellediğini doğrulamaktadır.

Hesaplama maliyetleri açısından değerlendirildiğinde, **ANN-3** modelinin eğitim süresi (`12.7426 sn`) geleneksel modellere göre daha yüksek olmakla birlikte, gerçek zamanlı ağ güvenliği sistemleri için kritik olan çıkarım (test) süresi (`0.0573 sn`) Random Forest modelinden (`0.0744 sn`) daha hızlı gerçekleşmiştir. Gelecek çalışmalarda, yalnızca tek bir saldırı aracına (LOIC) dayalı akışlar yerine çok vektörlü ve düşük hızlı (low-rate) DDoS saldırı senaryolarında derin sinir ağı mimarilerinin genelleme yeteneğinin incelenmesi planlanmaktadır.

## Kaynakça
1. Sharafaldin, I., Lashkari, A. H., & Ghorbani, A. A. (2018). Toward Generating a New Intrusion Detection Dataset and Intrusion Traffic Characterization. *Proceedings of the 4th International Conference on Information Systems Security and Privacy (ICISSP)*, 108–116.
2. Pedregosa, F., Varoquaux, G., Gramfort, A., Michel, V., Thirion, B., Grisel, O., ... & Duchesnay, E. (2011). Scikit-learn: Machine Learning in Python. *Journal of Machine Learning Research*, 12, 2825–2830.
3. Rumelhart, D. E., Hinton, G. E., & Williams, R. J. (1986). Learning representations by back-propagating errors. *Nature*, 323(6088), 533–536.
4. Breiman, L. (2001). Random Forests. *Machine Learning*, 45(1), 5–32.
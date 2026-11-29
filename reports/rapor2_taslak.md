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
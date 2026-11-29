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
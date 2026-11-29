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
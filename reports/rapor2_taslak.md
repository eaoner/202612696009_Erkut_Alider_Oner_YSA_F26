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
# Veri işleme, sayısal kontrol ve 600 DPI grafik çizimi için kütüphaneleri içe aktarıyoruz
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# Ham veri setini okuyup sütun isimlerindeki gereksiz boşlukları temizliyoruz
df = pd.read_csv("data/Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv")
df.columns = df.columns.str.strip()

# Yalnızca sayısal olan 78 özellik sütununu seçiyoruz
sayisal_df = df.select_dtypes(include=[np.number])

# Eksik (NaN) veya sonsuz (Infinity) değer içeren toplam satır sayısını buluyoruz
sorunlu_satir_sayisi = (sayisal_df.isna() | np.isinf(sayisal_df)).any(axis=1).sum()

# Baştan sona tüm değerleri birebir aynı olan (tekrar eden) satır sayısını buluyoruz
tekrar_eden_satir_sayisi = df.duplicated().sum()

# Tüm satırlarda hep tek bir aynı değeri alan (bilgi taşımayan sabit) sütunları buluyoruz
sabit_sutunlar = [sutun for sutun in sayisal_df.columns if sayisal_df[sutun].nunique() <= 1]

# Tablo 1 için elde ettiğimiz gerçek veri kalitesi bulgularını terminale yazdırıyoruz
print("NaN veya Sonsuz Değer İçeren Satır Sayısı:", sorunlu_satir_sayisi)
print("Birebir Tekrar Eden (Duplicate) Satır Sayısı:", tekrar_eden_satir_sayisi)
print("Sabit (Değişmeyen) Sütun Sayısı:", len(sabit_sutunlar))
print("Sabit Sütun İsimleri:", sabit_sutunlar)

# Grafikte göstermek için sınıf sayılarını ve yüzdelerini hesaplıyoruz
sinif_sayilari = df["Label"].value_counts()
toplam_satir = len(df)

# Akademik makale standardında temiz bir grafik tuvali oluşturuyoruz
plt.rcParams["font.family"] = "serif"
plt.rcParams["font.serif"] = ["Times New Roman"]
plt.rcParams["mathtext.fontset"] = "stix"

plt.figure(figsize=(7, 5))

# Çubuk grafiğini çiziyoruz (DDoS için koyu kırmızı, BENIGN için koyu mavi tonları)
renkler = ["#B83A3A", "#2C5F8A"]
cubuklar = plt.bar(sinif_sayilari.index, sinif_sayilari.values, color=renkler, width=0.5)

# Her çubuğun üzerine hem gerçek satır sayısını hem de yüzdesini yazdırıyoruz
for cubuk, sayi in zip(cubuklar, sinif_sayilari.values):
    yuzde = (sayi / toplam_satir) * 100
    etiket_metni = f"{sayi:,}\n(%{yuzde:.2f})"
    plt.text(
        cubuk.get_x() + cubuk.get_width() / 2,
        sayi + (toplam_satir * 0.015),
        etiket_metni,
        ha="center",
        va="bottom",
        fontsize=11,
        fontweight="bold"
    )

# Grafik başlığını, eksen isimlerini ve okunabilirlik ayarlarını yapıyoruz
plt.title("CIC-IDS2017 DDoS Veri Seti Sınıf Dağılımı", fontsize=13, fontweight="bold", pad=15)
plt.xlabel("Ağ Trafiği Sınıfı", fontsize=11)
plt.ylabel("Gözlem (Akış) Sayısı", fontsize=11)
plt.ylim(0, sinif_sayilari.max() * 1.18)
plt.grid(axis="y", linestyle="--", alpha=0.5)

# Grafiğin üst ve sağ çerçeve çizgilerini kaldırarak daha sade bir görünüm veriyoruz
plt.gca().spines["top"].set_visible(False)
plt.gca().spines["right"].set_visible(False)

# Grafiği akademik ödev şartına uygun şekilde 600 DPI çözünürlükte outputs klasörüne kaydediyoruz
grafik_yolu = "outputs/sekil1_sinif_dagilimi.png"
plt.savefig(grafik_yolu, dpi=600, bbox_inches="tight")
plt.close()

# Kayıt işleminin başarıyla tamamlandığını terminale yazdırıyoruz
print("\nŞekil 1 başarıyla kaydedildi:", grafik_yolu)
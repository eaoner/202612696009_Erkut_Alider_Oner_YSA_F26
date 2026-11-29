# Tablo işlemleri için pandas, sayısal ve sonsuz değer kontrolleri için numpy kütüphanesini içe aktarıyoruz
import pandas as pd
import numpy as np

# Ham veri setini data klasöründen okuyoruz
dosya_yolu = "data/Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv"
df = pd.read_csv(dosya_yolu)

# Tüm sütun isimlerinin başındaki ve sonundaki gereksiz boşlukları temizliyoruz
df.columns = df.columns.str.strip()

# Temizlik sonrası hedef sütun adının artık temiz olduğunu doğruluyoruz
print("Temizlenmiş Hedef Sütun Adı:", repr(df.columns[-1]))

# Sayısal olmayan (metin türünde) sütunları kontrol ediyoruz
sayisal_olmayanlar = list(df.select_dtypes(exclude=[np.number]).columns)
print("Sayısal Olmayan Sütunlar:", sayisal_olmayanlar)

# Yalnızca sayısal özellik sütunlarını ayrı bir tabloya alıyoruz
sayisal_df = df.select_dtypes(include=[np.number])

# Her sütundaki eksik (NaN) değer sayılarını hesaplıyoruz
eksik_sayilari = df.isna().sum()
eksik_olanlar = eksik_sayilari[eksik_sayilari > 0]
print("\nEksik (NaN) Değer İçeren Sütunlar:")
print(eksik_olanlar if len(eksik_olanlar) > 0 else "Eksik değer yok.")

# Sayısal sütunlardaki +Sonsuz veya -Sonsuz (Infinity) değer sayılarını hesaplıyoruz
sonsuz_sayilari = np.isinf(sayisal_df).sum()
sonsuz_olanlar = sonsuz_sayilari[sonsuz_sayilari > 0]
print("\nSonsuz (Infinity) Değer İçeren Sütunlar:")
print(sonsuz_olanlar if len(sonsuz_olanlar) > 0 else "Sonsuz değer yok.")

# Hedef sütundaki her sınıfın kaç kez geçtiğini (sayı ve yüzde olarak) hesaplıyoruz
sinif_sayilari = df["Label"].value_counts()
sinif_yuzdeleri = df["Label"].value_counts(normalize=True) * 100

# Sınıf dağılımını okunaklı bir özet olarak ekrana yazdırıyoruz
print("\nSınıf Dağılımı (Sayı ve Yüzde):")
for sinif in sinif_sayilari.index:
    print(f"- {sinif}: {sinif_sayilari[sinif]} adet (%{sinif_yuzdeleri[sinif]:.2f})")
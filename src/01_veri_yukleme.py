# Veri tablolarını okumak ve incelemek için pandas kütüphanesini pd kısaltmasıyla içe aktarıyoruz
import pandas as pd

# Ham CSV veri setimizin proje klasörü içindeki konumunu bir metin değişkeninde tutuyoruz
dosya_yolu = "data/Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv"

# CSV dosyasını okuyup df (DataFrame) adlı tablo yapısına yüklüyoruz
df = pd.read_csv(dosya_yolu)

# Tablonun toplam satır (gözlem) ve sütun (özellik + etiket) sayısını alıyoruz
satir_sayisi, sutun_sayisi = df.shape

# Toplam satır ve sütun sayılarını terminale okunaklı şekilde yazdırıyoruz
print("Toplam Satır Sayısı (Ağ Bağlantısı / Gözlem):", satir_sayisi)
print("Toplam Sütun Sayısı (Özellikler + Etiket):", sutun_sayisi)

# İlk 5 sütunun adını liste hâlinde ekrana yazdırıyoruz
print("\nİlk 5 Sütun Adı:", list(df.columns[:5]))

# Son 3 sütunun adını (hedef etiketi görmek için) ekrana yazdırıyoruz
print("Son 3 Sütun Adı:", list(df.columns[-3:]))

# En sondaki sütunun adını hedef sütun (etiket) olarak seçiyoruz
hedef_sutun = df.columns[-1]

# Hedef sütunun tam adını tırnak içinde yazdırarak olası gizli boşlukları görünür kılıyoruz
print("\nHedef Sütun Adı (Tırnak İçinde):", repr(hedef_sutun))

# Hedef sütundaki benzersiz sınıf isimlerini (problem türümüzü görmek için) yazdırıyoruz
print("Benzersiz Sınıflar (Etiketler):", list(df[hedef_sutun].unique()))

# İlk 3 satırın sadece ilk 3 özelliğini ve hedef sütununu tablo örneği olarak gösteriyoruz
ornek_sutunlar = list(df.columns[:3]) + [hedef_sutun]
print("\nVeri Setinden İlk 3 Satır Örneği:")
print(df[ornek_sutunlar].head(3))
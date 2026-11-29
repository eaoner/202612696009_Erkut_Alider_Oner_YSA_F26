# Dosya/klasör yönetimi için os, tablo ve sayısal işlemler için pandas ve numpy içe aktarıyoruz
import os
import pandas as pd
import numpy as np

# Sınıf oranlarını koruyarak (katmanlı) bölme yapmak için train_test_split aracını içe aktarıyoruz
from sklearn.model_selection import train_test_split

# Ham veri setini okuyoruz ve sütun adlarındaki baş/son boşlukları temizliyoruz
df = pd.read_csv("data/Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv")
df.columns = df.columns.str.strip()

# Sonsuz (+inf ve -inf) değerleri standart eksik değer (NaN) biçimine dönüştürüyoruz
df = df.replace([np.inf, -np.inf], np.nan)

# Girdi özelliklerini (X) ve hedef etiketi (y) birbirinden ayırıyoruz
X = df.drop(columns=["Label"])
y = df["Label"]

# 1. AŞAMA: Veriyi %70 Eğitim (Train) ve %30 Geçici (Val + Test) olarak katmanlı bölüyoruz
X_train, X_temp, y_train, y_temp = train_test_split(
    X, y,
    test_size=0.30,
    random_state=42,
    stratify=y
)

# 2. AŞAMA: %30'luk geçici parçayı %15 Doğrulama (Val) ve %15 Kilitli Test olarak ikiye bölüyoruz
X_val, X_test, y_val, y_test = train_test_split(
    X_temp, y_temp,
    test_size=0.50,
    random_state=42,
    stratify=y_temp
)

# Çalışma verileri (Train/Val) ile kilitli Test kasası için iki ayrı klasör oluşturuyoruz
calisma_klasoru = "data/splits"
kilitli_test_klasoru = "data/locked_test"
os.makedirs(calisma_klasoru, exist_ok=True)
os.makedirs(kilitli_test_klasoru, exist_ok=True)

# Eğer önceki denemeden kalan tek parça test.csv varsa güvenlik için siliyoruz
eski_test_dosyasi = f"{calisma_klasoru}/test.csv"
if os.path.exists(eski_test_dosyasi):
    os.remove(eski_test_dosyasi)

# Eğitim ve Doğrulama setlerini çalışma klasörüne kaydediyoruz
pd.concat([X_train, y_train], axis=1).to_csv(f"{calisma_klasoru}/train.csv", index=False)
pd.concat([X_val, y_val], axis=1).to_csv(f"{calisma_klasoru}/val.csv", index=False)

# Test özelliklerini (sorular) ve test etiketlerini (cevap anahtarı) ayrı dosyalara mühürlüyoruz
X_test.to_csv(f"{kilitli_test_klasoru}/test_X.csv", index=False)
y_test.to_frame(name="Label").to_csv(f"{kilitli_test_klasoru}/test_y.csv", index=False)

# Bölünme sonuçlarını ve sınıf oranlarını ekrana yazdırıyoruz
print("Fiziksel İzolasyon Tamamlandı!")
print(f"- Eğitim Seti (data/splits/train.csv)       : {len(X_train)} satır | DDoS: %{(y_train == 'DDoS').mean()*100:.2f}")
print(f"- Doğrulama Seti (data/splits/val.csv)      : {len(X_val)} satır | DDoS: %{(y_val == 'DDoS').mean()*100:.2f}")
print(f"- Kilitli Test X (data/locked_test/test_X)  : {len(X_test)} satır | (Etiketler ayrıldı)")
print(f"- Kilitli Test y (data/locked_test/test_y)  : {len(y_test)} satır | DDoS: %{(y_test == 'DDoS').mean()*100:.2f}")
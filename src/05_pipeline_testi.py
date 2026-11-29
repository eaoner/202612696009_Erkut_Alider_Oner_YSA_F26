# Veri tabloları ve sayısal kontroller için pandas ve numpy içe aktarıyoruz
import pandas as pd
import numpy as np

# Ön işleme adımlarını tek bir güvenli hatta toplamak için Pipeline ve araçlarını içe aktarıyoruz
from sklearn.pipeline import Pipeline
from sklearn.feature_selection import VarianceThreshold
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler

# Yalnızca çalışma klasöründeki Eğitim (train) ve Doğrulama (val) dosyalarını okuyoruz
# (Kilitli test kasasına bu aşamada kesinlikle dokunulmuyor)
train_df = pd.read_csv("data/splits/train.csv")
val_df = pd.read_csv("data/splits/val.csv")

# Eğitim ve doğrulama verilerinde girdi özelliklerini (X) ve etiketleri (y) ayırıyoruz
X_train = train_df.drop(columns=["Label"])
y_train = train_df["Label"]

X_val = val_df.drop(columns=["Label"])
y_val = val_df["Label"]

# 3 aşamalı güvenli ön işleme hattımızı (Pipeline) tanımlıyoruz:
# 1. sabit_temizle : Tüm satırlarda hep aynı değeri alan 10 sabit sütunu çıkarır
# 2. eksik_doldur  : Boş (NaN) hücreleri eğitim sütununun ortanca (medyan) değeriyle doldurur
# 3. olcekle       : Tüm özellikleri aynı sayısal ölçeğe (ortalama=0, standart sapma=1) getirir
on_isleme_hatti = Pipeline(steps=[
    ("sabit_temizle", VarianceThreshold(threshold=0.0)),
    ("eksik_doldur", SimpleImputer(strategy="median")),
    ("olcekle", StandardScaler())
])

# KRİTİK KURAL: Öğrenme (.fit) işlemini YALNIZCA Eğitim (X_train) verisi üzerinde yapıyoruz
on_isleme_hatti.fit(X_train)

# Öğrenilen kuralları kullanarak hem Eğitim hem Doğrulama verisini dönüştürüyoruz (.transform)
X_train_hazir = on_isleme_hatti.transform(X_train)
X_val_hazir = on_isleme_hatti.transform(X_val)

# Dönüşüm sonrası satır/sütun boyutlarını ve bozuk değer kalıp kalmadığını kontrol ediyoruz
print("Pipeline Ön İşleme Başarıyla Tamamlandı!")
print(f"- Eğitim Seti Boyutu (Önce -> Sonra)   : {X_train.shape} -> {X_train_hazir.shape}")
print(f"- Doğrulama Seti Boyutu (Önce -> Sonra): {X_val.shape} -> {X_val_hazir.shape}")
print(f"- Eğitim Setinde Kalan NaN / Inf       : {np.isnan(X_train_hazir).sum()} / {np.isinf(X_train_hazir).sum()}")
print(f"- Doğrulama Setinde Kalan NaN / Inf    : {np.isnan(X_val_hazir).sum()} / {np.isinf(X_val_hazir).sum()}")
print(f"- Eğitim Seti Yeni Ortalama / Std Sapma: {X_train_hazir.mean():.4f} / {X_train_hazir.std():.4f}")
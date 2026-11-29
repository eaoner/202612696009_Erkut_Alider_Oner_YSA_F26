# Tablo işlemleri için pandas ve sayısal hesaplamalar için numpy kütüphanesini içe aktarıyoruz
import pandas as pd
import numpy as np

# Pipeline ve Random Forest araçlarını içe aktarıyoruz
from sklearn.pipeline import Pipeline
from sklearn.feature_selection import VarianceThreshold
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import f1_score

# Eğitim ve Doğrulama setlerini okuyoruz
train_df = pd.read_csv("data/splits/train.csv")
val_df = pd.read_csv("data/splits/val.csv")

X_train = train_df.drop(columns=["Label"])
y_train = (train_df["Label"] == "DDoS").astype(int)

X_val = val_df.drop(columns=["Label"])
y_val = (val_df["Label"] == "DDoS").astype(int)

# 1. KONTROL: Girdi özellikleri (X) içinde hedef sütun ("Label") kalmış mı?
print("1. Girdi X içinde 'Label' sütunu var mı?:", "Label" in X_train.columns)

# 2. KONTROL: Eğitim setindeki satırların birebir kopyaları Doğrulama setine düşmüş mü?
train_parmak_izi = set(pd.util.hash_pandas_object(X_train, index=False))
val_parmak_izi = pd.util.hash_pandas_object(X_val, index=False)

cakisan_maske = val_parmak_izi.isin(train_parmak_izi)
benzersiz_maske = ~cakisan_maske

print(f"2. Doğrulama setindeki toplam satır: {len(X_val)}")
print(f"   - Eğitim setiyle birebir aynı (duplicate) satır sayısı: {cakisan_maske.sum()}")
print(f"   - Daha önce hiç görülmemiş benzersiz satır sayısı     : {benzersiz_maske.sum()}")

# 3. KONTROL: Modeli eğitip hem tüm val setinde hem de SADECE benzersiz satırlarda test ediyoruz
rf_pipeline = Pipeline(steps=[
    ("sabit_temizle", VarianceThreshold(threshold=0.0)),
    ("eksik_doldur", SimpleImputer(strategy="median")),
    ("olcekle", StandardScaler()),
    ("siniflandirici", RandomForestClassifier(n_estimators=100, random_state=42, n_jobs=-1))
])
rf_pipeline.fit(X_train, y_train)

tum_tahminler = rf_pipeline.predict(X_val)
f1_tum = f1_score(y_val, tum_tahminler)
f1_benzersiz = f1_score(y_val[benzersiz_maske], tum_tahminler[benzersiz_maske])

print(f"\n3. Random Forest F1-Skoru (Tüm Val Seti)            : {f1_tum:.4f}")
print(f"   Random Forest F1-Skoru (Sadece Benzersiz Satırlar): {f1_benzersiz:.4f}")

# 4. KONTROL: Modelin DDoS ile BENIGN'i ayırırken en çok güvendiği ilk 5 ağ özelliği hangileri?
secilen_sutunlar = X_train.columns[rf_pipeline.named_steps["sabit_temizle"].get_support()]
onem_skorlari = rf_pipeline.named_steps["siniflandirici"].feature_importances_

onem_df = pd.DataFrame({
    "Ozellik": secilen_sutunlar,
    "Onem_Orani": onem_skorlari
}).sort_values(by="Onem_Orani", ascending=False)

print("\n4. Modelin Karar Verirken En Çok Kullandığı İlk 5 Ağ Özelliği:")
print(onem_df.head(5).to_string(index=False, float_format=lambda x: f"{x:.4f}"))
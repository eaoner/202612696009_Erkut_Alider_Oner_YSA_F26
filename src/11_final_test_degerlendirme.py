# Klasör, süre, JSON kayıt ve model dondurma (joblib) kütüphanelerini içe aktarıyoruz
import os
import time
import json
import joblib
import pandas as pd

# Sızıntısız ön işleme Pipeline bileşenlerini içe aktarıyoruz
from sklearn.pipeline import Pipeline
from sklearn.feature_selection import VarianceThreshold
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler

# 5 final model ailesini içe aktarıyoruz
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import GaussianNB
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.neural_network import MLPClassifier

# DİKKAT: Bu dosyada kilitli test kasasına (data/locked_test) KESİNLİKLE dokunulmuyor!
# Yalnızca Eğitim (train.csv) verisini okuyoruz
train_df = pd.read_csv("data/splits/train.csv")
X_train = train_df.drop(columns=["Label"])
y_train = (train_df["Label"] == "DDoS").astype(int)

# Eğitilecek 5 model ailesini ve diske kaydedilecek dosya adlarını tanımlıyoruz
modeller = {
    "Logistic Regression": ("logistic_regression.joblib", LogisticRegression(max_iter=1000, random_state=42)),
    "Gaussian Naive Bayes": ("gaussian_nb.joblib", GaussianNB()),
    "Decision Tree": ("decision_tree.joblib", DecisionTreeClassifier(random_state=42)),
    "Random Forest": ("random_forest.joblib", RandomForestClassifier(n_estimators=100, random_state=42, n_jobs=-1)),
    "ANN-3 (64-32 | Tanh)": ("ann_3.joblib", MLPClassifier(
        hidden_layer_sizes=(64, 32), activation="tanh", alpha=0.001,
        max_iter=50, early_stopping=True, validation_fraction=0.1, random_state=42
    ))
}

# Eğitilmiş modelleri saklayacağımız klasörü oluşturuyoruz
os.makedirs("models", exist_ok=True)
egitim_sureleri = {}

print("1. ODA: Kilitli test kasası KAPALI. 5 model yalnızca train.csv ile eğitilip mühürleniyor...\n")

for model_adi, (dosya_adi, algoritma) in modeller.items():
    tam_pipeline = Pipeline(steps=[
        ("sabit_temizle", VarianceThreshold(threshold=0.0)),
        ("eksik_doldur", SimpleImputer(strategy="median")),
        ("olcekle", StandardScaler()),
        ("siniflandirici", algoritma)
    ])
    
    # Modeli yalnızca eğitim verisiyle eğitiyoruz
    baslangic = time.time()
    tam_pipeline.fit(X_train, y_train)
    sure = time.time() - baslangic
    egitim_sureleri[model_adi] = sure
    
    # Eğitimi biten modeli dondurulmuş dosya olarak diske kaydediyoruz
    kayit_yolu = os.path.join("models", dosya_adi)
    joblib.dump(tam_pipeline, kayit_yolu)
    print(f"- {model_adi:22s} eğitildi ({sure:6.4f} sn) -> Mühürlendi: {kayit_yolu}")

# Eğitim sürelerini de sınav salonunda Tablo 3'e eklemek üzere kaydediyoruz
with open("models/egitim_sureleri.json", "w", encoding="utf-8") as f:
    json.dump(egitim_sureleri, f, indent=2)

print("\nTüm modeller eğitimini tamamladı ve diske mühürlendi. Artık Sınav Salonuna geçilebilir!")
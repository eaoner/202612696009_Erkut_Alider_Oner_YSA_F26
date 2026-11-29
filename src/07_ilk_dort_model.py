# Eğitim sürelerini ölçmek için time, tablo işlemleri için pandas kütüphanesini içe aktarıyoruz
import time
import pandas as pd

# Güvenli ön işleme hattımızı kurmak için Pipeline ve ön işleme araçlarını içe aktarıyoruz
from sklearn.pipeline import Pipeline
from sklearn.feature_selection import VarianceThreshold
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler

# Ödevde istenen ilk 4 farklı algoritma ailesini içe aktarıyoruz
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import GaussianNB
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier

# Dengesiz veri setine uygun sınıflandırma başarı metriklerini içe aktarıyoruz
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score

# Yalnızca Eğitim (train) ve Doğrulama (val) dosyalarını okuyoruz (Kilitli test kasası kapalı kalır)
train_df = pd.read_csv("data/splits/train.csv")
val_df = pd.read_csv("data/splits/val.csv")

# Özellik matrislerini (X) ayırıyoruz
X_train = train_df.drop(columns=["Label"])
X_val = val_df.drop(columns=["Label"])

# Hedef etiketleri sayısal ikili biçime çeviriyoruz: DDoS (Saldırı) = 1, BENIGN (Normal) = 0
y_train = (train_df["Label"] == "DDoS").astype(int)
y_val = (val_df["Label"] == "DDoS").astype(int)

# Yarıştıracağımız ilk 4 farklı algoritma ailesini bir sözlük yapısında tanımlıyoruz
modeller = {
    "Logistic Regression": LogisticRegression(max_iter=1000, random_state=42),
    "Gaussian Naive Bayes": GaussianNB(),
    "Decision Tree": DecisionTreeClassifier(random_state=42),
    "Random Forest": RandomForestClassifier(n_estimators=100, random_state=42, n_jobs=-1)
}

# Sonuçları düzenli bir tabloda toplamak için boş bir liste oluşturuyoruz
sonuclar = []

print("İlk 4 algoritma ailesi aynı Pipeline ile eğitiliyor, lütfen bekleyin...\n")

# Her bir modeli aynı ön işleme Pipeline'ı içine yerleştirip sırayla eğitiyor ve ölçüyoruz
for model_adi, algoritma in modeller.items():
    # Tüm modeller için birebir aynı 3 adımlı ön işleme + model Pipeline'ını kuruyoruz
    tam_pipeline = Pipeline(steps=[
        ("sabit_temizle", VarianceThreshold(threshold=0.0)),
        ("eksik_doldur", SimpleImputer(strategy="median")),
        ("olcekle", StandardScaler()),
        ("siniflandirici", algoritma)
    ])
    
    # Eğitim süresini başlatıyor ve modeli YALNIZCA Eğitim (X_train, y_train) verisiyle eğitiyoruz
    baslangic = time.time()
    tam_pipeline.fit(X_train, y_train)
    egitim_suresi = time.time() - baslangic
    
    # Eğitilen modelle Doğrulama (X_val) seti üzerinde sınıf tahmini ve saldırı olasılığı üretiyoruz
    y_tahmin = tam_pipeline.predict(X_val)
    y_olasilik = tam_pipeline.predict_proba(X_val)[:, 1]
    
    # 5 zorunlu sınıflandırma metriğini gerçek doğrulama etiketleriyle (y_val) karşılaştırarak hesaplıyoruz
    sonuclar.append({
        "Model": model_adi,
        "Accuracy": accuracy_score(y_val, y_tahmin),
        "Precision": precision_score(y_val, y_tahmin),
        "Recall": recall_score(y_val, y_tahmin),
        "F1-Score": f1_score(y_val, y_tahmin),
        "ROC-AUC": roc_auc_score(y_val, y_olasilik),
        "Sure (sn)": egitim_suresi
    })

# Tüm sonuçları DataFrame tablosuna dönüştürüp 4 ondalık basamakla ekrana yazdırıyoruz
sonuc_df = pd.DataFrame(sonuclar)
print("=== DOĞRULAMA SETİ (val.csv) - İLK 4 ALGORİTMA KARŞILAŞTIRMASI ===")
print(sonuc_df.to_string(index=False, float_format=lambda x: f"{x:.4f}"))
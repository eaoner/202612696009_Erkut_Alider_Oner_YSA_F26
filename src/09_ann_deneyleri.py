# Eğitim sürelerini ve tablo/sayısal verileri işlemek için gerekli kütüphaneleri içe aktarıyoruz
import time
import pandas as pd

# Güvenli ön işleme hattımız için Pipeline ve araçlarını içe aktarıyoruz
from sklearn.pipeline import Pipeline
from sklearn.feature_selection import VarianceThreshold
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler

# Yapay Sinir Ağı (Multi-Layer Perceptron) sınıflandırıcısını içe aktarıyoruz
from sklearn.neural_network import MLPClassifier

# Değerlendirme metriklerini içe aktarıyoruz
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score

# Yalnızca Eğitim (train) ve Doğrulama (val) dosyalarını okuyoruz (Kilitli test kasası kapalı)
train_df = pd.read_csv("data/splits/train.csv")
val_df = pd.read_csv("data/splits/val.csv")

X_train = train_df.drop(columns=["Label"])
y_train = (train_df["Label"] == "DDoS").astype(int)

X_val = val_df.drop(columns=["Label"])
y_val = (val_df["Label"] == "DDoS").astype(int)

# Ödev şartı gereği 3 farklı Yapay Sinir Ağı (ANN) mimarisi ve hiperparametre kurgusu tanımlıyoruz
ann_deneyleri = {
    "ANN-1 (64 | ReLU | alpha=0.0001)": MLPClassifier(
        hidden_layer_sizes=(64,),
        activation="relu",
        alpha=0.0001,
        max_iter=50,
        early_stopping=True,
        validation_fraction=0.1,
        random_state=42
    ),
    "ANN-2 (128-64 | ReLU | alpha=0.0001)": MLPClassifier(
        hidden_layer_sizes=(128, 64),
        activation="relu",
        alpha=0.0001,
        max_iter=50,
        early_stopping=True,
        validation_fraction=0.1,
        random_state=42
    ),
    "ANN-3 (64-32 | Tanh | alpha=0.001)": MLPClassifier(
        hidden_layer_sizes=(64, 32),
        activation="tanh",
        alpha=0.001,
        max_iter=50,
        early_stopping=True,
        validation_fraction=0.1,
        random_state=42
    )
}

sonuclar = []
print("3 farklı Yapay Sinir Ağı (ANN) mimarisi eğitiliyor, lütfen bekleyin...\n")

# Her bir ANN mimarisini aynı sızıntısız Pipeline içinde eğitip doğrulama setinde ölçüyoruz
for model_adi, ann_modeli in ann_deneyleri.items():
    tam_pipeline = Pipeline(steps=[
        ("sabit_temizle", VarianceThreshold(threshold=0.0)),
        ("eksik_doldur", SimpleImputer(strategy="median")),
        ("olcekle", StandardScaler()),
        ("siniflandirici", ann_modeli)
    ])
    
    baslangic = time.time()
    tam_pipeline.fit(X_train, y_train)
    egitim_suresi = time.time() - baslangic
    
    # Eğitilen ANN içindeki gerçek epoch sayısını ve en iyi iç doğrulama skorunu alıyoruz
    egitilen_ann = tam_pipeline.named_steps["siniflandirici"]
    epoch_sayisi = egitilen_ann.n_iter_
    
    # Doğrulama seti (val.csv) üzerinde tahminleri ve olasılıkları hesaplıyoruz
    y_tahmin = tam_pipeline.predict(X_val)
    y_olasilik = tam_pipeline.predict_proba(X_val)[:, 1]
    
    sonuclar.append({
        "ANN Mimarisi": model_adi,
        "Accuracy": accuracy_score(y_val, y_tahmin),
        "Precision": precision_score(y_val, y_tahmin),
        "Recall": recall_score(y_val, y_tahmin),
        "F1-Score": f1_score(y_val, y_tahmin),
        "ROC-AUC": roc_auc_score(y_val, y_olasilik),
        "Epoch": epoch_sayisi,
        "Sure (sn)": egitim_suresi
    })

# Sonuç tablosunu (Tablo 2 verileri) ekrana yazdırıyoruz
ann_sonuc_df = pd.DataFrame(sonuclar)
print("=== DOĞRULAMA SETİ (val.csv) - 3 FARKLI ANN MİMARİSİ KARŞILAŞTIRMASI ===")
print(ann_sonuc_df.to_string(index=False, float_format=lambda x: f"{x:.4f}"))
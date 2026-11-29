# Süre, JSON, model yükleme (joblib) ve 600 DPI grafik kütüphanelerini içe aktarıyoruz
import time
import json
import joblib
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Değerlendirme metrikleri, karmaşıklık matrisi ve ROC araçlarını içe aktarıyoruz
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score,
    f1_score, roc_auc_score, confusion_matrix, roc_curve
)

# DİKKAT: Bu dosyada .fit() komutu YOKTUR! Eğitim verisi (train.csv) bile yüklenmez.
# Kilitli test kasasını ilk ve son kez açıyoruz
X_test = pd.read_csv("data/locked_test/test_X.csv")
y_test = (pd.read_csv("data/locked_test/test_y.csv")["Label"] == "DDoS").astype(int)

# 1. Odada kaydedilen eğitim sürelerini okuyoruz
with open("models/egitim_sureleri.json", "r", encoding="utf-8") as f:
    egitim_sureleri = json.load(f)

# Mühürlü model dosyalarının listesi
muhurlu_modeller = {
    "Logistic Regression": "models/logistic_regression.joblib",
    "Gaussian Naive Bayes": "models/gaussian_nb.joblib",
    "Decision Tree": "models/decision_tree.joblib",
    "Random Forest": "models/random_forest.joblib",
    "ANN-3 (64-32 | Tanh)": "models/ann_3.joblib"
}

test_sonuclari = []
matrisler = {}
roc_verileri = {}

print("2. ODA (SINAV SALONU): Mühürlü modeller yükleniyor ve kilitli test verisi tahmin ediliyor...\n")

for model_adi, dosya_yolu in muhurlu_modeller.items():
    # Daha önce eğitilmiş ve mühürlenmiş modeli diskten yüklüyoruz
    hazir_pipeline = joblib.load(dosya_yolu)
    
    # Sadece tahmin (.predict / .predict_proba) süresini ölçüyoruz
    t0 = time.time()
    y_tahmin = hazir_pipeline.predict(X_test)
    test_suresi = time.time() - t0
    y_olasilik = hazir_pipeline.predict_proba(X_test)[:, 1]
    
    cm = confusion_matrix(y_test, y_tahmin)
    matrisler[model_adi] = cm
    
    fpr, tpr, _ = roc_curve(y_test, y_olasilik)
    auc_skoru = roc_auc_score(y_test, y_olasilik)
    roc_verileri[model_adi] = (fpr, tpr, auc_skoru)
    
    test_sonuclari.append({
        "Model": model_adi,
        "Accuracy": accuracy_score(y_test, y_tahmin),
        "Precision": precision_score(y_test, y_tahmin),
        "Recall": recall_score(y_test, y_tahmin),
        "F1-Score": f1_score(y_test, y_tahmin),
        "ROC-AUC": auc_skoru,
        "Egitim (sn)": egitim_sureleri[model_adi],
        "Test (sn)": test_suresi
    })

# Kesin Tablo 3 sonuçlarını ekrana yazdırıyoruz
tablo3_df = pd.DataFrame(test_sonuclari)
print("=== KİLİTLİ TEST SETİ (33.862 Satır) KESİN FİNAL SONUÇLARI (TABLO 3) ===")
print(tablo3_df.to_string(index=False, float_format=lambda x: f"{x:.4f}"))

print("\n=== KARMAŞIKLIK MATRİSİ HATA ANALİZİ ===")
for model_adi, cm in matrisler.items():
    tn, fp, fn, tp = cm.ravel()
    print(f"- {model_adi:22s} -> TN: {tn:5d} | FP (Yanlış Alarm): {fp:3d} | FN (Kaçan Saldırı): {fn:3d} | TP: {tp:5d}")

# --- ŞEKİL 4: KARMAŞIKLIK MATRİSLERİ (600 DPI) ---
plt.rcParams["font.family"] = "serif"
plt.rcParams["font.serif"] = ["Times New Roman"]
plt.rcParams["mathtext.fontset"] = "stix"

fig, axes = plt.subplots(2, 3, figsize=(13, 8))
axes_duz = axes.flatten()
sinif_etiketleri = ["BENIGN (0)", "DDoS (1)"]

for idx, (model_adi, cm) in enumerate(matrisler.items()):
    ax = axes_duz[idx]
    sns.heatmap(
        cm, annot=True, fmt="d", cmap="Blues", cbar=False, ax=ax,
        xticklabels=sinif_etiketleri, yticklabels=sinif_etiketleri,
        annot_kws={"size": 11, "weight": "bold"}
    )
    ax.set_title(model_adi, fontsize=11, fontweight="bold", pad=8)
    ax.set_xlabel("Tahmin Edilen Sınıf", fontsize=9.5)
    ax.set_ylabel("Gerçek Sınıf", fontsize=9.5)

axes_duz[5].axis("off")
fig.suptitle("Kilitli Test Kümesi (33.862 Akış) Karmaşıklık Matrisleri", fontsize=14, fontweight="bold", y=1.01)
plt.tight_layout()
plt.savefig("outputs/sekil4_karmasiklik_matrisleri.png", dpi=600, bbox_inches="tight")
plt.close()

# --- ŞEKİL 5: ROC EĞRİLERİ (600 DPI) ---
fig, ax = plt.subplots(figsize=(8, 6))
renkler = ["#718096", "#D69E2E", "#319795", "#2F855A", "#C53030"]
ax_yakin = ax.inset_axes([0.38, 0.16, 0.56, 0.52])

for (model_adi, (fpr, tpr, auc_skoru)), renk in zip(roc_verileri.items(), renkler):
    kalinlik = 2.4 if "ANN-3" in model_adi else 1.7
    ax.plot(fpr, tpr, color=renk, lw=kalinlik, label=f"{model_adi} (AUC = {auc_skoru:.4f})")
    ax_yakin.plot(fpr, tpr, color=renk, lw=kalinlik)

ax.plot([0, 1], [0, 1], color="#A0AEC0", linestyle="--", lw=1.2, label="Rastgele Tahmin (AUC = 0.5000)")
ax.set_title("Kilitli Test Kümesi ROC Eğrileri ve AUC Karşılaştırması", fontsize=12.5, fontweight="bold", pad=12)
ax.set_xlabel("Yanlış Pozitif Oranı (False Positive Rate - FPR)", fontsize=10.5)
ax.set_ylabel("Doğru Pozitif Oranı (True Positive Rate - Recall)", fontsize=10.5)
ax.grid(True, linestyle="--", alpha=0.45)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
ax.legend(loc="lower right", fontsize=8.3, frameon=True)

ax_yakin.set_xlim(-0.002, 0.04)
ax_yakin.set_ylim(0.985, 1.0005)
ax_yakin.set_title("Sol Üst Köşe Yakınlaştırma (0.985 - 1.000)", fontsize=8.5, fontweight="bold")
ax_yakin.grid(True, linestyle=":", alpha=0.6)
ax.indicate_inset_zoom(ax_yakin, edgecolor="#4A5568", alpha=0.6)

plt.tight_layout()
plt.savefig("outputs/sekil5_roc_egrileri.png", dpi=600, bbox_inches="tight")
plt.close()

print("\nŞekil 4 ve Şekil 5 (600 DPI) başarıyla outputs klasörüne kaydedildi!")
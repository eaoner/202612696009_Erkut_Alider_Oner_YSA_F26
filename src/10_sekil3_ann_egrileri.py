# Veri işleme ve 600 DPI grafik çizimi için gerekli kütüphaneleri içe aktarıyoruz
import pandas as pd
import matplotlib.pyplot as plt

# Güvenli ön işleme hattımızı ve Yapay Sinir Ağı sınıflandırıcısını içe aktarıyoruz
from sklearn.pipeline import Pipeline
from sklearn.feature_selection import VarianceThreshold
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.neural_network import MLPClassifier

# Yalnızca Eğitim (train) setini okuyoruz (Kilitli test kasası hâlâ kapalı)
train_df = pd.read_csv("data/splits/train.csv")
X_train = train_df.drop(columns=["Label"])
y_train = (train_df["Label"] == "DDoS").astype(int)

# Bir önceki adımdaki 3 ANN mimarisini birebir aynı ayarlarla tanımlıyoruz
ann_modelleri = {
    "ANN-1 (64 | ReLU | alpha=0.0001)": MLPClassifier(
        hidden_layer_sizes=(64,), activation="relu", alpha=0.0001,
        max_iter=50, early_stopping=True, validation_fraction=0.1, random_state=42
    ),
    "ANN-2 (128-64 | ReLU | alpha=0.0001)": MLPClassifier(
        hidden_layer_sizes=(128, 64), activation="relu", alpha=0.0001,
        max_iter=50, early_stopping=True, validation_fraction=0.1, random_state=42
    ),
    "ANN-3 (64-32 | Tanh | alpha=0.001)": MLPClassifier(
        hidden_layer_sizes=(64, 32), activation="tanh", alpha=0.001,
        max_iter=50, early_stopping=True, validation_fraction=0.1, random_state=42
    )
}

# Yan yana iki grafikten oluşan geniş bir akademik çizim alanı oluşturuyoruz
plt.rcParams["font.family"] = "serif"
plt.rcParams["font.serif"] = ["Times New Roman"]
plt.rcParams["mathtext.fontset"] = "stix"

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.8))
renkler = ["#2B6CB0", "#2F855A", "#C53030"]

print("ANN öğrenme eğrileri hesaplanıyor ve çiziliyor...\n")

# Her mimariyi eğitip eğitim kaybı (loss) ve iç doğrulama eğrilerini çiziyoruz
for (etiket, model), renk in zip(ann_modelleri.items(), renkler):
    tam_pipeline = Pipeline(steps=[
        ("sabit_temizle", VarianceThreshold(threshold=0.0)),
        ("eksik_doldur", SimpleImputer(strategy="median")),
        ("olcekle", StandardScaler()),
        ("siniflandirici", model)
    ])
    tam_pipeline.fit(X_train, y_train)
    
    egitilen_ann = tam_pipeline.named_steps["siniflandirici"]
    kayip_egrisi = egitilen_ann.loss_curve_
    dogrulama_egrisi = egitilen_ann.validation_scores_
    epoch_ekseni = range(1, len(kayip_egrisi) + 1)
    
    # Sol grafik: Eğitim kaybının (hatanın) epoch ilerledikçe düşüşü
    ax1.plot(epoch_ekseni, kayip_egrisi, marker="o", markersize=3.5, linewidth=1.8, color=renk, label=etiket)
    
    # Sağ grafik: İç doğrulama doğruluğunun epoch ilerledikçe yükselişi
    ax2.plot(epoch_ekseni, dogrulama_egrisi, marker="s", markersize=3.5, linewidth=1.8, color=renk, label=etiket)
    
    print(f"- {etiket}: İlk Kayıp={kayip_egrisi[0]:.4f} -> Son Kayıp={kayip_egrisi[-1]:.4f} | En İyi İç Doğrulama={max(dogrulama_egrisi):.4f}")

# Sol grafik başlık ve eksen düzenlemeleri
ax1.set_title("Eğitim Kaybı (Training Loss) Eğrisi", fontsize=11.5, fontweight="bold")
ax1.set_xlabel("Epoch (Eğitim Turu)", fontsize=10.5)
ax1.set_ylabel("Kayıp Değeri (Log-Loss)", fontsize=10.5)
ax1.grid(True, linestyle="--", alpha=0.5)
ax1.spines["top"].set_visible(False)
ax1.spines["right"].set_visible(False)

# Sağ grafik başlık ve eksen düzenlemeleri
ax2.set_title("İç Doğrulama Başarımı (Validation Score) Eğrisi", fontsize=11.5, fontweight="bold")
ax2.set_xlabel("Epoch (Eğitim Turu)", fontsize=10.5)
ax2.set_ylabel("Doğruluk (Accuracy)", fontsize=10.5)
ax2.grid(True, linestyle="--", alpha=0.5)
ax2.spines["top"].set_visible(False)
ax2.spines["right"].set_visible(False)
ax2.legend(loc="lower right", fontsize=8.8, frameon=True)

# Tüm şeklin ana başlığını ekleyip 600 DPI çözünürlükte outputs klasörüne kaydediyoruz
fig.suptitle("Yapay Sinir Ağı (ANN) Mimarilerinin Eğitim ve Yakınsama Süreci", fontsize=13, fontweight="bold", y=1.02)
plt.tight_layout()

grafik_yolu = "outputs/sekil3_ann_egitim_egrileri.png"
plt.savefig(grafik_yolu, dpi=600, bbox_inches="tight")
plt.close()

print("\nŞekil 3 başarıyla kaydedildi:", grafik_yolu)
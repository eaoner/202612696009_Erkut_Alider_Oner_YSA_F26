# Grafik ve şekil çizimi için matplotlib kütüphanesini içe aktarıyoruz
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

# 600 DPI akademik baskıya uygun genişlikte temiz bir çizim tuvali oluşturuyoruz
plt.rcParams["font.family"] = "serif"
plt.rcParams["font.serif"] = ["Times New Roman"]
plt.rcParams["mathtext.fontset"] = "stix"

fig, ax = plt.subplots(figsize=(11, 6.6))
ax.set_xlim(0, 11)
ax.set_ylim(0, 6.6)
ax.axis("off")

# Kutuları standart ve estetik biçimde çizmek için yardımcı bir fonksiyon tanımlıyoruz
def kutu_ciz(ax, x, y, genislik, yukseklik, baslik, alt_metin, dolgu_rengi, kenar_rengi, kesikli=False):
    cizgi_stili = "--" if kesikli else "-"
    kutu = FancyBboxPatch(
        (x, y), genislik, yukseklik,
        boxstyle="round,pad=0.06,rounding_size=0.12",
        facecolor=dolgu_rengi,
        edgecolor=kenar_rengi,
        linewidth=1.8,
        linestyle=cizgi_stili
    )
    ax.add_patch(kutu)
    # Kutu içine ana başlığı ve alt açıklamayı ortalayarak yazıyoruz
    ax.text(x + genislik / 2, y + yukseklik * 0.65, baslik,
            ha="center", va="center", fontsize=10, fontweight="bold", color="#1A202C")
    ax.text(x + genislik / 2, y + yukseklik * 0.28, alt_metin,
            ha="center", va="center", fontsize=8.8, color="#2D3748")

# İki nokta arasına temiz yön oku çizmek için yardımcı bir fonksiyon tanımlıyoruz
def ok_ciz(ax, x1, y1, x2, y2, renk="#4A5568", kesikli=False):
    cizgi_stili = "--" if kesikli else "-"
    ax.annotate(
        "", xy=(x2, y2), xytext=(x1, y1),
        arrowprops=dict(arrowstyle="->", color=renk, lw=1.8, linestyle=cizgi_stili)
    )

# Diyagramın en üstüne ana başlığı yerleştiriyoruz
ax.text(5.5, 6.38, "Veri Sızıntısını Önleyen Fiziksel İzolasyon ve Ön İşleme Mimarisi",
        ha="center", va="center", fontsize=13, fontweight="bold", color="#1A202C")

# 1. KATMAN: Ham Veri Seti kutusunu en üste çiziyoruz
kutu_ciz(ax, 3.3, 5.25, 4.4, 0.82,
         "Ham Veri Seti (CIC-IDS2017)",
         "225.745 Ağ Akışı × 78 Sayısal Özellik (+1 Label)",
         "#EDF2F7", "#4A5568")

# Ham veriden üç fiziksel alt kümeye inen katmanlı bölme oklarını çiziyoruz
ok_ciz(ax, 5.5, 5.20, 1.85, 4.62)
ok_ciz(ax, 5.5, 5.20, 5.50, 4.62)
ok_ciz(ax, 5.5, 5.20, 9.15, 4.62)
ax.text(5.5, 4.92, "Katmanlı Bölme (Stratified Split - Sınıf Oranları Korunur)",
        ha="center", va="center", fontsize=8.5, style="italic", color="#4A5568",
        bbox=dict(boxstyle="round,pad=0.15", facecolor="white", edgecolor="none"))

# 2. KATMAN: Fiziksel olarak ayrılmış Eğitim, Doğrulama ve Kilitli Test kutularını çiziyoruz
kutu_ciz(ax, 0.3, 3.65, 3.1, 0.90,
         "Eğitim Seti (train.csv - %70)",
         "158.021 Satır | DDoS: %56,71",
         "#EBF8FF", "#2B6CB0")

kutu_ciz(ax, 3.95, 3.65, 3.1, 0.90,
         "Doğrulama Seti (val.csv - %15)",
         "33.862 Satır | DDoS: %56,71",
         "#F0FFF4", "#2F855A")

kutu_ciz(ax, 7.6, 3.65, 3.1, 0.90,
         "Kilitli Test Kasası (%15)",
         "test_X.csv & test_y.csv (33.862 Satır)",
         "#FFF5F5", "#C53030", kesikli=True)

# 3. KATMAN: Scikit-learn Pipeline dış çerçevesini çiziyoruz
pipeline_cerceve = FancyBboxPatch(
    (0.3, 1.45), 10.4, 1.55,
    boxstyle="round,pad=0.05,rounding_size=0.12",
    facecolor="#F7FAFC", edgecolor="#2D3748", linewidth=1.6, linestyle="--"
)
ax.add_patch(pipeline_cerceve)
ax.text(0.5, 2.84, "Scikit-learn Pipeline (Kurallar YALNIZCA Eğitim Setinden Öğrenilir)",
        ha="left", va="center", fontsize=9.5, fontweight="bold", color="#2D3748")

# Üst katmandan Pipeline içine giren okları ve veri sızıntısı duvarını çiziyoruz
ok_ciz(ax, 1.85, 3.60, 1.85, 3.05, renk="#2B6CB0")
ax.text(1.75, 3.33, ".fit(X_train) + .transform()", ha="right", va="center",
        fontsize=8.5, fontweight="bold", color="#2B6CB0")

ok_ciz(ax, 5.50, 3.60, 5.50, 3.05, renk="#2F855A")
ax.text(5.62, 3.33, "Yalnızca .transform()", ha="left", va="center",
        fontsize=8.5, fontweight="bold", color="#2F855A")

ax.text(9.15, 3.33, "Faz 6'ya Kadar Kapalı\n(Sızıntı = 0)", ha="center", va="center",
        fontsize=8.3, fontweight="bold", color="#C53030",
        bbox=dict(boxstyle="round,pad=0.2", facecolor="#FFF5F5", edgecolor="#C53030", lw=1))

# Pipeline içindeki 3 ardışık ön işleme adımını çiziyoruz
kutu_ciz(ax, 0.55, 1.60, 2.95, 0.95,
         "1. VarianceThreshold(0.0)",
         "10 Sabit Sütun Atılır (78 → 68)",
         "white", "#4A5568")

kutu_ciz(ax, 4.02, 1.60, 2.95, 0.95,
         "2. SimpleImputer('median')",
         "34 Bozuk Satır Medyanla Doldurulur",
         "white", "#4A5568")

kutu_ciz(ax, 7.50, 1.60, 2.95, 0.95,
         "3. StandardScaler()",
         "Ölçek Eşitleme (Ort=0, Std=1)",
         "white", "#4A5568")

# Pipeline adımları arasındaki yatay geçiş oklarını çiziyoruz
ok_ciz(ax, 3.55, 2.075, 3.98, 2.075)
ok_ciz(ax, 7.02, 2.075, 7.45, 2.075)

# 4. KATMAN: Pipeline çıkışından modellere giden son kutuyu çiziyoruz
ok_ciz(ax, 5.50, 1.40, 5.50, 1.02, renk="#553C9A")
kutu_ciz(ax, 2.1, 0.15, 6.8, 0.82,
         "Temiz ve Ölçeklenmiş Özellik Matrisi (68 Aktif Öznitelik)",
         "5 Farklı Algoritma Ailesi İçin Adil ve Standart Giriş Verisi",
         "#FAF5FF", "#553C9A")

# Şekil 2'yi 600 DPI çözünürlükte outputs klasörüne kaydediyoruz
grafik_yolu = "outputs/sekil2_pipeline_mimarisi.png"
plt.savefig(grafik_yolu, dpi=600, bbox_inches="tight")
plt.close()

# İşlemin tamamlandığını terminale yazdırıyoruz
print("Şekil 2 başarıyla oluşturuldu ve kaydedildi:", grafik_yolu)
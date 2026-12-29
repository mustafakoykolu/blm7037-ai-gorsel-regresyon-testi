"""Değerlendirme sonuçlarını Markdown tablolar ve üç grafik olarak sonuclar/ klasörüne yazar."""

import matplotlib.pyplot as plt
import numpy as np

from arac import ayarlar

plt.switch_backend("Agg")
RENKLER = {"hata": "#b8432f", "kozmetik": "#3a6ea5"}  # her grafikte aynı iki renk


def ozet_yaz(metrikler, gorulmemis, bozulma_bazinda):
    """Rapora kopyalanacak Markdown tabloları: ana tablo, görülmemiş bozulma ve bozulma bazında yanlış sayıları."""
    yontem_adlari = list(bozulma_bazinda[0]["yanlis"])
    tohum, tekrar = ayarlar.TOHUM, len(ayarlar.TEKRAR_TOHUMLARI)
    satirlar = [
        f"## Ana tablo (test yarısı, tohum {tohum})",
        "",
        f"| Yöntem | Precision | Recall | F1 | Doğruluk | F1 ({tekrar} tohum) |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for ad, m in metrikler.items():
        satirlar.append(
            f"| {ad} | {m['precision']:.3f} | {m['recall']:.3f} | {m['f1']:.3f} | "
            f"{m['dogruluk']:.3f} | {m['f1_ort']:.3f} ± {m['f1_std']:.3f} |"
        )
    satirlar += [
        "",
        "## Görülmemiş bozulma türü (eşik diğer 15 türle seçildi, 64 örnek)",
        "",
        "| Yöntem | Precision | Recall | F1 | AUC |",
        "| --- | --- | --- | --- | --- |",
    ]
    for ad, m in gorulmemis.items():
        satirlar.append(f"| {ad} | {m['precision']:.3f} | {m['recall']:.3f} | {m['f1']:.3f} | {m['auc']:.3f} |")
    satirlar += [
        "",
        f"## Bozulma bazında yanlış sayısı (tohum {tohum} eşikleri, 4 sayfa üzerinden)",
        "",
        "| Bozulma | Etiket | " + " | ".join(yontem_adlari) + " |",
        "| --- " * (len(yontem_adlari) + 2) + "|",
    ]
    for b in bozulma_bazinda:
        satirlar.append(
            f"| {b['bozulma']} | {b['etiket']} | " + " | ".join(f"{n}/4" for n in b["yanlis"].values()) + " |"
        )
    (ayarlar.SONUC_KLASORU / "ozet.md").write_text("\n".join(satirlar) + "\n", encoding="utf-8")


def kaydet(fig, ad, baslik):
    fig.suptitle(baslik)
    fig.tight_layout()
    fig.savefig(ayarlar.SONUC_KLASORU / ad, dpi=120)


def grafikleri_ciz(metrikler, skor, y, esikler):
    """F1 karşılaştırması, skor dağılımı ve karışıklık matrisleri grafiklerini çizer."""
    adlar = list(metrikler)
    fig, ax = plt.subplots(figsize=(10, 4.5))
    ax.bar(
        adlar,
        [metrikler[a]["f1"] for a in adlar],
        yerr=[metrikler[a]["f1_std"] for a in adlar],
        color="#5b6770",
        capsize=4,
    )
    ax.set(ylabel="Test F1 (hata sınıfı)", ylim=(0, 1.05))
    ax.tick_params(axis="x", rotation=20)
    kaydet(
        fig,
        "f1_karsilastirma.png",
        f"Yöntemlere göre test F1 (hata çubuğu: {len(ayarlar.TEKRAR_TOHUMLARI)} tohumun standart sapması)",
    )

    fig, eksenler = plt.subplots(2, 3, figsize=(13, 7.5))
    titreme = np.random.default_rng(ayarlar.TOHUM).uniform(-0.15, 0.15, len(y))
    for ax, ad in zip(eksenler.flat, esikler):
        for sinif, etiket in [(1, "hata"), (0, "kozmetik")]:
            secili = y == sinif
            ax.scatter(1 - sinif + titreme[secili], skor[ad][secili], color=RENKLER[etiket], label=etiket, s=22)
        ax.axhline(esikler[ad], color="#333333", linestyle="--", linewidth=1, label="eşik")
        ax.set(title=ad, yscale="log", xticks=[0, 1], xticklabels=["hata", "kozmetik"], ylabel="Fark skoru (log)")
    eksenler[0, 0].legend(fontsize=8)
    kaydet(fig, "skor_dagilimi.png", f"Skor dağılımı ve tohum {ayarlar.TOHUM} ile seçilen eşik ({len(y)} örnek)")

    fig, eksenler = plt.subplots(2, 4, figsize=(14, 7))
    for ax, ad in zip(eksenler.flat, adlar):
        km = np.array(metrikler[ad]["karisiklik"])
        ax.imshow(km, cmap="Greys", vmin=0, vmax=16)
        for (i, j), n in np.ndenumerate(km):
            ax.text(j, i, n, ha="center", va="center", fontsize=14, color="white" if n > 9 else "black")
        ax.set(
            title=ad,
            xticks=[0, 1],
            yticks=[0, 1],
            xlabel="Tahmin",
            ylabel="Gerçek",
            xticklabels=["kozmetik", "hata"],
            yticklabels=["kozmetik", "hata"],
        )
    eksenler.flat[-1].axis("off")
    kaydet(fig, "karisiklik_matrisleri.png", "Karışıklık matrisleri (test yarısı, 32 örnek)")
    plt.close("all")

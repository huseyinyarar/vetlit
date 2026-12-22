"""Rapor şekilleri -> report/figures/sekil_N.png

  python report/make_figures.py            # hepsi
  python report/make_figures.py 1          # yalnızca Şekil 1

Şekil 1: sistem mimarisi (veriden bağımsız).
Şekil 2: yöntem × dil sonuçları (eval/results_*.csv gerekir).
Şekil 6: çapraz kodlayıcının alaka ayırma gücü (ROC) ve arayüz uyarı eşiği (eval/confidence_*.csv).
Şekil 7: klinik sette soru başına MRR@10 ısı haritası (eval/runs/perquery_clinical_*.csv).
Renkler dataviz referans paletinden: kategorik 1 = mavi, 2 = turuncu; metin mürekkepleri gri.
"""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "report" / "figures"
EVAL = ROOT / "eval"

INK, INK2 = "#191919", "#666666"
GRID, AXIS = "#e7e7e7", "#c2c2c2"
BLUE, ORANGE = "#257de0", "#f47230"
BLUE_FILL, BLUE_EDGE = "#cce3fd", "#84b9f3"
GRAY_FILL = "#efefef"
DPI = 300
WIDTH_IN = 6.25  # build_report.js en çok 600 px (96 dpi) = 6,25 inç genişlikte yerleştirir

plt.rcParams.update({
    "font.family": "Arial", "font.size": 8, "text.color": INK,
    "axes.edgecolor": AXIS, "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2,
    "svg.fonttype": "none",
})


# ------------------------------------------------------------------ Şekil 1
def box(ax, x, y, w, h, title, sub=None, tag=None, kind="data", code=False):
    """tag: üçüncü satır; code=True ise yöntem kodu (eş aralıklı yazı)."""
    face, edge = {"data": (GRAY_FILL, AXIS), "model": (BLUE_FILL, BLUE_EDGE),
                  "proc": ("#ffffff", "#9a9a9a")}[kind]
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=1.2",
                                fc=face, ec=edge, lw=0.8, zorder=2))
    lines = [(title, dict(fontsize=7.8, fontweight="bold", color=INK))]
    if sub:
        lines.append((sub, dict(fontsize=6.6, color=INK2)))
    if tag:
        lines.append((tag, dict(fontsize=6.6, color=INK, family="Consolas") if code
                      else dict(fontsize=6.6, color=INK)))
    step = 2.55
    y0 = y + h / 2 + step * (len(lines) - 1) / 2
    for i, (t, kw) in enumerate(lines):
        ax.text(x + w / 2, y0 - i * step, t, ha="center", va="center", zorder=3, **kw)


def arrow(ax, pts, color, label=None, label_at=None, ha="left"):
    """pts: kırık çizgi noktaları; ok son parçada."""
    for (x1, y1), (x2, y2) in zip(pts[:-2], pts[1:-1]):
        ax.plot([x1, x2], [y1, y2], color=color, lw=1.1, solid_capstyle="round", zorder=1)
    ax.annotate("", xy=pts[-1], xytext=pts[-2], zorder=1,
                arrowprops=dict(arrowstyle="-|>,head_length=0.45,head_width=0.22",
                                color=color, lw=1.1, shrinkA=0, shrinkB=0))
    if label:
        ax.text(*label_at, label, fontsize=6.4, color=INK2, ha=ha, va="center", style="italic")


def layer_label(ax, x, y, text):
    ax.text(x, y, text, fontsize=7, fontweight="bold", color=INK2, ha="left", va="bottom")


def fig_architecture():
    fig = plt.figure(figsize=(WIDTH_IN, WIDTH_IN * 76 / 100))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 100)
    ax.set_ylim(-6, 70)
    ax.axis("off")
    G, B = INK2, BLUE  # çevrimdışı hazırlık / sorgu akışı

    # 1 · Veri
    layer_label(ax, 1, 66.3, "1 · VERİ")
    box(ax, 1, 54, 29, 10, "Europe PMC REST API", "arama, metadata, lisans", "CC BY / CC0")
    box(ax, 35, 54, 29, 10, "PMC AWS Open Data", "JATS XML tam metin", "3.000 makale")
    box(ax, 69, 54, 30, 10, "JATS ayrıştırma", "bölüm ve tür etiketi", "107.472 paragraf",
        kind="proc")
    arrow(ax, [(30, 59), (35, 59)], G)
    arrow(ax, [(64, 59), (69, 59)], G)

    # 2 · İndeks (kesikli grup)
    ax.add_patch(FancyBboxPatch((52, 19.5), 31, 30, boxstyle="round,pad=0,rounding_size=1.5",
                                fc="none", ec=AXIS, lw=0.9, ls=(0, (4, 3)), zorder=0))
    layer_label(ax, 53.5, 46, "2 · İNDEKS")
    box(ax, 54, 34, 27, 10.5, "BM25 indeksi", "bm25s · kök bulma", "bm25 · bm25_mt", code=True)
    box(ax, 54, 21.5, 27, 10.5, "Yoğun indeks (FAISS)", "bge-m3 · 1.024 boyut", "dense", code=True)
    arrow(ax, [(76, 54), (76, 49.5)], G, "indeksleme", (77.2, 51.8))

    # 3 · Arama
    layer_label(ax, 1, 46, "3 · ARAMA")
    box(ax, 1, 28, 14, 10, "Sorgu", "TR ya da EN", kind="proc")
    box(ax, 21, 34, 25, 10.5, "opus-mt-tr-en", "TR → EN çeviri", "yalnızca TR sorgu",
        kind="model")
    box(ax, 21, 21.5, 25, 10.5, "bge-m3", "sorgu vektörü", kind="model")
    arrow(ax, [(15, 35), (18, 35), (18, 39.25), (21, 39.25)], B)
    arrow(ax, [(15, 31), (18, 31), (18, 26.75), (21, 26.75)], B)
    arrow(ax, [(46, 39.25), (54, 39.25)], B)
    arrow(ax, [(46, 26.75), (54, 26.75)], B)
    box(ax, 87, 28, 12, 10, "RRF", "k = 60", "hybrid", kind="proc", code=True)
    arrow(ax, [(81, 39.25), (84.5, 39.25), (84.5, 35), (87, 35)], B)
    arrow(ax, [(81, 26.75), (84.5, 26.75), (84.5, 31), (87, 31)], B)
    box(ax, 63, 6.5, 36, 10, "Yeniden sıralama", "bge-reranker-v2-m3 · ilk 50 aday",
        "hybrid_rr", kind="model", code=True)
    arrow(ax, [(93, 28), (93, 16.5)], B)

    # 4 · Sunum
    layer_label(ax, 1, 14.2, "4 · SUNUM")
    box(ax, 1, 3, 54, 10.5, "Streamlit arayüzü",
        "paragraf + kaynak (yazar, yıl, dergi, DOI) · cümle vurgulama",
        "tür / bölüm / yıl filtresi · yöntem karşılaştırma", kind="proc")
    arrow(ax, [(63, 11.5), (55, 11.5)], B)
    arrow(ax, [(12.5, 13.5), (12.5, 28)], B, "kullanıcı sorusu", (13.8, 17.6))

    # Açıklama (lejant)
    y = -3.4
    ax.add_patch(FancyBboxPatch((1, y - 1.3), 3.2, 2.6, boxstyle="round,pad=0,rounding_size=0.5",
                                fc=GRAY_FILL, ec=AXIS, lw=0.8))
    ax.text(5.2, y, "veri / indeks", fontsize=6.8, color=INK2, va="center")
    ax.add_patch(FancyBboxPatch((20, y - 1.3), 3.2, 2.6, boxstyle="round,pad=0,rounding_size=0.5",
                                fc=BLUE_FILL, ec=BLUE_EDGE, lw=0.8))
    ax.text(24.2, y, "sinir ağı modeli", fontsize=6.8, color=INK2, va="center")
    ax.add_patch(FancyBboxPatch((42, y - 1.3), 3.2, 2.6, boxstyle="round,pad=0,rounding_size=0.5",
                                fc="#ffffff", ec="#9a9a9a", lw=0.8))
    ax.text(46.2, y, "işlem / arayüz", fontsize=6.8, color=INK2, va="center")
    ax.plot([62, 67], [y, y], color=G, lw=1.1)
    ax.text(68, y, "çevrimdışı hazırlık", fontsize=6.8, color=INK2, va="center")
    ax.plot([84, 89], [y, y], color=B, lw=1.1)
    ax.text(90, y, "sorgu akışı", fontsize=6.8, color=INK2, va="center")

    out = FIG / "sekil_1.png"
    fig.savefig(out, dpi=DPI, facecolor="white")
    plt.close(fig)
    print("yazıldı:", out)


# ------------------------------------------------------------------ Şekil 2
METHODS = ["bm25", "bm25_mt", "dense", "hybrid", "hybrid_rr"]
# Raporda ve arayüzde kullanılan adlar (app.py SHORT_LABELS ile aynı)
NAMES = {"bm25": "BM25 (çevirisiz)", "bm25_mt": "Çeviri + BM25", "dense": "Çok dilli embedding",
         "hybrid": "Hibrit füzyon", "hybrid_rr": "Hibrit + yeniden sıralama"}
LANGS = [("TR", "Türkçe soru", BLUE), ("EN", "İngilizce soru", ORANGE)]


def tr_num(v, nd=2):
    return f"{v:.{nd}f}".replace(".", ",")


def hbar(ax, y, v, h, color):
    """Yatay çubuk: tabanda kare, uçta 4 px yuvarlak (dataviz işaret kuralı)."""
    if v <= 0:
        return
    fig = ax.figure
    bb = ax.get_window_extent()
    x0, x1 = ax.get_xlim()
    y0, y1 = ax.get_ylim()
    px_x = bb.width / (x1 - x0)          # piksel / x birimi
    px_y = bb.height / abs(y1 - y0)      # piksel / y birimi
    r_px = 4 * fig.dpi / 96              # 4 px (96 dpi ekran) -> çıktı pikseli
    r = min(r_px / px_x, v / 2)
    ax.add_patch(FancyBboxPatch((0, y - h / 2), v, h, boxstyle=f"round,pad=0,rounding_size={r}",
                                mutation_aspect=px_x / px_y, fc=color, ec="none", zorder=2))
    ax.add_patch(plt.Rectangle((0, y - h / 2), min(v, max(v - r, v / 2)), h, fc=color, ec="none",
                               zorder=2))


def results_panel(ax, df, metric, title):
    ax.set_xlim(0, 1.09)  # 1'e yakın değerlerin etiketine yer
    n = len(METHODS)
    ax.set_ylim(n - 0.45, -0.55)
    ax.set_title(title, loc="left", fontsize=8.5, fontweight="bold", color=INK, pad=6)
    ax.set_xticks([0, 0.2, 0.4, 0.6, 0.8, 1.0])
    ax.set_xticklabels(["0", "0,2", "0,4", "0,6", "0,8", "1"], fontsize=7)
    ax.set_xlabel(metric, fontsize=7.5, color=INK2, labelpad=4)
    ax.set_yticks(range(n))
    ax.set_yticklabels([NAMES[m] for m in METHODS], fontsize=7.5, color=INK)
    ax.tick_params(axis="both", length=0, pad=4)
    for s in ("top", "right", "bottom"):
        ax.spines[s].set_visible(False)
    ax.spines["left"].set_color(AXIS)
    ax.spines["left"].set_linewidth(0.8)
    ax.grid(axis="x", color=GRID, lw=0.6)
    ax.set_axisbelow(True)
    if df is None:
        ax.text(0.5, n / 2 - 0.5, "sonuç henüz yok", ha="center", color=INK2, fontsize=7.5)
        return
    h, gap = 0.34, 0.03
    fig = ax.figure
    fig.canvas.draw()  # eksen boyutu kesinleşsin (yuvarlak uç hesabı için)
    for i, m in enumerate(METHODS):
        for j, (code, _, color) in enumerate(LANGS):
            row = df[(df["Yöntem"] == m) & (df["Dil"] == code)]
            if row.empty:
                continue
            v = float(row[metric].iloc[0])
            y = i + (j - 0.5) * (h + gap)
            hbar(ax, y, v, h, color)
            ax.text(v + 0.015, y, tr_num(v), va="center", ha="left", fontsize=6.8, color=INK)


def fig_results():
    import pandas as pd

    def load(name):
        f = EVAL / f"results_{name}.csv"
        return pd.read_csv(f) if f.exists() else None

    fig, axes = plt.subplots(1, 2, figsize=(WIDTH_IN, 2.75), sharey=True)
    fig.subplots_adjust(left=0.205, right=0.975, top=0.80, bottom=0.15, wspace=0.12)
    results_panel(axes[0], load("synth"), "MRR@10", "Makale bulma testi (60 soru)")
    results_panel(axes[1], load("clinical"), "MRR@10", "Klinik soru testi (30 soru)")
    handles = [plt.Rectangle((0, 0), 1, 1, fc=c, ec="none") for _, _, c in LANGS]
    fig.legend(handles, [lab for _, lab, _ in LANGS], loc="upper left", ncol=2, frameon=False,
               fontsize=7.5, bbox_to_anchor=(0.195, 0.995), handlelength=1.1, handleheight=1.1,
               columnspacing=1.6, labelcolor=INK2)
    out = FIG / "sekil_2.png"
    fig.savefig(out, dpi=DPI, facecolor="white")
    plt.close(fig)
    print("yazıldı:", out)


# ------------------------------------------------------------------ Şekil 6
AQUA = "#00b894"  # dataviz kategorik 3. renk: Türkçe sorgunun makine çevirisi
SERIES = [("rr_tr", "Türkçe soru", BLUE), ("rr_mt", "Türkçe sorunun makine çevirisi", AQUA),
          ("rr_en", "İngilizce soru", ORANGE)]


def style_axes(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(AXIS)
        ax.spines[s].set_linewidth(0.8)
    ax.tick_params(axis="both", length=0, pad=4, labelsize=7)
    ax.set_axisbelow(True)


def fig_reranker():
    """(a) Çapraz kodlayıcının alakalı/alakasız paragrafı ayırma gücü (ROC, 1.247 etiketli çift);
    (b) arayüz uyarısı: soru başına en yüksek alaka tahmini ve 0,65 eşiği."""
    import numpy as np
    import pandas as pd
    from sklearn.metrics import roc_auc_score, roc_curve

    pairs = pd.read_csv(EVAL / "confidence_pairs.csv")
    y = (pairs.rel > 0).astype(int)
    qd = pd.read_csv(EVAL / "confidence_queries.csv")
    thr = 0.65

    fig, (a, b) = plt.subplots(1, 2, figsize=(WIDTH_IN, 2.9), gridspec_kw={"width_ratios": [1, 1.45]})
    fig.subplots_adjust(left=0.085, right=0.9, top=0.78, bottom=0.16, wspace=0.55)

    # (a) ROC
    a.plot([0, 1], [0, 1], ls=(0, (2, 2)), color=AXIS, lw=0.8, zorder=1)
    labels = []
    for col, lab, c in SERIES:
        fpr, tpr, _ = roc_curve(y, pairs[col])
        a.plot(fpr, tpr, color=c, lw=1.6, zorder=2, solid_capstyle="round")
        labels.append(f"{lab} (AUC {tr_num(roc_auc_score(y, pairs[col]))})")
    a.set_xlim(0, 1)
    a.set_ylim(0, 1.01)
    a.set_xticks([0, 0.5, 1])
    a.set_xticklabels(["0", "0,5", "1"])
    a.set_yticks([0, 0.5, 1])
    a.set_yticklabels(["0", "0,5", "1"])
    a.set_xlabel("Yanlış pozitif oranı", fontsize=7.5, labelpad=4)
    a.set_ylabel("Doğru pozitif oranı", fontsize=7.5, labelpad=4)
    a.grid(color=GRID, lw=0.6)
    a.set_title(f"(a) Alaka ayırma gücü ({len(pairs):,} çift)".replace(",", "."), loc="left",
                fontsize=8.5, fontweight="bold", color=INK, pad=6)
    style_axes(a)

    # (b) soru başına en yüksek tahmin (Türkçe soru çevirisiyle, İngilizce soru kendisiyle puanlanır)
    rows = [("Klinik sorular:\nilk 5'te alakalı yok", (qd.set == "clinical") & ~qd["answered@5"]),
            ("Klinik sorular:\nilk 5'te alakalı var", (qd.set == "clinical") & qd["answered@5"]),
            ("Makale bulma soruları\n(cevap koleksiyonda)", qd.set == "synth")]
    rng = np.random.default_rng(7)
    b.axvspan(0, thr, color="#f6f6f6", zorder=0, lw=0)
    for i, (lab, mask) in enumerate(rows):
        d = qd[mask]
        for lang, c in (("tr", AQUA), ("en", ORANGE)):
            dd = d[d.lang == lang]
            b.scatter(dd["max_rr_mt"], i + rng.uniform(-0.24, 0.24, len(dd)), s=20, color=c,
                      edgecolor="white", linewidth=0.6, zorder=3)
        warn = int((d["max_rr_mt"] < thr).sum())
        b.text(1.03, i, f"{warn}/{len(d)}\nuyarı", va="center", ha="left", fontsize=6.8,
               color=INK, linespacing=1.15, transform=b.get_yaxis_transform())
    b.axvline(thr, color=INK2, lw=0.9, ls=(0, (3, 2)), zorder=2)
    b.text(thr - 0.02, -0.62, f"eşik {tr_num(thr)}", ha="right", va="center", fontsize=6.8, color=INK2)
    b.text(0.02, -0.62, "uyarı verilir", ha="left", va="center", fontsize=6.8, color=INK2,
           style="italic")
    b.set_xlim(0, 1)
    b.set_ylim(2.55, -0.85)
    b.set_xticks([0, 0.25, 0.5, 0.75, 1])
    b.set_xticklabels(["0", "0,25", "0,5", "0,75", "1"])
    b.set_yticks(range(len(rows)))
    b.set_yticklabels([r[0] for r in rows], fontsize=7, color=INK, linespacing=1.1)
    b.set_xlabel("Gösterilen ilk 5 sonucun en yüksek alaka tahmini", fontsize=7.5, labelpad=4)
    b.grid(axis="x", color=GRID, lw=0.6)
    b.set_title("(b) Arayüz uyarısı (soru × dil)", loc="left", fontsize=8.5, fontweight="bold",
                color=INK, pad=6)
    style_axes(b)

    handles = [plt.Line2D([0], [0], color=c, lw=2) for _, _, c in SERIES]
    fig.legend(handles, labels, loc="upper left", ncol=3, frameon=False, fontsize=7,
               bbox_to_anchor=(0.075, 1.0), handlelength=1.6, columnspacing=1.4, labelcolor=INK2)
    out = FIG / "sekil_6.png"
    fig.savefig(out, dpi=DPI, facecolor="white")
    plt.close(fig)
    print("yazıldı:", out)


# ------------------------------------------------------------------ Şekil 7
CONDS = [("bm25", "tr"), ("bm25_mt", "tr"), ("dense", "tr"), ("hybrid", "tr"), ("hybrid_rr", "tr"),
         ("bm25", "en"), ("dense", "en"), ("hybrid", "en"), ("hybrid_rr", "en")]
SEQ = ["#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#1757ac", "#0e3d7e"]  # dataviz mavi 100→700


def fig_perquery():
    """Klinik soru testinin 30 sorusunda dokuz koşulun soru başına MRR@10 değeri (ısı haritası)."""
    import pandas as pd
    from matplotlib.colors import LinearSegmentedColormap

    qs = pd.read_csv(EVAL / "queries_clinical.tsv", sep="\t")
    qids = list(qs.qid)
    cmap = LinearSegmentedColormap.from_list("seq", SEQ)
    fig, ax = plt.subplots(figsize=(WIDTH_IN, 2.85))
    fig.subplots_adjust(left=0.245, right=0.985, top=0.80, bottom=0.12)
    ypos = []
    for r, (m, lang) in enumerate(CONDS):
        y = r + (0.45 if lang == "en" else 0)  # TR ve EN blokları arasında boşluk
        ypos.append(y)
        d = pd.read_csv(EVAL / "runs" / f"perquery_clinical_{m}_{lang}.csv").set_index("qid")["MRR@10"]
        for x, q in enumerate(qids):
            ax.add_patch(plt.Rectangle((x + 0.05, y + 0.05), 0.9, 0.9, fc=cmap(float(d[q])), ec="none"))
    ax.set_xlim(0, len(qids))
    ax.set_ylim(ypos[-1] + 1, -0.2)
    ax.set_xticks([x + 0.5 for x in range(len(qids))])
    ax.set_xticklabels(qids, rotation=90, fontsize=6, color=INK2)
    ax.set_yticks([y + 0.5 for y in ypos])
    ax.set_yticklabels([NAMES[m] for m, _ in CONDS], fontsize=7, color=INK)
    ax.tick_params(axis="both", length=0, pad=3)
    for s in ax.spines.values():
        s.set_visible(False)
    # dil blokları
    for lang, lab in (("tr", "Türkçe\nsoru"), ("en", "İngilizce\nsoru")):
        ys = [y for y, (_, l) in zip(ypos, CONDS) if l == lang]
        ax.annotate(lab, xy=(-0.27, (ys[0] + ys[-1] + 1) / 2), xycoords=("axes fraction", "data"),
                    ha="center", va="center", fontsize=7.5, fontweight="bold", color=INK2)
    # konu grupları (soru sırasıyla ardışık)
    start = 0
    cats = list(qs.category)
    for i in range(1, len(cats) + 1):
        if i == len(cats) or cats[i] != cats[start]:
            ax.plot([start + 0.1, i - 0.1], [-0.35, -0.35], color=INK2, lw=0.8, clip_on=False)
            ax.text((start + i) / 2, -0.55, cats[start].capitalize(), ha="center", va="bottom",
                    fontsize=7, color=INK, clip_on=False)
            start = i
    # renk ölçeği
    cax = fig.add_axes([0.70, 0.93, 0.25, 0.03])
    import numpy as np
    cax.imshow(np.linspace(0, 1, 256)[None, :], aspect="auto", cmap=cmap, extent=(0, 1, 0, 1))
    cax.set_yticks([])
    cax.set_xticks([0, 0.5, 1])
    cax.set_xticklabels(["0", "0,5", "1"], fontsize=6.5, color=INK2)
    cax.tick_params(length=0, pad=2)
    for s in cax.spines.values():
        s.set_visible(False)
    fig.text(0.69, 0.945, "MRR@10", ha="right", va="center", fontsize=7, color=INK2)
    out = FIG / "sekil_7.png"
    fig.savefig(out, dpi=DPI, facecolor="white")
    plt.close(fig)
    print("yazıldı:", out)


def main():
    FIG.mkdir(parents=True, exist_ok=True)
    which = set(sys.argv[1:]) or {"1", "2", "6", "7"}
    if "1" in which:
        fig_architecture()
    if "2" in which:
        fig_results()
    if "6" in which:
        fig_reranker()
    if "7" in which:
        fig_perquery()


if __name__ == "__main__":
    main()

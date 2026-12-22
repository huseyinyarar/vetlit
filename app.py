"""VetLit: veteriner literatür arama arayüzü (Streamlit).

Çalıştırma:
    .venv/Scripts/streamlit run app.py
"""
import html
import re
import sys
import time
from collections import Counter
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd
import streamlit as st

sys.path.insert(0, str(Path(__file__).parent / "src"))
from config import CONF_THRESHOLD, ROOT  # noqa: E402
from evidence import LEVELS, load as load_evidence  # noqa: E402
from search import Searcher, is_turkish  # noqa: E402

st.set_page_config(page_title="VetLit: Veteriner Literatür Arama", page_icon="🐾", layout="wide")

AUTO = "auto"
ORDER = ["bm25", "bm25_mt", "dense", "hybrid", "hybrid_rr"]
# Değerlendirme sonucu (klinik soru testi, MRR@10): Türkçede hybrid 0,723 > hybrid_rr 0,572;
# İngilizcede hybrid_rr 0,848 en iyi. Otomatik seçim sorgunun diline göre buna uyar.
METHOD_LABELS = {
    "hybrid_rr": "Hibrit + yeniden sıralama",
    "hybrid": "Hibrit (çeviri+BM25 ⊕ embedding)",
    "dense": "Çok dilli embedding (bge-m3)",
    "bm25_mt": "Makine çevirisi + BM25",
    "bm25": "BM25 (anahtar kelime, çevirisiz)",
}
METHOD_SHORT = {
    "hybrid_rr": "Hibrit + yeniden sıralama", "hybrid": "Hibrit füzyon",
    "dense": "Çok dilli embedding", "bm25_mt": "Çeviri + BM25", "bm25": "BM25 (çevirisiz)",
}
USES_MT = {"bm25_mt", "hybrid", "hybrid_rr"}
SPECIES = ["köpek", "kedi", "at", "sığır", "koyun/keçi", "domuz", "kanatlı", "balık", "egzotik/vahşi"]
SECTIONS = {
    "Abstract": "Özet", "Introduction": "Giriş", "Methods": "Yöntem", "Results": "Bulgular",
    "Discussion": "Tartışma", "Conclusion": "Sonuç", "Case": "Vaka", "Other": "Diğer",
}
EXAMPLES = [
    "Süt ineklerinde topallık görülme sıklığını artıran barınak ve yönetim risk faktörleri",
    "Kedilerde kronik böbrek hastalığında beslenmenin etkileri",
    "Köpeklerde parvovirus enfeksiyonunun tedavisi",
    "Buzağılarda solunum yolu hastalığı risk faktörleri",
    "Antimicrobial resistance of E. coli in poultry",
]
SENT = re.compile(r"(?<=[.!?])\s+(?=[A-Z(])")
# Rapordaki Şekil 2 ile aynı renkler: Türkçe sorgu mavi, İngilizce sorgu turuncu
LANG_COLORS = {"Türkçe sorgu": "#257de0", "İngilizce sorgu": "#f47230"}

CSS = """
<style>
.block-container {padding-top: 1.6rem; max-width: 1240px;}
/* üst şerit */
.vl-hero {background: linear-gradient(120deg, #0b4f4a 0%, #0f766e 55%, #129b8e 100%);
  color: #fff; border-radius: 18px; padding: 26px 32px 24px; margin-bottom: 18px;
  box-shadow: 0 10px 30px rgba(15, 118, 110, .18);}
.vl-brand {font-size: .85rem; letter-spacing: .12em; text-transform: uppercase; opacity: .85;}
.vl-hero h1 {color: #fff; font-size: 2.05rem; line-height: 1.2; margin: 4px 0 6px; padding: 0;}
.vl-hero p {color: #dff7f2; margin: 0 0 16px; font-size: 1.02rem; max-width: 820px;}
.vl-stats {display: flex; gap: 10px; flex-wrap: wrap;}
.vl-stat {background: rgba(255,255,255,.13); border: 1px solid rgba(255,255,255,.25);
  border-radius: 12px; padding: 8px 16px; min-width: 120px;}
.vl-stat b {display: block; font-size: 1.2rem; color: #fff;}
.vl-stat span {font-size: .8rem; color: #dff7f2;}
/* özet kutuları */
[data-testid="stMetric"] {background: #fff;}
[data-testid="stMetricValue"] {font-size: 1.3rem;}
/* sorgu çevirisi */
.vl-mt {background: #eff6ff; border: 1px solid #cfe0fb; border-radius: 10px; padding: 9px 14px;
  margin: 4px 0 12px; color: #1e3a5f;}
.vl-mt .lbl {font-size: .72rem; font-weight: 700; letter-spacing: .06em; text-transform: uppercase;
  color: #3b6fb6; margin-right: 8px;}
/* sonuç kartları */
[class*="st-key-hit_"] {background: #fff; box-shadow: 0 1px 2px rgba(16,24,40,.05), 0 6px 18px rgba(16,24,40,.06);}
.vl-head {display: flex; gap: 14px; align-items: flex-start;}
.vl-rank {flex: 0 0 34px; height: 34px; border-radius: 50%; background: #0f766e; color: #fff;
  font-weight: 700; display: flex; align-items: center; justify-content: center; font-size: .95rem;}
.vl-title {font-weight: 700; font-size: 1.06rem; line-height: 1.35; color: #0f172a;}
.vl-meta {color: #64748b; font-size: .86rem; margin-top: 3px;}
.vl-chips {display: flex; gap: 6px; flex-wrap: wrap; margin: 10px 0 10px 48px;}
.vl-chip {font-size: .74rem; padding: 2px 10px; border-radius: 999px; background: #f1f5f9;
  color: #334155; border: 1px solid #e2e8f0; white-space: nowrap;}
.vl-chip.ev {background: #ccfbf1; color: #115e59; border-color: #99f6e4; font-weight: 600;}
.vl-chip.bad {background: #fee2e2; color: #991b1b; border-color: #fecaca; font-weight: 600;}
.vl-chip.rank {background: #fff; color: #475569;}
.vl-retracted {color: #991b1b; font-size: .88rem; margin: 0 0 8px 48px;}
.vl-text {line-height: 1.62; color: #1e293b; font-size: .95rem; margin-left: 48px;}
.vl-text mark {background: #fdf0a6; padding: 1px 2px; border-radius: 3px; color: inherit;}
.vl-foot {display: flex; gap: 16px; align-items: center; flex-wrap: wrap; margin: 12px 0 2px 48px;
  font-size: .8rem; color: #64748b;}
.vl-foot a {text-decoration: none; font-weight: 600; color: #0f766e; border: 1px solid #a7e3da;
  padding: 3px 11px; border-radius: 8px; background: #f0fdfa;}
.vl-meter {display: inline-flex; align-items: center; gap: 7px; color: #334155; font-weight: 600;}
.vl-bar {width: 88px; height: 7px; background: #e2e8f0; border-radius: 99px; overflow: hidden;}
.vl-bar i {display: block; height: 100%; background: #0f766e; border-radius: 99px;}
[class*="st-key-hit_"] [data-testid="stCheckbox"] {margin-left: 48px;}
[class*="st-key-trc_"] {margin-left: 48px; width: calc(100% - 48px) !important; background: #f8fafc;}
/* karşılaştırma */
.vl-colhead {background: #0f766e; color: #fff; border-radius: 10px; padding: 8px 12px; margin-bottom: 8px;
  min-height: 84px; display: flex; flex-direction: column; justify-content: center;}
.vl-colhead b {display: block; font-size: .92rem;}
.vl-colhead span {font-size: .74rem; opacity: .85; font-family: Consolas, monospace;}
.vl-mini {background: #fff; border: 1px solid #e2e8f0; border-radius: 10px; padding: 9px 11px;
  margin-bottom: 8px; font-size: .82rem;}
.vl-mini-t {color: #0f172a; line-height: 1.35; margin-bottom: 5px;}
.vl-mini-x {color: #64748b; line-height: 1.45; margin-top: 5px;}
/* kenar çubuğu */
.vl-side {display: flex; align-items: center; gap: 10px; margin: -6px 0 4px;}
.vl-side .logo {font-size: 1.6rem;}
.vl-side b {display: block; font-size: 1.15rem; color: #0f172a;}
.vl-side span {font-size: .78rem; color: #64748b;}
.vl-footer {color: #94a3b8; font-size: .78rem; text-align: center; margin-top: 28px;}
</style>
"""


@st.cache_resource(show_spinner="İndeks ve modeller yükleniyor (ilk açılışta ~1 dk)…")
def get_searcher():
    s = Searcher()
    # Bütün modeller açılışta yüklenir. Oturum ortasında bir model belleğe sığmazsa
    # transformers o süreçte bozuk kalıyor ve sonraki her çeviri ImportError veriyor
    # (16 Aralık, os error 1455). Açılışta yüklenince hata en başta, anlaşılır biçimde çıkar.
    # Atama şart: Streamlit tek başına duran ifadeleri sayfaya yazdırır ("magic").
    _ = (s.bm25, s.dense_model, s.reranker)
    _ = s.translate("kedi", lang="tr")
    _ = s.to_turkish("Lameness is common.")
    return s


@st.cache_resource(show_spinner=False)
def get_evidence():
    return load_evidence(ROOT / "data" / "raw" / "meta.jsonl", get_searcher().recs)


def num(v, nd=2):
    """Türkçe ondalık: 0,42"""
    return f"{v:.{nd}f}".replace(".", ",")


def thousands(n):
    return f"{n:,}".replace(",", ".")


def highlight(s, query, text):
    """Paragrafta sorguya anlamca en yakın cümleyi <mark> ile işaretle."""
    sents = SENT.split(text)
    if len(sents) < 2:
        return html.escape(text)
    e = s.dense_model.encode([query] + sents, normalize_embeddings=True, convert_to_numpy=True)
    best = int(np.argmax(e[1:] @ e[0]))
    return " ".join(
        f"<mark>{html.escape(x)}</mark>" if i == best else html.escape(x)
        for i, x in enumerate(sents)
    )


def who(h):
    au = h["authors"] or []
    return ", ".join(au[:3]) + (" vd." if len(au) > 3 else "")


def card_html(s, query, h, rel, pos, mark):
    e = EV.get(h["doc_id"])
    chips = []
    if e and e["retracted"]:
        chips.append("<span class='vl-chip bad'>⚠ Geri çekilmiş yayın</span>")
    if e:
        chips.append(f"<span class='vl-chip ev'>{html.escape(e['label'])}</span>")
    if pos != h["rank"]:
        chips.append(f"<span class='vl-chip rank'>Alaka sırası: {h['rank']}</span>")
    chips += [f"<span class='vl-chip'>🐾 {html.escape(sp)}</span>" for sp in (h["species"] or [])[:3]]
    sec = SECTIONS.get(h["section_canon"], h["section_canon"])
    sub = h["section"] if len(h["section"]) <= 40 else h["section"][:38] + "…"
    chips.append(f"<span class='vl-chip'>§ {html.escape(sec)} · {html.escape(sub)}</span>")
    retracted = ("<div class='vl-retracted'>Bu makale yayımlandıktan sonra geri çekilmiştir; "
                 "bulgularına dayanmayın.</div>") if e and e["retracted"] else ""
    text = h["text"].replace("\n", " ")
    body = highlight(s, query, text) if mark else html.escape(text)
    links = []
    if h.get("doi"):
        links.append(f"<a href='https://doi.org/{html.escape(h['doi'])}' target='_blank'>DOI ↗</a>")
    links.append(f"<a href='https://europepmc.org/article/PMC/{h['doc_id']}' target='_blank'>Europe PMC ↗</a>")
    pct = max(0.0, min(1.0, rel))
    meter = (f"<span class='vl-meter' title='Yeniden sıralayıcının alaka tahmini (0–1)'>Alaka tahmini"
             f"<span class='vl-bar'><i style='width:{pct * 100:.0f}%'></i></span>%{pct * 100:.0f}</span>")
    return (
        f"<div class='vl-head'><div class='vl-rank'>{pos}</div><div>"
        f"<div class='vl-title'>{html.escape(h['title'])}</div>"
        f"<div class='vl-meta'>{html.escape(who(h))} · {h['year']} · <i>{html.escape(h['journal'])}</i></div>"
        f"</div></div>"
        f"<div class='vl-chips'>{''.join(chips)}</div>{retracted}"
        f"<div class='vl-text'>{body}</div>"
        f"<div class='vl-foot'>{meter}{''.join(links)}"
        f"<span>Lisans: {html.escape((h['license'] or '?').upper())}</span>"
        f"<span>Sıralama skoru: {num(h['score'], 3)}</span></div>"
    )


@st.fragment
def translation_box(text, key):
    """Açılır Türkçe çeviri: yalnızca açılınca çevrilir; açıp kapamak yalnızca bu kutuyu yeniler."""
    if st.toggle("Türkçe çeviriyi göster", key=key):
        with st.spinner("Çevriliyor…"):
            tr = get_searcher().to_turkish(text)
        with st.container(border=True, key=f"trc_{key}"):
            st.caption("Türkçe · makine çevirisi (opus-mt-tc-big-en-tr). Hatalı olabilir; "
                       "kaynak, yukarıdaki İngilizce metindir.")
            st.markdown(f"<div style='line-height:1.6'>{html.escape(tr)}</div>",
                        unsafe_allow_html=True)


def render_hit(s, query, h, rel, pos, mark, show_tr):
    with st.container(border=True, key=f"hit_{pos}"):
        st.markdown(card_html(s, query, h, rel, pos, mark), unsafe_allow_html=True)
        if show_tr:
            translation_box(h["text"], key=f"tr_{abs(hash(query))}_{h['para_id']}")


def mrr_chart(df, title):
    d = df[df["Yöntem"].isin(ORDER)].copy()
    d["Dil"] = d["Dil"].map({"TR": "Türkçe sorgu", "EN": "İngilizce sorgu"})
    d["Değer"] = d["MRR@10"].map(lambda v: num(v, 3))
    langs = list(LANG_COLORS)
    base = alt.Chart(d).encode(
        y=alt.Y("Yöntem:N", sort=ORDER, title=None,
                axis=alt.Axis(labelFont="Consolas", labelFontSize=12, ticks=False, domain=False)),
        yOffset=alt.YOffset("Dil:N", sort=langs, scale=alt.Scale(paddingInner=0.12)),
        x=alt.X("MRR@10:Q", scale=alt.Scale(domain=[0, 1]), title="MRR@10",
                axis=alt.Axis(grid=True, gridColor="#eef2f1", tickCount=5, domain=False,
                              labelExpr="replace(format(datum.value, '.1f'), '.', ',')")),
        color=alt.Color("Dil:N", scale=alt.Scale(domain=langs, range=list(LANG_COLORS.values())),
                        legend=alt.Legend(orient="top", title=None, labelFontSize=12)),
        tooltip=[alt.Tooltip("Yöntem:N"), alt.Tooltip("Dil:N"), alt.Tooltip("Değer:N", title="MRR@10")],
    )
    bars = base.mark_bar(cornerRadiusEnd=4, height={"band": 0.85})
    labels = base.mark_text(align="left", dx=4, fontSize=11, color="#334155").encode(text="Değer:N")
    return (bars + labels).properties(title=title, height=300).configure_view(stroke=None) \
        .configure_title(fontSize=14, anchor="start", color="#0f172a")


# ------------------------------------------------------------------ yükleme
st.markdown(CSS, unsafe_allow_html=True)
try:
    s = get_searcher()
except (OSError, MemoryError, ImportError, RuntimeError) as e:
    st.error("Modeller yüklenemedi. Büyük olasılıkla bilgisayarda boş bellek yetersiz. "
             "Tarayıcı sekmeleri gibi açık programları kapatın, sonra arayüz sunucusunu "
             "yeniden başlatın (terminalde Ctrl+C, ardından yeniden `streamlit run app.py`).")
    st.caption(f"Ayrıntı: {type(e).__name__}: {e}")
    st.stop()
EV = get_evidence()
years = [r["year"] for r in s.recs if r["year"]]
n_docs = len({r["doc_id"] for r in s.recs})

# ------------------------------------------------------------------ kenar çubuğu
with st.sidebar:
    st.markdown("<div class='vl-side'><div class='logo'>🐾</div><div><b>VetLit</b>"
                "<span>Veteriner literatür arama</span></div></div>", unsafe_allow_html=True)
    st.subheader(":material/tune: Arama ayarları")
    method = st.selectbox("Arama yöntemi", [AUTO] + list(METHOD_LABELS),
                          format_func=lambda m: "Otomatik (önerilen): TR → hibrit, EN → hibrit + yeniden sıralama" if m == AUTO else METHOD_LABELS[m])
    k = st.slider("Sonuç sayısı", 3, 20, 5)
    one_per_doc = st.checkbox("Makale başına tek paragraf", value=True)
    mark = st.checkbox("En alakalı cümleyi vurgula", value=True)
    tr_mode = st.radio("Sonuçların Türkçe çevirisi", ["Türkçe sorularda", "Her zaman", "Kapalı"],
                       help="Her sonucun altında açılıp kapanan bir çeviri kutusu gösterir.")
    sort_ev = st.checkbox("Kanıt düzeyine göre sırala", value=False,
                          help="Bulunan sonuçları kanıt hiyerarşisine göre yeniden dizer; hangi "
                               "sonuçların bulunduğunu değiştirmez.")
    with st.expander("Kanıt düzeyi etiketleri"):
        st.caption("Yüksekten düşüğe: " + " › ".join(
            lab for _, (_, lab) in sorted(LEVELS.items(), key=lambda x: x[1][0])) +
            ". Etiket, makalenin MEDLINE yayın türünden ve başlığından otomatik çıkarılır; "
            "hatalı olabilir.")
    st.subheader(":material/filter_alt: Filtreler")
    f_species = st.multiselect("Hayvan türü", SPECIES, placeholder="Tümü")
    f_section = st.multiselect("Makale bölümü", list(SECTIONS), format_func=SECTIONS.get,
                               placeholder="Tümü")
    y0, y1 = st.slider("Yayın yılı", min(years), max(years), (min(years), max(years)))
    st.caption(f"Veri: {thousands(n_docs)} açık erişimli makale, {thousands(len(s.recs))} paragraf "
               "(Europe PMC · Frontiers in Veterinary Science, BMC Veterinary Research; "
               "CC BY / CC0)")

filters = {}
if f_species:
    filters["species"] = f_species
if f_section:
    filters["section"] = f_section
if (y0, y1) != (min(years), max(years)):
    filters["year_min"], filters["year_max"] = y0, y1

# ------------------------------------------------------------------ üst şerit ve sorgu
st.markdown(
    "<div class='vl-hero'><div class='vl-brand'>🐾 VetLit</div>"
    "<h1>Veteriner literatüründe Türkçe–İngilizce anlamsal arama</h1>"
    "<p>Sorunuzu Türkçe ya da İngilizce yazın; sistem açık erişimli makalelerden en alakalı "
    "paragrafları kaynağıyla getirir. Cevap üretmez, kaynağı gösterir.</p>"
    "<div class='vl-stats'>"
    f"<div class='vl-stat'><b>{thousands(n_docs)}</b><span>açık erişimli makale</span></div>"
    f"<div class='vl-stat'><b>{thousands(len(s.recs))}</b><span>paragraf</span></div>"
    "<div class='vl-stat'><b>5</b><span>arama yöntemi</span></div>"
    "<div class='vl-stat'><b>TR · EN</b><span>sorgu dili</span></div>"
    "</div></div>", unsafe_allow_html=True)


def _pick_example():
    if st.session_state.ex:
        st.session_state.q = st.session_state.ex


def _typed():
    if st.session_state.get("ex") != st.session_state.q:
        st.session_state.ex = None


if "q" not in st.session_state:
    st.session_state.q = EXAMPLES[0]
    st.session_state.ex = EXAMPLES[0]
query = st.text_input("Sorgu", key="q", icon=":material/search:", on_change=_typed,
                      placeholder="Örn. Köpeklerde parvovirus enfeksiyonunun tedavisi")
st.pills("Örnek sorular", EXAMPLES, key="ex", on_change=_pick_example)

tab_search, tab_cmp, tab_eval, tab_about = st.tabs(
    ["🔎 Arama", "⚖️ Yöntem karşılaştırma", "📊 Değerlendirme", "ℹ️ Hakkında"])

with tab_search:
    if query.strip():
        tr_query = is_turkish(query)
        m = ("hybrid" if tr_query else "hybrid_rr") if method == AUTO else method
        t = time.time()
        hits = s.search(query, m, k, filters=filters or None,
                        per_doc=1 if one_per_doc else None)
        conf = s.confidence(query, hits)
        dt = time.time() - t
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Yöntem" + (" · otomatik" if method == AUTO else ""), METHOD_SHORT[m], border=True)
        c2.metric("Sonuç", len(hits), border=True)
        c3.metric("Yanıt süresi", f"{num(dt)} sn", border=True)
        c4.metric("En yüksek alaka tahmini", f"%{max(conf) * 100:.0f}" if conf else "–", border=True,
                  help=f"Yeniden sıralayıcının tahmini; %{CONF_THRESHOLD * 100:.0f}'in altında "
                       "kalırsa uyarı gösterilir.")
        if m in USES_MT and tr_query:
            st.markdown(f"<div class='vl-mt'><span class='lbl'>Sorgu çevirisi · BM25 için</span>"
                        f"{html.escape(s.translate(query))}</div>", unsafe_allow_html=True)
        if not hits:
            st.warning("Sonuç bulunamadı. Filtreleri gevşetmeyi deneyin.")
        elif max(conf) < CONF_THRESHOLD:
            st.warning("Bu soruya doğrudan cevap veren bir paragraf bulunamamış olabilir. "
                       "Külliyat iki dergiden 3.000 makaleyle sınırlı; en yakın sonuçlar aşağıda. "
                       f"(En yüksek alaka tahmini: %{max(conf) * 100:.0f}; eşik "
                       f"%{CONF_THRESHOLD * 100:.0f})", icon=":material/info:")
        show_tr = tr_mode == "Her zaman" or (tr_mode == "Türkçe sorularda" and tr_query)
        pairs = list(zip(hits, conf))
        if sort_ev:
            pairs.sort(key=lambda p: EV[p[0]["doc_id"]]["rank"])
        for pos, (h, rel) in enumerate(pairs, 1):
            render_hit(s, query, h, rel, pos, mark, show_tr)

with tab_cmp:
    st.write("Aynı sorgu için beş yöntemin ilk 5 sonucu. Türkçe sorguda çevirisiz BM25'in "
             "neden başarısız olduğu burada açıkça görülür. Birden çok yöntemin bulduğu makaleler "
             "işaretlenir.")
    if query.strip() and st.button("Karşılaştır", type="primary", icon=":material/compare_arrows:"):
        res = {}
        for m in ORDER:
            t = time.time()
            res[m] = (s.search(query, m, 5, filters=filters or None, per_doc=1), time.time() - t)
        found = Counter(h["doc_id"] for hs, _ in res.values() for h in hs)
        for c, m in zip(st.columns(len(ORDER)), ORDER):
            hs, dt = res[m]
            with c:
                st.markdown(f"<div class='vl-colhead'><b>{METHOD_SHORT[m]}</b>"
                            f"<span>{m} · {num(dt)} sn</span></div>", unsafe_allow_html=True)
                if not hs:
                    st.caption("— sonuç yok —")
                for h in hs:
                    n = found[h["doc_id"]]
                    chip = f"<span class='vl-chip ev'>{n}/5 yöntem</span>" if n >= 3 else ""
                    st.markdown(
                        f"<div class='vl-mini'><div class='vl-mini-t'><b>{h['rank']}.</b> "
                        f"{html.escape(h['title'])}</div>{chip}"
                        f"<div class='vl-mini-x'>{html.escape(h['text'][:130])}…</div></div>",
                        unsafe_allow_html=True)

with tab_eval:
    st.markdown("#### Yöntemlerin ölçülen başarısı")
    st.caption("MRR@10: ilk alakalı sonucun sırasının tersi (1 = her soruda ilk sonuç alakalı). "
               "Alaka etiketleri büyük dil modeliyle üretilmiş, 100 çiftlik örneklem ikinci bir "
               "modelle kontrol edilmiştir (kappa 0,90); ayrıntılar proje raporundadır.")
    e1, e2 = st.columns(2)
    with e1:
        st.altair_chart(mrr_chart(pd.read_csv(ROOT / "eval" / "results_clinical.csv"),
                                  "Klinik soru testi · 30 soru"), width="stretch")
    with e2:
        st.altair_chart(mrr_chart(pd.read_csv(ROOT / "eval" / "results_synth.csv"),
                                  "Makale bulma testi · 60 soru"), width="stretch")
    st.markdown(
        "- Türkçe sorgularda en iyi yöntem **hibrit füzyon** (klinik soru testi 0,723); İngilizce "
        "sorgularda **hibrit + yeniden sıralama** (0,848). Otomatik seçim buna göre yapılır.\n"
        "- Çeviri yapılmayan BM25, Türkçe soruyu İngilizce metinle eşleştiremez (klinik soru testi 0,086).\n"
        "- Hibrit füzyonda Türkçe ile İngilizce sorgu arasındaki fark klinik soru testinde yalnızca 0,025'tir.")

with tab_about:
    a1, a2 = st.columns([3, 2], gap="large")
    with a1:
        st.image(str(ROOT / "report" / "figures" / "sekil_1.png"),
                 caption="Sistem mimarisi: çevrimdışı hazırlık (gri) ve sorgu akışı (mavi).")
    with a2:
        st.markdown(
            "**Veri.** Frontiers in Veterinary Science ve BMC Veterinary Research dergilerinden "
            f"{thousands(n_docs)} açık erişimli (CC BY / CC0) makale; Europe PMC'den JATS XML olarak "
            f"alınıp {thousands(len(s.recs))} paragrafa ayrıldı.\n\n"
            "**Türkçe soru, İngilizce literatür.** Türkçe sorgu iki yoldan İngilizce metne bağlanır: "
            "makine çevirisiyle İngilizceye çevrilip BM25'e verilir; çok dilli bge-m3 modeli ise "
            "soruyu ve paragrafları çeviri yapmadan aynı anlam uzayına taşır. Hibrit füzyon iki "
            "listeyi birleştirir; çapraz kodlayıcı ilk 50 adayı yeniden sıralayabilir.\n\n"
            "**Cevap üretmez.** Her sonuç makalenin künyesi, DOI'si ve lisansıyla gösterilir; "
            "yorum hekime bırakılır.\n\n"
            "**Sınırlılıklar.** Külliyat iki dergiyle sınırlıdır. Türkçe çeviriler makine "
            "çevirisidir ve veteriner terimlerinde hata yapabilir. Kanıt düzeyi etiketleri otomatik "
            "çıkarılır.")

st.markdown("<div class='vl-footer'>VetLit · Doğal Dil İşleme dersi dönem projesi · "
            "Afyon Kocatepe Üniversitesi Bilgisayar Mühendisliği Bölümü · 2026</div>",
            unsafe_allow_html=True)

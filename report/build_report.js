// rapor_taslak.md -> NLP dersi dönem projesi sonuç raporu (.docx), 2209-A sonuç raporu formatında
// TÜBİTAK 2209-A sonuç raporu şablonunun düzeni: A4, 2,5 cm kenar, Arial; çift çerçeveli ayrı
// kapak sayfası (logolu), Genel Bilgiler tablosu, numaralı bölümler (1–5), yürütücü/danışman
// tablosu ve tarih.
// Kullanım: node build_report.js [girdi.md] [çıktı.docx]
const fs = require("fs");
const path = require("path");
const {
  Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, WidthType, BorderStyle,
  AlignmentType, ShadingType, ImageRun, Footer, PageNumber, LevelFormat, HeadingLevel,
  TableLayoutType, VerticalAlign, HeightRule, PageBorderDisplay, PageBorderOffsetFrom, ExternalHyperlink,
} = require("docx");

const SRC = process.argv[2] || path.join(__dirname, "rapor_taslak.md");
const OUT = process.argv[3] || path.join(__dirname, "NLP_Donem_Projesi_Raporu_Huseyin_YARAR.docx");
const FIG_DIR = path.join(__dirname, "figures");

const FONT = "Arial";
const PAGE_W = 11905, PAGE_H = 16837, MARGIN = 1417;
const CONTENT_W = PAGE_W - 2 * MARGIN; // 9071 DXA
const BODY = 21;   // 10,5 pt
const SMALL = 18;  // 9 pt
const TABLE = 20;  // 10 pt (ana metindeki tablolar)
const TABLE_APPX = 18;  // 9 pt (eklerdeki uzun soru tabloları)
const border = { style: BorderStyle.SINGLE, size: 4, color: "808080" };
const borders = { top: border, bottom: border, left: border, right: border };

// ---------------------------------------------------------------- satır içi biçim
function runs(text, base = {}) {
  const out = [];
  const re = /(https?:\/\/[^\s)<>]+|\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`|\{\{[^}]+\}\})/g;
  let last = 0, m;
  const push = (t, extra = {}) => { if (t) out.push(new TextRun({ text: t, font: FONT, ...base, ...extra })); };
  const link = (url, extra = {}) => out.push(new ExternalHyperlink({ link: url,
    children: [new TextRun({ text: url, font: FONT, ...base, ...extra, color: "0563C1", underline: {} })] }));
  while ((m = re.exec(text)) !== null) {
    push(text.slice(last, m.index));
    const tok = m[0];
    if (/^https?:/.test(tok)) {  // bağlantı: tıklanabilir, mavi ve altı çizili; sondaki noktalama bağlantıya girmez
      const tail = (tok.match(/[.,;:]+$/) || [""])[0];
      link(tok.slice(0, tok.length - tail.length));
      push(tail);
    }
    else if (/^\*\*https?:/.test(tok)) link(tok.slice(2, -2), { bold: true });  // kalın bağlantı
    else if (tok.startsWith("**")) push(tok.slice(2, -2), { bold: true });
    else if (tok.startsWith("{{")) push(tok, { highlight: "yellow", bold: true });
    else if (tok.startsWith("`")) push(tok.slice(1, -1), { font: "Consolas", size: (base.size || BODY) - 2 });
    else push(tok.slice(1, -1), { italics: true });
    last = m.index + tok.length;
  }
  push(text.slice(last));
  return out;
}

const para = (text, opts = {}) => new Paragraph({
  children: runs(text, { size: opts.size || BODY, ...(opts.run || {}) }),
  alignment: opts.align || AlignmentType.JUSTIFIED,
  spacing: { after: opts.after ?? 120, before: opts.before ?? 0, line: opts.line ?? 276 },
  indent: opts.indent, keepNext: opts.keepNext, numbering: opts.numbering,
});

// ---------------------------------------------------------------- tablolar
function splitRow(line) {
  return line.trim().replace(/^\|/, "").replace(/\|$/, "").split("|").map(c => c.trim());
}

function colWidths(rows, n, cw = 105) {
  // 1) her sütun en uzun kelimesini bölmeden sığdırmalı (9 pt Arial ≈ 105 DXA/karakter + iç boşluk; 10 pt ≈ 117)
  // 2) kalan genişlik, sütunların toplam metin uzunluğuna göre orantılı dağıtılır
  const strip = c => c.replace(/\*\*|`|\{\{|\}\}/g, "");
  const minW = Array(n).fill(0), len = Array(n).fill(0);
  rows.forEach(r => r.forEach((c, i) => {
    const t = strip(c);
    const longest = Math.max(0, ...t.split(/[ \t]+/).map(w => w.length));  // bölünmez boşluk (NBSP) birimi sayıya bağlar
    minW[i] = Math.max(minW[i], Math.ceil(longest * cw * 1.1) + 300);  // kalın başlık ve hücre iç boşluğu payı
    len[i] = Math.max(len[i], Math.min(t.length, 160));
  }));
  let w = minW.slice();
  let rest = CONTENT_W - w.reduce((a, b) => a + b, 0);
  if (rest > 0) {
    const extra = len.map((l, i) => Math.max(0, l * cw + 220 - minW[i]));  // tek satıra sığması için gereken ek
    const tot = extra.reduce((a, b) => a + b, 0) || 1;
    w = w.map((x, i) => x + rest * extra[i] / tot);
  }
  const k = CONTENT_W / w.reduce((a, b) => a + b, 0);  // taşma varsa orantılı küçült
  w = w.map(x => Math.floor(x * k));
  w[w.length - 1] += CONTENT_W - w.reduce((a, b) => a + b, 0);
  return w;
}

function table(lines, size = TABLE) {
  const cw = Math.round(105 * size / 18);
  const rows = lines.filter(l => !/^\|\s*:?-{2,}/.test(l.trim())).map(splitRow);
  const n = Math.max(...rows.map(r => r.length));
  rows.forEach(r => { while (r.length < n) r.push(""); });
  const headerEmpty = rows[0].every(c => c === "");
  const body = headerEmpty ? rows.slice(1) : rows;
  const keyValue = headerEmpty && n === 2;
  const widths = keyValue ? [Math.floor(CONTENT_W * 0.32), CONTENT_W - Math.floor(CONTENT_W * 0.32)]
                          : colWidths(body, n, cw);
  // Kısa tablo bölünmesin ve alt yazısıyla aynı sayfada kalsın. Uzun (çok satıra yayılan) tablo
  // sayfa sonunda bölünebilir, yoksa önceki sayfanın altı boş kalır; başlık satırı tekrarlanır ve
  // son satır alt yazıyla birlikte kalır. Satır yüksekliği kaba bir karakter/genişlik tahminidir.
  const strip = c => c.replace(/\*\*|`/g, "");
  const lineCount = body.reduce((sum, r) => sum + Math.max(1, ...r.map((c, ci) =>
    Math.ceil(strip(c).length * cw / Math.max(400, widths[ci] - 200)))), 0);
  const keep = body.length <= 15 && lineCount <= 22;
  const trs = body.map((r, ri) => new TableRow({
    tableHeader: !headerEmpty && ri === 0,
    cantSplit: true,
    children: r.map((c, ci) => {
      const isHead = (!headerEmpty && ri === 0) || (keyValue && ci === 0);
      return new TableCell({
        borders, width: { size: widths[ci], type: WidthType.DXA },
        verticalAlign: VerticalAlign.CENTER,
        shading: isHead ? { fill: "E7E6E6", type: ShadingType.CLEAR, color: "auto" } : undefined,
        margins: { top: 70, bottom: 70, left: 110, right: 110 },
        children: [new Paragraph({
          children: runs(c, { size, bold: isHead || undefined }),
          alignment: AlignmentType.LEFT, spacing: { after: 0, line: 264 },
          keepNext: keep || ri === body.length - 1 || ri === 0,
        })],
      });
    }),
  }));
  return new Table({
    width: { size: CONTENT_W, type: WidthType.DXA }, columnWidths: widths,
    layout: TableLayoutType.FIXED, rows: trs,
  });
}

// ---------------------------------------------------------------- kapak
// Ayrı sayfa, çift çerçeve (2209-A şablonundaki gibi). Üstte AKÜ ve Mühendislik Fakültesi
// logoları (report/assets/; yoksa atlanır), altında ortalı üniversite/bölüm, ders, proje başlığı,
// yürütücü, danışman ve tarih. Bu bir ders projesidir, TÜBİTAK desteği alınmamıştır.
const ASSETS = path.join(__dirname, "assets");
function logo(file, heightPx) {
  const p = path.join(ASSETS, file);
  if (!fs.existsSync(p)) return null;
  const buf = fs.readFileSync(p);
  const w = buf.readUInt32BE(16), h = buf.readUInt32BE(20);
  return new ImageRun({ type: "png", data: buf,
    transformation: { width: Math.round(w * heightPx / h), height: heightPx },
    altText: { title: file, description: file, name: file } });
}
const FRAME = { style: BorderStyle.THICK_THIN_SMALL_GAP, size: 24, color: "000000", space: 28 };
const COVER_BORDERS = {
  pageBorders: { display: PageBorderDisplay.ALL_PAGES, offsetFrom: PageBorderOffsetFrom.TEXT },
  pageBorderTop: FRAME, pageBorderLeft: FRAME,
  pageBorderBottom: { ...FRAME, style: BorderStyle.THIN_THICK_SMALL_GAP },
  pageBorderRight: { ...FRAME, style: BorderStyle.THIN_THICK_SMALL_GAP },
};

function coverPage(meta) {
  const T = (text, extra = {}) => new TextRun({ text, font: FONT, size: 24, ...extra });
  const B = (text, size = 24) => T(text, { bold: true, size });
  const P = (children, before, line = 300) =>
    new Paragraph({ children, alignment: AlignmentType.CENTER, spacing: { before, after: 0, line } });
  const up = x => (x || "").toLocaleUpperCase("tr-TR");
  const [uni, dept] = meta.uni.split(/\s*\/\s*/);
  const logos = [logo("aku_logo.png", 104), logo("aku_muhendislik_logo.png", 104)].filter(Boolean);
  const logoRow = logos.flatMap((l, k) => (k ? [T("                    "), l] : [l]));
  return [
    ...(logoRow.length ? [P(logoRow, 300)] : []),
    P([B(up(uni), 26)], 500),
    P([B(up(dept))], 80),
    P([B("DOĞAL DİL İŞLEME DERSİ")], 1300),
    P([B("DÖNEM PROJESİ SONUÇ RAPORU")], 80),
    P([B(meta.title, 28)], 1300, 340),
    P([B("Proje Yürütücüsü")], 1500),
    P([...runs(meta.owner, { size: 24 })], 60),
    P([B("Danışman")], 400),
    P([...runs(meta.advisor, { size: 24 })], 60),
    ...(meta.repo ? [P([B("Proje Deposu (GitHub)")], 400), P([...runs(meta.repo, { size: 24 })], 60)] : []),
    P([B(meta.date || "Aralık 2026")], 1000),
  ];
}

// ---------------------------------------------------------------- yürütücü / danışman tablosu (imza satırı yok)
function signatureTable(lines) {
  const rows = lines.filter(l => !/^\|\s*:?-{2,}/.test(l.trim())).map(splitRow);
  const half = Math.floor(CONTENT_W / 2);
  const widths = [half, CONTENT_W - half];
  const trs = rows.map((r, ri) => new TableRow({
    cantSplit: true,
    // son boş satır imza içindir
    height: r.every(c => !c) ? { value: 1000, rule: HeightRule.ATLEAST } : undefined,
    children: r.map((c, ci) => new TableCell({
      borders, width: { size: widths[ci], type: WidthType.DXA }, verticalAlign: VerticalAlign.CENTER,
      shading: ri === 0 ? { fill: "E7E6E6", type: ShadingType.CLEAR, color: "auto" } : undefined,
      margins: { top: 100, bottom: 100, left: 90, right: 90 },
      children: [new Paragraph({
        children: runs(c, { size: BODY, bold: ri === 0 || undefined }),
        alignment: AlignmentType.CENTER, spacing: { after: 0 }, keepNext: true,
      })],
    })),
  }));
  return new Table({ width: { size: CONTENT_W, type: WidthType.DXA }, columnWidths: widths,
                     layout: TableLayoutType.FIXED, rows: trs });
}

// ---------------------------------------------------------------- şekiller
function figure(key, caption) {
  // İsteğe bağlı genişlik oranı: {{SEKIL_3: alt yazı | 0.85}} (sayfaya sığmayan uzun ekran görüntüleri için)
  let ratio = 1;
  const r = caption.match(/^(.*?)\s*\|\s*([\d.]+)\s*$/);
  if (r) { caption = r[1]; ratio = parseFloat(r[2]); }
  const file = path.join(FIG_DIR, `${key.toLowerCase()}.png`);
  if (!fs.existsSync(file)) return [para(`{{${key}: ${caption}}}`, { align: AlignmentType.CENTER })];
  const buf = fs.readFileSync(file);
  // PNG boyutu: IHDR (bayt 16-23)
  const w = buf.readUInt32BE(16), h = buf.readUInt32BE(20);
  const maxW = 600 * ratio; // px (600 px ≈ 15,9 cm)
  const scale = Math.min(1, maxW / w);
  return [new Paragraph({
    children: [new ImageRun({ type: "png", data: buf, transformation: { width: Math.round(w * scale), height: Math.round(h * scale) },
                              altText: { title: caption, description: caption, name: key } })],
    alignment: AlignmentType.CENTER, spacing: { after: 60 }, keepNext: true,
  })];
}

// ---------------------------------------------------------------- markdown -> blok
function build(md) {
  const lines = md.replace(/\r/g, "").split("\n");
  const blocks = [];
  const meta = { title: "", owner: "", advisor: "", uni: "{{UNIVERSITE_BOLUM}}" };
  let i = 0, inRefs = false, inSignature = false, inAppx = false;

  // meta: proje başlığı ve genel bilgiler tablosu
  const t = md.match(/\*\*PROJE BAŞLIĞI:\s*(.+?)\*\*/);
  if (t) meta.title = t[1].trim();
  const owner = md.match(/\| PROJE YÜRÜTÜCÜSÜNÜN ADI \| (.+?) \|/);
  if (owner) meta.owner = owner[1].trim();
  const adv = md.match(/\| DANIŞMANIN ADI \| (.+?) \|/);
  if (adv) meta.advisor = adv[1].trim();
  const repo = md.match(/\| PROJE DEPOSU \(GITHUB\) \| (.+?) \|/);
  if (repo) meta.repo = repo[1].trim();
  const uni = md.match(/<!--\s*UNIVERSITE:\s*(.+?)\s*-->/);
  if (uni) meta.uni = uni[1].trim();

  while (i < lines.length) {
    const L = lines[i];
    const s = L.trim();
    if (!s || s.startsWith("<!--")) { i++; continue; }
    if (s.startsWith("# ") || s.startsWith("**PROJE BAŞLIĞI")) { i++; continue; }  // kapakta
    if (s.startsWith("## ")) {
      const h = s.slice(3);
      inRefs = h.startsWith("KAYNAKLAR");
      if (h.startsWith("EKLER")) inAppx = true;
      inSignature = false;
      blocks.push(new Paragraph({
        heading: HeadingLevel.HEADING_1, children: runs(h, { size: 24, bold: true }),
        spacing: { before: 280, after: 140 }, keepNext: true,
        pageBreakBefore: h.startsWith("EKLER"),
      }));
      i++; continue;
    }
    if (s.startsWith("### ")) {
      blocks.push(new Paragraph({
        heading: HeadingLevel.HEADING_2, children: runs(s.slice(4), { size: 22, bold: true }),
        spacing: { before: 200, after: 100 }, keepNext: true,
      }));
      i++; continue;
    }
    if (s.startsWith("|")) {
      const tl = [];
      while (i < lines.length && lines[i].trim().startsWith("|")) tl.push(lines[i++]);
      if (/^\|\s*PROJE YÜRÜTÜCÜSÜ\s*\|/.test(tl[0].trim())) {  // sondaki isim tablosu (imzasız)
        inSignature = true;
        blocks.push(new Paragraph({ children: [], spacing: { before: 240, after: 0 }, keepNext: true }),
                    signatureTable(tl), new Paragraph({ children: [], spacing: { after: 60 } }));
        continue;
      }
      // alt yazı tablonun hemen altındaysa ara boşluk da ona bağlanır (alt yazı sonraki sayfaya kaçmasın)
      let j = i;
      while (j < lines.length && !lines[j].trim()) j++;
      const captionNext = j < lines.length && /^\*Tablo /.test(lines[j].trim());
      blocks.push(table(tl, inAppx ? TABLE_APPX : TABLE), new Paragraph({ children: [], spacing: { after: 60 }, keepNext: captionNext }));
      continue;
    }
    const fig = s.match(/^\{\{(SEKIL_\d+):\s*(.+?)\}\}$/);
    if (fig) { blocks.push(...figure(fig[1], fig[2])); i++; continue; }
    if (/^\*(Tablo|Şekil) [A-Z]?\d+\./.test(s)) {
      blocks.push(para(s, { size: SMALL, align: AlignmentType.CENTER, after: 200 }));
      i++; continue;
    }
    if (/^- /.test(s)) {
      while (i < lines.length && /^- /.test(lines[i].trim())) {
        blocks.push(para(lines[i].trim().slice(2), { numbering: { reference: "bullets", level: 0 }, after: 60 }));
        i++;
      }
      blocks.push(new Paragraph({ children: [], spacing: { after: 40 } }));
      continue;
    }
    if (/^\d+\. /.test(s)) {
      const ref = `num${i}`;
      numberedRefs.push(ref);
      while (i < lines.length && /^\d+\. /.test(lines[i].trim())) {
        blocks.push(para(lines[i].trim().replace(/^\d+\. /, ""), { numbering: { reference: ref, level: 0 }, after: 60 }));
        i++;
      }
      blocks.push(new Paragraph({ children: [], spacing: { after: 40 } }));
      continue;
    }
    // paragraf: ardışık satırları birleştir
    const buf = [];
    while (i < lines.length && lines[i].trim() && !/^(#|\||- |\d+\. |\{\{SEKIL)/.test(lines[i].trim())) {
      buf.push(lines[i].trim()); i++;
    }
    const text = buf.join(" ");
    if (inSignature || text.startsWith("Tarih:")) blocks.push(para(text, { align: AlignmentType.LEFT, before: 200 }));
    else if (inRefs) blocks.push(para(text, { size: SMALL + 1, align: AlignmentType.LEFT, indent: { left: 425, hanging: 425 }, after: 80 }));
    else blocks.push(para(text, { keepNext: /^\*\*[^*]+\*\*$/.test(text) || undefined }));  // tek başına kalın ara başlık sonraki blokla kalsın
  }
  return { meta, blocks };
}

const numberedRefs = [];
const md = fs.readFileSync(SRC, "utf8");
const { meta, blocks: children } = build(md);
const PAGE = { size: { width: PAGE_W, height: PAGE_H }, margin: { top: MARGIN, bottom: MARGIN, left: MARGIN, right: MARGIN } };

const doc = new Document({
  creator: "Hüseyin YARAR",
  title: "Doğal Dil İşleme Dersi Dönem Projesi Sonuç Raporu",
  styles: {
    default: { document: { run: { font: FONT, size: BODY } } },
    paragraphStyles: [
      { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: FONT, size: 24, bold: true }, paragraph: { spacing: { before: 280, after: 140 }, keepNext: true, outlineLevel: 0 } },
      { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: FONT, size: 22, bold: true }, paragraph: { spacing: { before: 200, after: 100 }, keepNext: true, outlineLevel: 1 } },
    ],
  },
  numbering: {
    config: [
      { reference: "bullets", levels: [{ level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT,
        style: { paragraph: { indent: { left: 425, hanging: 283 } } } }] },
      ...numberedRefs.map(ref => ({ reference: ref, levels: [{ level: 0, format: LevelFormat.DECIMAL, text: "%1.",
        alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 425, hanging: 283 } } } }] })),
    ],
  },
  sections: [{
    // kapak: çerçevesiz, sayfa numarasız (COVER_BORDERS kullanılmıyor)
    properties: { page: { ...PAGE } },
    children: coverPage(meta),
  }, {
    // rapor: Genel Bilgiler'den başlar, numara 1'den
    properties: { page: { ...PAGE, pageNumbers: { start: 1 } } },
    footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER,
      children: [new TextRun({ children: [PageNumber.CURRENT], font: FONT, size: SMALL })] })] }) },
    children,
  }],
});

Packer.toBuffer(doc).then(b => { fs.writeFileSync(OUT, b); console.log("yazıldı:", OUT); });

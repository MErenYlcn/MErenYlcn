#!/usr/bin/env python3
"""Profil panellerini üretir: assets/<panel>-<tema>.svg ve mobil sürümleri (-m-).

İçeriği değiştirmek için aşağıdaki veri bloklarını düzenle ve çalıştır:
    pip install fonttools brotli && python3 .github/scripts/gen_panels.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from svgkit import ACCENT, CUBE, ROOT, THEMES, Doc, cube_icon, font, icon, icon_hex, wrap, write  # noqa: E402

OUT = os.path.join(ROOT, "assets")

# ---------------------------------------------------------------- içerik
NAME = "M. Eren Yalçın"
TAGLINE = "Speedcuber ve geliştirici. Türkçe ve ücretsiz bir speedcubing platformu olan Rubik Academy'yi kuruyorum."

# Küp yüzü desenleri (CUBE indeksleri: 0 kırmızı, 1 turuncu, 2 sarı, 3 yeşil, 4 mavi, 5 beyaz)
P = {
    "solved": [5] * 9,
    "cross": [0, 5, 0, 5, 5, 5, 0, 5, 0],
    "check": [5, 2, 5, 2, 5, 2, 5, 2, 5],
    "oll": [2, 0, 2, 4, 2, 4, 2, 0, 2],
    "pll": [3, 3, 4, 0, 0, 0, 4, 3, 3],
    "roux": [4, 5, 4, 4, 5, 4, 4, 5, 4],
    "timer": [1, 1, 1, 5, 1, 5, 5, 1, 5],
    "magnet": [0, 5, 4, 0, 5, 4, 0, 5, 4],
    "live": [3, 2, 0, 2, 0, 3, 0, 3, 2],
    "daily": [1, 1, 1, 1, 5, 1, 1, 1, 1],
    "record": [2, 2, 2, 5, 2, 5, 5, 2, 5],
    "solver": [3, 1, 4, 0, 5, 2, 4, 3, 1],
    "lesson": [5, 5, 5, 3, 3, 3, 3, 3, 3],
}

# (başlık, [(ikon, düğüm başlığı, alt yazı), ...]); ikon: "si:<slug>", "cube:<desen>", "tag:<XX>"
GROUPS = [
    ("Küp", [
        ("cube:solved", "3x3 tekil", "6.73 saniye"),
        ("cube:oll", "CFOP", "full OLL + PLL"),
        ("cube:roux", "Roux", "sırada Belt ve ZZ"),
    ]),
    ("Öğret", [
        ("cube:pll", "Algoritmalar", "1.400+ vaka"),
        ("cube:cross", "Antrenörler", "tanıma, F2L, TPS"),
        ("cube:lesson", "Dersler", "sıfırdan öğrenme yolu"),
    ]),
    ("Ölç", [
        ("si:bluetooth", "Akıllı küp", "Web Bluetooth"),
        ("cube:timer", "Stackmat", "kablolu timer"),
        ("cube:magnet", "Mıknatıs, kamera", "sensörler, MediaPipe"),
    ]),
    ("Yarış", [
        ("cube:live", "Canlı yarışmalar", "evden, aynı karıştırma"),
        ("cube:daily", "Günün karıştırması", "günlük sıralama"),
        ("cube:record", "Rekorlar", "tekil, Ao5, Ao12"),
    ]),
    ("Kur", [
        ("si:javascript", "Web", "HTML, CSS, JavaScript"),
        ("si:firebase", "Veritabanı", "Firebase, Firestore"),
        ("si:android", "Android", "Java, WebView"),
    ]),
    ("Göster", [
        ("si:threedotjs", "3D küp", "Three.js, cubing.js"),
        ("cube:solver", "Küp çözücü", "Web Worker"),
        ("si:pwa", "PWA", "çevrimdışı çalışır"),
    ]),
    ("Otomatikleştir", [
        ("si:githubactions", "GitHub Actions", "bu profilin kartları"),
        ("si:python", "Python", "arama dizini, görseller"),
        ("si:git", "Git", "sürüm kontrolü"),
    ]),
    ("Konuş", [
        ("tag:TR", "Türkçe", "ana dilim"),
        ("tag:EN", "İngilizce", "biliyorum"),
        ("tag:DE", "Almanca", "öğreniyorum"),
    ]),
]
# Sütunlar arası bağlantılar (soldaki düğüm, sağdaki düğüm)
LINKS = [(0, 0), (0, 1), (1, 1), (1, 2), (2, 2), (2, 0)]

STATS = [("6.73", "3x3 tekil"), ("398+", "kullanıcı"), ("1.400+", "algoritma"), ("2020", "küpe başladım")]

ACADEMY_TITLE = "Rubik Academy"
ACADEMY_URL = "rubikacademy.fun"
ACADEMY_LEAD = (
    "Türkiye'de Türkçe speedcubing kaynağı bulmak zor. Bu fikri yaklaşık iki yıl düşündüm, "
    "dokuz ay önce kodlamaya başladım. Bugün 398'den fazla kişinin kullandığı, ücretsiz bir öğrenme ve yarışma platformu."
)
BLOCKS = [
    ("Antrenörler", "Seçtiğin vakaları karışık sorar, süreni ve gelişimini kaydeder. PLL, OLL ve CLL tanıma, Cross, X-Cross, F2L, look-ahead ve TPS çalışmaları."),
    ("Siteye özel timer", "Stackmat ve SpeedStacks ile kablolu, akıllı küplerle Bluetooth üzerinden çalışır. Mıknatıs ve kamera modları da var."),
    ("1.400+ algoritma", "3x3'ten Megaminx'e, Roux'dan 3BLD'ye. Her vaka için diyagram, alternatif algoritmalar ve animasyonlu oynatıcı."),
    ("Canlı ev yarışmaları", "Herkes aynı karıştırmayı çözer, sıralama anında güncellenir. Turlar, final ve şampiyon; ilk üçe başarı sertifikası."),
    ("Küp çözücü", "Renkleri gir ya da kamerayla tara, çözümü 3D küp üzerinde adım adım izle."),
    ("Android uygulaması", "Google Play'e çıkmak üzere, şu an kapalı testte. Test kullanıcısı arıyorum: rubikacademy.iletisim@gmail.com"),
]
ABOUT_TITLE = "Hakkımda"
ABOUT = (
    "17 yaşındayım, lise son sınıftayım. 2020'den beri küp çözüyorum, WCA ID'm 2024YALC04. "
    "Main küpüm MoYu WeiLong WRM V11 (8 mıknatıs, Ballcore); her WCA kategorisinden toplam 30'dan fazla küpüm var. "
    "Türkçe ve İngilizce biliyorum, Almanca öğreniyorum. İş birliğine açığım, yazman yeterli."
)

STACK = [
    ("Diller", [("javascript", "JavaScript"), ("html5", "HTML"), ("css3", "CSS"), ("openjdk", "Java"), ("python", "Python")]),
    ("Web ve veri", [("firebase", "Firebase"), ("threedotjs", "Three.js"), ("pwa", "PWA"), ("bluetooth", "Web Bluetooth")]),
    ("Mobil", [("android", "Android"), ("androidstudio", "Android Studio"), ("googleplay", "Google Play")]),
    ("Araçlar", [("git", "Git"), ("github", "GitHub"), ("githubactions", "GitHub Actions"), ("googlechrome", "Chrome")]),
]

LINK_PILLS = [
    ("web", "cube:solved", "rubikacademy.fun"),
    ("instagram", "si:instagram", "@rubikacademyy"),
    ("youtube", "si:youtube", "@rubikacademyy"),
    ("tiktok", "si:tiktok", "@rubikacademyy"),
    ("mail", "si:gmail", "rubikacademy.iletisim@gmail.com"),
]


# ---------------------------------------------------------------- yardımcılar
def lum(hexc):
    h = hexc.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def brand(doc, slug, x, y, size, t, theme):
    col = icon_hex(slug)
    if theme == "dark" and lum(col) < 0.18:
        col = t["text"]
    if theme == "light" and lum(col) > 0.85:
        col = t["text"]
    icon(doc, slug, x, y, size, col)


def draw_icon(doc, spec, x, y, size, t, theme):
    kind, val = spec.split(":", 1)
    if kind == "si":
        brand(doc, val, x, y, size, t, theme)
    elif kind == "cube":
        cube_icon(doc, x, y, size, P[val])
    elif kind == "tag":
        doc.add(f'<rect x="{x}" y="{y}" width="{size}" height="{size}" rx="6" fill="none" stroke="{ACCENT}" stroke-width="1.6"/>')
        doc.text(x + size / 2, y + size / 2 + 4.5, val, 12.5, mono=True, fill=ACCENT, anchor="middle")


FLOW_CSS = (
    "@keyframes flow{to{stroke-dashoffset:-60}}"
    ".fl{fill:none;stroke-width:2;stroke-dasharray:6 54;stroke-linecap:round;animation:flow 2.4s linear infinite}"
    "@media (prefers-reduced-motion:reduce){.fl{animation:none}}"
)


def wire(doc, d, t, i):
    doc.add(f'<path d="{d}" fill="none" stroke="{t["line"]}" stroke-width="1.2"/>')
    col = CUBE[i % 5]
    doc.add(f'<path class="fl" d="{d}" stroke="{col}" style="animation-delay:-{(i * 0.37) % 2.4:.2f}s"/>')


# ---------------------------------------------------------------- panel: harita
def hero(theme, mobile):
    t = THEMES[theme]
    W = 640 if mobile else 1200
    cols = 2 if mobile else 4
    colw = 280 if mobile else 252
    gapx = (W - cols * colw) / (cols - 1)
    nodeh, nodeg = 62, 10
    label = f"{NAME}. {TAGLINE} " + " ".join(
        f"{g}: " + ", ".join(f"{a} ({b})" for _, a, b in nodes) + "." for g, nodes in GROUPS
    )
    doc = Doc(W, 0, label)
    doc.style.append(FLOW_CSS)

    name_size = 64 if mobile else 84
    doc.text(0, name_size * 0.86, NAME, name_size, 800, t["text"])
    y = name_size + 22
    for line in wrap(TAGLINE, 20 if mobile else 22, W):
        y += 30 if mobile else 32
        doc.text(0, y, line, 20 if mobile else 22, 400, t["text"])
    y += 34

    rows = [GROUPS[i:i + cols] for i in range(0, len(GROUPS), cols)]
    group_h = 34 + 3 * nodeh + 2 * nodeg
    row_gap = 40
    k = 0
    for ri, row in enumerate(rows):
        top = y
        node_top = top + 34
        # sütunlar arası teller
        for ci in range(len(row) - 1):
            x1 = ci * (colw + gapx) + colw
            x2 = x1 + gapx
            for a, b in LINKS:
                y1 = node_top + a * (nodeh + nodeg) + nodeh / 2
                y2 = node_top + b * (nodeh + nodeg) + nodeh / 2
                mx = (x1 + x2) / 2
                wire(doc, f"M{x1:.1f} {y1:.1f}C{mx:.1f} {y1:.1f} {mx:.1f} {y2:.1f} {x2:.1f} {y2:.1f}", t, k)
                k += 1
        # satırlar arası yol
        if ri < len(rows) - 1:
            bus = top + group_h + row_gap / 2
            wire(doc, f"M{colw / 2:.1f} {bus:.1f}H{W - 28:.1f}", t, k)
            k += 1
            for ci in range(cols):
                cx = ci * (colw + gapx) + colw / 2
                wire(doc, f"M{cx:.1f} {top + group_h:.1f}V{bus:.1f}", t, k)
                k += 1
                nx = ci * (colw + gapx) + colw - 28
                wire(doc, f"M{nx:.1f} {bus:.1f}V{top + group_h + row_gap + 34:.1f}", t, k)
                k += 1
        # gruplar
        for ci, (title, nodes) in enumerate(row):
            gx = ci * (colw + gapx)
            doc.text(gx, top + 22, title, 22, 800, t["text"])
            for ni, (ic, a, b) in enumerate(nodes):
                ny = node_top + ni * (nodeh + nodeg)
                doc.add(f'<rect x="{gx + .5:.1f}" y="{ny + .5:.1f}" width="{colw - 1}" height="{nodeh - 1}" rx="6" fill="{t["card"]}" stroke="{t["line"]}"/>')
                draw_icon(doc, ic, gx + 14, ny + 17, 28, t, theme)
                doc.text(gx + 56, ny + 28, a, 18, 600, t["text"])
                doc.text(gx + 56, ny + 47, b, 13.5, 400, t["muted"])
        y = top + group_h + row_gap
    y -= row_gap

    # sayılar şeridi
    y += 34
    doc.add(f'<path d="M0 {y}H{W}" stroke="{t["line"]}"/>')
    per = 2 if mobile else 4
    cw = W / per
    for i, (num, lab) in enumerate(STATS):
        r, c = divmod(i, per)
        sx, sy = c * cw, y + 58 + r * 64
        w = doc.text(sx, sy, num, 40, 800, t["text"])
        doc.text(sx + w + 12, sy, lab, 15, mono=True, fill=t["muted"])
    y += 58 + (len(STATS) // per - 1) * 64 + 26
    doc.add(f'<path d="M0 {y}H{W}" stroke="{t["line"]}"/>')
    doc.h = y + 2
    return doc


# ---------------------------------------------------------------- panel: Rubik Academy
def academy(theme, mobile):
    t = THEMES[theme]
    W = 640 if mobile else 1200
    label = f"{ACADEMY_TITLE} ({ACADEMY_URL}). {ACADEMY_LEAD} " + " ".join(f"{a}: {b}" for a, b in BLOCKS) + f" {ABOUT_TITLE}: {ABOUT}"
    doc = Doc(W, 0, label)
    y = 50
    w = doc.text(0, y, ACADEMY_TITLE, 46, 800, t["text"])
    if mobile:
        y += 30
        doc.text(0, y, ACADEMY_URL, 16, mono=True, fill=ACCENT)
    else:
        doc.text(w + 18, y, ACADEMY_URL, 17, mono=True, fill=ACCENT)
    y += 10
    for line in wrap(ACADEMY_LEAD, 19, W):
        y += 30
        doc.text(0, y, line, 19, 400, t["text"])
    y += 22

    cols = 1 if mobile else 2
    gap = 48
    cw = (W - (cols - 1) * gap) / cols
    for i in range(0, len(BLOCKS), cols):
        doc.add(f'<path d="M0 {y}H{W}" stroke="{t["line"]}"/>' if mobile else
                "".join(f'<path d="M{c * (cw + gap):.1f} {y}h{cw:.1f}" stroke="{t["line"]}"/>' for c in range(cols)))
        row_h = 0
        for c in range(cols):
            if i + c >= len(BLOCKS):
                break
            title, body = BLOCKS[i + c]
            bx = c * (cw + gap)
            cube_icon(doc, bx, y + 22, 18, [(i + c + j) % 5 for j in range(9)], gap=1.2)
            doc.text(bx + 28, y + 38, title, 24, 800, t["text"])
            ly = y + 38
            for line in wrap(body, 17, cw):
                ly += 27
                doc.text(bx, ly, line, 17, 400, t["text"])
            row_h = max(row_h, ly - y)
        y += row_h + 24
    doc.add(f'<path d="M0 {y}H{W}" stroke="{t["line"]}"/>')
    y += 40
    doc.text(0, y, ABOUT_TITLE, 24, 800, t["text"])
    for line in wrap(ABOUT, 17, W):
        y += 27
        doc.text(0, y, line, 17, 400, t["text"])
    doc.h = y + 16
    return doc


# ---------------------------------------------------------------- panel: teknolojiler
def stack(theme, mobile):
    t = THEMES[theme]
    W = 640 if mobile else 1200
    cols = 2 if mobile else 4
    cw = W / cols
    label = "Teknolojiler. " + " ".join(f"{g}: " + ", ".join(n for _, n in items) + "." for g, items in STACK)
    doc = Doc(W, 0, label)
    y0, maxy = 0, 0
    for i in range(0, len(STACK), cols):
        row_max = 0
        for c, (title, items) in enumerate(STACK[i:i + cols]):
            x = c * cw
            doc.text(x, y0 + 26, title, 22, 800, t["text"])
            y = y0 + 40
            for slug, nm in items:
                brand(doc, slug, x, y + 10, 24, t, theme)
                doc.text(x + 38, y + 29, nm, 18, 400, t["text"])
                y += 46
            row_max = max(row_max, y)
        y0 = row_max + 24
        maxy = row_max
    doc.h = maxy + 8
    return doc


# ---------------------------------------------------------------- bağlantı hapları
def pill(theme, spec, text):
    t = THEMES[theme]
    size = 14.5
    W, H = max(270, int(font(400, True).width(text, size) + 70)), 44
    doc = Doc(W, H, text)
    doc.add(f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="22" fill="{t["card"]}" stroke="{t["line"]}"/>')
    draw_icon(doc, spec, 16, 12, 20, t, theme)
    doc.text(48, 27.5, text, size, mono=True, fill=t["text"])
    return doc


def main():
    for theme in THEMES:
        for mobile in (False, True):
            suf = ("-m-" if mobile else "-") + theme
            write(os.path.join(OUT, f"harita{suf}.svg"), hero(theme, mobile))
            write(os.path.join(OUT, f"academy{suf}.svg"), academy(theme, mobile))
            write(os.path.join(OUT, f"teknoloji{suf}.svg"), stack(theme, mobile))
        for key, spec, text in LINK_PILLS:
            write(os.path.join(OUT, f"link-{key}-{theme}.svg"), pill(theme, spec, text))
    print("paneller üretildi:", OUT)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Profil panellerini üretir: assets/<panel>-<tema>.svg ve mobil sürümleri (-m-).

Paneller:
  giris     : isim, kısa tanıtım, sayılar ve kendini çözen 3D küp
  alanlar   : üç sütunda kartlar (Küp, Rubik Academy, Geliştirme)
  mimari    : Rubik Academy nasıl çalışıyor (diyagram)
  cozum     : Rubik Academy'nin hikâyesi, CFOP adımlarıyla (Cross, F2L, OLL, PLL)
  teknoloji : teknoloji çipleri ve hakkımda
  link-*    : bağlantı butonları

İçeriği değiştirmek için aşağıdaki veri bloklarını düzenle ve çalıştır:
    pip install fonttools brotli && python3 .github/scripts/gen_panels.py
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from svgkit import ROOT, THEMES, Doc, font, icon, icon_hex, wrap, write  # noqa: E402

OUT = os.path.join(ROOT, "assets")

# Küp renkleri (Batı renk düzeni)
W_, Y_, G_, B_, R_, O_ = "#f3f4f6", "#facc15", "#22c55e", "#3b82f6", "#ef4444", "#f97316"
GRAY = "#4b5563"
BODY = "#111318"
INK = "#0b0f17"

# ---------------------------------------------------------------- içerik
NAME = "M. Eren Yalçın"
OVERLINE = "SPEEDCUBER  /  GELİŞTİRİCİ  /  RUBIK ACADEMY KURUCUSU"
TAGLINE = "Türkçe speedcubing içeriği az olduğu için Rubik Academy'yi kuruyorum: küpü sıfırdan öğrenmek ve hızlanmak isteyen herkes için ücretsiz bir platform."
STATS = [("6.73", "3x3 en iyi tekil", O_), ("398+", "Rubik Academy kullanıcısı", G_),
         ("1.400+", "algoritma", B_), ("2020", "küpe başladığım yıl", R_)]

# Üç sütun: (başlık, renk, [(ikon, başlık, alt yazı), ...]); ikon: "si:<slug>" ya da "cube:<renk>"
AREAS = [
    ("Küp", O_, [
        ("cube:O", "3x3 tekil 6.73", "en iyi süre"),
        ("cube:O", "CFOP", "full OLL + PLL"),
        ("cube:O", "Roux", "sırada Belt ve ZZ var"),
        ("cube:O", "WCA 2024YALC04", "main: MoYu WRM V11"),
    ]),
    ("Rubik Academy", G_, [
        ("cube:G", "1.400+ algoritma", "3x3'ten Megaminx'e, 3BLD"),
        ("cube:G", "Antrenörler", "tanıma, F2L, look-ahead, TPS"),
        ("cube:G", "Siteye özel timer", "Stackmat, Bluetooth, mıknatıs"),
        ("cube:G", "Canlı yarışmalar", "evden, aynı karıştırmayla"),
    ]),
    ("Geliştirme", B_, [
        ("si:javascript", "Web", "HTML, CSS, JavaScript"),
        ("si:firebase", "Firebase", "Auth, Firestore"),
        ("si:android", "Android", "Java, WebView"),
        ("si:threedotjs", "3D küp", "Three.js, cubing.js"),
    ]),
]

# CFOP adımları: (adım, başlık, metin)
STEPS = [
    ("CROSS", "Fikir", "Türkçe speedcubing kaynağı yok denecek kadar az. Fikir yaklaşık iki yıl önce doğdu."),
    ("F2L", "Geliştirme", "Dokuz ay önce kodlamaya başladım: algoritmalar, antrenörler, timer ve yarışmalar."),
    ("OLL", "Bugün", "398+ kullanıcı, 165 kayıtlı hesap ve 1.400'den fazla algoritma."),
    ("PLL", "Sırada", "Android uygulaması Google Play'e çıkıyor. Kapalı testte, test kullanıcısı arıyorum."),
]

TECH = ["javascript:JavaScript", "html5:HTML", "css3:CSS", "openjdk:Java", "python:Python",
        "firebase:Firebase", "threedotjs:Three.js", "pwa:PWA", "bluetooth:Web Bluetooth",
        "android:Android", "androidstudio:Android Studio", "googleplay:Google Play",
        "git:Git", "github:GitHub", "githubactions:GitHub Actions", "googlechrome:Chrome"]
ABOUT_TITLE = "Hakkımda"
ABOUT = (
    "17 yaşındayım, lise son sınıftayım. 2020'den beri küp çözüyorum ve her WCA kategorisinden toplam 30'dan fazla küpüm var. "
    "Türkçe ve İngilizce biliyorum, Almanca öğreniyorum. İş birliğine açığım."
)

# Bağlantılar: (anahtar, ikon, etiket, renk)
LINKS = [
    ("web", None, "rubikacademy.fun", O_),
    ("instagram", "instagram", "Instagram", R_),
    ("youtube", "youtube", "YouTube", Y_),
    ("tiktok", "tiktok", "TikTok", B_),
    ("mail", "gmail", "E-posta", G_),
]

# "Rubik Academy nasıl çalışıyor?" diyagramı: (başlık, renk, [(ikon, başlık, alt yazı), ...])
# Kaynak: rubikacademy reposundaki kod (js/, sw.js, .github/push, android/)
ARCH_TITLE = "Rubik Academy nasıl çalışıyor?"
ARCH_SUB = "siteden telefona, küpten sıralamaya"
ARCH = [
    [  # 1. satır: bir çözüm nasıl kaydedilir
        ("Küpten", O_, [
            ("si:bluetooth", "Akıllı küp", "Web Bluetooth: GAN, MoYu, QiYi"),
            ("cube:O", "Stackmat", "mikrofon girişinden sinyal"),
            ("cube:O", "Kamera timer", "MediaPipe el algılama"),
            ("cube:O", "Mıknatıs timer", "telefonun manyetometresi"),
        ]),
        ("Tarayıcıda", Y_, [
            ("cube:Y", "Timer çekirdeği", "süre, Ao5, Ao12, ceza"),
            ("si:threedotjs", "3D küp", "Three.js, cubing.js"),
            ("cube:Y", "Küp çözücü", "Web Worker, Kociemba"),
            ("si:pwa", "Service Worker", "önbellek, çevrimdışı"),
        ]),
        ("Firebase'de", R_, [
            ("si:firebase", "Giriş", "Google, e-posta bağlantısı"),
            ("si:firebase", "Firestore", "profil, süreler, rekorlar"),
            ("cube:R", "Canlı yarışma", "onSnapshot ile anlık"),
            ("si:githubactions", "Güvenlik kuralları", "Actions ile yayınlanır"),
        ]),
        ("Kullanıcıya", G_, [
            ("cube:G", "Sıralama", "anında güncellenir"),
            ("cube:G", "Sertifika", "jsPDF ile ilk 3'e"),
            ("si:googlechrome", "Web bildirimi", "Web Push, VAPID"),
            ("si:android", "Android", "WebView, BLE köprüsü, widget"),
        ]),
    ],
    [  # 2. satır: bir bildirim nasıl gider
        ("Kaynak", B_, [
            ("cube:B", "Duyuru", "broadcasts, herkese"),
            ("cube:B", "Kişisel bildirim", "users/…/notifications"),
            ("cube:B", "Yarışma hatırlatma", "lobide açılan yarışma"),
        ]),
        ("GitHub Actions", W_, [
            ("si:githubactions", "Canlı dinleyici", "onSnapshot, ~5,5 saat açık"),
            ("si:githubactions", "Saatlik yedek", "kaçanı toplar"),
            ("cube:W", "Tek gönderim", "pushed alanı, transaction"),
        ]),
        ("Gönderim", Y_, [
            ("si:googlechrome", "Web Push", "VAPID anahtarı"),
            ("si:firebase", "FCM", "Firebase Cloud Messaging"),
            ("cube:Y", "Temizlik", "ölü abonelik silinir"),
        ]),
        ("Cihazda", G_, [
            ("si:pwa", "Tarayıcı", "Service Worker gösterir"),
            ("si:android", "Android", "PushService gösterir"),
            ("cube:G", "Tıklayınca", "ilgili sayfa açılır"),
        ]),
    ],
]
ARCH_ROW_TITLES = ["Bir çözüm nasıl kaydedilir", "Bir bildirim nasıl gider"]
# Satır içi bağlantılar: (sol düğüm, sağ düğüm), her komşu sütun çifti için
ARCH_LINKS = [
    [[(0, 0), (1, 0), (2, 0), (3, 0)], [(0, 1), (0, 2)], [(1, 0), (2, 0), (2, 1), (1, 3)]],
    [[(0, 0), (1, 0), (2, 0), (2, 1)], [(0, 0), (0, 1), (1, 0), (1, 1)], [(0, 0), (1, 1), (0, 2), (1, 2)]],
]

CUBE_COL = {"O": O_, "G": G_, "B": B_, "R": R_, "Y": Y_, "W": W_}

# ---------------------------------------------------------------- çizim yardımcıları
def lum(hexc):
    h = hexc.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def brand(doc, slug, x, y, size, t, theme, on=None):
    """Marka ikonu; zemine göre okunmayan renkleri metin rengine çevirir."""
    col = icon_hex(slug)
    bg = on or ("#0d1117" if theme == "dark" else "#ffffff")
    if abs(lum(col) - lum(bg)) < 0.25:
        col = INK if lum(bg) > 0.5 else "#f0f6fc"
    icon(doc, slug, x, y, size, col)


def poly(doc, pts, fill, extra=""):
    p = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    doc.add(f'<polygon points="{p}" fill="{fill}"{extra}/>')


def iso_cube(doc, cx, cy, s, top, left, right, anim=None):
    """İzometrik küp. cx,cy üst köşe; s kenar uzunluğu. top/left/right: 9 renk.

    anim: (çözülmüş renkler (top,left,right), süre, sıra fonksiyonu) verilirse
    çıkartmalar karışık renkten çözülmüş renge geçer ve döngü tekrar eder.
    """
    c30, s30 = math.cos(math.pi / 6), 0.5
    u = (s * c30, s * s30)
    v = (-s * c30, s * s30)
    d = (0, s)
    O = (cx, cy)

    def add(a, b):
        return (a[0] + b[0], a[1] + b[1])

    def mul(a, k):
        return (a[0] * k, a[1] * k)

    faces = [
        (O, u, v, top),
        (add(O, v), u, d, left),
        (add(add(O, u), v), mul(v, -1), d, right),
    ]
    # gövde
    poly(doc, [O, add(O, u), add(add(O, u), d), add(add(add(O, u), v), d), add(add(O, v), d), add(O, v)], BODY)
    pad = 0.07
    for fi, (org, a, b, cols) in enumerate(faces):
        for i in range(3):
            for j in range(3):
                p0 = add(add(org, mul(a, (i + pad) / 3)), mul(b, (j + pad) / 3))
                p1 = add(p0, mul(a, (1 - 2 * pad) / 3))
                p2 = add(p1, mul(b, (1 - 2 * pad) / 3))
                p3 = add(p0, mul(b, (1 - 2 * pad) / 3))
                k = j * 3 + i
                col = cols[k]
                extra = ""
                if anim:
                    solved, dur, order = anim
                    sc = solved[fi][k]
                    if sc != col:
                        st = order(fi, k)  # 0..1 arasında: bu çıkartma ne zaman çözülür
                        t1, t2 = 0.08 + st * 0.5, 0.1 + st * 0.5
                        extra = (f'><animate attributeName="fill" dur="{dur}s" repeatCount="indefinite" calcMode="discrete" '
                                 f'values="{col};{col};{sc};{sc};{col}" keyTimes="0;{t1:.3f};{t2:.3f};0.92;1"/></polygon')
                if extra:
                    p = " ".join(f"{x:.1f},{y:.1f}" for x, y in (p0, p1, p2, p3))
                    doc.add(f'<polygon points="{p}" fill="{col}"{extra}>')
                else:
                    poly(doc, [p0, p1, p2, p3], col)


# ---------------------------------------------------------------- küp durumları
SOLVED = ([Y_] * 9, [R_] * 9, [G_] * 9)  # üst sarı, sol kırmızı, sağ yeşil
SCRAMBLED = (
    [O_, W_, B_, Y_, Y_, R_, G_, B_, W_],
    [Y_, G_, R_, B_, R_, O_, W_, R_, G_],
    [B_, O_, Y_, R_, G_, W_, G_, Y_, O_],
)


def stage(name):
    """CFOP adımına göre küpün görünen hâli (gri = henüz çözülmedi)."""
    t, left, right = [GRAY] * 9, [GRAY] * 9, [GRAY] * 9
    left[4], right[4], t[4] = R_, G_, Y_  # merkezler
    if name in ("CROSS", "F2L", "OLL", "PLL"):
        left[7], right[7] = R_, G_  # alt kenar (cross)
    if name in ("F2L", "OLL", "PLL"):
        for k in (3, 5, 6, 8):
            left[k], right[k] = R_, G_
    if name in ("OLL", "PLL"):
        t = [Y_] * 9
        left[0:3] = [G_, R_, B_]
        right[0:3] = [O_, G_, R_]
    if name == "PLL":
        return SOLVED
    return t, left, right



# ---------------------------------------------------------------- panel: çözüm (CFOP)
def cozum(theme, mobile):
    t = THEMES[theme]
    W = 640 if mobile else 1200
    label = "Rubik Academy'nin çözümü. " + " ".join(f"{a} ({b}): {c}" for a, b, c in STEPS)
    doc = Doc(W, 0, label)
    doc.text(0, 40, "Rubik Academy'nin çözümü", 34 if mobile else 40, 800, t["text"])
    doc.text(0, 70, "dört adımda, CFOP gibi", 15, mono=True, fill=t["muted"])
    y0 = 104
    if mobile:
        y = y0
        for i, (st, title, body) in enumerate(STEPS):
            iso_cube(doc, 70, y, 62, *stage(st))
            doc.text(160, y + 22, st, 14, mono=True, fill=O_)
            doc.text(160, y + 50, title, 24, 800, t["text"])
            ly = y + 50
            for line in wrap(body, 16, W - 160):
                ly += 25
                doc.text(160, ly, line, 16, 400, t["text"])
            y = max(ly, y + 124) + 30
            if i < len(STEPS) - 1:
                doc.add(f'<path d="M70 {y - 24}V{y - 4}" stroke="{t["line"]}" stroke-width="2" stroke-dasharray="3 5"/>')
        doc.h = y
        return doc
    cw = W / 4
    maxy = 0
    for i, (st, title, body) in enumerate(STEPS):
        x = i * cw
        iso_cube(doc, x + 62, y0, 62, *stage(st))
        if i < 3:  # adımlar arası ok
            ax = x + 170
            doc.add(f'<path d="M{ax} {y0 + 62}H{x + cw - 20}" stroke="{t["line"]}" stroke-width="2" stroke-dasharray="3 6"/>')
            doc.add(f'<path d="M{x + cw - 26} {y0 + 55}l8 7l-8 7" fill="none" stroke="{t["muted"]}" stroke-width="2"/>')
        ty = y0 + 160
        doc.text(x, ty, f"{i + 1}  {st}", 14, mono=True, fill=O_)
        doc.text(x, ty + 32, title, 26, 800, t["text"])
        ly = ty + 32
        for line in wrap(body, 16, cw - 34):
            ly += 25
            doc.text(x, ly, line, 16, 400, t["text"])
        maxy = max(maxy, ly)
    doc.h = maxy + 16
    return doc



def mini_face(doc, x, y, size, col):
    """Tek renkli küçük 3x3 küp yüzü."""
    doc.add(f'<rect x="{x - 1.5:.1f}" y="{y - 1.5:.1f}" width="{size + 3:.1f}" height="{size + 3:.1f}" rx="{size * 0.2:.1f}" fill="{BODY}"/>')
    g = 1.6
    c = (size - 2 * g) / 3
    for i in range(9):
        doc.add(f'<rect x="{x + (i % 3) * (c + g):.1f}" y="{y + (i // 3) * (c + g):.1f}" width="{c:.1f}" height="{c:.1f}" rx="1.5" fill="{col}"/>')


def card(doc, x, y, w, h, t, accent):
    doc.add(f'<rect x="{x + .5:.1f}" y="{y + .5:.1f}" width="{w - 1:.1f}" height="{h - 1:.1f}" rx="10" fill="{t["card"]}" stroke="{t["line"]}"/>')
    doc.add(f'<path d="M{x + .5:.1f} {y + 12:.1f}v{h - 24:.1f}" stroke="{accent}" stroke-width="3" stroke-linecap="round"/>')


def solve_order(fi, k):
    """Çıkartmaların çözülme sırası: önce yan yüzlerin alt sıraları, en son üst yüz."""
    if fi == 0:
        return 0.8 + (k % 3) * 0.04
    return (2 - k // 3) * 0.26 + (k % 3) * 0.04


# ---------------------------------------------------------------- panel: giriş
def giris(theme, mobile):
    t = THEMES[theme]
    W = 640 if mobile else 1200
    label = f"{NAME}. {TAGLINE} " + ", ".join(f"{a} {b}" for a, b, _ in STATS) + "."
    doc = Doc(W, 0, label)
    textw = W if mobile else 780
    y = 0
    if mobile:
        iso_cube(doc, W / 2, 6, 110, *SCRAMBLED, anim=(SOLVED, 7, solve_order))
        y = 6 + 2 * 110 + 30
    doc.text(0, y + 18, OVERLINE, 13 if mobile else 14, mono=True, fill=O_)
    ns = 54 if mobile else 80
    y += 18 + ns * 1.05
    doc.text(0, y, NAME, ns, 800, t["text"])
    for line in wrap(TAGLINE, 19 if mobile else 21, textw):
        y += 32 if mobile else 34
        doc.text(0, y, line, 19 if mobile else 21, 400, t["muted"])
    y += 34
    per = 2 if mobile else 4
    gap = 12
    cw = (W - (per - 1) * gap) / per
    ch = 92
    for i, (num, lab, col) in enumerate(STATS):
        r, c = divmod(i, per)
        x, yy = c * (cw + gap), y + r * (ch + gap)
        card(doc, x, yy, cw, ch, t, col)
        doc.text(x + 22, yy + 50, num, 36, 800, t["text"])
        doc.text(x + 22, yy + 76, lab, 14, 400, t["muted"])
    y += (len(STATS) // per) * (ch + gap) - gap
    if not mobile:
        iso_cube(doc, 1100, 4, 96, *SCRAMBLED, anim=(SOLVED, 7, solve_order))
    doc.h = y + 4
    return doc


# ---------------------------------------------------------------- panel: alanlar
def alanlar(theme, mobile):
    t = THEMES[theme]
    W = 640 if mobile else 1200
    label = " ".join(f"{g}: " + ", ".join(f"{a} ({b})" for _, a, b in items) + "." for g, _, items in AREAS)
    doc = Doc(W, 0, label)
    cols = 1 if mobile else 3
    gap = 24
    cw = (W - (cols - 1) * gap) / cols
    nh, ng = 66, 10
    y0 = 0
    for gi, (title, col, items) in enumerate(AREAS):
        c = gi % cols
        if mobile:
            x, top = 0, y0
        else:
            x, top = c * (cw + gap), 0
        mini_face(doc, x, top + 6, 18, col)
        doc.text(x + 30, top + 22, title, 22, 800, t["text"])
        for ni, (ic, a, b) in enumerate(items):
            ny = top + 40 + ni * (nh + ng)
            card(doc, x, ny, cw, nh, t, col)
            kind, val = ic.split(":", 1)
            if kind == "si":
                brand(doc, val, x + 20, ny + 21, 24, t, theme)
            else:
                mini_face(doc, x + 20, ny + 21, 24, CUBE_COL[val])
            doc.text(x + 60, ny + 30, a, 17, 600, t["text"])
            doc.text(x + 60, ny + 50, b, 14, 400, t["muted"])
        if mobile:
            y0 = top + 40 + len(items) * (nh + ng) + 24
    doc.h = (y0 - 24) if mobile else 40 + 4 * (nh + ng) - ng
    return doc


# ---------------------------------------------------------------- panel: teknoloji + hakkımda
def teknoloji(theme, mobile):
    t = THEMES[theme]
    W = 640 if mobile else 1200
    names = [s.split(":", 1)[1] for s in TECH]
    doc = Doc(W, 0, "Teknolojiler: " + ", ".join(names) + f". {ABOUT_TITLE}: {ABOUT}")
    doc.text(0, 30, "Teknolojiler", 30, 800, t["text"])
    x, y, h = 0.0, 56, 44
    for spec in TECH:
        slug, nm = spec.split(":", 1)
        w = font(400).width(nm, 16) + 64
        if x + w > W:
            x, y = 0.0, y + h + 10
        doc.add(f'<rect x="{x + .5:.1f}" y="{y + .5}" width="{w - 1:.1f}" height="{h - 1}" rx="{h / 2 - 1}" fill="{t["card"]}" stroke="{t["line"]}"/>')
        brand(doc, slug, x + 16, y + 12, 20, t, theme)
        doc.text(x + 46, y + 28, nm, 16, 400, t["text"])
        x += w + 10
    y += h + 54
    doc.text(0, y, ABOUT_TITLE, 30, 800, t["text"])
    for line in wrap(ABOUT, 18, W):
        y += 30
        doc.text(0, y, line, 18, 400, t["muted"])
    doc.h = y + 12
    return doc


# ---------------------------------------------------------------- panel: mimari diyagram
FLOW_CSS = ("@keyframes akis{to{stroke-dashoffset:-28}}"
            ".ak{fill:none;stroke-width:3.2;stroke-linecap:round;stroke-dasharray:0 14;animation:akis 1.6s linear infinite}"
            "@media (prefers-reduced-motion:reduce){.ak{animation:none}}")


def mimari(theme, mobile):
    t = THEMES[theme]
    W = 640 if mobile else 1200
    label = ARCH_TITLE + ". " + " ".join(
        f"{rt}: " + " ".join(f"{g}: " + ", ".join(f"{a} ({b})" for _, a, b in items) + "." for g, _, items in row)
        for rt, row in zip(ARCH_ROW_TITLES, ARCH))
    doc = Doc(W, 0, label)
    doc.style.append(FLOW_CSS)
    doc.text(0, 40, ARCH_TITLE, 30 if mobile else 40, 800, t["text"])
    doc.text(0, 70, ARCH_SUB, 15, mono=True, fill=O_)
    cols = 2 if mobile else 4
    colw = (W - 48) / 2 if mobile else 252
    gapx = (W - cols * colw) / (cols - 1)
    nh, ng = 64, 10
    y = 104
    k = 0
    for ri, (row, links) in enumerate(zip(ARCH, ARCH_LINKS)):
        doc.text(0, y + 16, f"{ri + 1}. {ARCH_ROW_TITLES[ri]}".upper(), 13, mono=True, fill=t["muted"])
        y += 34
        chunks = [row[i:i + cols] for i in range(0, len(row), cols)]
        for ci0, chunk in enumerate(chunks):
            base = ci0 * cols
            top = y
            ntop = top + 34
            gh = 34 + max(len(g[2]) for g in chunk) * (nh + ng) - ng
            # teller (önce, kartların altında kalsın)
            for c in range(len(chunk) - 1):
                x1 = c * (colw + gapx) + colw
                x2 = x1 + gapx
                col = chunk[c][1]
                for a, b in links[base + c]:
                    y1 = ntop + a * (nh + ng) + nh / 2
                    y2 = ntop + b * (nh + ng) + nh / 2
                    mx = (x1 + x2) / 2
                    d = f"M{x1:.1f} {y1:.1f}C{mx:.1f} {y1:.1f} {mx:.1f} {y2:.1f} {x2:.1f} {y2:.1f}"
                    doc.add(f'<path d="{d}" fill="none" stroke="{t["line"]}" stroke-width="1.2"/>')
                    doc.add(f'<path class="ak" d="{d}" stroke="{col}" style="animation-delay:-{(k * 0.29) % 1.6:.2f}s"/>')
                    k += 1
            for c, (title, col, items) in enumerate(chunk):
                gx = c * (colw + gapx)
                mini_face(doc, gx, top + 4, 16, col)
                doc.text(gx + 26, top + 19, title, 20, 800, t["text"])
                for ni, (ic, a, b) in enumerate(items):
                    ny = ntop + ni * (nh + ng)
                    card(doc, gx, ny, colw, nh, t, col)
                    kind, val = ic.split(":", 1)
                    if kind == "si":
                        brand(doc, val, gx + 18, ny + 20, 24, t, theme)
                    else:
                        mini_face(doc, gx + 18, ny + 20, 24, CUBE_COL[val])
                    doc.text(gx + 56, ny + 29, a, 16.5, 600, t["text"])
                    sub_size = 13
                    while font(400).width(b, sub_size) > colw - 66 and sub_size > 10:
                        sub_size -= 0.5
                    doc.text(gx + 56, ny + 48, b, sub_size, 400, t["muted"])
            y = top + gh + 28
        y += 12
    doc.h = y - 30
    return doc


# ---------------------------------------------------------------- bağlantı butonları
def link_button(theme, key, slug, text, col):
    t = THEMES[theme]
    H = 48
    W = int(font(600).width(text, 15) + 78)
    doc = Doc(W, H, text)
    doc.add(f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="10" fill="{t["card"]}" stroke="{t["line"]}"/>')
    doc.add(f'<rect x="7" y="7" width="34" height="34" rx="7" fill="{col}"/>')
    if slug:
        icon(doc, slug, 14, 14, 20, INK)
    else:
        g, c = 1.8, (20 - 3.6) / 3
        for i in range(9):
            doc.add(f'<rect x="{14 + (i % 3) * (c + g):.1f}" y="{14 + (i // 3) * (c + g):.1f}" width="{c:.1f}" height="{c:.1f}" rx="1.2" fill="{INK}"/>')
    doc.text(54, 30, text, 15, 600, t["text"])
    return doc


def main():
    for theme in THEMES:
        for mobile in (False, True):
            suf = ("-m-" if mobile else "-") + theme
            for name, fn in (("giris", giris), ("alanlar", alanlar), ("cozum", cozum), ("mimari", mimari), ("teknoloji", teknoloji)):
                write(os.path.join(OUT, f"{name}{suf}.svg"), fn(theme, mobile))
        for key, slug, text, col in LINKS:
            write(os.path.join(OUT, f"link-{key}-{theme}.svg"), link_button(theme, key, slug, text, col))
    print("paneller üretildi:", OUT)


if __name__ == "__main__":
    main()

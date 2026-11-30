#!/usr/bin/env python3
"""GitHub istatistik panelini GraphQL API'sinden üretir.

Çıktılar: assets/generated/github-<tema>.svg ve github-m-<tema>.svg
Ortam değişkenleri: GITHUB_TOKEN ve GH_LOGIN (zorunlu)
Test için: GEN_STATS_FIXTURE=ornek.json (API yerine bu dosyayı okur)
"""
import datetime as dt
import json
import os
import sys
import urllib.request

sys.path.insert(0, os.path.dirname(__file__))
from svgkit import ROOT, THEMES, Doc, font, write  # noqa: E402

LOGIN = os.environ.get("GH_LOGIN", "MErenYlcn")
OUT = os.path.join(ROOT, "assets", "generated")
# Isı haritası: boş → koyu turuncu → turuncu → sarı (küp renkleri)
LEVELS = ["#7c2d12", "#c2410c", "#f97316", "#facc15"]
MONTHS = ["Oca", "Şub", "Mar", "Nis", "May", "Haz", "Tem", "Ağu", "Eyl", "Eki", "Kas", "Ara"]

QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      totalCommitContributions
      restrictedContributionsCount
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount weekday } }
      }
    }
    repositories(ownerAffiliations: OWNER, isFork: false, first: 100) {
      nodes {
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name color } }
        }
      }
    }
  }
}
"""


def fetch():
    fixture = os.environ.get("GEN_STATS_FIXTURE")
    if fixture:
        with open(fixture, encoding="utf-8") as f:
            return json.load(f)
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": LOGIN}}).encode(),
        headers={
            "Authorization": "bearer " + os.environ["GITHUB_TOKEN"],
            "Content-Type": "application/json",
            "User-Agent": "profile-stats",
        },
    )
    with urllib.request.urlopen(req, timeout=60) as r:
        data = json.load(r)
    if data.get("errors"):
        raise SystemExit(json.dumps(data["errors"], ensure_ascii=False))
    return data["data"]["user"]


def fmt(n):
    return f"{n:,}".replace(",", ".")


def streaks(days):
    today = dt.date.today()
    longest = run = cur = 0
    for d in days:
        run = run + 1 if d["contributionCount"] > 0 else 0
        longest = max(longest, run)
    rev = [d for d in reversed(days) if dt.date.fromisoformat(d["date"]) <= today]
    if rev and rev[0]["contributionCount"] == 0:  # bugün henüz katkı yoksa dünden say
        rev = rev[1:]
    for d in rev:
        if d["contributionCount"] == 0:
            break
        cur += 1
    return cur, longest


def languages(u):
    sizes, colors = {}, {}
    for r in u["repositories"]["nodes"]:
        for e in r["languages"]["edges"]:
            n = e["node"]["name"]
            sizes[n] = sizes.get(n, 0) + e["size"]
            colors[n] = e["node"]["color"] or "#8b949e"
    top = sorted(sizes.items(), key=lambda kv: -kv[1])[:6]
    total = sum(s for _, s in top) or 1
    return [(n, s / total, colors[n]) for n, s in top]


def panel(u, theme, mobile):
    t = THEMES[theme]
    W = 640 if mobile else 1200
    cc = u["contributionsCollection"]
    cal = cc["contributionCalendar"]
    weeks = cal["weeks"][-26:] if mobile else cal["weeks"]
    days = [d for wk in cal["weeks"] for d in wk["contributionDays"]]
    cur, longest = streaks(days)
    stats = [
        (fmt(cal["totalContributions"]), "katkı, son 1 yıl"),
        (f"{cur} gün", "güncel seri"),
        (f"{longest} gün", "en uzun seri"),
        (fmt(cc["totalCommitContributions"] + cc["restrictedContributionsCount"]), "commit"),
    ]
    langs = languages(u)
    label = "GitHub. " + ", ".join(f"{a} {b}" for a, b in stats) + ". Diller: " + ", ".join(
        f"{n} %{p * 100:.0f}" for n, p, _ in langs) + "."
    doc = Doc(W, 0, label)

    doc.text(0, 40, "GitHub", 46, 800, t["text"])
    stamp = dt.datetime.now(dt.timezone(dt.timedelta(hours=3))).strftime("%d.%m.%Y")
    doc.text(W, 40, f"güncellendi {stamp}", 13, mono=True, fill=t["muted"], anchor="end")
    y = 66
    per = 2 if mobile else 4
    gap, ch = 12, 92
    cw = (W - (per - 1) * gap) / per
    accents = ["#f97316", "#22c55e", "#3b82f6", "#ef4444"]
    for i, (num, lab) in enumerate(stats):
        r, c = divmod(i, per)
        x, yy = c * (cw + gap), y + r * (ch + gap)
        doc.add(f'<rect x="{x + .5:.1f}" y="{yy + .5:.1f}" width="{cw - 1:.1f}" height="{ch - 1}" rx="10" fill="{t["card"]}" stroke="{t["line"]}"/>')
        doc.add(f'<path d="M{x + .5:.1f} {yy + 12:.1f}v{ch - 24}" stroke="{accents[i]}" stroke-width="3" stroke-linecap="round"/>')
        doc.text(x + 22, yy + 50, num, 36, 800, t["text"])
        doc.text(x + 22, yy + 76, lab, 14, 400, t["muted"])
    y += (len(stats) // per) * (ch + gap) - gap

    # dil çubuğu
    if langs:
        y += 26
        doc.add(f'<clipPath id="lb"><rect x="0" y="{y}" width="{W}" height="10" rx="5"/></clipPath><g clip-path="url(#lb)">')
        x = 0.0
        for n, p, col in langs:
            doc.add(f'<rect x="{x:.1f}" y="{y}" width="{W * p + 1:.1f}" height="10" fill="{col}"/>')
            x += W * p
        doc.add("</g>")
        y += 38
        lx = 0.0
        for n, p, col in langs:
            txt = f"{n} {p * 100:.1f}%"
            tw = font(400, True).width(txt, 13.5) + 16
            if lx + tw > W:
                lx, y = 0.0, y + 26
            doc.add(f'<circle cx="{lx + 5}" cy="{y - 4.5}" r="5" fill="{col}"/>')
            doc.text(lx + 16, y, txt, 13.5, mono=True, fill=t["muted"])
            lx += tw + 24
        y += 26

    # ısı haritası
    mx = max((d["contributionCount"] for wk in weeks for d in wk["contributionDays"]), default=0)
    left = 34
    step = (W - left) / len(weeks)
    cell = step * 0.78
    top = y + 22
    last = None
    for wi, wk in enumerate(weeks):
        x = left + wi * step
        first = dt.date.fromisoformat(wk["contributionDays"][0]["date"])
        if first.month != last and first.day <= 7 and wi < len(weeks) - 1:
            doc.text(x, top - 8, MONTHS[first.month - 1], 11, mono=True, fill=t["muted"])
            last = first.month
        for d in wk["contributionDays"]:
            n = d["contributionCount"]
            col = t["cell0"] if n == 0 or mx == 0 else LEVELS[min(3, int(4 * (n / mx) ** 0.5 - 1e-9))]
            yy = top + d["weekday"] * step
            doc.add(f'<rect x="{x:.1f}" y="{yy:.1f}" width="{cell:.1f}" height="{cell:.1f}" '
                    f'rx="{cell * .22:.1f}" fill="{col}"><title>{d["date"]}: {n}</title></rect>')
    for i, nm in ((1, "Pzt"), (3, "Çar"), (5, "Cum")):
        doc.text(0, top + i * step + cell * 0.8, nm, 11, mono=True, fill=t["muted"])
    y = top + 7 * step + 18
    lw = 5 * (cell + 4)
    ex = W - lw - 30
    doc.text(ex - 8, y + cell * 0.8, "az", 11, mono=True, fill=t["muted"], anchor="end")
    for i, col in enumerate([t["cell0"]] + LEVELS):
        doc.add(f'<rect x="{ex + i * (cell + 4):.1f}" y="{y:.1f}" width="{cell:.1f}" height="{cell:.1f}" rx="{cell * .22:.1f}" fill="{col}"/>')
    doc.text(ex + lw + 4, y + cell * 0.8, "çok", 11, mono=True, fill=t["muted"])
    doc.h = int(y + cell + 6)
    return doc


def main():
    u = fetch()
    for theme in THEMES:
        for mobile in (False, True):
            suf = ("-m-" if mobile else "-") + theme
            write(os.path.join(OUT, f"github{suf}.svg"), panel(u, theme, mobile))
    print("istatistikler üretildi:", OUT)


if __name__ == "__main__":
    main()

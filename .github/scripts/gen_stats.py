#!/usr/bin/env python3
"""Profil için istatistik kartlarını (SVG) GitHub GraphQL API'sinden üretir.

Çıktılar: assets/generated/stats.svg, langs.svg, contrib.svg
Ortam değişkenleri: GITHUB_TOKEN (zorunlu), GH_LOGIN (zorunlu)
Test için: GEN_STATS_FIXTURE=ornek.json (API yerine bu dosyayı okur)
"""
import datetime as dt
import json
import os
import urllib.request
from html import escape

LOGIN = os.environ.get("GH_LOGIN", "MErenYlcn")
OUT = os.path.join(os.path.dirname(__file__), "..", "..", "assets", "generated")

BG1, BG2 = "#0f172a", "#1e1b4b"
MUTED, TEXT = "#94a3b8", "#e2e8f0"
FONT = "'Segoe UI',Ubuntu,'Helvetica Neue',Arial,sans-serif"
# Küp renkleriyle ısı haritası: boş → kahverengi → turuncu → sarı
LEVELS = ["#1e293b", "#7c2d12", "#c2410c", "#f97316", "#facc15"]
CUBE = ["#ef4444", "#f97316", "#facc15", "#22c55e", "#3b82f6", "#f8fafc"]

QUERY = """
query($login: String!) {
  user(login: $login) {
    followers { totalCount }
    pullRequests { totalCount }
    issues { totalCount }
    contributionsCollection {
      totalCommitContributions
      restrictedContributionsCount
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount weekday } }
      }
    }
    repositories(ownerAffiliations: OWNER, isFork: false, first: 100) {
      totalCount
      nodes {
        stargazerCount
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


def defs():
    return f"""<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{BG1}"/><stop offset="1" stop-color="{BG2}"/></linearGradient>
  <linearGradient id="hl" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#facc15"/><stop offset=".5" stop-color="#f97316"/><stop offset="1" stop-color="#ef4444"/></linearGradient>
  <style>
    text{{font-family:{FONT}}}
    .f{{animation:f .8s ease-out both}}
    @keyframes f{{from{{opacity:0}}to{{opacity:1}}}}
  </style>
</defs>"""


def frame(w, h, body, title):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(title)}">
{defs()}
<rect width="{w}" height="{h}" rx="16" fill="url(#bg)"/>
{body}
</svg>
"""


def streaks(days):
    today = dt.date.today()
    longest = cur = run = 0
    for d in days:
        run = run + 1 if d["contributionCount"] > 0 else 0
        longest = max(longest, run)
    # Bugün henüz katkı yoksa seriyi dünden itibaren say
    rev = [d for d in reversed(days) if dt.date.fromisoformat(d["date"]) <= today]
    if rev and rev[0]["contributionCount"] == 0:
        rev = rev[1:]
    for d in rev:
        if d["contributionCount"] == 0:
            break
        cur += 1
    return cur, longest


def fmt(n):
    return f"{n:,}".replace(",", ".")


def stats_svg(u, days):
    cc = u["contributionsCollection"]
    cur, longest = streaks(days)
    stars = sum(r["stargazerCount"] for r in u["repositories"]["nodes"])
    rows = [
        ("🔥", "Güncel seri", f"{cur} gün"),
        ("🏆", "En uzun seri", f"{longest} gün"),
        ("📝", "Commit (son 1 yıl)", fmt(cc["totalCommitContributions"] + cc["restrictedContributionsCount"])),
        ("🔀", "Pull request", fmt(u["pullRequests"]["totalCount"])),
        ("📦", "Repo", fmt(u["repositories"]["totalCount"])),
        ("⭐", "Yıldız", fmt(stars)),
    ]
    total = cc["contributionCalendar"]["totalContributions"]
    w, h = 480, 230
    body = [
        f'<text x="28" y="44" font-size="18" font-weight="700" fill="{TEXT}">GitHub istatistikleri</text>',
        f'<text x="28" y="98" font-size="46" font-weight="800" fill="url(#hl)" class="f">{fmt(total)}</text>',
        f'<text x="28" y="122" font-size="13" fill="{MUTED}">son 1 yılda katkı</text>',
    ]
    for i, (ico, label, val) in enumerate(rows):
        col, row = i % 2, i // 2
        x, y = 220 + col * 125, 70 + row * 52
        body.append(
            f'<g class="f" style="animation-delay:{0.1 * i:.1f}s">'
            f'<text x="{x}" y="{y}" font-size="12" fill="{MUTED}">{ico} {escape(label)}</text>'
            f'<text x="{x}" y="{y + 22}" font-size="19" font-weight="700" fill="{TEXT}">{escape(val)}</text></g>'
        )
    # küçük küp şeridi
    for i, c in enumerate(CUBE):
        body.append(f'<rect x="{28 + i * 22}" y="{h - 52}" width="18" height="18" rx="4" fill="{c}" opacity=".9"/>')
    body.append(f'<text x="28" y="{h - 16}" font-size="11" fill="{MUTED}">Her gün otomatik güncellenir</text>')
    return frame(w, h, "\n".join(body), "GitHub istatistikleri")


def langs_svg(u):
    sizes, colors = {}, {}
    for r in u["repositories"]["nodes"]:
        for e in r["languages"]["edges"]:
            n = e["node"]["name"]
            sizes[n] = sizes.get(n, 0) + e["size"]
            colors[n] = e["node"]["color"] or "#64748b"
    top = sorted(sizes.items(), key=lambda kv: -kv[1])[:6]
    total = sum(s for _, s in top) or 1
    w, h = 480, 230
    body = [f'<text x="28" y="44" font-size="18" font-weight="700" fill="{TEXT}">En çok kullandığım diller</text>']
    bar_w, x = w - 56, 28.0
    body.append(f'<clipPath id="bar"><rect x="28" y="66" width="{bar_w}" height="14" rx="7"/></clipPath><g clip-path="url(#bar)">')
    for n, s in top:
        seg = bar_w * s / total
        body.append(f'<rect x="{x:.1f}" y="66" width="{seg + 0.5:.1f}" height="14" fill="{colors[n]}"/>')
        x += seg
    body.append("</g>")
    for i, (n, s) in enumerate(top):
        col, row = i % 2, i // 2
        lx, ly = 28 + col * 210, 118 + row * 34
        body.append(
            f'<g class="f" style="animation-delay:{0.1 * i:.1f}s">'
            f'<circle cx="{lx + 6}" cy="{ly - 5}" r="6" fill="{colors[n]}"/>'
            f'<text x="{lx + 20}" y="{ly}" font-size="14" fill="{TEXT}">{escape(n)}</text>'
            f'<text x="{lx + 180}" y="{ly}" font-size="14" fill="{MUTED}" text-anchor="end">{100 * s / total:.1f}%</text></g>'
        )
    if not top:
        body.append(f'<text x="28" y="130" font-size="14" fill="{MUTED}">Henüz veri yok</text>')
    return frame(w, h, "\n".join(body), "En çok kullanılan diller")


def contrib_svg(u, days):
    cal = u["contributionsCollection"]["contributionCalendar"]
    weeks = cal["weeks"]
    mx = max((d["contributionCount"] for d in days), default=0)

    def level(n):
        if n == 0 or mx == 0:
            return 0
        return min(4, 1 + int(3 * n / mx))

    cell, gap = 13, 3
    left, top = 48, 70
    w = left + len(weeks) * (cell + gap) + 24
    h = top + 7 * (cell + gap) + 56
    months = ["Oca", "Şub", "Mar", "Nis", "May", "Haz", "Tem", "Ağu", "Eyl", "Eki", "Kas", "Ara"]
    body = [
        f'<text x="24" y="40" font-size="18" font-weight="700" fill="{TEXT}">Katkı grafiği</text>',
        f'<text x="{w - 24}" y="40" font-size="14" fill="{MUTED}" text-anchor="end">son 1 yılda <tspan fill="#f97316" font-weight="700">{fmt(cal["totalContributions"])}</tspan> katkı</text>',
    ]
    for i, name in ((1, "Pzt"), (3, "Çar"), (5, "Cum")):
        body.append(f'<text x="{left - 8}" y="{top + i * (cell + gap) + 10}" font-size="10" fill="{MUTED}" text-anchor="end">{name}</text>')
    last_month = None
    for wi, wk in enumerate(weeks):
        x = left + wi * (cell + gap)
        first = dt.date.fromisoformat(wk["contributionDays"][0]["date"])
        if first.month != last_month and first.day <= 7:
            body.append(f'<text x="{x}" y="{top - 8}" font-size="10" fill="{MUTED}">{months[first.month - 1]}</text>')
            last_month = first.month
        for d in wk["contributionDays"]:
            y = top + d["weekday"] * (cell + gap)
            n = d["contributionCount"]
            body.append(
                f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="3" fill="{LEVELS[level(n)]}">'
                f'<title>{d["date"]}: {n} katkı</title></rect>'
            )
    ly, rx = h - 22, w - 52
    body.append(f'<text x="{rx - 5 * (cell + gap) - 6}" y="{ly + 10}" font-size="10" fill="{MUTED}" text-anchor="end">Az</text>')
    for i, c in enumerate(LEVELS):
        body.append(f'<rect x="{rx - (5 - i) * (cell + gap)}" y="{ly}" width="{cell}" height="{cell}" rx="3" fill="{c}"/>')
    body.append(f'<text x="{rx + 4}" y="{ly + 10}" font-size="10" fill="{MUTED}">Çok</text>')
    stamp = dt.datetime.now(dt.timezone(dt.timedelta(hours=3))).strftime("%d.%m.%Y %H:%M")
    body.append(f'<text x="24" y="{ly + 10}" font-size="10" fill="{MUTED}">Güncellendi: {stamp} (TSİ)</text>')
    return frame(w, h, "\n".join(body), "Katkı grafiği")


def main():
    u = fetch()
    days = [d for wk in u["contributionsCollection"]["contributionCalendar"]["weeks"] for d in wk["contributionDays"]]
    os.makedirs(OUT, exist_ok=True)
    for name, svg in (("stats.svg", stats_svg(u, days)), ("langs.svg", langs_svg(u)), ("contrib.svg", contrib_svg(u, days))):
        with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
            f.write(svg)
        print("yazıldı:", name)


if __name__ == "__main__":
    main()

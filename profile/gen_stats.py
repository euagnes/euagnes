"""
Gera stats.svg, langs.svg, heatmap.svg e heatmap-3d.svg com dados reais do GitHub.

Roda no GitHub Actions (.github/workflows/stats.yml). Variáveis:
  GH_TOKEN  token pessoal (escopos: repo, read:user) -> conta repositórios privados
  GH_USER   seu usuário
Teste local sem token:  python profile/gen_stats.py --demo
"""
import json, os, sys, random, math, urllib.request
from datetime import date, datetime, timedelta, timezone
from html import escape
from pathlib import Path

OUT = Path(__file__).resolve().parent   # pasta profile/ (onde ficam os SVGs)
EXCLUDE_LANGS = {"HTML", "CSS", "Jupyter Notebook"}   # linguagens a ignorar no gráfico
TOP_LANGS = 6

BG, PANEL, LINE = "#0d0e14", "#14151f", "#262838"
TXT, MUTED = "#e8e6f0", "#8b8aa0"
C1, C2, C3, C4 = "#ff5fa2", "#ffb86b", "#4fd1c5", "#a78bfa"
SANS = "'Segoe UI','Inter','Helvetica Neue',Arial,sans-serif"
MONO = "ui-monospace,'SFMono-Regular','Cascadia Code',Consolas,Menlo,monospace"
LEVELS = ["#1b1c29", "#4a2340", "#7a2e5c", "#c2427f", "#ff5fa2"]
MESES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]


# ---------------------------------------------------------------- dados
def gql(query, variables, token):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": variables}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req) as r:
        out = json.load(r)
    if "errors" in out:
        raise SystemExit(f"Erro da API: {out['errors']}")
    return out["data"]


def fetch(user, token):
    base = gql("""query($u:String!){ user(login:$u){ createdAt
        repositories(ownerAffiliations:OWNER, first:100, isFork:false){ totalCount nodes{
          languages(first:10, orderBy:{field:SIZE, direction:DESC}){ edges{ size node{ name color }}}}}
        contributionsCollection{ contributionCalendar{ totalContributions
          weeks{ contributionDays{ date contributionCount }}}}}}""", {"u": user}, token)["user"]

    created = datetime.fromisoformat(base["createdAt"].replace("Z", "+00:00"))
    now = datetime.now(timezone.utc)
    total, commits, start = 0, 0, created
    while start < now:
        end = min(start + timedelta(days=365), now)
        c = gql("""query($u:String!,$f:DateTime!,$t:DateTime!){ user(login:$u){
            contributionsCollection(from:$f,to:$t){ totalCommitContributions restrictedContributionsCount
              contributionCalendar{ totalContributions }}}}""",
                {"u": user, "f": start.isoformat(), "t": end.isoformat()}, token)["user"]["contributionsCollection"]
        total += c["contributionCalendar"]["totalContributions"]
        commits += c["totalCommitContributions"]
        start = end

    langs = {}
    for repo in base["repositories"]["nodes"]:
        for e in repo["languages"]["edges"]:
            n = e["node"]["name"]
            if n in EXCLUDE_LANGS:
                continue
            langs.setdefault(n, [0, e["node"]["color"] or MUTED])[0] += e["size"]

    cal = base["contributionsCollection"]["contributionCalendar"]
    days = [(d["date"], d["contributionCount"]) for w in cal["weeks"] for d in w["contributionDays"]]
    return {
        "since": created.year, "total": total, "commits": commits,
        "year": cal["totalContributions"], "repos": base["repositories"]["totalCount"],
        "langs": langs, "days": days,
    }


def demo():
    random.seed(7)
    today = date.today()
    start = today - timedelta(days=364 + (today.weekday() + 1) % 7)
    days = []
    for i in range((today - start).days + 1):
        d = start + timedelta(days=i)
        busy = 0.25 + 0.6 * (i / 365)
        n = 0 if random.random() > busy else int(random.expovariate(0.25)) + 1
        days.append((d.isoformat(), n))
    return {"since": 2023, "total": 1240, "commits": 980, "year": sum(n for _, n in days), "repos": 26,
            "langs": {"TypeScript": [520000, "#3178c6"], "JavaScript": [210000, "#f1e05a"],
                      "Python": [90000, "#3572A5"], "PHP": [60000, "#4F5D95"], "Shell": [9000, "#89e051"],
                      "PLpgSQL": [30000, "#336790"], "Vue": [5000, "#41b883"]},
            "days": days}


# ---------------------------------------------------------------- svg helpers
def card(w, h, body, label):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{escape(label)}">
<style>.f{{opacity:0;animation:f .7s ease-out forwards}}@keyframes f{{to{{opacity:1}}}}</style>
{body}
</svg>"""


def panel(x, y, w, h):
    return f'<rect x="{x+.5}" y="{y+.5}" width="{w-1}" height="{h-1}" rx="14" fill="{BG}" stroke="{LINE}"/>'


def fmt(n):
    return f"{n:,}".replace(",", ".")


# ---------------------------------------------------------------- cards
def stats_svg(d):
    W, H, gap = 880, 128, 14
    cw = (W - gap * 3) / 4
    items = [(fmt(d["total"]), "CONTRIBUIÇÕES", f"desde {d['since']}", C4),
             (fmt(d["commits"]), "COMMITS", "inclui privados", C3),
             (fmt(d["year"]), "NO ÚLTIMO ANO", "contribuições", C2),
             (fmt(d["repos"]), "REPOSITÓRIOS", "públicos e privados", C1)]
    body = []
    for i, (v, k, sub, col) in enumerate(items):
        x = i * (cw + gap)
        body.append(f"""<g class="f" style="animation-delay:{i*.12:.2f}s">{panel(x, 0, cw, H)}
<rect x="{x+20}" y="20" width="26" height="4" rx="2" fill="{col}"/>
<text x="{x+20}" y="74" font-family="{SANS}" font-size="40" font-weight="800" fill="{TXT}">{v}</text>
<text x="{x+20}" y="98" font-family="{MONO}" font-size="10.5" font-weight="700" letter-spacing="1.6" fill="{col}">{k}</text>
<text x="{x+20}" y="114" font-family="{MONO}" font-size="10.5" fill="{MUTED}">{sub}</text></g>""")
    (OUT / "stats.svg").write_text(card(W, H, "".join(body), "Estatísticas do GitHub"), encoding="utf-8")


def langs_svg(d):
    W = 880
    items = sorted(d["langs"].items(), key=lambda kv: -kv[1][0])
    total = sum(v[0] for _, v in items) or 1
    top = items[:TOP_LANGS]
    rest = sum(v[0] for _, v in items[TOP_LANGS:])
    if rest:
        top.append(("Outras", [rest, "#4b4d63"]))
    rows = math.ceil(len(top) / 3)
    H = 96 + rows * 26
    bx, bw, by = 24, W - 48, 50
    parts, x = [], bx
    for name, (size, col) in top:
        w = bw * size / total
        parts.append(f'<rect x="{x:.1f}" y="{by}" width="{max(w-2,1):.1f}" height="12" fill="{col}"/>')
        x += w
    legend = []
    for i, (name, (size, col)) in enumerate(top):
        cx = 24 + (i % 3) * 285
        cy = by + 44 + (i // 3) * 26
        legend.append(f"""<circle cx="{cx+5}" cy="{cy-4}" r="5" fill="{col}"/>
<text x="{cx+18}" y="{cy}" font-family="{SANS}" font-size="14" font-weight="600" fill="{TXT}">{escape(name)}</text>
<text x="{cx+240}" y="{cy}" text-anchor="end" font-family="{MONO}" font-size="11.5" fill="{MUTED}">{100*size/total:.1f}%</text>""")
    body = f"""{panel(0, 0, W, H)}
<text x="24" y="32" font-family="{MONO}" font-size="11" font-weight="700" letter-spacing="2" fill="{C1}">LINGUAGENS MAIS USADAS</text>
<text x="{W-24}" y="32" text-anchor="end" font-family="{MONO}" font-size="10.5" fill="{MUTED}">por tamanho de código · inclui privados</text>
<clipPath id="bar"><rect x="{bx}" y="{by}" width="{bw}" height="12" rx="6"/></clipPath>
<g clip-path="url(#bar)" class="f">{''.join(parts)}</g>
{''.join(legend)}"""
    (OUT / "langs.svg").write_text(card(W, H, body, "Linguagens mais usadas"), encoding="utf-8")


def level(n, mx):
    if n == 0:
        return 0
    return min(4, 1 + int(3 * n / max(mx, 1)))


def heatmap_svg(d):
    W, H = 880, 190
    days = d["days"]
    mx = max(n for _, n in days) or 1
    first = date.fromisoformat(days[0][0])
    off = (first.weekday() + 1) % 7         # domingo = 0
    cs, x0, y0 = 14.6, 62, 58
    cells, months, seen = [], [], set()
    for i, (ds, n) in enumerate(days):
        k = i + off
        wk, wd = divmod(k, 7)
        dt = date.fromisoformat(ds)
        if dt.day <= 7 and (dt.year, dt.month) not in seen:
            seen.add((dt.year, dt.month))
            months.append(f'<text x="{x0+wk*cs:.1f}" y="{y0-10}" font-family="{MONO}" font-size="10" fill="{MUTED}">{MESES[dt.month-1]}</text>')
        cells.append(f'<rect x="{x0+wk*cs:.1f}" y="{y0+wd*cs:.1f}" width="{cs-3}" height="{cs-3}" rx="2.5" fill="{LEVELS[level(n, mx)]}"><title>{ds}: {n}</title></rect>')
    labels = "".join(f'<text x="24" y="{y0+wd*cs+9:.1f}" font-family="{MONO}" font-size="10" fill="{MUTED}">{t}</text>'
                     for wd, t in ((1, "seg"), (3, "qua"), (5, "sex")))
    leg = "".join(f'<rect x="{W-118+i*14}" y="{H-26}" width="10" height="10" rx="2" fill="{c}"/>' for i, c in enumerate(LEVELS))
    body = f"""{panel(0, 0, W, H)}
<text x="24" y="30" font-family="{MONO}" font-size="11" font-weight="700" letter-spacing="2" fill="{C1}">CONTRIBUIÇÕES NO ÚLTIMO ANO</text>
<text x="{W-24}" y="30" text-anchor="end" font-family="{MONO}" font-size="11" fill="{MUTED}"><tspan fill="{TXT}" font-weight="700">{fmt(d['year'])}</tspan> contribuições</text>
{''.join(months)}{labels}<g class="f">{''.join(cells)}</g>
<text x="{W-124}" y="{H-17}" text-anchor="end" font-family="{MONO}" font-size="10" fill="{MUTED}">menos</text>{leg}
<text x="{W-44}" y="{H-17}" font-family="{MONO}" font-size="10" fill="{MUTED}">mais</text>"""
    (OUT / "heatmap.svg").write_text(card(W, H, body, "Contribuições no último ano"), encoding="utf-8")


def shade(hex_color, f):
    r, g, b = (int(hex_color[i:i+2], 16) for i in (1, 3, 5))
    return "#%02x%02x%02x" % tuple(max(0, min(255, int(c * f))) for c in (r, g, b))


def heatmap3d_svg(d):
    W, H = 880, 420
    days = d["days"]
    mx = max(n for _, n in days) or 1
    active = [n for _, n in days if n]
    streak = best = 0
    for _, n in days:
        streak = streak + 1 if n else 0
        best = max(best, streak)
    avg = sum(active) / len(active) if active else 0

    first = date.fromisoformat(days[0][0])
    off = (first.weekday() + 1) % 7
    ux, uy, vx, vy = 12.4, 3.1, -6.2, 5.6     # direção das semanas (u) e dos dias (v)
    ox, oy = 130, 215
    maxh = 85
    bars = []
    months, seen = [], set()
    for i, (ds, n) in enumerate(days):
        wk, wd = divmod(i + off, 7)
        px, py = ox + wk * ux + wd * vx, oy + wk * uy + wd * vy
        dt = date.fromisoformat(ds)
        if dt.day <= 7 and (dt.year, dt.month) not in seen:
            seen.add((dt.year, dt.month))
            months.append(f'<text x="{px+7*vx-2:.1f}" y="{py+7*vy+14:.1f}" font-family="{MONO}" font-size="10" fill="{MUTED}">{MESES[dt.month-1]}</text>')
        h = 0 if n == 0 else 4 + (maxh - 4) * math.sqrt(n / mx)
        bars.append((py, px, h, LEVELS[level(n, mx)] if n else "#191a26", ds, n))
    bars.sort()
    k = 0.82
    a = lambda x, y: f"{x:.1f},{y:.1f}"
    shapes = []
    for py, px, h, col, ds, n in bars:
        p0 = (px, py); p1 = (px + ux*k, py + uy*k); p2 = (px + ux*k + vx*k, py + uy*k + vy*k); p3 = (px + vx*k, py + vy*k)
        if h == 0:
            shapes.append(f'<polygon points="{a(*p0)} {a(*p1)} {a(*p2)} {a(*p3)}" fill="{col}"/>')
            continue
        up = lambda p: (p[0], p[1] - h)
        shapes.append(f'<g><title>{ds}: {n}</title>'
                      f'<polygon points="{a(*p3)} {a(*p2)} {a(*up(p2))} {a(*up(p3))}" fill="{shade(col, .62)}"/>'
                      f'<polygon points="{a(*p1)} {a(*p2)} {a(*up(p2))} {a(*up(p1))}" fill="{shade(col, .8)}"/>'
                      f'<polygon points="{a(*up(p0))} {a(*up(p1))} {a(*up(p2))} {a(*up(p3))}" fill="{shade(col, 1.15)}"/></g>')
    dl = "".join(f'<text x="{ox+wd*vx-48:.1f}" y="{oy+wd*vy+8:.1f}" font-family="{MONO}" font-size="10" fill="{MUTED}">{t}</text>'
                 for wd, t in ((1, "seg"), (3, "qua"), (5, "sex")))
    kpis = "".join(f"""<rect x="{24+i*170}" y="50" width="26" height="3" rx="1.5" fill="{c}"/>
<text x="{24+i*170}" y="86" font-family="{SANS}" font-size="28" font-weight="800" fill="{TXT}">{v}</text>
<text x="{24+i*170}" y="104" font-family="{MONO}" font-size="10.5" fill="{MUTED}">{t}</text>"""
                   for i, (v, t, c) in enumerate(((fmt(len(active)), "dias ativos", C3),
                                                  (f"{best} dias", "maior sequência", C2),
                                                  (f"{avg:.1f}".replace(".", ","), "média por dia ativo", C4))))
    body = f"""{panel(0, 0, W, H)}
<text x="24" y="30" font-family="{MONO}" font-size="11" font-weight="700" letter-spacing="2" fill="{C1}">CONTRIBUIÇÕES NO ÚLTIMO ANO · 3D</text>
<text x="{W-24}" y="30" text-anchor="end" font-family="{MONO}" font-size="11" fill="{MUTED}"><tspan fill="{TXT}" font-weight="700">{fmt(d['year'])}</tspan> contribuições</text>
{kpis}
<text x="{W-24}" y="104" text-anchor="end" font-family="{MONO}" font-size="10" fill="{MUTED}">altura = contribuições do dia</text>
{dl}<g class="f">{''.join(shapes)}</g>{''.join(months)}"""
    (OUT / "heatmap-3d.svg").write_text(card(W, H, body, "Contribuições no último ano em 3D"), encoding="utf-8")


if __name__ == "__main__":
    if "--demo" in sys.argv:
        data = demo()
    else:
        tok, usr = os.environ.get("GH_TOKEN"), os.environ.get("GH_USER")
        if not tok or not usr:
            raise SystemExit("Defina GH_TOKEN e GH_USER (ou use --demo).")
        data = fetch(usr, tok)
    stats_svg(data); langs_svg(data); heatmap_svg(data); heatmap3d_svg(data)
    print("ok: stats.svg langs.svg heatmap.svg heatmap-3d.svg")

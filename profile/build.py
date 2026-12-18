"""Gera os SVGs do README de perfil da Agnes. Edite CONFIG e rode: python3 build.py"""
from pathlib import Path
from html import escape

CONFIG = {
    "user": "euagnes",
    "first": "Agnes",
    "last": "Samira",
    "status": "online · Juiz de Fora, MG",
    "subtitle": "DESENVOLVEDORA FULL STACK · TYPESCRIPT · NODE.JS",
    "tags": "BACK-END · FRONT-END · INTEGRAÇÕES · IA",
    "typing": [
        "construindo APIs REST com Node.js e TypeScript",
        "integrando sistemas com webhooks e APIs",
        "criando dashboards com React e BigQuery",
        "criando agentes de IA com Claude",
    ],
    "about": [
        "Desenvolvedora full stack com mais de 3 anos criando aplicações",
        "web, serviços back-end e integrações entre sistemas.",
        "Uso IA no dia a dia para desenvolver e automatizar.",
    ],
    "rows": [
        ("BACK-END", "Node.js · TypeScript · APIs REST · webhooks · jobs agendados"),
        ("FRONT-END", "React · Tailwind CSS · HTML/CSS · Figma"),
        ("DADOS", "PostgreSQL · Prisma · BigQuery · Supabase"),
        ("IA", "Claude · Claude Code · agentes de IA · skills"),
        ("DEPLOY", "Railway · Cloudflare · DNS · SSL · Git"),
        ("ESTUDO", "Sistemas de Informação · Estácio"),
    ],
}

OUT = Path(__file__).resolve().parent
OUT.mkdir(exist_ok=True)

BG, PANEL, LINE = "#0d0e14", "#14151f", "#262838"
TXT, MUTED = "#e8e6f0", "#8b8aa0"
C1, C2, C3 = "#ff5fa2", "#ffb86b", "#4fd1c5"   # rosa, âmbar, verde-água
SANS = "'Segoe UI','Inter','Helvetica Neue',Arial,sans-serif"
MONO = "ui-monospace,'SFMono-Regular','Cascadia Code',Consolas,Menlo,monospace"
ROW_COLORS = [C3, C1, C2, "#a78bfa", "#60a5fa"]


def header():
    W, H = 1000, 320
    lines = CONFIG["typing"]
    slot, n = 4.0, len(lines)
    total = slot * n
    css, typing = [], []
    for i, t in enumerate(lines):
        w = len(t) * 9.6
        a = i * slot / total * 100
        type_end = a + 1.6 / total * 100
        hold_end = a + 3.2 / total * 100
        erase_end = a + 3.7 / total * 100
        css.append(f"""
@keyframes t{i}{{0%,{a:.2f}%{{width:0}}{type_end:.2f}%,{hold_end:.2f}%{{width:{w:.1f}px}}{erase_end:.2f}%,100%{{width:0}}}}
@keyframes c{i}{{0%,{a:.2f}%{{transform:translateX(0)}}{type_end:.2f}%,{hold_end:.2f}%{{transform:translateX({w:.1f}px)}}{erase_end:.2f}%,100%{{transform:translateX(0)}}}}
@keyframes v{i}{{0%,{a:.2f}%{{opacity:0}}{a+0.01:.2f}%,{erase_end:.2f}%{{opacity:1}}{erase_end+0.01:.2f}%,100%{{opacity:0}}}}
#m{i}{{animation:t{i} {total}s steps({len(t)}) infinite}}
#k{i}{{animation:c{i} {total}s steps({len(t)}) infinite, v{i} {total}s linear infinite}}""")
        typing.append(f"""
  <clipPath id="clip{i}"><rect id="m{i}" x="76" y="200" height="26" width="0"/></clipPath>
  <text clip-path="url(#clip{i})" x="76" y="218" font-family="{MONO}" font-size="16" fill="{TXT}" textLength="{w:.1f}" lengthAdjust="spacingAndGlyphs">{escape(t)}</text>
  <g id="k{i}"><rect class="blink" x="78" y="203" width="9" height="19" fill="{C1}"/></g>""")

    # mini workflow à direita
    nodes = [("React", "dashboard.tsx", 616, 88, C3), ("Node API", "GET /api/dados", 816, 88, C2),
             ("AI Agent", "claude · LLM", 616, 198, "#a78bfa"), ("PostgreSQL", "prisma.upsert", 816, 198, C1)]
    nw, nh = 140, 58
    node_svg = []
    for k, (name, sub, x, y, col) in enumerate(nodes):
        node_svg.append(f"""
  <g>
    <rect x="{x}" y="{y}" width="{nw}" height="{nh}" rx="12" fill="{PANEL}" stroke="{LINE}"/>
    <rect x="{x}" y="{y}" width="5" height="{nh}" rx="2.5" fill="{col}"/>
    <text x="{x+20}" y="{y+27}" font-family="{SANS}" font-size="15" font-weight="700" fill="{TXT}">{name}</text>
    <text x="{x+20}" y="{y+46}" font-family="{MONO}" font-size="11" fill="{MUTED}">{sub}</text>
    <circle class="ok ok{k}" cx="{x+nw-16}" cy="{y+16}" r="5" fill="{C3}"/>
  </g>""")
    path = "M756 117 L816 117 M886 146 L886 162 Q886 172 876 172 L696 172 Q686 172 686 182 L686 198 M756 227 L816 227"
    packet = "M756 117 L816 117 L886 117 L886 172 L686 172 L686 227 L756 227 L816 227"

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{CONFIG['first']} {CONFIG['last']}">
<style>
.blink{{animation:blink 1s steps(1) infinite}}
@keyframes blink{{50%{{opacity:0}}}}
.ok{{opacity:.15;animation:ok 6s infinite}}
.ok0{{animation-delay:0s}} .ok1{{animation-delay:.9s}} .ok2{{animation-delay:2.1s}} .ok3{{animation-delay:3s}}
@keyframes ok{{0%{{opacity:.15}}8%,70%{{opacity:1}}85%,100%{{opacity:.15}}}}
.dot{{animation:blink 2s steps(1) infinite}}
.glow{{animation:glow 6s ease-in-out infinite alternate}}
@keyframes glow{{from{{opacity:.35}}to{{opacity:.7}}}}
{''.join(css)}
</style>
<defs>
  <linearGradient id="name" x1="0" x2="1"><stop offset="0" stop-color="{C1}"/><stop offset="1" stop-color="{C2}"/></linearGradient>
  <radialGradient id="g1" cx=".85" cy=".1" r=".6"><stop offset="0" stop-color="{C1}" stop-opacity=".22"/><stop offset="1" stop-color="{C1}" stop-opacity="0"/></radialGradient>
  <radialGradient id="g2" cx=".1" cy="1" r=".6"><stop offset="0" stop-color="{C3}" stop-opacity=".14"/><stop offset="1" stop-color="{C3}" stop-opacity="0"/></radialGradient>
  <pattern id="grid" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r="1" fill="#ffffff" fill-opacity=".045"/></pattern>
  <clipPath id="card"><rect width="{W}" height="{H}" rx="18"/></clipPath>
</defs>
<g clip-path="url(#card)">
  <rect width="{W}" height="{H}" fill="{BG}"/>
  <rect width="{W}" height="{H}" fill="url(#grid)"/>
  <rect class="glow" width="{W}" height="{H}" fill="url(#g1)"/>
  <rect width="{W}" height="{H}" fill="url(#g2)"/>
</g>
<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="18" fill="none" stroke="{LINE}"/>

<circle class="dot" cx="50" cy="52" r="4" fill="{C3}"/>
<text x="62" y="56" font-family="{MONO}" font-size="12" fill="{MUTED}">~/{CONFIG['user']} · {CONFIG['status']}</text>

<text x="48" y="132" font-family="{SANS}" font-size="64" font-weight="800" letter-spacing="-1.5" fill="{TXT}">{CONFIG['first']} <tspan fill="url(#name)">{CONFIG['last']}</tspan></text>
<rect x="50" y="150" width="90" height="4" rx="2" fill="{C1}"/><rect x="146" y="150" width="34" height="4" rx="2" fill="{C2}"/>
<text x="50" y="182" font-family="{MONO}" font-size="12" font-weight="700" letter-spacing="1.6" fill="{C1}">{escape(CONFIG['subtitle'])}</text>
<text x="50" y="218" font-family="{MONO}" font-size="16" font-weight="700" fill="{C3}">›</text>
{''.join(typing)}
<text x="50" y="270" font-family="{MONO}" font-size="11" letter-spacing="2" fill="{MUTED}" fill-opacity=".8">{escape(CONFIG['tags'])}</text>

<rect x="596" y="40" width="380" height="250" rx="14" fill="#0f1018" fill-opacity=".85" stroke="{LINE}"/>
<circle cx="616" cy="60" r="5" fill="#ff5f57"/><circle cx="632" cy="60" r="5" fill="#febc2e"/><circle cx="648" cy="60" r="5" fill="#28c840"/>
<text x="786" y="64" text-anchor="middle" font-family="{MONO}" font-size="11" fill="{MUTED}">fullstack.ts</text>
<path d="{path}" fill="none" stroke="{LINE}" stroke-width="2" stroke-dasharray="4 4"/>
{''.join(node_svg)}
<circle r="5" fill="{C2}">
  <animateMotion dur="3.6s" repeatCount="indefinite" path="{packet}" keyPoints="0;1;1" keyTimes="0;.6;1" calcMode="linear"/>
</circle>
<circle r="11" fill="{C2}" fill-opacity=".18">
  <animateMotion dur="3.6s" repeatCount="indefinite" path="{packet}" keyPoints="0;1;1" keyTimes="0;.6;1" calcMode="linear"/>
</circle>
<text x="786" y="278" text-anchor="middle" font-family="{MONO}" font-size="10" fill="{MUTED}">✓ 200 OK · em produção</text>
</svg>"""
    (OUT / "header.svg").write_text(svg, encoding="utf-8")


def title(num, cmd, label, name):
    W, H = 880, 52
    cw = len(f"{CONFIG['first'].lower()}@github:~$ ") * 8.4
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{num} / {label}">
<style>.b{{animation:b 1s steps(1) infinite}}@keyframes b{{50%{{opacity:0}}}}</style>
<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="10" fill="{BG}" stroke="{LINE}"/>
<rect x="0" y="10" width="4" height="{H-20}" rx="2" fill="{C1}"/>
<text x="22" y="31" font-family="{MONO}" font-size="12" font-weight="700" fill="{C1}">{num}</text>
<text x="52" y="31" font-family="{MONO}" font-size="14" fill="{C3}">{CONFIG['first'].lower()}@github<tspan fill="{MUTED}">:~$ </tspan><tspan fill="{TXT}" font-weight="700">{escape(cmd)}</tspan></text>
<rect class="b" x="{52 + cw + len(cmd)*8.4 + 8:.0f}" y="18" width="9" height="17" fill="{C1}"/>
<text x="{W-22}" y="31" text-anchor="end" font-family="{MONO}" font-size="11" letter-spacing="2" fill="{MUTED}">{label.upper()}</text>
</svg>"""
    (OUT / f"title-{name}.svg").write_text(svg, encoding="utf-8")


def about():
    W = 880
    rows = CONFIG["rows"]
    H = 170 + len(rows) * 34
    about_txt = "".join(
        f'<text x="40" y="{62 + i*28}" font-family="{SANS}" font-size="17" fill="{TXT}">{escape(l)}</text>'
        for i, l in enumerate(CONFIG["about"]))
    y0 = 62 + len(CONFIG["about"]) * 28 + 10
    rows_svg = []
    for i, (k, v) in enumerate(rows):
        y = y0 + 34 + i * 34
        col = ROW_COLORS[i % len(ROW_COLORS)]
        rows_svg.append(f"""
<g class="r" style="animation-delay:{i*0.15:.2f}s">
  <rect x="40" y="{y-13}" width="8" height="8" transform="rotate(45 44 {y-9})" fill="{col}"/>
  <text x="62" y="{y-4}" font-family="{MONO}" font-size="11" font-weight="700" letter-spacing="1.8" fill="{col}">{k}</text>
  <text x="210" y="{y-3}" font-family="{SANS}" font-size="15" fill="{TXT}">{escape(v)}</text>
</g>""")
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Sobre">
<style>.r{{opacity:0;animation:in .6s ease-out forwards}}@keyframes in{{from{{opacity:0;transform:translateX(-8px)}}to{{opacity:1;transform:none}}}}</style>
<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="14" fill="{BG}" stroke="{LINE}"/>
<path d="M14 30 V14 H30 M{W-30} 14 H{W-14} V30" fill="none" stroke="{LINE}" stroke-width="2"/>
{about_txt}
<rect x="40" y="{y0}" width="54" height="4" rx="2" fill="{C1}"/>
<line x1="100" y1="{y0+2}" x2="{W-40}" y2="{y0+2}" stroke="{LINE}"/>
{''.join(rows_svg)}
</svg>"""
    (OUT / "about-card.svg").write_text(svg, encoding="utf-8")


header()
title("01", "whoami", "Sobre", "about")
title("02", "ls projetos/", "Projetos", "projects")
title("03", "cat stack.txt", "Tecnologias", "stack")
title("04", "git log --stats", "Atividade", "stats")
title("05", "ping", "Contato", "contact")
about()
print("ok:", sorted(p.name for p in OUT.iterdir()))


# ---------------------------------------------------------------- cards de projeto
import textwrap

PROJECTS = [
    ("project-bi", "DADOS · BI", "Dashboards de BI", "EM PRODUÇÃO", C3,
     "Indicadores de produtividade, financeiro, equipamentos e chamados, com exportação para PDF e Excel e modo TV para telões.",
     ["React", "BigQuery", "APIs REST"]),
    ("project-relatorios", "BACK-END · AUTOMAÇÃO", "Relatórios automáticos", "EM PRODUÇÃO", C2,
     "Envio agendado por e-mail, destinatários por cliente e proteção contra envio duplicado, substituindo um fluxo manual.",
     ["Node.js", "TypeScript", "jobs agendados"]),
    ("project-ia", "IA · PRODUTIVIDADE", "IA no desenvolvimento", "NO DIA A DIA", "#a78bfa",
     "Uso Claude Code, agentes e skills no dia a dia para desenvolver mais rápido e automatizar tarefas repetitivas.",
     ["Claude", "Claude Code", "agentes"]),
    ("project-sites", "WEB · FRONT-END", "Sites e landing pages", "ENTREGUE", C1,
     "Landing pages e temas WordPress sob medida a partir do Figma, com SEO local e formulários integrados ao WhatsApp.",
     ["React", "Tailwind", "WordPress", "Figma"]),
]


def project_card(slug, kicker, title_txt, status, col, desc, tags):
    W, H = 440, 232
    lines = textwrap.wrap(desc, 50)
    desc_svg = "".join(f'<text x="24" y="{108 + i*21}" font-family="{SANS}" font-size="14" fill="#c9c7d6">{escape(l)}</text>'
                       for i, l in enumerate(lines))
    chips, x = [], 24
    for t in tags:
        w = len(t) * 6.6 + 22
        chips.append(f'<rect x="{x}" y="{H-46}" width="{w:.0f}" height="24" rx="12" fill="{col}" fill-opacity=".1" stroke="{col}" stroke-opacity=".45"/>'
                     f'<text x="{x + w/2:.0f}" y="{H-30}" text-anchor="middle" font-family="{MONO}" font-size="10.5" font-weight="700" fill="{col}">{escape(t)}</text>')
        x += w + 8
    pw = len(status) * 7 + 34
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{escape(title_txt)}">
<style>
.pulse{{animation:p 2s ease-in-out infinite}}@keyframes p{{50%{{opacity:.35}}}}
.sweep{{animation:s 5s ease-in-out infinite}}@keyframes s{{0%{{transform:translateX(-120px);opacity:0}}20%{{opacity:1}}60%{{opacity:1}}100%{{transform:translateX(320px);opacity:0}}}}
.glow{{animation:g 4s ease-in-out infinite alternate}}@keyframes g{{from{{opacity:.55}}to{{opacity:1}}}}
</style>
<defs>
  <radialGradient id="t" cx="0" cy="0" r="1"><stop offset="0" stop-color="{col}" stop-opacity=".16"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>
  <linearGradient id="l" x1="0" x2="1"><stop offset="0" stop-color="{col}" stop-opacity="0"/><stop offset=".5" stop-color="{col}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></linearGradient>
  <clipPath id="c"><rect width="{W}" height="{H}" rx="14"/></clipPath>
</defs>
<g clip-path="url(#c)">
  <rect width="{W}" height="{H}" fill="{BG}"/>
  <rect class="glow" width="{W}" height="{H}" fill="url(#t)"/>
  <rect x="{W/2-90}" y="0" width="180" height="2" fill="url(#l)"/>
  <rect class="sweep" x="{W/2-60}" y="0" width="80" height="2" fill="#fff" fill-opacity=".55"/>
</g>
<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="14" fill="none" stroke="{LINE}"/>
<text x="24" y="38" font-family="{MONO}" font-size="10.5" font-weight="700" letter-spacing="2" fill="{col}">{escape(kicker)}</text>
<rect x="{W-24-pw}" y="22" width="{pw}" height="24" rx="12" fill="{col}" fill-opacity=".1" stroke="{col}" stroke-opacity=".5"/>
<circle class="pulse" cx="{W-24-pw+14}" cy="34" r="3.5" fill="{col}"/>
<text x="{W-24-pw+24}" y="38" font-family="{MONO}" font-size="10" font-weight="700" letter-spacing="1" fill="{col}">{escape(status)}</text>
<text x="24" y="76" font-family="{SANS}" font-size="23" font-weight="800" fill="{TXT}">{escape(title_txt)}</text>
{desc_svg}
{''.join(chips)}
</svg>"""
    (OUT / f"{slug}.svg").write_text(svg, encoding="utf-8")


for p in PROJECTS:
    project_card(*p)

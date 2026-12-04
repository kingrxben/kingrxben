#!/usr/bin/env python3
"""Genera los SVG del perfil (estilo plano técnico, grafito).

    python3 build.py              # todo
    python3 build.py demo         # solo la mini demo de la hackatón
    python3 build.py actividad    # solo contribuciones (gráfico + estadísticas del año)

El contenido vive en DATOS, abajo: para cambiar un texto, edítalo ahí y vuelve
a correr el script. Las contribuciones se leen de la API de GitHub con
GITHUB_TOKEN (en la Action) o con `gh` (en local).
"""
import datetime as dt
import html
import json
import os
import subprocess
import sys
import textwrap
import urllib.parse
import urllib.request

USER = "kingrxben"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
W = 840

BG, INK, DIM, ACC, DARK = "#1d2024", "#e6e9ee", "rgba(230,233,238,.55)", "#5b9cff", "#10151d"
MONO = "'IBM Plex Mono',ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
COND = "'IBM Plex Sans Condensed','Roboto Condensed','Arial Narrow',Arial,sans-serif"

# ---------------------------------------------------------------- datos ----
DATOS = {
    "nombre": ("Rubén", "Macaya", "Navarro"),
    "rol": "Software developer full stack + IA",
    "puertos": [("IN", "linkedin.com/in/rubenmacaya"), ("GIT", "github.com/kingrxben")],
    "franja": [("FORMACIÓN", "Ing. Computación · UCN"), ("PAÍS", "Chile"),
               ("AHORA", "Kiza Booking"), ("LOGRO", "Ganador Dev3pack 2026")],
    "certificaciones": [
        {"top": "CERT · 2024", "marca": "CINTURÓN NEGRO", "ico": "PY",
         "titulo": "Desarrollador Full Stack Python",
         "texto": "Coding Dojo Latam × BHP Escondida. Más de 250 h de Python, Flask, MySQL y JavaScript."},
        {"top": "INSIGNIA · 2024", "ico": "NET", "titulo": "Networking Basics",
         "texto": "Cisco Networking Academy"},
        {"top": "INSIGNIA · 2024", "ico": "SEC", "titulo": "Introduction to Cybersecurity",
         "texto": "Cisco Networking Academy"},
    ],
    "proyectos": [
        {"id": "M-01", "estado": "● PRODUCCIÓN", "vivo": True, "nombre": "APEX FITNESS",
         "texto": "Sistema completo del gimnasio: socios y planes, acceso con QR y reportes, comunicación, inventario, rutinas y nutrición.",
         "tech": "Next.js · TypeScript · Supabase · shadcn/ui"},
        {"id": "M-02", "estado": "○ EN DESARROLLO", "nombre": "KIZA BOOKING",
         "texto": "Agenda y reservas para negocios, con los datos de cada empresa aislados en la base.",
         "tech": "Next.js · Supabase (RLS) · Zod"},
        {"id": "M-03", "estado": "○ NOMBRE PROVISIONAL", "nombre": "VUELTITO",
         "texto": "Punto de venta e inventario sin internet para almacenes de barrio: caja, dueño y administración.",
         "tech": "Next.js · Supabase · Zod"},
        {"id": "M-04", "estado": "2 SITIOS", "nombre": "LANDINGS LOCALES",
         "texto": "Legacy Auto Studio y Grúas Bully: sitios rápidos con animación que llevan a WhatsApp.",
         "tech": "Astro · GSAP · Lenis"},
    ],
    "recorrido": [
        ("v2025.2", "jul–dic 2025", "Metric Studio · capstone full stack",
         "Plataforma de reclutamiento y trazabilidad para smartpos.cl, en Next.js + Supabase con GitFlow y Jira."),
        ("v2025.1", "ene–mar 2025", "Brouter SpA · práctica full stack y QA",
         "Laravel, MySQL y JavaScript; casos de prueba y validación de requerimientos."),
        ("v2023", "2023–2024", "UCN · ayudante de Redes y de SYMAC",
         "Labs de Cisco (VLAN, OSPF, NAT) y soporte de hardware en laboratorios."),
        ("v1.0", "2022–2025", "UCN · Ingeniería en Computación e Informática", ""),
    ],
    "stack": [
        ("FRONT", [("Next.js / React", 3), ("TypeScript", 3), ("Tailwind · shadcn", 3), ("Astro", 2), ("GSAP · Lenis", 2)]),
        ("BACK", [("Supabase · RLS", 3), ("Zod", 2), ("Solana · Anchor", 1), ("Laravel · PHP", 1), ("Flask · MySQL · C#", 1)]),
        ("IA + HERRAMIENTAS", [("Claude Code", 3), ("Codex", 3), ("ElevenLabs", 1), ("Git · GitFlow · Jira", 3), ("Vercel", 2)]),
    ],
}

# ------------------------------------------------------------- utilidades ----
e = lambda s: html.escape(s, quote=True)


def svg(h, body, css="", label=""):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}" role="img" aria-label="{e(label)}">
<style>
text{{font-family:{MONO};font-size:11px;fill:{INK}}}
.c{{font-family:{COND};font-weight:600}}.d{{fill:{DIM}}}.a{{fill:{ACC}}}.k{{fill:{DARK}}}
.h{{font-size:9.5px;letter-spacing:1.6px}}
.ln{{fill:none;stroke:{INK};stroke-width:1.5}}.al{{fill:none;stroke:{ACC};stroke-width:1.5}}.dl{{fill:none;stroke:{DIM};stroke-width:1}}
{css}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
<defs><pattern id="g" width="16" height="16" patternUnits="userSpaceOnUse"><path d="M16 0H0V16" fill="none" stroke="rgba(230,233,238,.06)"/></pattern></defs>
<rect width="{W}" height="{h}" fill="{BG}"/><rect width="{W}" height="{h}" fill="url(#g)"/>
<rect class="ln" x="16" y="16" width="{W-32}" height="{h-32}"/>
{body}
</svg>
"""


def label(x, y, fuerte, resto=""):
    return (f'<text class="h" x="{x}" y="{y}"><tspan class="a">{e(fuerte)}</tspan>'
            f'<tspan class="d"> {e(resto)}</tspan></text>'
            f'<line class="dl" x1="{x + 8 * (len(fuerte) + len(resto)) + 24}" y1="{y-3}" x2="{W-32}" y2="{y-3}" stroke-dasharray="3 3"/>')


def lines(x, y, txt, width, cls="", step=15, size=None):
    out = []
    for i, ln in enumerate(textwrap.wrap(txt, width)):
        st = f' style="font-size:{size}px"' if size else ""
        out.append(f'<text class="{cls}" x="{x}" y="{y + i * step}"{st}>{e(ln)}</text>')
    return "".join(out), len(textwrap.wrap(txt, width))


def write(name, content):
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(content)
    print(f"assets/{name}  {len(content.encode()) // 1024} KB")


# ----------------------------------------------------------------- bloques ----
def header():
    d = DATOS
    n1, n2, n3 = d["nombre"]
    ports = "".join(
        f'<rect x="580" y="{34 + i * 22}" width="38" height="15" fill="{ACC}"/>'
        f'<text class="k" x="599" y="{45 + i * 22}" text-anchor="middle" style="font-weight:600;font-size:10px">{k}</text>'
        f'<text x="626" y="{45 + i * 22}" style="font-size:10.5px">{e(v)}</text>'
        for i, (k, v) in enumerate(d["puertos"]))
    cw = (W - 64) / 4
    strip = f'<rect class="ln" x="32" y="160" width="{W-64}" height="44"/>' + "".join(
        (f'<line class="dl" x1="{32 + i * cw}" y1="160" x2="{32 + i * cw}" y2="204"/>' if i else "")
        + f'<text class="d h" x="{44 + i * cw}" y="176" style="font-size:8.5px">{e(k)}</text>'
        f'<text x="{44 + i * cw}" y="194" style="font-size:12px">{e(v)}</text>'
        for i, (k, v) in enumerate(d["franja"]))
    body = f"""
<text class="d h" x="32" y="46">SPEC · RX-001</text>
<text class="c" x="32" y="104" style="font-size:44px;letter-spacing:.5px">{e(n1.upper())} <tspan class="a">{e(n2.upper())}</tspan> {e(n3.upper())}</text>
<text class="c" x="32" y="138" style="font-size:19px">{e(d["rol"])}<tspan class="a cur"> ▌</tspan></text>
{ports}{strip}
<rect class="tr" x="32" y="208" width="{W-64}" height="1.5" fill="{ACC}"/>"""
    css = (".cur{animation:bl 1.1s steps(1) infinite}@keyframes bl{50%{opacity:0}}"
           ".tr{transform-box:fill-box;transform-origin:left;animation:tr 1.6s cubic-bezier(.2,.8,.2,1) both}"
           "@keyframes tr{from{transform:scaleX(0)}}")
    write("header.svg", svg(232, body, css,
          f"{n1} {n2} {n3}. {d['rol']}. Ingeniero en Computación e Informática, UCN, Chile. Ahora: Kiza Booking. Ganador de la Dev3pack Global Hackathon 2026."))


def certificaciones():
    ws = [296, 234, 234]
    x, body = 32, label(32, 46, "CERTIFICACIONES")
    for c, w in zip(DATOS["certificaciones"], ws):
        hexa = c["ico"] != "PY"
        ico = (f'<path class="ln" d="M{x+30} 70 L{x+46} 79 V97 L{x+30} 106 L{x+14} 97 V79Z"/>' if hexa else
               f'<rect class="al" x="{x+12}" y="70" width="34" height="26"/><path d="M{x+18} 104 L{x+29} 99 L{x+40} 104 V96 H{x+18}Z" fill="{ACC}"/>')
        ico += f'<text class="{"a" if hexa else ""}" x="{x+29 if not hexa else x+30}" y="{91 if hexa else 87}" text-anchor="middle" style="font-size:8px">{c["ico"]}</text>'
        tx = x + 58
        top = f'<text class="d h" x="{tx}" y="74" style="font-size:8.5px">{e(c["top"])}</text>'
        if c.get("marca"):
            top += f'<text class="a h" x="{x+w-10}" y="74" text-anchor="end" style="font-size:8.5px">{e(c["marca"])}</text>'
        tl, n = lines(tx, 94, c["titulo"], 22 if w < 250 else 30, "c", 17, 15)
        dl, _ = lines(tx, 94 + n * 17 + 4, c["texto"], int((w - 70) / 6.2), "d", 14, 10.5)
        body += f'<rect class="ln" x="{x}" y="58" width="{w}" height="112"/>{ico}{top}{tl}{dl}'
        x += w + 6
    write("certificaciones.svg", svg(202, body, "",
          "Certificaciones: Desarrollador Full Stack Python (Coding Dojo Latam × BHP Escondida, 2024, cinturón negro); Networking Basics e Introduction to Cybersecurity (Cisco Networking Academy, 2024)."))


def proyectos():
    mw, mh = (W - 64 - 12) / 2, 128
    body = label(32, 46, "MÓDULOS", "EN SERVICIO")
    for i, p in enumerate(DATOS["proyectos"]):
        x, y = 32 + (i % 2) * (mw + 12), 60 + (i // 2) * (mh + 12)
        t, _ = lines(x + 12, y + 60, p["texto"], 54, "", 15)
        body += (f'<rect class="ln" x="{x}" y="{y}" width="{mw}" height="{mh}"/>'
                 f'<text class="d" x="{x+12}" y="{y+20}" style="font-size:10px">{p["id"]}</text>'
                 f'<text class="{"a" if p.get("vivo") else "d"}" x="{x+mw-12}" y="{y+20}" text-anchor="end" style="font-size:10px">{e(p["estado"])}</text>'
                 f'<text class="c" x="{x+12}" y="{y+42}" style="font-size:18px;letter-spacing:.5px">{e(p["nombre"])}</text>{t}'
                 f'<line class="dl" x1="{x+12}" y1="{y+mh-26}" x2="{x+mw-12}" y2="{y+mh-26}" stroke-dasharray="3 3"/>'
                 f'<text class="d" x="{x+12}" y="{y+mh-11}" style="font-size:10px">{e(p["tech"])}</text>')
    write("proyectos.svg", svg(60 + 2 * mh + 12 + 32, body, "",
          "Proyectos: " + "; ".join(f'{p["nombre"].title()} ({p["estado"].strip("●○ ").lower()}): {p["texto"]}' for p in DATOS["proyectos"])))


def recorrido():
    body = label(32, 46, "CHANGELOG", "PROFESIONAL")
    y = 60
    body += (f'<rect class="ln" x="32" y="{y}" width="{W-64}" height="24"/>'
             f'<text class="d h" x="42" y="{y+16}" style="font-size:9px">VERSIÓN</text>'
             f'<text class="d h" x="130" y="{y+16}" style="font-size:9px">FECHA</text>'
             f'<text class="d h" x="240" y="{y+16}" style="font-size:9px">CAMBIO</text>')
    y += 24
    for v, f, t, d in DATOS["recorrido"]:
        h = 46 if d else 30
        body += (f'<rect class="ln" x="32" y="{y}" width="{W-64}" height="{h}"/>'
                 f'<text class="a" x="42" y="{y+19}" style="font-size:10.5px">{v}</text>'
                 f'<text x="130" y="{y+19}" style="font-size:10.5px">{e(f)}</text>'
                 f'<text class="c" x="240" y="{y+19}" style="font-size:14px">{e(t)}</text>'
                 + (f'<text class="d" x="240" y="{y+36}" style="font-size:10.5px">{e(d)}</text>' if d else ""))
        y += h
    write("recorrido.svg", svg(y + 32, body, "",
          "Recorrido: " + "; ".join(f"{f}, {t}. {d}" for _, f, t, d in DATOS["recorrido"])))


def stack():
    cw = (W - 64 - 20) / 3
    body = label(32, 46, "DEPENDENCIAS", "· ●●● USO DIARIO")
    for i, (titulo, items) in enumerate(DATOS["stack"]):
        x = 32 + i * (cw + 10)
        body += (f'<rect class="ln" x="{x}" y="60" width="{cw}" height="{30 + len(items) * 20 + 8}"/>'
                 f'<line class="ln" x1="{x}" y1="86" x2="{x+cw}" y2="86"/>'
                 f'<text class="h" x="{x+10}" y="78" style="font-size:9.5px">{e(titulo)}</text>'
                 f'<text class="a" x="{x+cw-10}" y="78" text-anchor="end" style="font-size:10px">0{i+1}</text>')
        for j, (n, u) in enumerate(items):
            yy = 106 + j * 20
            body += (f'<text x="{x+10}" y="{yy}">{e(n)}</text>'
                     f'<text class="a" x="{x+cw-10}" y="{yy}" text-anchor="end" style="letter-spacing:1px">{"●" * u}{"○" * (3 - u)}</text>')
    h = 60 + 30 + 5 * 20 + 8 + 32
    write("stack.svg", svg(h, body, "",
          "Stack. " + ". ".join(f'{t}: ' + ", ".join(n for n, _ in it) for t, it in DATOS["stack"])))


# ------------------------------------------------------------ actividad ----
QUERY = ('query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{'
         'totalContributions weeks{contributionDays{date contributionCount}}}}}}')


QUERY_ANIO = ('query($u:String!,$f:DateTime!){user(login:$u){contributionsCollection(from:$f){'
              'contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}')


def graphql(query, **vars):
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        req = urllib.request.Request("https://api.github.com/graphql",
                                     data=json.dumps({"query": query, "variables": vars}).encode(),
                                     headers={"Authorization": f"bearer {token}", "Content-Type": "application/json"})
        return json.load(urllib.request.urlopen(req, timeout=30))
    args = ["gh", "api", "graphql", "-f", f"query={query}"]
    for k, v in vars.items():
        args += ["-f", f"{k}={v}"]
    return json.loads(subprocess.run(args, capture_output=True, text=True, check=True).stdout)


def calendario():
    return graphql(QUERY, u=USER)["data"]["user"]["contributionsCollection"]["contributionCalendar"]


def estadisticas():
    """Badges con las contribuciones del año en curso (incluye las privadas), escritos en el README."""
    anio = dt.date.today().year
    cal = graphql(QUERY_ANIO, u=USER, f=f"{anio}-01-01T00:00:00Z")["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    dias = [d for w in cal["weeks"] for d in w["contributionDays"] if d["date"].startswith(str(anio))]
    activos = sum(1 for d in dias if d["contributionCount"])
    racha = mejor_racha = 0
    for d in dias:
        racha = racha + 1 if d["contributionCount"] else 0
        mejor_racha = max(mejor_racha, racha)
    pico = max(dias, key=lambda d: d["contributionCount"]) if dias else {"contributionCount": 0}
    datos = [(f"CONTRIBUCIONES {anio}", f"{cal['totalContributions']:,}".replace(",", "."), ACC[1:]),
             ("DÍAS ACTIVOS", str(activos), "e6e9ee"),
             ("RACHA", f"{mejor_racha} días", "e6e9ee"),
             ("MEJOR DÍA", str(pico["contributionCount"]), "e6e9ee")]
    q = lambda t: urllib.parse.quote(t.replace("-", "--").replace("_", "__"))
    badges = "\n".join(
        f'<img src="https://img.shields.io/badge/{q(k)}-{q(v)}-{c}?style=flat-square&labelColor=2a2e34" alt="{e(k.capitalize())}: {e(v)}" />'
        for k, v, c in datos)
    readme = os.path.join(os.path.dirname(OUT), "README.md")
    with open(readme, encoding="utf-8") as f:
        txt = f.read()
    ini, fin = "<!-- stats:inicio -->", "<!-- stats:fin -->"
    i, j = txt.index(ini) + len(ini), txt.index(fin)
    with open(readme, "w", encoding="utf-8") as f:
        f.write(txt[:i] + "\n" + badges + "\n" + txt[j:])
    print("README.md  stats actualizadas")


def actividad():
    cal = calendario()
    weeks = cal["weeks"]
    total = cal["totalContributions"]
    vals = sorted(d["contributionCount"] for w in weeks for d in w["contributionDays"] if d["contributionCount"])
    q = lambda p: vals[min(len(vals) - 1, int(len(vals) * p))] if vals else 1
    cuts = [q(.25), q(.5), q(.8)]

    def lvl(c):
        return 0 if c == 0 else 1 if c <= cuts[0] else 2 if c <= cuts[1] else 3 if c <= cuts[2] else 4

    fills = ["none", "rgba(91,156,255,.3)", "rgba(91,156,255,.6)", ACC, INK]
    s, x0, y0 = 14, 32 + (W - 64 - len(weeks) * 14) / 2, 66
    body = label(32, 46, "ACTIVIDAD", f"· {total} CONTRIBUCIONES EN LOS ÚLTIMOS 12 MESES")
    meses = "ENE FEB MAR ABR MAY JUN JUL AGO SEP OCT NOV DIC".split()
    ult, ultw = None, -9
    for wi, w in enumerate(weeks):
        x = x0 + wi * s
        m = int(w["contributionDays"][0]["date"][5:7])
        if m != ult and wi < len(weeks) - 2 and (ult is None or wi - ultw >= 3):
            ultw = wi
            body += f'<text class="d" x="{x}" y="{y0 + 7 * s + 14}" style="font-size:9px">{meses[m-1]}</text>'
            ult = m
        for d in w["contributionDays"]:
            wd = (dt.date.fromisoformat(d["date"]).weekday() + 1) % 7
            l = lvl(d["contributionCount"])
            st = f' style="animation-delay:{wi * 18}ms"' if l else ""
            body += (f'<rect class="cl{" on" if l else ""}" x="{x}" y="{y0 + wd * s}" width="11" height="11" fill="{fills[l]}"'
                     f' stroke="{"rgba(230,233,238,.2)" if l < 4 else INK}"{st}/>')
    yb = y0 + 7 * s + 32
    body += (f'<line class="dl" x1="32" y1="{yb}" x2="{W/2-52}" y2="{yb}"/><line class="dl" x1="{W/2+52}" y1="{yb}" x2="{W-32}" y2="{yb}"/>'
             f'<text class="d" x="{W/2}" y="{yb+3}" text-anchor="middle" style="font-size:9.5px">{len(weeks)} SEMANAS</text>')
    css = ".on{animation:in .5s ease-out both}@keyframes in{from{opacity:0}}"
    write("actividad.svg", svg(int(yb + 32), body, css, f"Actividad en GitHub: {total} contribuciones en los últimos 12 meses."))



# ------------------------------------------------------------------ demo ----
def demo():
    """Mini demo animada de Remedio Seguro (hackatón). Estilo sobrio tipo GitHub."""
    T = 14.0                                     # duración del ciclo, en segundos
    BGd, CARD, LINE, TXT, MUT = "#0d1117", "#161b22", "#30363d", "#e6edf3", "#8b949e"
    BLUE, GREEN = "#1f6feb", "#3fb950"
    SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
    MONO_ = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
    css, n = [], [0]

    def aparece(t, hasta=None):
        """Clase CSS: entra en t (s) y se queda hasta el final del ciclo (o hasta `hasta`)."""
        n[0] += 1
        a, b = t / T * 100, (t + .35) / T * 100
        fin = (hasta / T * 100, (hasta + .3) / T * 100) if hasta else (91, 95)
        css.append(f".k{n[0]}{{animation:k{n[0]} {T}s ease-out infinite}}"
                   f"@keyframes k{n[0]}{{0%,{a:.1f}%{{opacity:0;transform:translateY(6px)}}"
                   f"{b:.1f}%,{fin[0]:.1f}%{{opacity:1;transform:none}}{fin[1]:.1f}%,100%{{opacity:0}}}}")
        return f"k{n[0]}"

    def burbuja(x, y, w, h, txt, usuario, t, extra=""):
        fill, stroke, col = (BLUE, "none", "#fff") if usuario else (CARD, LINE, TXT)
        return (f'<g class="{aparece(t)}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{fill}" stroke="{stroke}"/>'
                f'<text x="{x + 14}" y="{y + 21}" fill="{col}" font-size="13">{e(txt)}</text>{extra}</g>')

    b = []
    # encabezado
    b.append(f'<circle cx="34" cy="28" r="10" fill="{BLUE}"/><path d="M29.5 28h9M34 23.5v9" stroke="#fff" stroke-width="2.2" stroke-linecap="round"/>'
             f'<text x="52" y="33" fill="{TXT}" font-size="14" font-weight="600">Remedio Seguro</text>'
             f'<text x="168" y="33" fill="{MUT}" font-size="12">agente de voz · demo</text>'
             f'<rect x="716" y="16" width="100" height="24" rx="12" fill="none" stroke="{LINE}"/>'
             f'<circle class="pulso" cx="732" cy="28" r="4" fill="{GREEN}"/>'
             f'<text x="742" y="32" fill="{TXT}" font-size="11.5">En llamada</text>'
             f'<line x1="0" y1="52" x2="840" y2="52" stroke="{LINE}"/>')
    # conversación (izquierda)
    onda = "".join(f'<rect class="onda" style="animation-delay:{i*.12:.2f}s" x="{392 + i*5}" y="78" width="2.5" height="10" rx="1.2" fill="#fff"/>' for i in range(5))
    b.append(burbuja(228, 68, 200, 32, "Necesito mi losartán", True, .6, onda))
    puntos = "".join(f'<circle class="tipeo" style="animation-delay:{i*.18:.2f}s" cx="{46 + i*10}" cy="128" r="3" fill="{MUT}"/>' for i in range(3))
    b.append(f'<g class="{aparece(1.4, 2.3)}"><rect x="24" y="112" width="64" height="32" rx="12" fill="{CARD}" stroke="{LINE}"/>{puntos}</g>')
    b.append(f'<g class="{aparece(2.5)}"><rect x="24" y="112" width="300" height="92" rx="12" fill="{CARD}" stroke="{LINE}"/>'
             f'<text x="38" y="133" fill="{TXT}" font-size="13">Comparé 2 farmacias:</text></g>')
    b.append(f'<g class="{aparece(3.0)}"><text x="38" y="161" fill="{TXT}" font-size="13">Cruz Verde</text>'
             f'<text x="160" y="161" fill="{TXT}" font-size="13" font-family="{MONO_}">$1.890</text></g>')
    b.append(f'<g class="{aparece(3.8)}"><rect x="226" y="148" width="86" height="19" rx="9.5" fill="rgba(63,185,80,.15)" stroke="rgba(63,185,80,.4)"/>'
             f'<text x="269" y="161" fill="{GREEN}" font-size="10.5" text-anchor="middle">más barato</text></g>')
    b.append(f'<g class="{aparece(3.4)}"><text x="38" y="187" fill="{MUT}" font-size="13">Salcobrand</text>'
             f'<text x="160" y="187" fill="{MUT}" font-size="13" font-family="{MONO_}">$2.287</text>'
             f'<text x="226" y="187" fill="{MUT}" font-size="11">+21%</text></g>')
    b.append(burbuja(24, 214, 238, 32, "Cruz Verde, $1.890. ¿Lo compro?", False, 4.8))
    b.append(burbuja(312, 256, 116, 32, "Sí, cómpralo", True, 6.0))
    # política en Solana (derecha)
    b.append(f'<rect x="460" y="68" width="356" height="220" rx="12" fill="{CARD}" stroke="{LINE}"/>'
             f'<text x="478" y="94" fill="{TXT}" font-size="13" font-weight="600">Política familiar</text>'
             f'<text x="798" y="94" fill="{MUT}" font-size="11" text-anchor="end">programa en Solana</text>'
             f'<line x1="460" y1="106" x2="816" y2="106" stroke="{LINE}"/>')
    reglas = ["Agente autorizado", "Farmacia permitida", "Medicamento permitido", "Bajo el tope por compra", "Dentro del presupuesto"]
    for i, r in enumerate(reglas):
        y = 128 + i * 24
        b.append(f'<circle cx="486" cy="{y - 4}" r="7" fill="none" stroke="{LINE}"/>'
                 f'<text x="502" y="{y}" fill="{MUT}" font-size="12.5">{e(r)}</text>'
                 f'<g class="{aparece(6.8 + i * .45)}"><circle cx="486" cy="{y - 4}" r="7" fill="{GREEN}"/>'
                 f'<path d="M482.6 {y - 4}l2.4 2.4 4.2-4.6" fill="none" stroke="{BGd}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>'
                 f'<text x="502" y="{y}" fill="{TXT}" font-size="12.5">{e(r)}</text></g>')
    b.append(f'<g class="{aparece(9.4)}"><rect x="478" y="244" width="320" height="30" rx="8" fill="rgba(63,185,80,.12)" stroke="rgba(63,185,80,.45)"/>'
             f'<text x="492" y="263" fill="{GREEN}" font-size="12.5" font-weight="600">✓ Pagado en devnet</text>'
             f'<text x="786" y="263" fill="{MUT}" font-size="11" text-anchor="end" font-family="{MONO_}">tx 5h2hEx…dWuA</text></g>')

    estilo = ("g{transform-box:fill-box}"
              + "".join(css)
              + ".pulso{animation:pulso 1.6s ease-in-out infinite}@keyframes pulso{50%{opacity:.25}}"
              + ".onda{transform-box:fill-box;transform-origin:center;animation:onda .9s ease-in-out infinite}@keyframes onda{50%{transform:scaleY(.3)}}"
              + ".tipeo{animation:tipeo 1s ease-in-out infinite}@keyframes tipeo{50%{opacity:.2}}"
              + "@media (prefers-reduced-motion:reduce){*{animation:none!important}}")
    contenido = (f'<svg xmlns="http://www.w3.org/2000/svg" width="840" height="304" viewBox="0 0 840 304" font-family="{SANS}" role="img" '
                 f'aria-label="Demo de Remedio Seguro: la persona pide losartán por voz, el agente compara Cruz Verde ($1.890) y Salcobrand ($2.287), '
                 f'pregunta si comprar, recibe un sí, y el programa en Solana revisa cinco reglas antes de pagar en devnet.">'
                 f'<style>{estilo}</style><rect x=".5" y=".5" width="839" height="303" rx="14" fill="{BGd}" stroke="{LINE}"/>'
                 + "".join(b) + "</svg>\n")
    write("demo-remedio-seguro.svg", contenido)


if __name__ == "__main__":
    solo = sys.argv[1:]
    if solo == ["demo"]:
        demo()
        sys.exit()
    if not solo or "actividad" not in solo or len(solo) > 1:
        header(); certificaciones(); proyectos(); recorrido(); stack(); demo()
    actividad()
    estadisticas()

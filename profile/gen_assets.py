"""Builds the static profile SVGs. Usage: python profile/gen_assets.py

To change any copy, edit the constants below and run it again.
"""
import random

from kit import (AMBER, BAR, BG, BORDER, CYAN, EMERALD, MINT, MONO, MUTED, PANEL, ROSE, SANS,
                 SOFT, TEXT, VIOLET, appear, chips, esc, panel, pulse, save, t, wrap)

PHRASES = [
    "fluid interfaces with Next.js and React",
    "mobile apps with React Native and Expo",
    "open source components at Pittaya UI",
    "APIs with Node.js and Go",
    "features with spec-driven development",
]
FETCH = [
    ("role", "Software Engineer"),
    ("company", "Ativos Precatórios"),
    ("focus", "Front-end · Web · Mobile"),
    ("stack", "Next.js · React Native · TS"),
    ("ai", "Claude Code · Cursor · SDD"),
    ("oss", "Pittaya UI"),
    ("product", "agrupe.app"),
]
TITLES = [
    ("about", "01", "whoami", "ABOUT"),
    ("work", "02", "git log --author=lucas --career", "EXPERIENCE"),
    ("ai", "03", "cat .spec/workflow.md", "AI WORKFLOW"),
    ("projects", "04", "ls ~/projects --featured", "PROJECTS"),
    ("stack", "05", "cat package.json", "TECH STACK"),
    ("stats", "06", "git shortlog --all", "ACTIVITY"),
    ("contact", "07", "./connect.sh", "CONTACT"),
]
BIO = [
    "Front-end focused Software Engineer with 3+ years of experience building",
    "scalable web and mobile apps, from fintech platforms to social impact",
    "products. I also work with Node.js and Go when a project needs it.",
]
FACTS = [
    ("NOW", "Building Celer at Ativos Precatórios", MINT),
    ("PRODUCT", "Agrupe, a shared calendar app for groups", CYAN),
    ("OPEN SOURCE", "Co-creator of Pittaya UI, a React component library", ROSE),
    ("EDUCATION", "BSc in Computer Science, UNINASSAU (2022 — 2026)", VIOLET),
    ("BASED IN", "Recife, Brazil", AMBER),
]
JOBS = [
    ("Jan 2025 — present", "Software Engineer", "Ativos Precatórios", [
        "Building Celer, a one-stop platform to manage and trade precatórios (court-ordered",
        "government debt): complex state, optimized async data, strict validation, reusable UI.",
    ], ["Next.js", "TypeScript", "Tailwind CSS", "TanStack Query", "Zustand", "Zod", "shadcn/ui"], MINT),
    ("Mar 2024 — Jan 2025", "Software Engineer Intern", "Grupo Ser Educacional", [
        "Built web and mobile apps with a focus on performance and accessibility, plus internal",
        "admin dashboards that replaced manual workflows.",
    ], ["React", "Next.js", "React Native", "Expo", "Tailwind CSS"], CYAN),
]
AI_INTRO = [
    "AI is part of my daily work, guided by Spec-Driven Development (SDD):",
    "the spec comes before the code, and every change is checked before the PR.",
]
AI_STEPS = [
    ("SPEC", ["Context, scope and", "acceptance criteria"], ROSE),
    ("PLAN", ["Small technical steps", "that can be verified"], AMBER),
    ("BUILD", ["Agents implement,", "following the spec"], MINT),
    ("REVIEW", ["Build, types, lint", "and browser checks"], CYAN),
]
AI_TOOLS = ["Claude Code", "Cursor", "Agent Skills", "Custom Agents", "MCP"]
PROJECTS = [
    ("pittaya", "LIBRARY · REACT", "Pittaya UI", "OPEN SOURCE",
     "Accessible, customizable React components built on Radix UI, with a CLI to install only what you need.",
     ["TypeScript", "Tailwind", "Radix UI"], ROSE),
    ("agrupe", "PRODUCT · PWA", "Agrupe", "LIVE",
     "Shared calendar for families, friends and small teams: groups, invites, roles and reminders.",
     ["Next.js", "Supabase", "TanStack Query"], MINT),
    ("weather", "MOBILE · CROSS-PLATFORM", "WeatherNow", "PUBLIC",
     "Weather app for iOS, Android and web, with geolocation, favorite cities and 5-day forecasts.",
     ["Expo", "React Native", "Reanimated"], CYAN),
    ("gopportunities", "BACK-END · REST API", "Gopportunities", "PUBLIC",
     "API for managing job openings, with full CRUD and auto-generated Swagger documentation.",
     ["Go", "Gin", "GORM", "SQLite"], VIOLET),
]


def header():
    W, H = 1200, 360
    rnd = random.Random(7)  # fixed seed: the banner stays the same between runs
    rain = []
    for col in range(50):
        x, n = 12 + col * 24, rnd.randint(5, 11)
        glyphs = "".join(
            f'<text x="{x}" y="{j * 20}" fill-opacity="{.05 + .16 * j / n:.2f}">{esc(rnd.choice("01<>/{}[]=+*;#$"))}</text>'
            for j in range(n))
        dur, off = rnd.uniform(14, 28), rnd.uniform(0, 28)
        rain.append(f'<g transform="translate(0 {rnd.randint(-40, 260)})">'
                    f'<animateTransform attributeName="transform" type="translate" values="0 {-n * 20};0 {H + 20}" '
                    f'dur="{dur:.1f}s" begin="-{off:.1f}s" repeatCount="indefinite"/>{glyphs}</g>')

    slot, total = 3.6, 3.6 * len(PHRASES)
    typed = []
    for i, p in enumerate(PHRASES):
        a, b, c, d = (v / total for v in (i * slot, i * slot + 1.2, (i + 1) * slot - .4, (i + 1) * slot))
        full = len(p) * 12 + 8
        frames = [(0, 0)] if a > 0 else []
        frames += [(a, 0), (b, full), (c, full), (d, 0)]
        frames += [(1, 0)] if d < 1 else []
        typed.append(
            f'<clipPath id="p{i}"><rect x="88" y="222" width="{full if i == 0 else 0}" height="34">'
            f'<animate attributeName="width" dur="{total}s" repeatCount="indefinite" '
            f'keyTimes="{";".join(f"{k:.4f}" for k, _ in frames)}" values="{";".join(str(v) for _, v in frames)}"/>'
            f'</rect></clipPath><g clip-path="url(#p{i})">{t(88, 246, p, 19, TEXT, MONO)}</g>')

    rows = "".join(
        appear(t(724, 153 + i * 21, k, 13.5, MINT, MONO, 600) + t(806, 153 + i * 21, v, 13.5, SOFT, MONO), .7 + i * .18)
        for i, (k, v) in enumerate(FETCH))
    swatches = "".join(f'<rect x="{724 + i * 24}" y="292" width="18" height="10" rx="2" fill="{c}"/>'
                       for i, c in enumerate([EMERALD, MINT, CYAN, VIOLET, ROSE, AMBER]))
    save("header.svg", W, H, f"""
<defs>
<clipPath id="card"><rect width="{W}" height="{H}" rx="14"/></clipPath>
<radialGradient id="g1" cx=".2" cy=".1" r=".6"><stop stop-color="{EMERALD}" stop-opacity=".28"/><stop offset="1" stop-color="{EMERALD}" stop-opacity="0"/></radialGradient>
<radialGradient id="g2" cx=".95" cy="1" r=".55"><stop stop-color="{CYAN}" stop-opacity=".2"/><stop offset="1" stop-color="{CYAN}" stop-opacity="0"/></radialGradient>
<linearGradient id="nm" x1="0" x2="1"><stop stop-color="#fff"/><stop offset=".6" stop-color="{MINT}"/><stop offset="1" stop-color="{CYAN}"/></linearGradient>
</defs>
<g clip-path="url(#card)"><rect width="{W}" height="{H}" fill="{BG}"/>
<g font-family="{MONO}" font-size="14" fill="{MINT}">{''.join(rain)}</g>
<rect width="{W}" height="{H}" fill="url(#g1)"/><rect width="{W}" height="{H}" fill="url(#g2)"/></g>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="14" fill="none" stroke="{BORDER}"/>
{pulse(68, 62, 4.5, MINT)}{t(84, 67, "~/lucasadsr · Recife, Brazil", 13, MUTED, MONO, track=1)}
{appear(t(58, 152, "Lucas Ribeiro", 82, "url(#nm)", SANS, 800, track=-2), .1, .7)}
{t(62, 196, "SOFTWARE ENGINEER · WEB AND MOBILE", 14, MINT, MONO, 600, track=2.5)}
{t(62, 246, "$", 19, EMERALD, MONO, 700)}{''.join(typed)}
{t(62, 300, "REACT · NEXT.JS · REACT NATIVE · TYPESCRIPT · NODE.JS · GO", 12, MUTED, MONO, track=2)}
{panel(456, 268, 700, 50)}
<path d="M700.5 84V62a11.5 11.5 0 0 1 11.5-11.5h432a11.5 11.5 0 0 1 11.5 11.5v22z" fill="{BAR}"/>
<circle cx="720" cy="67" r="5" fill="#ff5f57"/><circle cx="737" cy="67" r="5" fill="#febc2e"/><circle cx="754" cy="67" r="5" fill="#28c840"/>
{t(928, 71, "lucas@recife: ~", 12, MUTED, MONO, anchor="middle")}
<text x="724" y="118" font-family="{MONO}" font-size="13.5"><tspan fill="{EMERALD}">$</tspan><tspan fill="{TEXT}"> neofetch</tspan></text>
<line x1="724" y1="130" x2="1132" y2="130" stroke="{BORDER}"/>
{rows}{swatches}
""", "Lucas Ribeiro, Software Engineer in Recife, Brazil. Web and mobile.")


def title(slug, num, cmd, tag):
    W, H = 880, 50
    save(f"title-{slug}.svg", W, H, f"""{panel(W, H)}
<rect y="12" width="4" height="26" rx="2" fill="{EMERALD}"/>{t(22, 31, num, 13, EMERALD, MONO, 700)}
<text x="54" y="31" font-family="{MONO}" font-size="15"><tspan fill="{MINT}">lucas@recife</tspan><tspan fill="{MUTED}">:</tspan><tspan fill="{CYAN}">~</tspan><tspan fill="{MUTED}">$ </tspan><tspan fill="{TEXT}" font-weight="700">{esc(cmd)}</tspan><tspan fill="{EMERALD}"> ▍<animate attributeName="fill-opacity" values="1;0" calcMode="discrete" dur="1.1s" repeatCount="indefinite"/></tspan></text>
{t(W - 22, 30, tag, 11, MUTED, MONO, anchor="end", track=2)}""", f"{num} {tag.capitalize()}")


def about():
    W, H = 880, 322
    out = [panel(W, H)] + [t(36, 52 + i * 28, line, 18) for i, line in enumerate(BIO)]
    out.append(f'<line x1="36" y1="134" x2="{W - 36}" y2="134" stroke="{BORDER}"/>'
               f'<rect x="36" y="133" width="56" height="3" rx="1.5" fill="{EMERALD}"/>')
    for i, (k, v, c) in enumerate(FACTS):
        y = 172 + i * 31
        out.append(appear(f'<rect x="36" y="{y - 10}" width="3" height="12" rx="1.5" fill="{c}"/>'
                          + t(52, y, k, 12, c, MONO, 700, track=1.5) + t(190, y, v, 16), .2 + i * .15))
    save("about.svg", W, H, "\n".join(out), "About Lucas Ribeiro")


def work():
    W, H, step = 880, 346, 156
    out = [panel(W, H), f'<line x1="42" y1="48" x2="42" y2="{H - 36}" stroke="{BORDER}" stroke-width="2"/>']
    for i, (when, role, org, desc, stack, c) in enumerate(JOBS):
        y = 48 + i * step
        dot = pulse(42, y - 5, 6, c) if i == 0 else f'<circle cx="42" cy="{y - 5}" r="6" fill="{PANEL}" stroke="{c}" stroke-width="2"/>'
        out.append(dot + appear(
            t(68, y, role, 18, TEXT, SANS, 700) + t(W - 28, y, when, 12.5, c, MONO, 600, "end")
            + t(68, y + 23, org, 14, c, SANS, 600)
            + "".join(t(68, y + 48 + j * 21, line, 14.5, SOFT) for j, line in enumerate(desc))
            + chips(68, y + 84, stack, c), .2 + i * .25))
    save("work.svg", W, H, "\n".join(out), "Lucas Ribeiro's work experience")


def ai():
    W, H, bw, bh, gap, top = 880, 296, 190, 112, 16, 112
    out = [panel(W, H)] + [t(36, 52 + i * 28, line, 18) for i, line in enumerate(AI_INTRO)]
    for i, (name, desc, c) in enumerate(AI_STEPS):
        x = 36 + i * (bw + gap)
        out.append(appear(
            f'<rect x="{x + .5}" y="{top + .5}" width="{bw - 1}" height="{bh - 1}" rx="10" fill="{c}" fill-opacity=".06" stroke="{c}" stroke-opacity=".35"/>'
            + t(x + 18, top + 32, f"{i + 1}", 13, MUTED, MONO, 700) + t(x + 36, top + 32, name, 15, c, MONO, 700, track=1.5)
            + "".join(t(x + 18, top + 64 + j * 20, line, 14, SOFT) for j, line in enumerate(desc)), .2 + i * .2))
        if i:
            out.append(f'<path d="M{x - gap + 5} {top + bh / 2 - 5}l5 5l-5 5" fill="none" stroke="{MUTED}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>')
    out.append(chips(36, H - 48, AI_TOOLS, MINT))
    save("ai.svg", W, H, "\n".join(out), "AI workflow: spec, plan, build and review")


def project(slug, kicker, name, status, desc, stack, c):
    W, H = 430, 216
    sw = round(len(status) * 7.4) + 30
    # 9 transparent px at the bottom separate the card rows in the README
    save(f"project-{slug}.svg", W, H + 9, f"""<defs>
<radialGradient id="g" cx="1" cy="0" r=".9"><stop stop-color="{c}" stop-opacity=".17"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient>
<linearGradient id="s"><stop stop-color="{c}" stop-opacity="0"/><stop offset=".5" stop-color="{c}"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></linearGradient>
<clipPath id="c"><rect width="{W}" height="{H}" rx="12"/></clipPath></defs>
{panel(W, H)}<rect width="{W}" height="{H}" rx="12" fill="url(#g)"/>
<g clip-path="url(#c)"><rect x="-150" width="150" height="2.5" fill="url(#s)"><animate attributeName="x" values="-150;{W};{W}" keyTimes="0;.6;1" dur="5s" repeatCount="indefinite"/></rect></g>
{t(24, 37, kicker, 10.5, c, MONO, 700, track=1.5)}
<rect x="{W - 20 - sw}" y="21" width="{sw}" height="22" rx="11" fill="{MINT}" fill-opacity=".1" stroke="{MINT}" stroke-opacity=".4"/>
<circle cx="{W - 20 - sw + 13}" cy="32" r="3" fill="{MINT}"/>{t(W - 20 - sw + 22, 36, status, 10.5, MINT, MONO, 700, track=.7)}
{t(24, 76, name, 25, TEXT, SANS, 800)}
{''.join(t(24, 104 + i * 21, line, 14.5, SOFT) for i, line in enumerate(wrap(desc, 52)))}
{chips(24, H - 42, stack, c)}""", f"{name}: {desc}")


def footer():
    W, H = 1200, 120

    def wave(y, amp, dur, op):
        a, b = (f"M0 {y}C200 {y - s} 400 {y + s} 600 {y}S1000 {y - s} 1200 {y}V{H}H0Z" for s in (amp, -amp))
        return (f'<path d="{a}" fill="url(#w)" fill-opacity="{op}"><animate attributeName="d" values="{a};{b};{a}" '
                f'dur="{dur}s" repeatCount="indefinite"/></path>')

    save("footer.svg", W, H, f"""<defs><linearGradient id="w"><stop stop-color="{EMERALD}"/><stop offset="1" stop-color="{CYAN}"/></linearGradient></defs>
{wave(62, 26, 10, .18)}{wave(84, 18, 7, .35)}
<text x="600" y="26" text-anchor="middle" font-family="{MONO}" font-size="14" fill="{MUTED}"><tspan fill="{EMERALD}">$</tspan> exit 0 · thanks for stopping by</text>""",
         "Thanks for stopping by")


if __name__ == "__main__":
    header()
    for args in TITLES:
        title(*args)
    about()
    work()
    ai()
    for args in PROJECTS:
        project(*args)
    footer()

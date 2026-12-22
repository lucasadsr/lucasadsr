"""Builds stats.svg, langs.svg and heatmap.svg from live account data.

GH_TOKEN must be able to read private repositories; without it nothing changes.
Local usage (PowerShell): $env:GH_TOKEN = gh auth token; python profile/gen_stats.py
"""
import json
import os
import sys
import urllib.request
from datetime import date, datetime, timedelta, timezone

from kit import (AMBER, BAR, BORDER, CYAN, FAINT, MINT, MONO, MUTED, ROSE, SANS, TEXT, appear,
                 panel, save, t)

USER = os.environ.get("GH_USER", "lucasadsr")
ORG = "pittaya-ui"
# Markup, styling and config are left out of the language chart
IGNORED = {"HTML", "CSS", "SCSS", "MDX", "Dockerfile", "Shell", "Makefile", "PLpgSQL", "Jupyter Notebook", "Procfile"}
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
LEVELS = [BAR, "#064e3b", "#047857", "#10b981", "#6ee7b7"]


def gql(token, query, **variables):
    req = urllib.request.Request(
        "https://api.github.com/graphql", json.dumps({"query": query, "variables": variables}).encode(),
        {"Authorization": f"bearer {token}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        res = json.load(r)
    if res.get("errors"):
        raise RuntimeError(res["errors"])
    return res["data"]


REPOS = """nodes{ stargazerCount languages(first:12,orderBy:{field:SIZE,direction:DESC}){ edges{ size node{ name color } } } }
  pageInfo{ hasNextPage endCursor } totalCount"""


def collect(token):
    now = datetime.now(timezone.utc)
    created = int(gql(token, "query($u:String!){user(login:$u){createdAt}}", u=USER)["user"]["createdAt"][:4])
    years = " ".join(
        f'y{y}:contributionsCollection(from:"{y}-01-01T00:00:00Z",to:"{y}-12-31T23:59:59Z")'
        "{contributionCalendar{totalContributions}}" for y in range(created, now.year + 1))
    u = gql(token, "query($u:String!,$from:DateTime!,$to:DateTime!){user(login:$u){" + years +
            " last:contributionsCollection(from:$from,to:$to){contributionCalendar{totalContributions "
            "weeks{contributionDays{date contributionCount}}}}}}",
            u=USER, **{"from": (now - timedelta(days=364)).isoformat(), "to": now.isoformat()})["user"]
    last = u.pop("last")["contributionCalendar"]

    nodes, cursor, count = [], None, 0
    while True:
        r = gql(token, "query($u:String!,$c:String){user(login:$u){repositories(first:100,after:$c,"
                "ownerAffiliations:OWNER,isFork:false){" + REPOS + "}}}", u=USER, c=cursor)["user"]["repositories"]
        nodes += r["nodes"]
        count, cursor = r["totalCount"], r["pageInfo"]["endCursor"]
        if not r["pageInfo"]["hasNextPage"]:
            break
    org = gql(token, "query($o:String!){organization(login:$o){repositories(first:100,privacy:PUBLIC,isFork:false){"
              + REPOS + "}}}", o=ORG)["organization"]["repositories"]["nodes"]

    # Every repository weighs the same, so one huge project does not dominate the chart
    share, color = {}, {}
    for n in nodes:
        edges = [e for e in n["languages"]["edges"] if e["node"]["name"] not in IGNORED]
        size = sum(e["size"] for e in edges)
        for e in edges:
            name = e["node"]["name"]
            share[name] = share.get(name, 0) + e["size"] / size
            color[name] = e["node"]["color"] or MUTED
    total = sum(share.values()) or 1
    return {
        "since": created, "total": sum(c["contributionCalendar"]["totalContributions"] for c in u.values()),
        "last": last["totalContributions"], "repos": count, "stars": sum(n["stargazerCount"] for n in org),
        "langs": sorted(((k, color[k], v * 100 / total) for k, v in share.items()), key=lambda x: -x[2]),
        "weeks": [[(d["date"], d["contributionCount"]) for d in w["contributionDays"]] for w in last["weeks"]],
    }


def num(n):
    return f"{n:,}"


def dec(n):
    return f"{n:.1f}"


def stats(d):
    W, H, tw = 880, 150, 205
    tiles = [(num(d["total"]), "CONTRIBUTIONS", f"since {d['since']}", MINT),
             (num(d["last"]), "LAST 12 MONTHS", "contributions", CYAN),
             (num(d["repos"]), "REPOSITORIES", "public and private", AMBER),
             (num(d["stars"]), "STARS", "across Pittaya UI", ROSE)]
    out = []
    for i, (n, lab, sub, c) in enumerate(tiles):
        x = i * (tw + 20)
        out.append(appear(panel(tw, H, x) + f'<rect x="{x + 20}" y="0" width="36" height="3" rx="1.5" fill="{c}"/>'
                          + t(x + 20, 72, n, 44, TEXT, SANS, 800, track=-1) + t(x + 20, 104, lab, 11.5, c, MONO, 700, track=1.5)
                          + t(x + 20, 125, sub, 12.5, MUTED, MONO), .1 + i * .12))
    save("stats.svg", W, H, "\n".join(out), ", ".join(f"{a} {b.lower()} {c}" for a, b, c, _ in tiles))


def langs(d, limit=7):
    W, H, bw = 880, 150, 832
    rows = d["langs"][:limit]
    rest = 100 - sum(r[2] for r in rows)
    if rest > .05:
        rows = rows + [("Other", FAINT, rest)]
    out = [panel(W, H), t(24, 36, "LANGUAGES", 11.5, MINT, MONO, 700, track=2),
           t(W - 24, 36, "average across my repositories", 11.5, MUTED, MONO, anchor="end"),
           '<clipPath id="b"><rect x="24" y="52" width="832" height="12" rx="6">'
           '<animate attributeName="width" values="0;832" dur="1.2s" calcMode="spline" keyTimes="0;1" keySplines=".2 .7 .2 1"/></rect></clipPath>',
           '<g clip-path="url(#b)">']
    x = 24.0
    for _, c, pct in rows:
        out.append(f'<rect x="{x:.1f}" y="52" width="{bw * pct / 100 + .5:.1f}" height="12" fill="{c}"/>')
        x += bw * pct / 100
    out.append("</g>")
    for i, (name, c, pct) in enumerate(rows):
        cx, cy = 24 + i % 4 * 208, 98 + i // 4 * 27
        out.append(f'<circle cx="{cx + 5}" cy="{cy - 5}" r="5" fill="{c}"/>' + t(cx + 18, cy, name, 14, TEXT, SANS, 600)
                   + t(cx + 180, cy, f"{dec(pct)}%", 12.5, MUTED, MONO, anchor="end"))
    save("langs.svg", W, H, "\n".join(out), "Languages: " + ", ".join(f"{n} {dec(p)}%" for n, _, p in rows))


def shade(color, f):
    return "#" + "".join(f"{int(int(color[i:i + 2], 16) * f):02x}" for i in (1, 3, 5))


def heatmap(d):
    """3D calendar. Height uses a square root so one unusual day does not flatten the rest."""
    W, H = 880, 370
    weeks = d["weeks"]
    counts = [c for w in weeks for _, c in w]
    peak = max(counts + [1])

    def at(w, day, z=0.0):
        return f"{88 + w * 13.7 - day * 8:.1f},{168 + w * 2.1 + day * 7.2 - z:.1f}"

    def faces(w, r, h, s=.8):
        return (" ".join((at(w, r, h), at(w + s, r, h), at(w + s, r + s, h), at(w, r + s, h))),
                " ".join((at(w, r + s), at(w + s, r + s), at(w + s, r + s, h), at(w, r + s, h))),
                " ".join((at(w + s, r), at(w + s, r + s), at(w + s, r + s, h), at(w + s, r, h))))

    out = [panel(W, H), t(24, 36, "CONTRIBUTIONS IN THE LAST YEAR", 11.5, MINT, MONO, 700, track=2)]
    best = run = 0
    for c in counts:
        run = run + 1 if c else 0
        best = max(best, run)
    active = sum(1 for c in counts if c)
    for i, (n, lab, c) in enumerate([(num(active), "active days", MINT), (f"{best} days", "longest streak", CYAN),
                                     (dec(d["last"] / max(active, 1)), "average per active day", AMBER)]):
        x = 24 + i * 145
        out.append(f'<rect x="{x}" y="54" width="18" height="3" rx="1.5" fill="{c}"/>'
                   + t(x, 82, n, 20, TEXT, SANS, 800) + t(x, 100, lab, 11, MUTED, MONO))
    out.append(t(738, 36, "less", 11, MUTED, MONO, anchor="end") + t(826, 36, "more", 11, MUTED, MONO)
               + "".join(f'<rect x="{746 + i * 15}" y="26" width="11" height="11" rx="2" fill="{c}"/>' for i, c in enumerate(LEVELS)))
    n = len(weeks)
    out.append(f'<polygon points="{at(-.4, -.4)} {at(n + .2, -.4)} {at(n + .2, 7.2)} {at(-.4, 7.2)}" fill="#0c0c0e" stroke="{BORDER}"/>')

    cells = [(w + r, w, r, day, c) for w, week in enumerate(weeks) for day, c in week
             for r in [(date.fromisoformat(day).weekday() + 1) % 7]]  # Sunday = 0
    for _, w, r, day, c in sorted(cells):  # back to front
        rel = (c / peak) ** .5
        col = LEVELS[0 if not c else 1 + sum(rel > lim for lim in (.25, .45, .7))]
        polys = zip(faces(w, r, 5 + 95 * rel if c else 1.5), faces(w, r, 1.5), (1, .66, .44))
        when, total = .2 + w * .025, .8 + w * .025
        body = "".join(
            f'<polygon points="{p}" fill="{shade(col, f)}"' +
            (f'><animate attributeName="points" values="{p0};{p0};{p}" keyTimes="0;{when / total:.3f};1" dur="{total:.2f}s"/></polygon>'
             if c else "/>") for p, p0, f in polys)
        out.append(f"<g>{body}</g>")
    prev = None
    for w, week in enumerate(weeks):
        m = int(week[0][0][5:7])
        if m != prev and w < n - 2:
            x, y = at(w, 8).split(",")
            out.append(t(x, float(y) + 8, MONTHS[m - 1], 11, MUTED, MONO))
        prev = m
    for r, lab in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
        x, y = at(-.8, r + .5).split(",")
        out.append(t(x, float(y) + 4, lab, 10.5, MUTED, MONO, anchor="end"))
    save("heatmap.svg", W, H, "\n".join(out), f"{num(d['last'])} contributions in the last year, {active} active days")


if __name__ == "__main__":
    token = os.environ.get("GH_TOKEN")
    if not token:
        sys.exit("GH_TOKEN is not set; nothing was changed.")
    data = collect(token)
    stats(data)
    langs(data)
    heatmap(data)
    print({k: v for k, v in data.items() if k != "weeks"})

#!/usr/bin/env python3
"""Generates the profile's SVG assets from live GitHub data (run by .github/workflows/profile.yml)."""
import json, os, sys, urllib.request, html, datetime

USER = "nataliThaerAbushbak"
OUT = "assets/generated"
C = dict(bg="#070d1d", pn="#0b1430", br="#1e2a4a", cy="#22d3ee", ix="#818cf8", mg="#e879f9", gr="#34d399",
         t1="#f8fafc", t2="#e2e8f0", t3="#94a3b8", t4="#64748b")
FONT = 'font-family="Segoe UI,Inter,Helvetica,Arial,sans-serif"'
MONO = "Consolas,Menlo,monospace"
LANG = {"Python": "#3776ab", "TypeScript": "#3178c6", "Dart": "#00b4ab", "PHP": "#777bb4", "Java": "#e76f00",
        "JavaScript": "#f7df1e", "C++": "#f34b7d", "HTML": "#e34c26", "CSS": "#663399", "Swift": "#f05138",
        "Kotlin": "#a97bff", "CMake": "#064f8c", "Shell": "#89e051", "Dockerfile": "#384d54"}
PROJECTS = ["ContextGuard", "ChangeGuard", "Body-Mass-Health-Assistant-Web-App", "spendwise-flutter", "Chat-app", "Recipe_app"]
ACCENT = [C["cy"], C["ix"], C["mg"], C["cy"], C["ix"], C["mg"]]
TITLES = {"Body-Mass-Health-Assistant-Web-App": "Body Mass Health Assistant", "spendwise-flutter": "SpendWise",
          "Chat-app": "Chat App", "Recipe_app": "Recipe App"}
SCAFFOLD = {"C++", "CMake", "C", "Swift", "Kotlin", "Objective-C"}  # Flutter platform boilerplate
LANG_FIX = {"spendwise-flutter": "Dart"}
TOPIC_FIX = {"spendwise-flutter": ["flutter", "dart", "local-storage"], "Chat-app": ["flutter", "firebase", "firestore"],
             "Recipe_app": ["flutter", "dart", "mobile-app"]}
e = lambda s: html.escape(str(s), quote=True)


def api(url, data=None):
    h = {"Accept": "application/vnd.github+json", "User-Agent": USER}
    if os.environ.get("GITHUB_TOKEN"):
        h["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    req = urllib.request.Request(url, data=json.dumps(data).encode() if data else None, headers=h)
    return json.load(urllib.request.urlopen(req, timeout=30))


def fetch():
    repos = api(f"https://api.github.com/users/{USER}/repos?per_page=100&type=owner")
    repos = [r for r in repos if not r["fork"] and r["name"] != USER]
    langs = {}
    for r in repos:
        for k, v in api(r["languages_url"]).items():
            langs[k] = langs.get(k, 0) + v
    user = api(f"https://api.github.com/users/{USER}")
    q = {"query": "query($l:String!){user(login:$l){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{contributionCount}}}}}}",
         "variables": {"l": USER}}
    cal = api("https://api.github.com/graphql", q)["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    weeks = [sum(d["contributionCount"] for d in w["contributionDays"]) for w in cal["weeks"]]
    return dict(repos=repos, langs=langs, followers=user["followers"], total=cal["totalContributions"], weeks=weeks)


def wrap(text, n):
    out, line = [], ""
    for w in (text or "").split():
        if len(line) + len(w) + 1 > n:
            out.append(line); line = w
        else:
            line = (line + " " + w).strip()
    return out + [line] if line else out


def svg(w, h, body, style=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" {FONT}>'
            f'<style>{style}</style><rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="16" fill="{C["bg"]}" stroke="{C["br"]}"/>{body}</svg>')


def card(r, accent, i):
    name = TITLES.get(r["name"], r["name"])
    lines = wrap(r["description"], 52)
    if len(lines) > 3:
        lines = lines[:3]; lines[2] = lines[2].rstrip(",.;") + "…"
    lang = LANG_FIX.get(r["name"], r["language"] or "—")
    topics = r.get("topics") or TOPIC_FIX.get(r["name"], [])
    b = (f'<rect x="1" y="1" width="4" height="178" rx="2" fill="{accent}"/>'
         f'<text x="24" y="34" fill="{C["t4"]}" font-family="{MONO}" font-size="11">PROJECT_{i+1:02d}</text>'
         f'<circle class="p" cx="406" cy="30" r="5" fill="{C["gr"]}"/>'
         f'<text x="24" y="62" fill="{C["t1"]}" font-size="21" font-weight="700">{e(name)}</text>')
    for j, l in enumerate(lines):
        b += f'<text class="f" style="animation-delay:{.15*j:.2f}s" x="24" y="{88+19*j}" fill="{C["t3"]}" font-size="13.5">{e(l)}</text>'
    x = 24
    for t in topics:
        wdt = 14 + 6.6 * len(t)
        if x + wdt > 290:
            break
        b += (f'<rect x="{x}" y="138" width="{wdt:.0f}" height="22" rx="11" fill="{C["pn"]}" stroke="{accent}" stroke-opacity=".5"/>'
              f'<text x="{x+7}" y="153" fill="{accent}" font-family="{MONO}" font-size="11">{e(t)}</text>')
        x += wdt + 6
    b += (f'<circle cx="{x+10}" cy="149" r="5" fill="{LANG.get(lang, C["t4"])}"/>'
          f'<text x="{x+20}" y="153" fill="{C["t3"]}" font-size="12">{e(lang)} · ★ {r["stargazers_count"]}</text>')
    return svg(430, 180, b, ".p{animation:p 2s ease-in-out infinite}@keyframes p{50%{opacity:.3}}"
               ".f{opacity:0;animation:f .6s ease-out forwards}@keyframes f{to{opacity:1}}")


def stats(d):
    repos = d["repos"]
    stars = sum(r["stargazers_count"] for r in repos)
    kpis = [("CONTRIBUTIONS · 12 MO", d["total"], C["cy"]), ("PUBLIC REPOS", len(repos), C["ix"]),
            ("STARS EARNED", stars, C["mg"]), ("FOLLOWERS", d["followers"], C["gr"])]
    b = (f'<text x="32" y="42" fill="{C["t1"]}" font-size="20" font-weight="700">Engineering telemetry</text>'
         f'<text x="1168" y="42" text-anchor="end" fill="{C["t4"]}" font-family="{MONO}" font-size="12">'
         f'live · updated {datetime.date.today().isoformat()}</text>')
    for i, (k, v, col) in enumerate(kpis):
        x = 32 + i * 284
        b += (f'<g class="f" style="animation-delay:{.12*i:.2f}s"><rect x="{x}" y="62" width="268" height="92" rx="12" fill="{C["pn"]}" stroke="{C["br"]}"/>'
              f'<rect x="{x}" y="62" width="268" height="3" rx="1.5" fill="{col}"/>'
              f'<text x="{x+18}" y="92" fill="{C["t4"]}" font-family="{MONO}" font-size="11">{k}</text>'
              f'<text x="{x+18}" y="136" fill="{C["t1"]}" font-size="34" font-weight="800">{v}</text></g>')
    # contribution bars
    wk = d["weeks"][-52:]
    mx = max(wk + [1])
    b += (f'<rect x="32" y="172" width="700" height="196" rx="12" fill="{C["pn"]}" stroke="{C["br"]}"/>'
          f'<text x="50" y="200" fill="{C["t4"]}" font-family="{MONO}" font-size="11">WEEKLY CONTRIBUTIONS · LAST 52 WEEKS</text>')
    for i, v in enumerate(wk):
        hgt = max(2, 130 * v / mx)
        col = C["cy"] if i % 3 == 0 else C["ix"] if i % 3 == 1 else C["mg"]
        b += (f'<rect class="g" style="animation-delay:{i*0.02:.2f}s" x="{50+i*12.8:.1f}" y="{350-hgt:.1f}" width="8" '
              f'height="{hgt:.1f}" rx="2" fill="{col}" fill-opacity="{.35+.65*v/mx:.2f}"/>')
    # languages
    tot = sum(v for k, v in d["langs"].items() if k not in SCAFFOLD) or 1
    top = sorted(((k, v) for k, v in d["langs"].items() if k not in SCAFFOLD), key=lambda x: -x[1])[:6]
    b += (f'<rect x="748" y="172" width="420" height="196" rx="12" fill="{C["pn"]}" stroke="{C["br"]}"/>'
          f'<text x="766" y="200" fill="{C["t4"]}" font-family="{MONO}" font-size="11">LANGUAGES · BY CODE VOLUME (EXCL. FLUTTER SCAFFOLDING)</text>')
    x = 766
    for k, v in top:
        wd = 384 * v / tot
        b += f'<rect class="g2" x="{x:.1f}" y="214" width="{max(wd,1):.1f}" height="10" fill="{LANG.get(k, C["t4"])}"/>'
        x += wd
    for i, (k, v) in enumerate(top):
        cx, cy = 766 + (i % 2) * 196, 252 + (i // 2) * 34
        b += (f'<circle cx="{cx+5}" cy="{cy-4}" r="5" fill="{LANG.get(k, C["t4"])}"/>'
              f'<text x="{cx+16}" y="{cy}" fill="{C["t2"]}" font-size="13">{e(k)}</text>'
              f'<text x="{cx+180}" y="{cy}" text-anchor="end" fill="{C["t3"]}" font-family="{MONO}" font-size="12">{100*v/tot:.1f}%</text>')
    return svg(1200, 392, b, ".f{opacity:0;animation:f .6s ease-out forwards}@keyframes f{to{opacity:1}}"
               ".g{transform-box:fill-box;transform-origin:bottom;animation:g .9s cubic-bezier(.2,.8,.2,1) both}@keyframes g{from{transform:scaleY(0)}}"
               ".g2{transform-box:fill-box;transform-origin:left;animation:h 1.4s ease-out both}@keyframes h{from{transform:scaleX(0)}}")


def flow(title, sub, steps, y, col):
    n = len(steps); w = (1136 - (n - 1) * 22) / n
    b = (f'<text x="32" y="{y}" fill="{col}" font-size="16" font-weight="700">{e(title)}</text>'
         f'<text x="1168" y="{y}" text-anchor="end" fill="{C["t4"]}" font-family="{MONO}" font-size="11">{e(sub)}</text>')
    for i, (a, s) in enumerate(steps):
        x = 32 + i * (w + 22)
        b += (f'<g class="f" style="animation-delay:{.18*i:.2f}s"><rect x="{x:.1f}" y="{y+16}" width="{w:.1f}" height="74" rx="10" fill="{C["pn"]}" stroke="{col}" stroke-opacity=".55"/>'
              f'<text x="{x+14:.1f}" y="{y+38}" fill="{C["t4"]}" font-family="{MONO}" font-size="10.5">{i+1:02d}</text>'
              f'<text x="{x+14:.1f}" y="{y+60}" fill="{C["t1"]}" font-size="14" font-weight="600">{e(a)}</text>'
              f'<text x="{x+14:.1f}" y="{y+79}" fill="{C["t3"]}" font-size="11.5">{e(s)}</text></g>')
        if i < n - 1:
            ax = x + w
            b += f'<path class="d" d="M{ax+2:.1f} {y+53}h18" stroke="{col}" stroke-width="2"/>'
    b += (f'<circle r="4" fill="{col}"><animateMotion dur="{n*0.9:.1f}s" repeatCount="indefinite" '
          f'path="M32 {y+102} H1168"/></circle><path d="M32 {y+102}H1168" stroke="{col}" stroke-opacity=".25" stroke-dasharray="2 6"/>')
    return b


def architecture():
    b = (f'<text x="32" y="44" fill="{C["t1"]}" font-size="20" font-weight="700">System architecture</text>'
         f'<text x="1168" y="44" text-anchor="end" fill="{C["t4"]}" font-family="{MONO}" font-size="12">// how the flagship tools work</text>')
    b += flow("ContextGuard · visual requirements audit", "React · Gemini multimodal · human-in-the-loop", [
        ("Requirements", "product spec in"), ("Decompose", "testable criteria"), ("Screenshots", "visual evidence"),
        ("Gemini analysis", "multimodal check"), ("Human review", "refine verdicts"), ("QA report", "tests + bug drafts")], 84, C["cy"])
    b += flow("ChangeGuard · regression guard for AI edits", "Claude Code skill · stdlib-only Python", [
        ("Scope", "risk + dependents"), ("Baseline", "related tests"), ("Minimal edit", "agent changes code"),
        ("Diff check", "exit 1 on HIGH"), ("Test compare", "per-test regressions"), ("Report", "compact summary")], 236, C["ix"])
    return svg(1200, 372, b, ".f{opacity:0;animation:f .6s ease-out forwards}@keyframes f{to{opacity:1}}"
               ".d{stroke-dasharray:4 4;animation:d 1s linear infinite}@keyframes d{to{stroke-dashoffset:-16}}")


def research():
    rows = [("AI evaluation", "Can multimodal models verify a UI against its written requirements?",
             "Criteria decomposition + screenshot evidence + human review", "ContextGuard", C["cy"]),
            ("Agent reliability", "How do we stop AI coding agents from introducing silent regressions?",
             "Deterministic scope, diff and test-comparison checks", "ChangeGuard", C["ix"]),
            ("Human-in-the-loop", "Where should people stay in the loop of automated QA?",
             "AI drafts findings; a reviewer confirms or refines them", "ContextGuard", C["mg"])]
    b = (f'<text x="32" y="44" fill="{C["t1"]}" font-size="20" font-weight="700">Research focus</text>'
         f'<text x="1168" y="44" text-anchor="end" fill="{C["t4"]}" font-family="{MONO}" font-size="12">question → approach → artifact</text>')
    for i, (area, q, a, art, col) in enumerate(rows):
        y = 70 + i * 92
        b += (f'<g class="f" style="animation-delay:{.2*i:.1f}s"><rect x="32" y="{y}" width="1136" height="78" rx="12" fill="{C["pn"]}" stroke="{C["br"]}"/>'
              f'<rect x="32" y="{y}" width="4" height="78" rx="2" fill="{col}"/>'
              f'<text x="56" y="{y+32}" fill="{col}" font-size="15" font-weight="700">{e(area)}</text>'
              f'<text x="56" y="{y+56}" fill="{C["t4"]}" font-family="{MONO}" font-size="11">RQ{i+1:02d}</text>'
              f'<text x="250" y="{y+32}" fill="{C["t1"]}" font-size="14.5">{e(q)}</text>'
              f'<text x="250" y="{y+56}" fill="{C["t3"]}" font-size="12.5">↳ {e(a)}</text>'
              f'<rect x="1010" y="{y+25}" width="140" height="28" rx="14" fill="none" stroke="{col}" stroke-opacity=".6"/>'
              f'<text x="1080" y="{y+44}" text-anchor="middle" fill="{col}" font-family="{MONO}" font-size="12">{e(art)}</text></g>')
    return svg(1200, 352, b, ".f{opacity:0;animation:f .6s ease-out forwards}@keyframes f{to{opacity:1}}")


def stack():
    cats = [("AI & LLM", C["cy"], ["Google Gemini", "Google AI Studio", "Claude Code", "Multimodal AI"]),
            ("Languages", C["ix"], ["Python", "TypeScript", "Dart", "Java", "PHP", "JavaScript", "SQL"]),
            ("Frameworks", C["mg"], ["React", "Tailwind CSS", "Flutter", "GetX", "Provider"]),
            ("Data & Backend", C["cy"], ["MySQL", "Cloud Firestore", "Firebase Auth", "Apache"]),
            ("Delivery & Tooling", C["ix"], ["Docker", "Git", "GitHub Actions", "Vercel"])]
    b = (f'<text x="32" y="44" fill="{C["t1"]}" font-size="20" font-weight="700">Technology stack</text>'
         f'<text x="1168" y="44" text-anchor="end" fill="{C["t4"]}" font-family="{MONO}" font-size="12">used in public repositories</text>')
    for i, (cat, col, items) in enumerate(cats):
        y = 66 + i * 52
        b += (f'<g class="f" style="animation-delay:{.15*i:.2f}s"><text x="32" y="{y+25}" fill="{col}" font-family="{MONO}" font-size="12.5">{e(cat.upper())}</text>')
        x = 236
        for it in items:
            wd = 26 + 7.4 * len(it)
            b += (f'<rect x="{x:.0f}" y="{y+6}" width="{wd:.0f}" height="30" rx="8" fill="{C["pn"]}" stroke="{col}" stroke-opacity=".45"/>'
                  f'<text x="{x+13:.0f}" y="{y+26}" fill="{C["t2"]}" font-size="13.5">{e(it)}</text>')
            x += wd + 10
        b += "</g>"
    return svg(1200, 340, b, ".f{opacity:0;animation:f .6s ease-out forwards}@keyframes f{to{opacity:1}}")


def main():
    d = json.load(open(sys.argv[1])) if len(sys.argv) > 1 else fetch()
    os.makedirs(OUT, exist_ok=True)
    by = {r["name"]: r for r in d["repos"]}
    files = {"stats.svg": stats(d), "architecture.svg": architecture(), "research.svg": research(), "stack.svg": stack()}
    for i, n in enumerate(PROJECTS):
        if n in by:
            files[f"card-{i+1}.svg"] = card(by[n], ACCENT[i], i)
    for k, v in files.items():
        open(os.path.join(OUT, k), "w", encoding="utf-8").write(v)
    print("wrote", ", ".join(sorted(files)))


if __name__ == "__main__":
    main()

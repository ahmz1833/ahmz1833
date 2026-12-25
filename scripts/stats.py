"""Render assets/stats-{dark,light}.svg from public GitHub data. Needs GITHUB_TOKEN."""
import json
import os
import urllib.request
from collections import Counter
from html import escape
from pathlib import Path

LOGIN = "ahmz1833"
# is:public keeps the count the same whichever token runs this.
PRS = f"author:{LOGIN} is:pr is:merged is:public"
# Markup and generated output would drown the languages actually written.
SKIP = {"HTML", "CSS", "SCSS", "TeX", "Jupyter Notebook", "MDX"}
THEMES = {
    "dark": dict(bg="#0d1117", line="#30363d", fg="#e6edf3", dim="#8b949e", bar="#58b6a9"),
    "light": dict(bg="#ffffff", line="#d0d7de", fg="#1f2328", dim="#59636e", bar="#1b7f72"),
}
QUERY = """query($login:String!,$after:String,$prs:String!){
  search(query:$prs,type:ISSUE){issueCount}
  user(login:$login){
  contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{contributionCount}}}}
  repositories(first:100,after:$after,ownerAffiliations:OWNER,privacy:PUBLIC,isFork:false){
    totalCount pageInfo{hasNextPage endCursor}
    nodes{stargazerCount languages(first:20){edges{size node{name color}}}}}}}"""


def fetch(after=None):
    body = json.dumps({"query": QUERY, "variables": {"login": LOGIN, "after": after, "prs": PRS}}).encode()
    request = urllib.request.Request(
        "https://api.github.com/graphql", body, {"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}"}
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        data = json.load(response)
    # Fail before writing, so the last good card stays in place.
    if data.get("errors"):
        raise SystemExit(data["errors"])
    return data["data"]["user"] | {"prs": data["data"]["search"]["issueCount"]}


def render(c, facts, weeks, langs):
    out = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 250" role="img" aria-labelledby="t">',
        '<title id="t">' + escape("; ".join(f"{v} {k}" for k, v in facts)) + "</title>",
        '<style>text{font-family:-apple-system,"Segoe UI","Noto Sans",Helvetica,Arial,sans-serif}</style>',
        f'<rect x=".5" y=".5" width="839" height="249" rx="10" fill="{c["bg"]}" stroke="{c["line"]}"/>',
    ]
    for i, (label, value) in enumerate(facts):
        x = 36 + i * 200
        out.append(f'<text x="{x}" y="56" font-size="28" font-weight="600" fill="{c["fg"]}">{value:,}</text>')
        out.append(f'<text x="{x}" y="80" font-size="15" fill="{c["dim"]}">{label}</text>')
    step, top = 768 / len(weeks), max(weeks) or 1
    for i, count in enumerate(weeks):
        h = max(2, 60 * count / top)
        out.append(f'<rect x="{36 + i * step:.1f}" y="{164 - h:.1f}" width="{step - 4:.1f}" height="{h:.1f}" rx="2" fill="{c["bar"]}"/>')
    total, x = sum(size for _, _, size in langs), 36
    for i, (name, color, size) in enumerate(langs):
        w = 768 * size / total
        out.append(f'<rect x="{x:.1f}" y="186" width="{max(1, w - 2):.1f}" height="8" rx="2" fill="{color}"/>')
        x += w
        lx = 36 + i * 128
        out.append(f'<circle cx="{lx + 5}" cy="219" r="5" fill="{color}"/>')
        out.append(f'<text x="{lx + 16}" y="224" font-size="14" fill="{c["fg"]}">{escape(name)} <tspan fill="{c["dim"]}">{100 * size / total:.0f}%</tspan></text>')
    return "\n".join(out + ["</svg>", ""])


user = page = fetch()
repos = list(page["repositories"]["nodes"])
while page["repositories"]["pageInfo"]["hasNextPage"]:
    page = fetch(page["repositories"]["pageInfo"]["endCursor"])
    repos += page["repositories"]["nodes"]

sizes, colors = Counter(), {}
for repo in repos:
    for edge in repo["languages"]["edges"]:
        name = edge["node"]["name"]
        if name not in SKIP:
            sizes[name] += edge["size"]
            colors[name] = edge["node"]["color"] or "#8b949e"
calendar = user["contributionsCollection"]["contributionCalendar"]
facts = [
    ("contributions, last year", calendar["totalContributions"]),
    ("merged public PRs", user["prs"]),
    ("stars", sum(r["stargazerCount"] for r in repos)),
    ("original public repos", user["repositories"]["totalCount"]),
]
weeks = [sum(d["contributionCount"] for d in w["contributionDays"]) for w in calendar["weeks"]]
langs = [(n, colors[n], s) for n, s in sizes.most_common(6)]
for name, theme in THEMES.items():
    Path(__file__).parents[1].joinpath(f"assets/stats-{name}.svg").write_text(render(theme, facts, weeks, langs))
print(facts, langs)

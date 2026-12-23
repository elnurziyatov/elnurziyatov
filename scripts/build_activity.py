"""Draws assets/activity.svg from the GitHub API. The Activity workflow runs it once a week."""

import json
import os
import urllib.request
from collections import Counter
from datetime import date
from pathlib import Path

LOGIN = "elnurziyatov"
REPOS = ["premora", "Birthday-Reminder-bot", "messenger-app", "texstyle-portal"]
BG, LINE, TEXT, SOFT, DIM, ACCENT = "#0c0d0b", "#24281f", "#ebe6d6", "#c6c1b1", "#8f8b7a", "#d4ff3a"
FONT = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
WIDTH, LEFT, RIGHT, TOP, BASE = 1200, 68, 1132, 104, 224

QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks { firstDay contributionDays { contributionCount } }
      }
    }
    repositories(first: 100, ownerAffiliations: OWNER, privacy: PUBLIC, isFork: false) {
      nodes { name languages(first: 20) { edges { size node { name } } } }
    }
  }
}
"""


def fetch() -> dict:
    request = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": LOGIN}}).encode(),
        headers={"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        body = json.load(response)
    if body.get("errors"):
        raise SystemExit(body["errors"])
    return body["data"]["user"]


def text(x: float, y: float, value: str, size: int = 15, fill: str = SOFT, anchor: str = "start") -> str:
    return f'<text x="{x:.0f}" y="{y:.0f}" font-size="{size}" fill="{fill}" text-anchor="{anchor}">{value}</text>'


def draw(user: dict) -> str:
    calendar = user["contributionsCollection"]["contributionCalendar"]
    weeks = [(w["firstDay"], sum(d["contributionCount"] for d in w["contributionDays"])) for w in calendar["weeks"]]
    total, peak = calendar["totalContributions"], max(count for _, count in weeks) or 1
    out = [text(LEFT, 54, f"{total} contributions in the last 12 months", 22, TEXT), text(LEFT, 80, "Per week")]

    step = (RIGHT - LEFT) / len(weeks)
    month, labelled = "", -99.0
    for i, (first_day, count) in enumerate(weeks):
        x = LEFT + i * step
        if count:
            height = max(3, (BASE - TOP) * count / peak)
            radius = min(4, height / 2, (step - 4) / 2)
            out.append(
                f'<path fill="{ACCENT}" d="M{x:.1f} {BASE}v{-(height - radius):.1f}q0 {-radius:.1f} {radius:.1f} {-radius:.1f}'
                f'h{step - 4 - 2 * radius:.1f}q{radius:.1f} 0 {radius:.1f} {radius:.1f}v{height - radius:.1f}z"/>'
            )
            if count == peak:
                out.append(text(x + (step - 4) / 2, BASE - height - 8, str(count), 15, TEXT, "middle"))
        name = date.fromisoformat(first_day).strftime("%b")
        if name != month:
            if x - labelled > 50 and x < RIGHT - 30:
                out.append(text(x, BASE + 24, name, 14, DIM))
                labelled = x
            month = name
    out.append(f'<path stroke="{LINE}" d="M{LEFT} {BASE + 0.5}H{RIGHT}"/>')

    sizes: Counter = Counter()
    for repo in user["repositories"]["nodes"]:
        if repo["name"] in REPOS:
            sizes.update({edge["node"]["name"]: edge["size"] for edge in repo["languages"]["edges"]})
    code = sum(sizes.values()) or 1
    shares = "   ".join(f"{name} {100 * size / code:.0f}%" for name, size in sizes.most_common(4))
    out.append(f'<text x="{LEFT}" y="294" font-size="15" fill="{SOFT}" xml:space="preserve">Code in the featured projects:   {shares}</text>')

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} 324" font-family="{FONT}" role="img" '
        f'aria-label="{total} contributions in the last 12 months. {shares}">'
        f'<rect width="{WIDTH}" height="324" rx="12" fill="{BG}"/>' + "".join(out) + "</svg>\n"
    )


if __name__ == "__main__":
    Path("assets/activity.svg").write_text(draw(fetch()), encoding="utf-8")

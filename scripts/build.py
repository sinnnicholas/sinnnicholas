#!/usr/bin/env python3
"""Generate every image on Nicholas Sinn's GitHub profile page.

Modelled on qwelpl's profile: one Python script builds all the SVGs into
assets/ (light + dark pairs, one art direction), and a GitHub Actions
workflow re-runs it on a 30-minute schedule and commits the refresh.
No third-party card or badge services are used anywhere.

Data comes from scripts/data.json plus live sources where reachable:

- the GitHub API for the organisations' public repositories and language
  mix (no token needed);
- with PROFILE_STATS_TOKEN (or GITHUB_TOKEN) set, the way
  pedrocatalao/github-cool-readme does it — commit totals, a merged-PR
  count, and the contribution calendar, all counting private and
  organisation work as totals only. No private repository name is ever
  written to a card;
- a plain HTTPS check of the three live sites, so each project card's
  status dot says whether the site was actually answering when the
  card was drawn.

Honest degradation is a design rule: anything the refresh cannot
reach is omitted or drawn without a number — never invented. Without
a token there is no commits row, no merged-PR count (the Pull Shark
tile shows its held tier and the next threshold only), the calendar
card carries no grid, and the badger pack runs at its baseline.

The header animation is deliberately light (the all-SVG profile
caution): a fill-only colour cycle on the name letters, 72-second
loop, no transforms, filters or blur. The badger scene animates with
transforms and opacity only, and honours prefers-reduced-motion.

Version 2 (Nicholas's redesign, 29 Nov 2026): the centrepiece is a
running-badgers scene. The badger artwork was generated with the image
model as a four-pose run-cycle sheet, masked, traced into Bezier paths
with VTracer, and normalized; the traced frames are committed at
scripts/badger_frames.json and this script composes them.

Version 3 (the seven improvements, approved 29 Nov 2026):
1. the pack's size and speed follow the last 30 days' commit count —
   with a floor: the baseline five runners at their base pace are
   always there, even in a zero-activity month;
2. live status dots on the three site cards, from a real HTTPS check
   at generation time;
3. a self-updating "now" strip — the project whose repository was
   pushed most recently, with a badger carrying the line;
4. the achievements strip redraws every refresh and shows Pull Shark's
   counted progress toward the next tier when a count is reachable
   (GitHub offers no achievements API, so the badge set itself is a
   recorded fact in data.json);
5. a contribution calendar for the last year, drawn in the page's own
   colours, counting private work too when the token is set;
6. a closing scene: the badgers reach a burrow and settle;
7. the README gains tap-to-open <details> sections (fleet jobs, SPILL
   matching, how this page is made) — README-side, no new assets.
Badgers also appear beside the name in the header, lying on the
achievements strip, standing in the fleet card and on the "now" strip,
as paw-print dividers between sections, and as list markers in the
details sections.

Version 4 (Nicholas's feedback on the v3 previews, 29 Nov 2026):
1. the header badger is gone — the header is the name and chips only;
2. a new front-facing badger (generated and traced the same way as
   the run cycle; scripts/badger_front.json) sits on the "now" strip
   facing the reader, and sits by the burrow in the closing scene;
3. the closing scene's burrow is now generated artwork too (a traced
   earth mound with a proper arched entrance; scripts/burrow.json),
   not two ellipses;
4. the sun is drawn — halo, layered gradient discs, and a ring of
   rays turning very slowly (240 s) — in both scenes;
5. the main scene gains drifting clouds and a bird that crosses the
   sky once a cycle. All new motion is transform/opacity only and
   stops under prefers-reduced-motion.
The README's expandable sections were also replaced with Nicholas's
own text under his heading "Behind the Projects" (README-side only).
"""

import json
import os
import re
import sys
import urllib.error
import urllib.request
from datetime import date, datetime, timedelta, timezone
from xml.sax.saxutils import escape

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ASSETS = os.path.join(ROOT, "assets")

FONT = "-apple-system, 'Segoe UI', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, 'SF Mono', Menlo, Consolas, monospace"

THEMES = {
    "light": {
        "bg": "#ffffff", "border": "#d0d7de", "text": "#1f2328",
        "muted": "#59636e", "accent": "#c5050c", "link": "#0969da",
        "track": "#eaeef2",
    },
    "dark": {
        "bg": "#0d1117", "border": "#3d444d", "text": "#f0f6fc",
        "muted": "#9198a1", "accent": "#ff9490", "link": "#4493f8",
        "track": "#21262d",
    },
}

UP_DOT = "#1a7f37"
DOWN_DOT = {"light": "#cf222e", "dark": "#f85149"}


def load_data():
    with open(os.path.join(HERE, "data.json"), encoding="utf-8") as fh:
        return json.load(fh)


def gh(path, token=None, accept="application/vnd.github+json"):
    req = urllib.request.Request(
        "https://api.github.com" + path,
        headers={"User-Agent": "sinnnicholas-profile-build", "Accept": accept},
    )
    if token:
        req.add_header("Authorization", "Bearer " + token)
    with urllib.request.urlopen(req, timeout=25) as resp:
        return json.load(resp), resp.headers


def gh_graphql(query, variables, token):
    payload = json.dumps({"query": query, "variables": variables}).encode()
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "User-Agent": "sinnnicholas-profile-build",
            "Content-Type": "application/json",
        },
    )
    if token:
        req.add_header("Authorization", "Bearer " + token)
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.load(resp)


def search_total(kind, query, token):
    """Total count for a GitHub search, or None when unreachable."""
    body, _ = gh(f"/search/{kind}?q={urllib.parse.quote(query)}&per_page=1",
                 token=token)
    total = body.get("total_count")
    return int(total) if total is not None else None


def site_answering(url):
    """True when the site answers with a status below 400 (redirects
    followed), False when it does not answer or errors. This is the
    check the card dot reports — nothing softer."""
    req = urllib.request.Request(
        url, headers={"User-Agent": "sinnnicholas-profile-build"}
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            return resp.status < 400
    except urllib.error.HTTPError as exc:
        return exc.code < 400
    except Exception:
        return False


def fetch_stats(data):
    """Best-effort live numbers; falls back to data.json values, and to
    honest blanks (None) for anything that needs a token."""
    stats = {
        "live_sites": data["facts"]["live_sites"],
        "organisations": len(data["orgs"]),
        "public_repos": data["fallbacks"]["public_repos"],
        "languages": dict(data["fallbacks"]["languages"]),
        "commits_12mo": None,
        "commits_30d": None,
        "merged_prs": None,
        "contributions": None,
        "repo_pushed": {},
        "site_up": {},
        "now_project": None,
    }
    token = os.environ.get("PROFILE_STATS_TOKEN") or os.environ.get("GITHUB_TOKEN")

    # Public organisation repositories: counts, languages, push times.
    try:
        lang_bytes = {}
        repos_total = 0
        for org in data["orgs"]:
            repos, _ = gh(f"/orgs/{org}/repos?per_page=100&type=public")
            repos_total += len(repos)
            for repo in repos:
                full = f"{org}/{repo['name']}"
                if repo.get("pushed_at"):
                    stats["repo_pushed"][full] = repo["pushed_at"]
                langs, _ = gh(f"/repos/{full}/languages")
                for name, size in langs.items():
                    lang_bytes[name] = lang_bytes.get(name, 0) + size
        if repos_total:
            stats["public_repos"] = repos_total
        if lang_bytes:
            total = sum(lang_bytes.values())
            stats["languages"] = {
                k: round(100 * v / total, 1)
                for k, v in sorted(lang_bytes.items(), key=lambda kv: -kv[1])
            }
    except Exception as exc:  # offline or rate-limited: fallbacks stand
        print(f"note: repo/language fetch skipped ({exc})", file=sys.stderr)

    # Per-project repositories (private ones answer only with a token).
    for project in data["projects"]:
        repo = project.get("repo")
        if not repo or repo in stats["repo_pushed"]:
            continue
        try:
            body, _ = gh(f"/repos/{repo}", token=token)
            if body.get("pushed_at"):
                stats["repo_pushed"][repo] = body["pushed_at"]
        except Exception as exc:
            print(f"note: repo {repo} not reachable ({exc})", file=sys.stderr)

    # The "now" line: the project whose repository moved most recently.
    best = None
    for project in data["projects"]:
        pushed = stats["repo_pushed"].get(project.get("repo", ""))
        if pushed and (best is None or pushed > best[1]):
            best = (project, pushed)
    if best:
        stats["now_project"] = {
            "id": best[0]["id"], "name": best[0]["name"],
            "line": best[0]["line"], "pushed": best[1],
        }

    # Live status of the three sites — a real check, token or not.
    for project in data["projects"]:
        url = project.get("check_url")
        if url:
            stats["site_up"][project["id"]] = site_answering(url)

    if token:
        today = date.today()
        try:
            since = (today - timedelta(days=365)).isoformat()
            stats["commits_12mo"] = search_total(
                "commits",
                f"author:{data['user']} committer-date:>={since}", token)
        except Exception as exc:
            print(f"note: commit search skipped ({exc})", file=sys.stderr)
        try:
            since30 = (today - timedelta(days=30)).isoformat()
            stats["commits_30d"] = search_total(
                "commits",
                f"author:{data['user']} committer-date:>={since30}", token)
        except Exception as exc:
            print(f"note: 30-day commit search skipped ({exc})",
                  file=sys.stderr)
        try:
            stats["merged_prs"] = search_total(
                "issues",
                f"is:pr author:{data['user']} is:merged", token)
        except Exception as exc:
            print(f"note: merged-PR search skipped ({exc})", file=sys.stderr)
        try:
            start = datetime.combine(
                today - timedelta(days=364), datetime.min.time(),
                tzinfo=timezone.utc)
            end = datetime.combine(
                today + timedelta(days=1), datetime.min.time(),
                tzinfo=timezone.utc)
            out = gh_graphql(
                "query($login:String!,$from:DateTime!,$to:DateTime!){"
                " user(login:$login){ contributionsCollection(from:$from,to:$to){"
                " contributionCalendar{ totalContributions weeks{"
                " contributionDays{ date contributionCount } } } } } }",
                {"login": data["user"],
                 "from": start.strftime("%Y-%m-%dT%H:%M:%SZ"),
                 "to": end.strftime("%Y-%m-%dT%H:%M:%SZ")},
                token)
            cal = out["data"]["user"]["contributionsCollection"][
                "contributionCalendar"]
            days = {}
            for week in cal["weeks"]:
                for day in week["contributionDays"]:
                    days[day["date"]] = day["contributionCount"]
            stats["contributions"] = {
                "total": cal["totalContributions"], "days": days,
            }
        except Exception as exc:
            print(f"note: contribution calendar skipped ({exc})",
                  file=sys.stderr)
    return stats


def svg_open(width, height):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" '
        f'height="{height}" viewBox="0 0 {width} {height}" role="img">'
    )


def write(name, content):
    path = os.path.join(ASSETS, name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(content + "\n")
    return name


# ---------------------------------------------------------------- badgers

_FRAMES = None


def load_badger_frames():
    """The traced run-cycle frames (see the module docstring). Returns a
    list of dicts with the frame's inner SVG content and pixel sizes."""
    global _FRAMES
    if _FRAMES is not None:
        return _FRAMES
    path = os.path.join(HERE, "badger_frames.json")
    with open(path, encoding="utf-8") as fh:
        raw = json.load(fh)["frames"]
    frames = []
    for fr in raw:
        inner = re.sub(r"^<\?xml[^>]*>\s*", "", fr["svg"])
        inner = re.sub(r"<!--[^>]*-->\s*", "", inner)
        inner = re.sub(r"^<svg[^>]*>", "", inner)
        inner = re.sub(r"</svg>\s*$", "", inner)
        frames.append(
            {
                "inner": inner.strip(),
                "width": fr["width"],
                "height": fr["height"],
                "orig_w": fr["orig_w"],
                "orig_h": fr["orig_h"],
            }
        )
    _FRAMES = frames
    return frames


def badger_defs(frames):
    """<defs> holding the four poses, each drawn with its feet at the
    local origin and its body centred on x=0, at one shared scale (the
    scene's K: pose 0 displays 150 wide before any group scaling)."""
    K = 150 / frames[0]["orig_w"]
    defs = []
    for i, fr in enumerate(frames):
        s = fr["orig_w"] * K / fr["width"]
        dw = fr["orig_w"] * K
        dh = fr["orig_h"] * K
        defs.append(
            f'    <g id="bf{i}">'
            f'<g transform="translate({-dw / 2:.1f} {-dh:.1f}) scale({s:.4f})">'
            f"{fr['inner']}</g></g>"
        )
    return "\n".join(defs)


def badger_at(frames, i, x, y, display_w, flip=False):
    """A still badger: pose i with its feet at (x, y), display_w wide."""
    K = 150 / frames[0]["orig_w"]
    dw = frames[i]["orig_w"] * K
    f = display_w / dw
    fx = -f if flip else f
    return (
        f'<g transform="translate({x:.0f} {y:.0f}) scale({fx:.3f} {f:.3f})">'
        f'<use href="#bf{i}"/></g>'
    )


def _art_frame(name):
    """Parse a single-frame traced-art JSON (badger_front.json,
    burrow.json) the same way load_badger_frames parses the cycle."""
    path = os.path.join(HERE, name)
    with open(path, encoding="utf-8") as fh:
        fr = json.load(fh)["frames"][0]
    inner = re.sub(r"^<\?xml[^>]*>\s*", "", fr["svg"])
    inner = re.sub(r"<!--[^>]*-->\s*", "", inner)
    inner = re.sub(r"^<svg[^>]*>", "", inner)
    inner = re.sub(r"</svg>\s*$", "", inner)
    return {
        "inner": inner.strip(),
        "width": fr["width"], "height": fr["height"],
        "orig_w": fr["orig_w"], "orig_h": fr["orig_h"],
    }


_FRONT = None
_BURROW = None


def load_front():
    global _FRONT
    if _FRONT is None:
        _FRONT = _art_frame("badger_front.json")
    return _FRONT


def load_burrow():
    global _BURROW
    if _BURROW is None:
        _BURROW = _art_frame("burrow.json")
    return _BURROW


def front_defs():
    """<defs> for the front-facing badger: drawn 120 tall, its base at
    the local origin, centred on x=0."""
    fr = load_front()
    dh = 120.0
    dw = fr["orig_w"] * dh / fr["orig_h"]
    s = dw / fr["width"]
    return (
        f'    <g id="bfront"><g transform="translate({-dw / 2:.1f} '
        f'{-dh:.1f}) scale({s:.4f})">{fr["inner"]}</g></g>'
    )


def front_at(x, y, display_h):
    """The front-facing badger with its base at (x, y), display_h tall."""
    f = display_h / 120.0
    return (
        f'<g transform="translate({x:.0f} {y:.0f}) scale({f:.3f})">'
        f'<use href="#bfront"/></g>'
    )


def burrow_defs():
    """<defs> for the burrow mound: drawn 400 wide, its base at the
    local origin, centred on x=0."""
    fr = load_burrow()
    dw = 400.0
    dh = fr["orig_h"] * dw / fr["orig_w"]
    s = dw / fr["width"]
    return (
        f'    <g id="bburrow"><g transform="translate({-dw / 2:.1f} '
        f'{-dh:.1f}) scale({s:.4f})">{fr["inner"]}</g></g>'
    )


def burrow_at(x, y, display_w):
    """The burrow mound with its base at (x, y), display_w wide."""
    f = display_w / 400.0
    return (
        f'<g transform="translate({x:.0f} {y:.0f}) scale({f:.3f})">'
        f'<use href="#bburrow"/></g>'
    )


def sun_markup(cx, cy, r, theme_name, gid):
    """A drawn sun: soft halo, layered discs with a warm radial
    gradient, and a ring of rays turning very slowly. The rotation is
    transform-only; each scene's <style> carries the .sunrays rule and
    stops it under prefers-reduced-motion."""
    import math

    gold = "#bf8700" if theme_name == "light" else "#d29922"
    hi = "#ffd33d" if theme_name == "light" else "#f0b72f"
    rays = []
    for i in range(12):
        a = math.radians(i * 30)
        x1 = cx + (r + 5) * math.cos(a)
        y1 = cy + (r + 5) * math.sin(a)
        x2 = cx + (r + 13) * math.cos(a)
        y2 = cy + (r + 13) * math.sin(a)
        rays.append(
            f'    <line x1="{x1:.1f}" y1="{y1:.1f}" '
            f'x2="{x2:.1f}" y2="{y2:.1f}"/>'
        )
    return f"""
  <defs>
    <radialGradient id="{gid}" cx="42%" cy="42%" r="68%">
      <stop offset="0%" stop-color="{hi}"/>
      <stop offset="100%" stop-color="{gold}"/>
    </radialGradient>
  </defs>
  <circle cx="{cx}" cy="{cy}" r="{r * 2.05:.0f}" fill="{gold}" opacity="0.10"/>
  <g class="sunrays" stroke="{gold}" stroke-width="3.5"
     stroke-linecap="round" opacity="0.65"
     style="transform-origin:{cx}px {cy}px">
{chr(10).join(rays)}
  </g>
  <circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#{gid})"/>
  <circle cx="{cx}" cy="{cy}" r="{r * 0.72:.0f}" fill="{hi}" opacity="0.5"/>"""


def scene_scenery(theme_name):
    """Sun, hills and ground band shared by the running scene and the
    closing scene. Returns (markup, colours dict)."""
    t = THEMES[theme_name]
    hill = "#eaeef2" if theme_name == "light" else "#21262d"
    hill2 = "#dde3e9" if theme_name == "light" else "#272e36"
    sun = "#bf8700" if theme_name == "light" else "#d29922"
    grass = "#1a7f37" if theme_name == "light" else "#3fb950"
    return hill, hill2, sun, grass


# ---------------------------------------------------------------- header

def header_svg(data, theme_name):
    t = THEMES[theme_name]
    palette = data["header"][f"palette_{theme_name}"]
    text = data["header"]["text"]
    stops = "\n".join(
        f"      {int(i * 100 / len(palette))}% {{ fill: {c}; }}"
        for i, c in enumerate(palette)
    )
    letters = []
    for i, ch in enumerate(text):
        if ch == " ":
            letters.append("<tspan> </tspan>")
        else:
            letters.append(
                f'<tspan class="l" style="animation-delay:{-2.5 * i:.1f}s">'
                f"{escape(ch)}</tspan>"
            )
    return f"""{svg_open(880, 104)}
  <style>
    .l {{ animation: cycle 72s linear infinite; }}
    @keyframes cycle {{
{stops}
      100% {{ fill: {palette[0]}; }}
    }}
  </style>
  <rect width="880" height="104" fill="{t['bg']}"/>
  <text x="2" y="66" font-family="{FONT}" font-size="46" font-weight="700"
        fill="{palette[0]}" xml:space="preserve">{''.join(letters)}</text>
</svg>"""


def chip_svg(chip, theme_name):
    t = THEMES[theme_name]
    label = chip["label"]
    width = int(34 + len(label) * 7.1 + 14)
    return f"""{svg_open(width, 30)}
  <rect x="0.5" y="0.5" width="{width - 1}" height="29" rx="15"
        fill="{t['bg']}" stroke="{t['border']}"/>
  <rect x="7" y="7" width="16" height="16" rx="4" fill="{chip['mark_bg']}"/>
  <text x="15" y="19" font-family="{FONT}" font-size="9" font-weight="700"
        fill="{chip['mark_fg']}" text-anchor="middle">{escape(chip['mark'])}</text>
  <text x="29" y="20" font-family="{FONT}" font-size="13"
        fill="{t['text']}">{escape(label)}</text>
</svg>"""


def wrap(text, max_chars):
    words, lines, cur = text.split(), [], ""
    for w in words:
        if len(cur) + len(w) + 1 > max_chars:
            lines.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}".strip()
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- projects

def project_svg(project, theme_name, up=None):
    """A project card. For the three sites, `up` is the live check from
    fetch_stats: the pill dot is green and reads Live when the site was
    answering at generation time, red and 'Not answering' when it was
    not. The fleet has no site to check and keeps its standing pill."""
    t = THEMES[theme_name]
    frames = load_badger_frames()
    lines = wrap(project["line"], 54)[:2]
    line_els = "\n".join(
        f'  <text x="30" y="{78 + 20 * i}" font-family="{FONT}" '
        f'font-size="14.5" fill="{t["muted"]}">{escape(line)}</text>'
        for i, line in enumerate(lines)
    )
    detail = wrap(project["detail"], 62)[:2]
    detail_els = "\n".join(
        f'  <text x="30" y="{116 + 17 * i}" font-family="{FONT}" '
        f'font-size="12.5" fill="{t["muted"]}">{escape(line)}</text>'
        for i, line in enumerate(detail)
    )
    if project.get("check_url"):
        status = project["status"] if up else "Not answering"
        dot = UP_DOT if up else DOWN_DOT[theme_name]
    else:
        status = project["status"]
        dot = UP_DOT
    pill_w = 26 + len(status) * 6.4
    extra = ""
    if project["id"] == "fleet":
        # One badger stands in the fleet's card — the fleet is where
        # the badgers' work runs. Still pose, on a grass tuft.
        _, _, _, grass = scene_scenery(theme_name)
        extra = f"""
  <defs>
{badger_defs(frames)}
  </defs>
  <path d="M330 66 l4 -11 l4 11 l4 -9 l3 9 Z" fill="{grass}" opacity="0.5"/>
  {badger_at(frames, 0, 366, 66, 56)}"""
    return f"""{svg_open(424, 176)}
  <rect x="0.5" y="0.5" width="423" height="175" rx="8"
        fill="{t['bg']}" stroke="{t['border']}"/>
  <circle cx="21" cy="25" r="5" fill="{project['dot']}"/>
  <text x="34" y="32" font-family="{FONT}" font-size="19" font-weight="600"
        fill="{t['text']}">{escape(project['name'])}</text>
  <text x="30" y="54" font-family="{MONO}" font-size="12.5"
        fill="{t['link']}">{escape(project['domain'])}</text>
{line_els}
{detail_els}
  <rect x="30" y="146" width="{pill_w:.0f}" height="18" rx="9"
        fill="{t['track']}"/>
  <circle cx="41" cy="155" r="3.5" fill="{dot}"/>
  <text x="49" y="159" font-family="{FONT}" font-size="11"
        fill="{t['text']}">{escape(status)}</text>
  <text x="394" y="159" font-family="{FONT}" font-size="11.5"
        fill="{t['muted']}" text-anchor="end">{escape(project['stack'])}</text>{extra}
</svg>"""


# ---------------------------------------------------------------- the pack

def badger_scene_svg(theme_name, commits_30d=None):
    """Chubby badgers running across a small landscape, on a loop.

    Improvement 1: the pack follows the last 30 days' counted commits —
    extra runners join and everyone speeds up as the count rises — but
    the baseline five at their base pace are the floor and are always
    drawn, activity or none. Each badger is the four traced poses
    cycling (opacity, steps), with a small vertical bob, carried across
    the scene by a linear translate. Transforms/opacity only.
    """
    t = THEMES[theme_name]
    frames = load_badger_frames()
    hill, hill2, sun, grass = scene_scenery(theme_name)
    cloud = "#eef1f4" if theme_name == "light" else "#1b2129"
    runners = [
        # scale, ground y, crossing seconds, delay, cycle s, phase 0..1
        (0.55, 158, 22.0, -13.0, 0.68, 0.10),
        (0.72, 176, 17.5, -8.0, 0.60, 0.35),
        (0.85, 192, 15.0, -11.0, 0.58, 0.50),
        (1.00, 205, 13.0, -3.0, 0.55, 0.00),
        (1.15, 222, 11.5, -6.5, 0.50, 0.20),
    ]
    speed = 1.0
    if commits_30d:
        speed = 1.0 + min(0.5, commits_30d / 150.0)
        extras = [
            (0.45, 154, 25.0, -5.0, 0.72, 0.15),
            (0.52, 164, 23.0, -16.0, 0.70, 0.55),
            (0.65, 174, 20.0, -9.0, 0.64, 0.30),
        ]
        n_extra = min(3, commits_30d // 25)
        runners = extras[:n_extra] + runners
    runner_els = []
    for scale, gy, dur, delay, cyc, phase in runners:
        dur = dur / speed
        cyc = max(0.34, cyc / speed)
        uses = []
        for i in range(len(frames)):
            pdelay = -((phase + i / len(frames)) % 1.0) * cyc
            uses.append(
                f'          <use href="#bf{i}" class="pose p{i}" '
                f'style="animation-duration:{cyc:.2f}s;'
                f'animation-delay:{pdelay:.3f}s"/>'
            )
        runner_els.append(
            f"""    <g class="runner" style="animation-duration:{dur:.1f}s;animation-delay:{delay:.1f}s">
      <g transform="translate(0 {gy})">
        <g transform="scale({scale:.2f})">
          <g class="bob" style="animation-duration:{cyc:.2f}s;animation-delay:{-phase * cyc:.3f}s">
{chr(10).join(uses)}
          </g>
        </g>
      </g>
    </g>"""
        )
    tufts = "\n".join(
        f'    <path d="M{x} 231 l4 -11 l4 11 l4 -9 l3 9 Z" fill="{grass}" opacity="0.45"/>'
        for x in (36, 120, 210, 470, 590, 690, 828)
    )
    return f"""{svg_open(880, 232)}
  <style>
    .runner {{ animation-name: runx; animation-timing-function: linear;
               animation-iteration-count: infinite; }}
    @keyframes runx {{ from {{ transform: translateX(-230px); }}
                      to {{ transform: translateX(1010px); }} }}
    .bob {{ animation-name: bob; animation-timing-function: ease-in-out;
            animation-iteration-count: infinite; }}
    @keyframes bob {{ 0%, 100% {{ transform: translateY(0px); }}
                     35% {{ transform: translateY(-5px); }}
                     60% {{ transform: translateY(0px); }}
                     82% {{ transform: translateY(-2.5px); }} }}
    .pose {{ opacity: 0; animation-name: cyc; animation-timing-function: steps(1, end);
             animation-iteration-count: infinite; }}
    @keyframes cyc {{ 0% {{ opacity: 1; }} 25% {{ opacity: 0; }} 100% {{ opacity: 0; }} }}
    .sunrays {{ animation-name: sunspin; animation-duration: 240s;
                animation-timing-function: linear;
                animation-iteration-count: infinite; }}
    @keyframes sunspin {{ to {{ transform: rotate(360deg); }} }}
    .cloud {{ animation-name: drift; animation-timing-function: linear;
              animation-iteration-count: infinite; }}
    @keyframes drift {{ from {{ transform: translateX(-170px); }}
                       to {{ transform: translateX(1030px); }} }}
    .bird {{ opacity: 0; animation-name: birdfly; animation-duration: 52s;
             animation-timing-function: linear;
             animation-iteration-count: infinite; }}
    @keyframes birdfly {{ 0% {{ transform: translate(-60px, 66px); opacity: 0; }}
                         5% {{ opacity: 0.55; }}
                         30% {{ transform: translate(950px, 36px); opacity: 0.55; }}
                         34% {{ transform: translate(1030px, 34px); opacity: 0; }}
                         100% {{ transform: translate(1030px, 34px); opacity: 0; }} }}
    @media (prefers-reduced-motion: reduce) {{
      .runner, .bob, .pose, .sunrays, .cloud, .bird {{ animation: none !important; }}
      .pose {{ opacity: 0; }} .p0 {{ opacity: 1; }}
      .bird {{ opacity: 0; }}
    }}
  </style>
  <defs>
{badger_defs(frames)}
  </defs>
  <rect width="880" height="232" fill="{t['bg']}"/>
{sun_markup(792, 44, 19, theme_name, "sun-main")}
  <g transform="translate(0 26)">
    <g class="cloud" style="animation-duration:135s;animation-delay:-44s"
       fill="{cloud}" opacity="0.9">
      <ellipse cx="0" cy="0" rx="34" ry="11"/>
      <ellipse cx="-21" cy="3" rx="22" ry="8"/>
      <ellipse cx="23" cy="3" rx="24" ry="8.5"/>
    </g>
  </g>
  <g transform="translate(0 58)">
    <g class="cloud" style="animation-duration:180s;animation-delay:-120s"
       fill="{cloud}" opacity="0.65">
      <ellipse cx="0" cy="0" rx="26" ry="8.5"/>
      <ellipse cx="-16" cy="2.5" rx="17" ry="6.5"/>
      <ellipse cx="18" cy="2.5" rx="18" ry="7"/>
    </g>
  </g>
  <g class="bird">
    <path d="M0 0 Q6 -7 12 0 Q18 -7 24 0" stroke="{t['muted']}"
          stroke-width="2.2" fill="none" stroke-linecap="round"/>
  </g>
  <ellipse cx="140" cy="238" rx="330" ry="62" fill="{hill}"/>
  <ellipse cx="720" cy="242" rx="360" ry="66" fill="{hill2}"/>
  <rect x="0" y="150" width="880" height="82" fill="{hill}" opacity="0.55"/>
{tufts}
{chr(10).join(runner_els)}
</svg>"""


def now_svg(data, stats, theme_name):
    """Improvement 3: the 'now' strip — the project whose repository
    was pushed most recently. The front-facing badger (v4) sits at
    the left facing the reader, with a small bob. When no repository
    answers, the strip carries the standing line from data.json
    instead of a guess."""
    t = THEMES[theme_name]
    _, _, _, grass = scene_scenery(theme_name)
    now = stats.get("now_project")
    if now:
        main = f"Most recently working on {now['name']}"
        when = datetime.strptime(
            now["pushed"][:10], "%Y-%m-%d").strftime("%d %b %Y")
        sub = f"{now['line']} · last push {when}"
    else:
        main = "The work, currently"
        sub = data["now_fallback"]
    return f"""{svg_open(880, 68)}
  <style>
    .frontbob {{ animation-name: fbob; animation-duration: 3.2s;
                 animation-timing-function: ease-in-out;
                 animation-iteration-count: infinite; }}
    @keyframes fbob {{ 0%, 100% {{ transform: translateY(0px); }}
                      50% {{ transform: translateY(-1.6px); }} }}
    @media (prefers-reduced-motion: reduce) {{
      .frontbob {{ animation: none !important; }}
    }}
  </style>
  <defs>
{front_defs()}
  </defs>
  <rect x="0.5" y="0.5" width="879" height="67" rx="8"
        fill="{t['bg']}" stroke="{t['border']}"/>
  <rect x="40" y="61" width="52" height="3" rx="1.5" fill="{grass}" opacity="0.55"/>
  <g class="frontbob">{front_at(66, 61, 54)}</g>
  <text x="138" y="24" font-family="{FONT}" font-size="11" font-weight="600"
        letter-spacing="1.5" fill="{t['muted']}">NOW</text>
  <text x="138" y="45" font-family="{FONT}" font-size="16" font-weight="600"
        fill="{t['text']}">{escape(main)}</text>
  <text x="866" y="45" font-family="{FONT}" font-size="12.5"
        fill="{t['muted']}" text-anchor="end">{escape(sub)}</text>
</svg>"""


# ---------------------------------------------------------------- achievements

def _star_points(cx, cy, r_out, r_in, n=5):
    import math

    pts = []
    for i in range(2 * n):
        r = r_out if i % 2 == 0 else r_in
        a = -math.pi / 2 + i * math.pi / n
        pts.append(f"{cx + r * math.cos(a):.1f},{cy + r * math.sin(a):.1f}")
    return " ".join(pts)


def achievements_svg(data, stats, theme_name):
    """Improvement 4: the strip redraws on every refresh. Pull Shark
    shows its counted progress toward the next tier when the merged-PR
    count is reachable; when it is not, the tile shows the held tier
    and the threshold only — no number is ever invented. A badger lies
    along the top of the strip, resting on the badges."""
    t = THEMES[theme_name]
    frames = load_badger_frames()
    glyphs = {
        "fin": '<path d="M-13 12 C-7 0 2 -10 15 -14 C11 -3 10 5 13 12 Z" fill="#ffffff"/>'
               '<path d="M-14 16 q7 -4 14 0 q7 -4 14 0" stroke="#ffffff" stroke-width="2.5" fill="none"/>',
        "bolt": '<polygon points="3,-15 -8,3 -1,3 -4,15 9,-4 1,-4" fill="#ffffff"/>',
        "star": f'<polygon points="{_star_points(0, 0, 14, 5.6)}" fill="#ffffff"/>',
    }
    tiles = []
    for i, ach in enumerate(data["achievements"]):
        x = 16 + i * 288
        third = ""
        if ach["id"] == "pullshark" and stats.get("merged_prs") is not None:
            n = stats["merged_prs"]
            goal = ach["next_tier_at"]
            pct = min(100.0, 100.0 * n / goal)
            third = f"""
    <rect x="{x + 74}" y="106" width="128" height="7" rx="3.5" fill="{t['track']}"/>
    <rect x="{x + 74}" y="106" width="{128 * pct / 100:.0f}" height="7" rx="3.5" fill="{ach['bg']}"/>
    <text x="{x + 210}" y="113" font-family="{FONT}" font-size="11.5"
          fill="{t['muted']}">{n} of {goal}</text>"""
        else:
            third = f"""
    <text x="{x + 74}" y="113" font-family="{FONT}" font-size="11.5"
          fill="{t['muted']}">{escape(ach['sub'])}</text>"""
        tiles.append(
            f"""  <g>
    <rect x="{x}" y="46" width="272" height="84" rx="10"
          fill="{t['bg']}" stroke="{t['border']}"/>
    <circle cx="{x + 38}" cy="82" r="24" fill="{ach['bg']}"/>
    <g transform="translate({x + 38} 82)">{glyphs[ach['glyph']]}</g>
    <text x="{x + 74}" y="78" font-family="{FONT}" font-size="16"
          font-weight="600" fill="{t['text']}">{escape(ach['name'])}</text>
    <text x="{x + 74}" y="97" font-family="{FONT}" font-size="12"
          fill="{t['muted']}">{escape(ach['detail'])}</text>{third}
  </g>"""
        )
    return f"""{svg_open(880, 142)}
  <defs>
{badger_defs(frames)}
  </defs>
{chr(10).join(tiles)}
  {badger_at(frames, 3, 706, 50, 118)}
</svg>"""


# ---------------------------------------------------------------- activity

def summary_svg(stats, theme_name):
    t = THEMES[theme_name]
    rows = [
        ("Live sites", str(stats["live_sites"])),
        ("Public repositories", str(stats["public_repos"])),
        ("Organisations", str(stats["organisations"])),
    ]
    if stats.get("commits_12mo") is not None:
        rows.append(("Commits · last 12 months", f"{stats['commits_12mo']:,}"))
    height = 46 + 26 * len(rows) + 12
    row_els = "\n".join(
        f'  <text x="16" y="{66 + 26 * i}" font-family="{FONT}" font-size="14"'
        f' fill="{t["muted"]}">{escape(label)}</text>\n'
        f'  <text x="408" y="{66 + 26 * i}" font-family="{FONT}" font-size="14"'
        f' font-weight="600" fill="{t["text"]}" text-anchor="end">'
        f"{escape(value)}</text>"
        for i, (label, value) in enumerate(rows)
    )
    return f"""{svg_open(424, height)}
  <rect x="0.5" y="0.5" width="423" height="{height - 1}" rx="8"
        fill="{t['bg']}" stroke="{t['border']}"/>
  <text x="16" y="28" font-family="{FONT}" font-size="12" font-weight="600"
        letter-spacing="1.5" fill="{t['muted']}">ACTIVITY</text>
{row_els}
</svg>""", height


def langs_svg(stats, data, theme_name, height):
    t = THEMES[theme_name]
    colors = data["language_colors"]
    langs = sorted(stats["languages"].items(), key=lambda kv: -kv[1])
    top, rest = langs[:4], langs[4:]
    if rest:
        top = top + [("Other", round(sum(v for _, v in rest), 1))]
    segments, x = [], 16.0
    for name, pct in top:
        w = 392 * pct / 100.0
        if w >= 1:
            segments.append(
                f'  <rect x="{x:.1f}" y="44" width="{w:.1f}" height="10" '
                f'fill="{colors.get(name, colors["Other"])}"/>'
            )
        x += w
    legend = []
    for i, (name, pct) in enumerate(top):
        lx = 16 + (i % 2) * 200
        ly = 84 + (i // 2) * 22
        legend.append(
            f'  <circle cx="{lx + 4}" cy="{ly - 4}" r="4" '
            f'fill="{colors.get(name, colors["Other"])}"/>\n'
            f'  <text x="{lx + 14}" y="{ly}" font-family="{FONT}" '
            f'font-size="12.5" fill="{t["text"]}">{escape(name)} '
            f'<tspan fill="{t["muted"]}">{pct:g}%</tspan></text>'
        )
    return f"""{svg_open(424, height)}
  <rect x="0.5" y="0.5" width="423" height="{height - 1}" rx="8"
        fill="{t['bg']}" stroke="{t['border']}"/>
  <text x="16" y="28" font-family="{FONT}" font-size="12" font-weight="600"
        letter-spacing="1.5" fill="{t['muted']}">LANGUAGES</text>
  <rect x="16" y="44" width="392" height="10" rx="5" fill="{t['track']}"/>
  <clipPath id="barclip"><rect x="16" y="44" width="392" height="10" rx="5"/></clipPath>
  <g clip-path="url(#barclip)">
{chr(10).join(segments)}
  </g>
{chr(10).join(legend)}
</svg>"""


def calendar_svg(stats, theme_name):
    """Improvement 5: a year of contributions in the page's own
    colours (a cream-to-brown badger-fur ramp, not GitHub green),
    counting private work too when the token reached the calendar.
    Without the data, the card says so plainly and shows no grid —
    an honest blank, never a fabricated year."""
    t = THEMES[theme_name]
    contrib = stats.get("contributions")
    if not contrib:
        return f"""{svg_open(880, 96)}
  <rect x="0.5" y="0.5" width="879" height="95" rx="8"
        fill="{t['bg']}" stroke="{t['border']}"/>
  <text x="16" y="30" font-family="{FONT}" font-size="12" font-weight="600"
        letter-spacing="1.5" fill="{t['muted']}">CONTRIBUTIONS · LAST 12 MONTHS</text>
  <text x="16" y="60" font-family="{FONT}" font-size="14"
        fill="{t['text']}">The year fills in when the refresh can read it — the profile token counts private work too, as totals only.</text>
  <text x="16" y="80" font-family="{FONT}" font-size="12.5"
        fill="{t['muted']}">No grid is drawn rather than a made-up one.</text>
</svg>"""
    ramp = {
        "light": ["#eaeef2", "#eadfc6", "#d9bd7a", "#b98a2f", "#6e4f14"],
        "dark": ["#21262d", "#4a3d20", "#7a5f1e", "#b98a2f", "#e3b341"],
    }[theme_name]

    def level(count):
        if count == 0:
            return 0
        if count <= 2:
            return 1
        if count <= 5:
            return 2
        if count <= 9:
            return 3
        return 4

    days = contrib["days"]
    today = date.today()
    start = today - timedelta(days=364)
    start -= timedelta(days=(start.weekday() + 1) % 7)  # back to Sunday
    cell, gap, x0, y0 = 12.5, 3.0, 38, 46
    cells, months = [], []
    last_month = None
    last_label_col = -10
    for col in range(53):
        col_start = start + timedelta(days=7 * col)
        if (col_start.month != last_month and col_start <= today
                and col - last_label_col >= 3):
            last_label_col = col
            months.append(
                f'  <text x="{x0 + col * (cell + gap):.0f}" y="38" '
                f'font-family="{FONT}" font-size="10" '
                f'fill="{t["muted"]}">{col_start.strftime("%b")}</text>'
            )
            last_month = col_start.month
        for row in range(7):
            d = col_start + timedelta(days=row)
            if d > today:
                continue
            count = days.get(d.isoformat(), 0)
            cells.append(
                f'  <rect x="{x0 + col * (cell + gap):.1f}" '
                f'y="{y0 + row * (cell + gap):.1f}" width="{cell}" '
                f'height="{cell}" rx="2.5" fill="{ramp[level(count)]}"/>'
            )
    weekday_labels = "\n".join(
        f'  <text x="0" y="{y0 + row * (cell + gap) + 10:.0f}" '
        f'font-family="{FONT}" font-size="9.5" fill="{t["muted"]}">'
        f"{label}</text>"
        for row, label in ((1, "Mon"), (3, "Wed"), (5, "Fri"))
    )
    legend_x = 700
    legend = "\n".join(
        f'  <rect x="{legend_x + 34 + i * (cell + gap):.0f}" y="168" '
        f'width="{cell}" height="{cell}" rx="2.5" fill="{c}"/>'
        for i, c in enumerate(ramp)
    )
    return f"""{svg_open(880, 196)}
  <rect x="0.5" y="0.5" width="879" height="195" rx="8"
        fill="{t['bg']}" stroke="{t['border']}"/>
  <text x="16" y="24" font-family="{FONT}" font-size="12" font-weight="600"
        letter-spacing="1.5" fill="{t['muted']}">CONTRIBUTIONS</text>
  <text x="864" y="24" font-family="{FONT}" font-size="13" font-weight="600"
        fill="{t['text']}" text-anchor="end">{contrib['total']:,} in the last year · private work counted</text>
{chr(10).join(months)}
{weekday_labels}
{chr(10).join(cells)}
  <text x="{legend_x}" y="179" font-family="{FONT}" font-size="10.5"
        fill="{t['muted']}">Less</text>
{legend}
  <text x="{legend_x + 34 + 5 * (cell + gap) + 2:.0f}" y="179"
        font-family="{FONT}" font-size="10.5" fill="{t['muted']}">More</text>
</svg>"""


# ---------------------------------------------------------------- closing

def closing_svg(theme_name):
    """Improvement 6: the closing scene — the badgers reach a burrow
    and settle. The burrow is generated, traced artwork (v4): a
    layered earth mound with an arched entrance, a loose-earth rim,
    grass and stones. One badger sleeps in front of the entrance
    (its Zs drift up and fade — the scene's one small loop besides
    the sun's rays), one sits to the left, and the front-facing
    badger sits facing the reader."""
    t = THEMES[theme_name]
    frames = load_badger_frames()
    hill, hill2, sun, grass = scene_scenery(theme_name)
    tufts = "\n".join(
        f'    <path d="M{x} 175 l4 -11 l4 11 l4 -9 l3 9 Z" fill="{grass}" opacity="0.45"/>'
        for x in (60, 215)
    )
    return f"""{svg_open(880, 176)}
  <style>
    .z {{ opacity: 0; animation-name: zfloat; animation-duration: 3.6s;
          animation-timing-function: ease-in-out;
          animation-iteration-count: infinite; }}
    @keyframes zfloat {{ 0% {{ opacity: 0; transform: translateY(0px); }}
                        30% {{ opacity: 0.85; }}
                        100% {{ opacity: 0; transform: translateY(-12px); }} }}
    .sunrays {{ animation-name: sunspin; animation-duration: 240s;
                animation-timing-function: linear;
                animation-iteration-count: infinite; }}
    @keyframes sunspin {{ to {{ transform: rotate(360deg); }} }}
    @media (prefers-reduced-motion: reduce) {{
      .z, .sunrays {{ animation: none !important; }}
      .z {{ opacity: 0.7; }}
    }}
  </style>
  <defs>
{badger_defs(frames)}
{front_defs()}
{burrow_defs()}
  </defs>
  <rect width="880" height="176" fill="{t['bg']}"/>
{sun_markup(72, 36, 15, theme_name, "sun-close")}
  <ellipse cx="150" cy="182" rx="330" ry="58" fill="{hill}"/>
  <ellipse cx="730" cy="186" rx="360" ry="62" fill="{hill2}"/>
  <rect x="0" y="118" width="880" height="58" fill="{hill}" opacity="0.55"/>
  {burrow_at(618, 171, 440)}
{tufts}
  {badger_at(frames, 1, 168, 162, 62)}
  {front_at(322, 168, 56)}
  {badger_at(frames, 3, 618, 169, 120)}
  <text class="z" x="682" y="110" font-family="{FONT}" font-size="14"
        font-weight="700" fill="{t['muted']}">Z</text>
  <text class="z" style="animation-delay:1.2s" x="698" y="96"
        font-family="{FONT}" font-size="18" font-weight="700"
        fill="{t['muted']}">Z</text>
  <text class="z" style="animation-delay:2.4s" x="718" y="78"
        font-family="{FONT}" font-size="23" font-weight="700"
        fill="{t['muted']}">Z</text>
</svg>"""


# ---------------------------------------------------------------- small pieces

def paws_svg(theme_name):
    """A paw-print trail — the divider between sections. Prints
    alternate left/right steps, fading as the trail goes."""
    fur = "#b09a72" if theme_name == "light" else "#7d683f"
    prints = []
    for i in range(12):
        x = 70 + i * 68
        y = 16 + (5 if i % 2 else -4)
        rot = -18 if i % 2 else 18
        op = 0.6 - i * 0.038
        prints.append(
            f'  <g transform="translate({x} {y}) rotate({rot})" '
            f'fill="{fur}" opacity="{op:.2f}">'
            f'<ellipse cx="0" cy="3" rx="5.2" ry="4.2"/>'
            f'<ellipse cx="-6" cy="-3.5" rx="2.1" ry="2.7"/>'
            f'<ellipse cx="-2" cy="-5.5" rx="2.1" ry="2.7"/>'
            f'<ellipse cx="2.5" cy="-5.5" rx="2.1" ry="2.7"/>'
            f'<ellipse cx="6.5" cy="-3.5" rx="2.1" ry="2.7"/></g>'
        )
    return f"""{svg_open(880, 32)}
{chr(10).join(prints)}
</svg>"""


def marker_svg(theme_name):
    """A tiny badger used as the list marker in the README's details
    sections. Same traced art in both themes — a badger reads on
    either ground."""
    frames = load_badger_frames()
    return f"""{svg_open(34, 18)}
  <defs>
{badger_defs(frames)}
  </defs>
  {badger_at(frames, 0, 17, 17.5, 33)}
</svg>"""


# ---------------------------------------------------------------- stack

def _stack_icon_inner(item, theme_name):
    """The 48x48 icon drawing, without the outer <svg> element."""
    t = THEMES[theme_name]
    parts = []
    if item["kind"] == "grid":
        parts.append(
            f'  <rect x="0.5" y="0.5" width="47" height="47" rx="10" '
            f'fill="{t["bg"]}" stroke="{t["border"]}"/>'
        )
        for i, c in enumerate(["#4285f4", "#ea4335", "#fbbc05", "#34a853"]):
            x = 10 + (i % 2) * 15
            y = 10 + (i // 2) * 15
            parts.append(
                f'  <rect x="{x}" y="{y}" width="13" height="13" rx="3" '
                f'fill="{c}"/>'
            )
    else:
        parts.append(
            f'  <rect width="48" height="48" rx="10" fill="{item["bg"]}"/>'
        )
        if item["kind"] == "text":
            size = 17 if len(item["glyph"]) <= 2 else 14
            parts.append(
                f'  <text x="24" y="31" font-family="{FONT}" font-size="{size}"'
                f' font-weight="700" fill="{item["fg"]}" '
                f'text-anchor="middle">{escape(item["glyph"])}</text>'
            )
        elif item["kind"] == "play":
            parts.append(
                '  <polygon points="20,15 34,24 20,33" fill="#ffffff"/>'
            )
        elif item["kind"] == "branch":
            parts.append(
                '  <path d="M16 18 V30 M32 18 C32 27 16 24 16 30" '
                'stroke="#ffffff" stroke-width="2.5" fill="none"/>\n'
                '  <circle cx="16" cy="14" r="3.5" fill="#ffffff"/>\n'
                '  <circle cx="32" cy="14" r="3.5" fill="#ffffff"/>\n'
                '  <circle cx="16" cy="34" r="3.5" fill="#ffffff"/>'
            )
    return "\n".join(parts)


def stack_svg(item, theme_name):
    """A labelled tile: the icon above its name in text."""
    t = THEMES[theme_name]
    lines = item["label_lines"]
    label_els = "\n".join(
        f'  <text x="52" y="{72 + 13 * i}" font-family="{FONT}" font-size="11.5"'
        f' fill="{t["text"]}" text-anchor="middle">{escape(line)}</text>'
        for i, line in enumerate(lines)
    )
    height = 80 + 13 * (len(lines) - 1)
    return f"""{svg_open(104, height)}
  <rect x="0.5" y="0.5" width="103" height="{height - 1}" rx="10"
        fill="{t['bg']}" stroke="{t['border']}"/>
  <g transform="translate(28 8)">
{_stack_icon_inner(item, theme_name)}
  </g>
{label_els}
</svg>"""


# ---------------------------------------------------------------- main

def main():
    import urllib.parse  # noqa: F401  (search_total quotes queries)

    data = load_data()
    stats = fetch_stats(data)
    made = []
    for theme in THEMES:
        made.append(write(f"header-{theme}.svg", header_svg(data, theme)))
        made.append(write(f"badgers-{theme}.svg",
                          badger_scene_svg(theme, stats["commits_30d"])))
        made.append(write(f"now-{theme}.svg", now_svg(data, stats, theme)))
        made.append(write(f"achievements-{theme}.svg",
                          achievements_svg(data, stats, theme)))
        made.append(write(f"closing-{theme}.svg", closing_svg(theme)))
        made.append(write(f"paws-{theme}.svg", paws_svg(theme)))
        made.append(write(f"marker-{theme}.svg", marker_svg(theme)))
        for chip in data["chips"]:
            made.append(write(f"link-{chip['id']}-{theme}.svg",
                              chip_svg(chip, theme)))
        for project in data["projects"]:
            made.append(write(
                f"project-{project['id']}-{theme}.svg",
                project_svg(project, theme,
                            stats["site_up"].get(project["id"]))))
        summary, height = summary_svg(stats, theme)
        made.append(write(f"stats-{theme}.svg", summary))
        made.append(write(f"langs-{theme}.svg",
                          langs_svg(stats, data, theme, height)))
        made.append(write(f"calendar-{theme}.svg",
                          calendar_svg(stats, theme)))
        for item in data["stack"]:
            made.append(write(f"stack/{item['id']}-{theme}.svg",
                              stack_svg(item, theme)))
    print(f"generated {len(made)} assets")
    print("  sites answering:",
          {k: v for k, v in stats["site_up"].items()})
    print("  now:", stats["now_project"]["name"]
          if stats["now_project"] else "fallback line")
    print("  commits 30d:", stats["commits_30d"],
          "· 12mo:", stats["commits_12mo"],
          "· merged PRs:", stats["merged_prs"],
          "· calendar:", "yes" if stats["contributions"] else "no token/data")


if __name__ == "__main__":
    main()

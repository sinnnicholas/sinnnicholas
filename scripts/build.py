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

Version 5 (Nicholas's feedback on the live page, 29 Nov 2026):
1. the bird flies a rising-and-dipping path, banking as it goes, with
   flapping wings — no more flat glide;
2. every runner has its own gait (bob amplitude and rhythm differ per
   badger), a ground shadow that tightens as it lifts, dust kicked
   back where its feet land, and a grass tuft that bends as it passes;
3. the sun visibly shines: its halo pulses and its rays shimmer while
   they turn;
4. the README's link pills and stack tiles each sit on ONE line with
   no blank lines between them — blank lines were the fault: GitHub
   wraps each blank-line-separated block in its own paragraph, which
   stacked them in a column on the live page while local previews
   (which used no blank lines) looked right;
5. the closing scene moves: the sleeper breathes, the sitter looks
   around, grass sways, fireflies wander, stars twinkle;
6. every other badger and visual carries motion too — the fleet
   card's badger, the achievements badger, the list markers, the paw
   prints, the stack icons, the status dots, a sheen on the pills and
   the language bar, a pulse on the busiest calendar days;
7. a "Pause animations" pill under the hero links to STILL.md, a
   still copy of the page built from assets/still/ — GitHub renders
   README images as plain image tags, so no in-place pause control
   can exist; prefers-reduced-motion remains the automatic pause.
All motion is transform/opacity only and stops under
prefers-reduced-motion.

Version 6 (Nicholas, 29 Nov 2026): the badgers you can click. GitHub
renders README images as plain image tags, so a click inside an
image cannot be detected and no in-image click animation can fire;
what works is wrapping an image in a link. The "now" strip, the
achievements strip and the fleet card are therefore links (the fleet
card already was): the "now" strip opens the repository of the
project it names — build.py re-aims that link in README.md and
STILL.md on every run, and the workflow commits the two files
alongside the assets — the achievements strip opens the profile's
Achievements view, and the fleet card opens the Badger-Gather
organisation. Each of those badgers also gets a "notice me" hop: a
short double hop on a slow cycle, layered over its idle animation,
so a visitor can tell it is tappable. The closing scene's badgers
stay unlinked — they are part of one combined scene image, and the
scene as a whole is not a link.

Version 7 (Nicholas, 29 Nov 2026): variation and real movement.
1. the hero crossings vary along the way (see CROSSINGS): trots
   break into bounds, bounds settle back, and some badgers stop
   mid-crossing to sniff the ground — legs, body, shadow, dust and
   grass all share one timeline per runner, so a stopped badger's
   legs stop too, and the bound pitches nose-down then nose-up the
   way a badger's stiff-backed gallop actually goes;
2. the closing scene's badgers do things: the sitter scratches its
   neck with a hind paw in bursts, head tilting into it; the
   front-facing badger shifts its weight side to side and looks
   around; the sleeper scrapes a front paw and settles lower in
   stages — the old whole-body sways of a degree or two read as
   frozen at page size, which is what prompted this;
3. the "Pause animations" pill is removed from README.md at
   Nicholas's direction; STILL.md stays in the repository unlinked,
   and prefers-reduced-motion remains the automatic still route.

Version 8 (Nicholas's feedback on the live page, 29 Nov 2026):
1. the achievements tiles can no longer overflow: YOLO's line is
   shortened to "Merged without review", and every tile line is
   fitted by _fit_font, which shrinks a line's font size until its
   estimated width fits the tile;
2. the closing scene gains real paw action: the front-facing
   badger digs in bursts with dust, and the sleeper — a stretched
   pose that read as frozen — scrabbles with both front paws and
   stretches forward on its cycle;
3. the sun is unmistakable now: the halo pulse is wider and
   stronger, the core brightens as it pulses, and each ray grows
   and fades in sequence, a ripple running round the ring — the
   slow 120 s turn and the shimmer stay;
4. the link pills sit closer to the name: the header's own bottom
   padding is trimmed (104 -> 92 tall) and README.md / STILL.md
   keep the pill row in the header's paragraph, no blank lines
   between them;
5. four more stack tiles in the same style: Node.js, Python,
   Cloudflare (a drawn cloud) and GitHub.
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
            f'    <line class="sunray" x1="{x1:.1f}" y1="{y1:.1f}" '
            f'x2="{x2:.1f}" y2="{y2:.1f}" '
            f'style="transform-origin:{cx}px {cy}px;'
            f'animation-delay:{-0.32 * i:.2f}s"/>'
        )
    return f"""
  <defs>
    <radialGradient id="{gid}" cx="42%" cy="42%" r="68%">
      <stop offset="0%" stop-color="{hi}"/>
      <stop offset="100%" stop-color="{gold}"/>
    </radialGradient>
  </defs>
  <circle class="sunhalo" cx="{cx}" cy="{cy}" r="{r * 2.05:.0f}"
     fill="{gold}" opacity="0.10"
     style="transform-origin:{cx}px {cy}px"/>
  <circle class="sunhalo" cx="{cx}" cy="{cy}" r="{r * 1.45:.0f}"
     fill="{gold}" opacity="0.12"
     style="transform-origin:{cx}px {cy}px;animation-delay:-2.5s"/>
  <g class="sunrays" stroke="{gold}" stroke-width="3.5"
     stroke-linecap="round" opacity="0.65"
     style="transform-origin:{cx}px {cy}px">
{chr(10).join(rays)}
  </g>
  <circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#{gid})"/>
  <circle class="suncore" cx="{cx}" cy="{cy}" r="{r * 0.72:.0f}"
     fill="{hi}" opacity="0.5"
     style="transform-origin:{cx}px {cy}px"/>"""


SUN_CSS = """
    .sunhalo { animation-name: sunpulse; animation-duration: 3.6s;
                animation-timing-function: ease-in-out;
                animation-iteration-count: infinite;
                animation-direction: alternate; }
    @keyframes sunpulse { from { opacity: 0.04; transform: scale(0.88); }
                         to { opacity: 0.22; transform: scale(1.18); } }
    .sunrays { animation-name: sunspin, sunshimmer; animation-duration: 120s, 4.5s;
                animation-timing-function: linear, ease-in-out;
                animation-iteration-count: infinite, infinite;
                animation-direction: normal, alternate; }
    @keyframes sunspin { to { transform: rotate(360deg); } }
    @keyframes sunshimmer { from { opacity: 0.5; } to { opacity: 0.95; } }
    .sunray { animation-name: sunray; animation-duration: 3.84s;
                animation-timing-function: ease-in-out;
                animation-iteration-count: infinite; }
    @keyframes sunray { 0%, 100% { transform: scale(0.78); opacity: 0.55; }
                        50% { transform: scale(1.16); opacity: 1; } }
    .suncore { animation-name: suncore; animation-duration: 3.6s;
                animation-timing-function: ease-in-out;
                animation-iteration-count: infinite;
                animation-direction: alternate; }
    @keyframes suncore { from { opacity: 0.32; transform: scale(0.97); }
                         to { opacity: 0.68; transform: scale(1.06); } }"""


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
    return f"""{svg_open(880, 92)}
  <style>
    .l {{ animation: cycle 72s linear infinite; }}
    @keyframes cycle {{
{stops}
      100% {{ fill: {palette[0]}; }}
    }}
  </style>
  <rect width="880" height="92" fill="{t['bg']}"/>
  <text x="2" y="66" font-family="{FONT}" font-size="46" font-weight="700"
        fill="{palette[0]}" xml:space="preserve">{''.join(letters)}</text>
</svg>"""


def chip_svg(chip, theme_name):
    t = THEMES[theme_name]
    label = chip["label"]
    width = int(34 + len(label) * 7.1 + 14)
    sheen_delay = -(len(label) % 5)
    if chip.get("mark_icon") == "mail":
        mark_inner = f"""<rect x="10" y="11.5" width="10" height="7" rx="1.2"
        fill="none" stroke="{chip['mark_fg']}" stroke-width="1.3"/>
    <path d="M10.4 12.2 L15 15.4 L19.6 12.2" fill="none"
        stroke="{chip['mark_fg']}" stroke-width="1.3"
        stroke-linecap="round" stroke-linejoin="round"/>"""
    else:
        mark_inner = f"""<text x="15" y="19" font-family="{FONT}" font-size="9" font-weight="700"
        fill="{chip['mark_fg']}" text-anchor="middle">{escape(chip['mark'])}</text>"""
    return f"""{svg_open(width, 30)}
  <style>
    .sheen {{ animation-name: sheenmove; animation-duration: 7s;
              animation-timing-function: ease-in-out;
              animation-iteration-count: infinite; }}
    @keyframes sheenmove {{ 0%, 55% {{ transform: translateX(-26px); }}
                           85%, 100% {{ transform: translateX({width + 26}px); }} }}
    @media (prefers-reduced-motion: reduce) {{
      .sheen {{ animation: none !important; opacity: 0; }}
    }}
  </style>
  <defs>
    <clipPath id="pillclip"><rect x="0.5" y="0.5" width="{width - 1}" height="29" rx="15"/></clipPath>
  </defs>
  <rect x="0.5" y="0.5" width="{width - 1}" height="29" rx="15"
        fill="{t['bg']}" stroke="{t['border']}"/>
  <g clip-path="url(#pillclip)">
    <rect class="sheen" x="0" y="0" width="16" height="30"
          fill="{t['text']}" opacity="0.07"
          style="animation-delay:{sheen_delay}s"/>
  </g>
  <rect x="7" y="7" width="16" height="16" rx="4" fill="{chip['mark_bg']}"/>
  {mark_inner}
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
        # the badgers' work runs. It breathes and looks around, on a
        # grass tuft that sways.
        _, _, _, grass = scene_scenery(theme_name)
        extra = f"""
  <defs>
{badger_defs(frames)}
  </defs>
  <g class="sway" style="transform-box:fill-box;transform-origin:50% 100%">
    <path d="M330 66 l4 -11 l4 11 l4 -9 l3 9 Z" fill="{grass}" opacity="0.5"/>
  </g>
  <g class="fleethop"><g class="fleetbadger">{badger_at(frames, 0, 366, 66, 56)}</g></g>"""
    return f"""{svg_open(424, 176)}
  <style>
    .livedot {{ animation-name: dotpulse; animation-duration: 2.6s;
                animation-timing-function: ease-in-out;
                animation-iteration-count: infinite;
                transform-box: fill-box; transform-origin: center; }}
    @keyframes dotpulse {{ 0%, 100% {{ transform: scale(1); opacity: 1; }}
                          50% {{ transform: scale(1.35); opacity: 0.7; }} }}
    .fleetbadger {{ animation-name: fleetb; animation-duration: 4.6s;
                animation-timing-function: ease-in-out;
                animation-iteration-count: infinite;
                transform-box: fill-box; transform-origin: 50% 100%; }}
    @keyframes fleetb {{ 0%, 100% {{ transform: translateY(0px) rotate(0deg); }}
                        30% {{ transform: translateY(-1.6px) rotate(-1.4deg); }}
                        62% {{ transform: translateY(-0.6px) rotate(1.1deg); }}
                        80% {{ transform: translateY(-1.8px) rotate(0deg); }} }}
    .fleethop {{ animation-name: fleethop; animation-duration: 9s;
                animation-timing-function: ease-in-out;
                animation-iteration-count: infinite; }}
    @keyframes fleethop {{ 0%, 80%, 100% {{ transform: translateY(0px); }}
                          85% {{ transform: translateY(-4.5px); }}
                          90% {{ transform: translateY(0px); }}
                          95% {{ transform: translateY(-2.5px); }} }}
    .sway {{ animation-name: swayb; animation-duration: 3.8s;
             animation-timing-function: ease-in-out;
             animation-iteration-count: infinite; }}
    @keyframes swayb {{ 0%, 100% {{ transform: rotate(-2.5deg); }}
                       50% {{ transform: rotate(2.5deg); }} }}
    @media (prefers-reduced-motion: reduce) {{
      .livedot, .fleetbadger, .fleethop, .sway {{ animation: none !important; }}
    }}
  </style>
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
  <circle class="livedot" cx="41" cy="155" r="3.5" fill="{dot}"/>
  <text x="49" y="159" font-family="{FONT}" font-size="11"
        fill="{t['text']}">{escape(status)}</text>
  <text x="394" y="159" font-family="{FONT}" font-size="11.5"
        fill="{t['muted']}" text-anchor="end">{escape(project['stack'])}</text>{extra}
</svg>"""


# ---------------------------------------------------------------- the pack

# How a crossing is paced (v7). Research first, per Nicholas's
# direction: a badger is plantigrade and low-slung — it walks with a
# shuffling, head-low amble, trots jerkily with the rump swaying, and
# gallops in short bounds; it cannot flex its back like other
# mustelids, so a bound reads as a whole-body rock: front feet land
# together and the nose dips, then the hind feet drive it forward
# and the nose lifts. And badgers constantly stop to snuffle —
# head down, nose to the ground — their main way of foraging. So no
# crossing below is one steady run: each is a list of segments,
# (kind, distance covered by its end, time used by its end), both as
# fractions of the whole crossing. Kinds: "trot" (level body, small
# quick bob, slight pitch), "bound" (the rocking gallop above), and
# "pause" (no distance: settle, two sniffs, then a crouch —
# anticipation — before moving on). Animation practice backs the
# shape: layer cycles of different lengths so they never line up,
# vary a cycle rather than repeat it, ease in and out of poses, and
# let secondary motion (dust, shadow, grass) follow the main one.
CROSSINGS = [
    # trot, a bound in the middle, trot out — no stop
    [("trot", 0.30, 0.27), ("bound", 0.68, 0.54), ("trot", 1.0, 1.0)],
    # a sniff in the middle, a bound out of it
    [("trot", 0.34, 0.30), ("pause", 0.34, 0.44), ("bound", 0.72, 0.69),
     ("trot", 1.0, 1.0)],
    # bound first, a sniff late
    [("bound", 0.40, 0.31), ("trot", 0.62, 0.56), ("pause", 0.62, 0.69),
     ("trot", 1.0, 1.0)],
    # no stop: two bounds
    [("trot", 0.25, 0.28), ("bound", 0.60, 0.55), ("trot", 0.78, 0.79),
     ("bound", 1.0, 1.0)],
    # a sniff early, a bound home
    [("trot", 0.20, 0.19), ("pause", 0.20, 0.33), ("trot", 0.55, 0.59),
     ("bound", 1.0, 1.0)],
]


def _crossing_css(idx, pattern, dur, cyc, amp, dust_col, grass):
    """One runner's whole crossing as a single timeline (v7): the
    travel, the leg cycle, the body pitch and bob, the shadow, the
    dust and the grass kick all share the crossing's duration, so
    the pace can change along the way and the legs stop when the
    badger stops. Returns (css_text, dust_markup, uses_markup)."""
    move = {0.0: -230.0}      # time s -> translateX px
    body = {}                 # time s -> (pitch deg, lift px)
    shadow = {}               # time s -> (scaleX, opacity)
    windows = []              # (t0, t1, pose) leg-cycle windows
    contacts = []             # stride-start times while moving
    t = 0.0

    def body_stop(tt, pitch, lift):
        body[round(tt, 3)] = (pitch, lift)
        frac = max(-0.35, min(1.0, lift / amp if amp else 0.0))
        shadow[round(tt, 3)] = (1.0 - 0.20 * frac, 0.17 - 0.06 * frac)

    def add_window(w0, w1, p):
        if (windows and windows[-1][2] == p
                and abs(windows[-1][1] - w0) < 1e-9):
            windows[-1] = (windows[-1][0], w1, p)
        else:
            windows.append((w0, w1, p))

    pose = 0
    for kind, d_end, t_end in pattern:
        seg_t = t_end * dur
        seg_len = seg_t - t
        if kind == "pause":
            add_window(t, seg_t, 2)
            for rel, pitch, lift in (
                (0.0, 0.0, -0.5), (0.16, 1.0, -0.8), (0.30, 5.5, -1.8),
                (0.42, 2.0, -0.8), (0.56, 6.0, -2.0), (0.68, 1.5, -0.6),
                (0.82, 0.5, -0.4), (0.93, -2.2, -1.2), (1.0, -1.0, -0.6),
            ):
                body_stop(t + rel * seg_len, pitch, lift)
        else:
            stride = cyc * (1.45 if kind == "bound" else 1.0)
            a = amp if kind == "bound" else amp * 0.55
            ts = t
            while ts < seg_t - 1e-9:
                if seg_t - ts < 0.34 and windows:
                    # a part-stride too short to read: hold the
                    # current pose to the segment's end instead of
                    # squeezing a whole stride into the gap
                    w0, w1, wp = windows[-1]
                    windows[-1] = (w0, seg_t, wp)
                    break
                step = min(stride, seg_t - ts)
                contacts.append(ts)
                for q in range(4):
                    w0 = ts + step * q / 4.0
                    if w0 >= seg_t - 1e-9:
                        break
                    w1 = min(ts + step * (q + 1) / 4.0, seg_t)
                    add_window(w0, w1, pose)
                    pose = (pose + 1) % 4
                if kind == "trot":
                    body_stop(ts, 1.2, 0.0)
                    body_stop(ts + step / 2.0, -1.2, a)
                    body_stop(ts + step, 1.2, 0.0)
                else:
                    body_stop(ts, 3.4, -0.5)
                    body_stop(ts + step * 0.30, 1.0, a * 0.4)
                    body_stop(ts + step * 0.55, -3.2, a)
                    body_stop(ts + step * 0.80, -1.0, a * 0.5)
                    body_stop(ts + step, 3.4, -0.5)
                ts += step
        move[round(seg_t, 3)] = -230.0 + 1240.0 * d_end
        t = seg_t
    if 0.0 in body:
        body[round(dur, 3)] = body[0.0]
        shadow[round(dur, 3)] = shadow[0.0]
    move[round(dur, 3)] = 1010.0

    def pct(tt):
        return f"{100.0 * tt / dur:.2f}%"

    def fmt_stops(table, fmt):
        return " ".join(
            f"{pct(tt)} {{ {fmt(v)} }}" for tt, v in sorted(table.items()))

    css = [
        f"    @keyframes runx{idx} {{ "
        + fmt_stops(move, lambda v: f"transform: translateX({v:.0f}px);")
        + " }",
        f"    @keyframes body{idx} {{ "
        + fmt_stops(body, lambda v: f"transform: translateY({-v[1]:.1f}px) "
                                    f"rotate({v[0]:.1f}deg);")
        + " }",
        f"    @keyframes shad{idx} {{ "
        + fmt_stops(shadow, lambda v: f"transform: scaleX({v[0]:.2f}); "
                                      f"opacity: {v[1]:.2f};")
        + " }",
    ]
    # the leg cycle: each pose visible only inside its own windows.
    # One shared eps for the whole runner: at a window boundary the
    # outgoing pose fades and the incoming pose rises over the same
    # eps interval, so the two always add up to one.
    eps_r = min([0.04] + [(w1 - w0) / 3.0 for w0, w1, _ in windows])
    for p in range(4):
        stops = {}
        for w0, w1, wp in windows:
            if wp != p:
                continue
            eps = eps_r
            if w0 > eps:
                stops[round(w0 - eps, 3)] = 0
            stops[round(w0, 3)] = 1
            if w1 - w0 > 2 * eps:
                stops[round(w1 - eps, 3)] = 1
            if w1 < dur - 1e-9:
                stops[round(w1, 3)] = 0
        first = 1 if (windows and windows[0][2] == p
                      and windows[0][0] == 0.0) else 0
        stops[0.0] = first
        # the loop seam: the value at 100% must equal the value at
        # 0%, and the change into it must happen in the last 40 ms,
        # not ramp across the whole gap since this pose's last window
        last_end = max((w1 for w0, w1, wp in windows if wp == p),
                       default=0.0)
        if last_end < dur - eps_r:
            stops[round(dur - eps_r, 3)] = 0
        stops[round(dur, 3)] = first
        css.append(
            f"    @keyframes pose{idx}_{p} {{ "
            + fmt_stops(stops, lambda v: f"opacity: {v};") + " }"
        )
    # dust: a puff just after some footfalls, never while paused
    dust_els = []
    for k in range(3):
        stops = {0.0: (0, 0.0, 0.0, 0.6), round(dur, 3): (0, 0.0, 0.0, 0.6)}
        last = -10.0
        for j, tc in enumerate(contacts):
            if j % 3 != k or tc - last < 0.95:
                continue
            last = tc
            stops[round(tc, 3)] = (0, 0.0, 0.0, 0.6)
            stops[round(tc + 0.22, 3)] = (1, -12.0, -3.0, 0.9)
            stops[round(tc + 0.85, 3)] = (0, -48.0, -11.0, 1.7)
        css.append(
            f"    @keyframes dust{idx}_{k} {{ "
            + fmt_stops(stops, lambda v: f"opacity: {0.5 * v[0]:.2f}; "
                        f"transform: translate({v[1]:.0f}px, {v[2]:.0f}px) "
                        f"scale({v[3]:.1f});")
            + " }"
        )
        dust_els.append(
            f'          <circle class="dust" cx="{-52 - 14 * k}" cy="-3" '
            f'r="{3.5 + 1.3 * k}" fill="{dust_col}" '
            f'style="animation-name:dust{idx}_{k};'
            f'animation-duration:{dur:.1f}s;animation-delay:{0.0:.1f}s"/>'
        )
    # the grass tuft at the feet bends just after each footfall
    kick = {0.0: 0.0, round(dur, 3): 0.0}
    for tc in contacts:
        kick[round(tc, 3)] = 0.0
        kick[round(tc + 0.30, 3)] = -17.0
        kick[round(tc + 0.62, 3)] = 0.0
    css.append(
        f"    @keyframes kick{idx} {{ "
        + fmt_stops(kick, lambda v: f"transform: rotate({v:.0f}deg);")
        + " }"
    )
    return "\n".join(css), dust_els


def badger_scene_svg(theme_name, commits_30d=None):
    """Chubby badgers running across a small landscape, on a loop.

    Improvement 1: the pack follows the last 30 days' counted commits —
    extra runners join and everyone speeds up as the count rises — but
    the baseline five at their base pace are the floor and are always
    drawn, activity or none.

    Version 7: no crossing is one steady run any more. Each runner
    follows its own pacing pattern from CROSSINGS — trots that break
    into bounds, bounds that settle back to a trot, and (on three of
    the five patterns) a full stop to sniff the ground — with the
    legs, body pitch, shadow, dust and grass all on the same
    timeline, so a stopped badger's legs stop too. The bound pitches
    like a real badger's: nose down as the front feet land, nose up
    as the hind feet drive. Transforms/opacity only.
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
    # Each runner keeps its own stride size (the v5 gait amplitudes);
    # what varies along the way is the pacing pattern above.
    amps = [5.0, 3.2, 6.4, 4.2, 5.6, 2.8, 3.8, 4.8]
    dust_col = "#b09a72" if theme_name == "light" else "#8a7350"
    anim = f'animation-duration:{{:.1f}}s;animation-delay:{{:.1f}}s'
    runner_css = []
    runner_els = []
    for idx, (scale, gy, dur, delay, cyc, phase) in enumerate(runners):
        dur = dur / speed
        cyc = max(0.34, cyc / speed)
        amp = amps[idx % len(amps)]
        pattern = CROSSINGS[idx % len(CROSSINGS)]
        css, dust_els = _crossing_css(idx, pattern, dur, cyc, amp,
                                      dust_col, grass)
        runner_css.append(css)
        for k in range(3):
            dust_els[k] = dust_els[k].replace(
                "animation-delay:0.0s", f"animation-delay:{delay:.1f}s")
        uses = []
        for i in range(len(frames)):
            uses.append(
                f'          <use href="#bf{i}" class="pose p{i}" '
                f'style="animation-name:pose{idx}_{i};'
                f'animation-duration:{dur:.1f}s;'
                f'animation-delay:{delay:.1f}s"/>'
            )
        runner_els.append(
            f"""    <g class="runner" style="animation-name:runx{idx};animation-duration:{dur:.1f}s;animation-delay:{delay:.1f}s">
      <g transform="translate(0 {gy})">
        <g transform="scale({scale:.2f})">
          <ellipse class="rshadow" cx="0" cy="3" rx="60" ry="6"
            fill="#000000" opacity="0.17"
            style="animation-name:shad{idx};animation-duration:{dur:.1f}s;animation-delay:{delay:.1f}s"/>
{chr(10).join(dust_els)}
          <path class="kick" d="M-40 0 l-3 -12 l-1 12 l-4 -10 l1 10 Z"
            fill="{grass}" opacity="0.55"
            style="animation-name:kick{idx};animation-duration:{dur:.1f}s;animation-delay:{delay:.1f}s"/>
          <g class="bod" style="animation-name:body{idx};animation-duration:{dur:.1f}s;animation-delay:{delay:.1f}s">
{chr(10).join(uses)}
          </g>
        </g>
      </g>
    </g>"""
        )
    runner_css_text = "\n".join(runner_css)
    tufts = "\n".join(
        f'    <path d="M{x} 231 l4 -11 l4 11 l4 -9 l3 9 Z" fill="{grass}" opacity="0.45"/>'
        for x in (36, 120, 210, 470, 590, 690, 828)
    )
    return f"""{svg_open(880, 232)}
  <style>
    .runner {{ animation-timing-function: linear;
               animation-iteration-count: infinite; }}
    .bod {{ animation-timing-function: linear;
            animation-iteration-count: infinite;
            transform-box: fill-box; transform-origin: 50% 100%; }}
    .pose {{ opacity: 0; animation-timing-function: linear;
             animation-iteration-count: infinite; }}
    .rshadow {{ animation-timing-function: linear;
                animation-iteration-count: infinite;
                transform-box: fill-box; transform-origin: center; }}
    .dust {{ opacity: 0; animation-timing-function: linear;
             animation-iteration-count: infinite; }}
    .kick {{ animation-timing-function: linear;
             animation-iteration-count: infinite;
             transform-box: fill-box; transform-origin: 50% 100%; }}
{runner_css_text}
{SUN_CSS}
    .cloud {{ animation-name: drift; animation-timing-function: linear;
              animation-iteration-count: infinite; }}
    @keyframes drift {{ from {{ transform: translateX(-170px); }}
                       to {{ transform: translateX(1030px); }} }}
    .bird {{ opacity: 0; animation-name: birdfly; animation-duration: 52s;
             animation-timing-function: linear;
             animation-iteration-count: infinite; }}
    @keyframes birdfly {{ 0% {{ transform: translate(-60px, 74px) rotate(2deg); opacity: 0; }}
                         4% {{ opacity: 0.6; }}
                         13% {{ transform: translate(120px, 48px) rotate(-6deg); opacity: 0.6; }}
                         26% {{ transform: translate(300px, 70px) rotate(4deg); }}
                         39% {{ transform: translate(480px, 42px) rotate(-6deg); }}
                         53% {{ transform: translate(660px, 66px) rotate(3deg); }}
                         66% {{ transform: translate(830px, 47px) rotate(-3deg); opacity: 0.6; }}
                         72% {{ transform: translate(950px, 58px) rotate(0deg); opacity: 0; }}
                         100% {{ transform: translate(950px, 58px); opacity: 0; }} }}
    .flap {{ animation-name: flap; animation-duration: 0.85s;
             animation-timing-function: ease-in-out;
             animation-iteration-count: infinite;
             transform-box: fill-box; transform-origin: center; }}
    @keyframes flap {{ 0%, 100% {{ transform: scaleY(1) rotate(0deg); }}
                      50% {{ transform: scaleY(0.3) rotate(-5deg); }} }}
    @media (prefers-reduced-motion: reduce) {{
      .runner, .pose, .bod, .rshadow, .dust, .kick, .sunrays, .sunhalo,
      .sunray, .suncore, .cloud, .bird, .flap {{ animation: none !important; }}
      .pose {{ opacity: 0; }} .p0 {{ opacity: 1; }}
      .bird, .dust {{ opacity: 0; }}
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
    <g class="flap">
      <path d="M0 0 Q6 -7 12 0 Q18 -7 24 0" stroke="{t['muted']}"
            stroke-width="2.2" fill="none" stroke-linecap="round"/>
    </g>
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
    @keyframes fbob {{ 0%, 100% {{ transform: translateY(0px) rotate(-0.8deg); }}
                      50% {{ transform: translateY(-1.6px) rotate(0.8deg); }} }}
    .nowhop {{ animation-name: nowhop; animation-duration: 7s;
               animation-timing-function: ease-in-out;
               animation-iteration-count: infinite; }}
    @keyframes nowhop {{ 0%, 76%, 100% {{ transform: translateY(0px); }}
                        82% {{ transform: translateY(-6px); }}
                        88% {{ transform: translateY(0px); }}
                        93% {{ transform: translateY(-3.5px); }}
                        97% {{ transform: translateY(0px); }} }}
    @media (prefers-reduced-motion: reduce) {{
      .frontbob, .nowhop {{ animation: none !important; }}
    }}
  </style>
  <defs>
{front_defs()}
  </defs>
  <rect x="0.5" y="0.5" width="879" height="67" rx="8"
        fill="{t['bg']}" stroke="{t['border']}"/>
  <rect x="40" y="61" width="52" height="3" rx="1.5" fill="{grass}" opacity="0.55"/>
  <g class="nowhop"><g class="frontbob">{front_at(66, 61, 54)}</g></g>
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


def _fit_font(text, size, max_w, bold=False):
    """Shrink a font size until the estimated rendered width of text
    fits max_w. The profile font stack averages about 0.52 em advance
    per character at regular weight (0.56 semibold) — measured against
    the v7 strip, where YOLO's 36-character line at 12px ran exactly
    to its tile edge and out of the card on the live page (v8 fix:
    the wording was shortened AND this guard fitted, so no tile text
    can run out of its container again)."""
    factor = 0.56 if bold else 0.52
    while len(text) * size * factor > max_w and size > 9.5:
        size -= 0.5
    return size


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
    <text x="{x + 210}" y="113" font-family="{FONT}" font-size="{_fit_font(f'{n} of {goal}', 11.5, 52):.1f}"
          fill="{t['muted']}">{n} of {goal}</text>"""
        else:
            third = f"""
    <text x="{x + 74}" y="113" font-family="{FONT}" font-size="{_fit_font(ach['sub'], 11.5, 184):.1f}"
          fill="{t['muted']}">{escape(ach['sub'])}</text>"""
        tiles.append(
            f"""  <g>
    <rect x="{x}" y="46" width="272" height="84" rx="10"
          fill="{t['bg']}" stroke="{t['border']}"/>
    <circle cx="{x + 38}" cy="82" r="24" fill="{ach['bg']}"/>
    <g transform="translate({x + 38} 82)"><g class="glyphfloat" style="animation-duration:{4.0 + i * 0.6:.1f}s;animation-delay:{-i * 0.9:.1f}s">{glyphs[ach['glyph']]}</g></g>
    <text x="{x + 74}" y="78" font-family="{FONT}" font-size="{_fit_font(ach['name'], 16, 184, bold=True):.1f}"
          font-weight="600" fill="{t['text']}">{escape(ach['name'])}</text>
    <text x="{x + 74}" y="97" font-family="{FONT}" font-size="{_fit_font(ach['detail'], 12, 184):.1f}"
          fill="{t['muted']}">{escape(ach['detail'])}</text>{third}
  </g>"""
        )
    return f"""{svg_open(880, 142)}
  <style>
    .restbadger {{ animation-name: restb; animation-duration: 5.4s;
                animation-timing-function: ease-in-out;
                animation-iteration-count: infinite;
                transform-box: fill-box; transform-origin: 50% 100%; }}
    @keyframes restb {{ 0%, 100% {{ transform: translateY(0px) rotate(0deg); }}
                       35% {{ transform: translateY(-1.8px) rotate(-1.1deg); }}
                       70% {{ transform: translateY(-0.8px) rotate(0.8deg); }} }}
    .achhop {{ animation-name: achhop; animation-duration: 8.5s;
               animation-timing-function: ease-in-out;
               animation-iteration-count: infinite; }}
    @keyframes achhop {{ 0%, 78%, 100% {{ transform: translateY(0px); }}
                        84% {{ transform: translateY(-5px); }}
                        90% {{ transform: translateY(0px); }}
                        95% {{ transform: translateY(-3px); }} }}
    .glyphfloat {{ animation-name: glyphf; animation-timing-function: ease-in-out;
                animation-iteration-count: infinite; }}
    @keyframes glyphf {{ 0%, 100% {{ transform: translateY(0px); }}
                        50% {{ transform: translateY(-2.2px); }} }}
    @media (prefers-reduced-motion: reduce) {{
      .restbadger, .achhop, .glyphfloat {{ animation: none !important; }}
    }}
  </style>
  <defs>
{badger_defs(frames)}
  </defs>
{chr(10).join(tiles)}
  <g class="achhop"><g class="restbadger">{badger_at(frames, 3, 706, 50, 118)}</g></g>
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
  <style>
    .livedot {{ animation-name: dotpulse; animation-duration: 2.6s;
                animation-timing-function: ease-in-out;
                animation-iteration-count: infinite;
                transform-box: fill-box; transform-origin: center; }}
    @keyframes dotpulse {{ 0%, 100% {{ transform: scale(1); opacity: 1; }}
                          50% {{ transform: scale(1.4); opacity: 0.65; }} }}
    @media (prefers-reduced-motion: reduce) {{
      .livedot {{ animation: none !important; }}
    }}
  </style>
  <rect x="0.5" y="0.5" width="423" height="{height - 1}" rx="8"
        fill="{t['bg']}" stroke="{t['border']}"/>
  <circle class="livedot" cx="20" cy="24" r="4" fill="{UP_DOT}"/>
  <text x="32" y="28" font-family="{FONT}" font-size="12" font-weight="600"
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
  <style>
    .barsheen {{ animation-name: barsheen; animation-duration: 7.5s;
                animation-timing-function: ease-in-out;
                animation-iteration-count: infinite; }}
    @keyframes barsheen {{ 0%, 60% {{ transform: translateX(-30px); }}
                          90%, 100% {{ transform: translateX(430px); }} }}
    @media (prefers-reduced-motion: reduce) {{
      .barsheen {{ animation: none !important; opacity: 0; }}
    }}
  </style>
  <rect x="0.5" y="0.5" width="423" height="{height - 1}" rx="8"
        fill="{t['bg']}" stroke="{t['border']}"/>
  <text x="16" y="28" font-family="{FONT}" font-size="12" font-weight="600"
        letter-spacing="1.5" fill="{t['muted']}">LANGUAGES</text>
  <rect x="16" y="44" width="392" height="10" rx="5" fill="{t['track']}"/>
  <clipPath id="barclip"><rect x="16" y="44" width="392" height="10" rx="5"/></clipPath>
  <g clip-path="url(#barclip)">
{chr(10).join(segments)}
    <rect class="barsheen" x="0" y="44" width="22" height="10"
          fill="#ffffff" opacity="0.35"/>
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
            lv = level(count)
            pulse = ""
            if lv >= 3:
                pulse = (
                    f' class="calpulse" style="animation-delay:'
                    f'{-((col * 7 + row) % 7) * 0.45:.2f}s"'
                )
            cells.append(
                f'  <rect x="{x0 + col * (cell + gap):.1f}" '
                f'y="{y0 + row * (cell + gap):.1f}" width="{cell}" '
                f'height="{cell}" rx="2.5" fill="{ramp[lv]}"{pulse}/>'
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
  <style>
    .calpulse {{ animation-name: calp; animation-duration: 3.6s;
                animation-timing-function: ease-in-out;
                animation-iteration-count: infinite; }}
    @keyframes calp {{ 0%, 100% {{ opacity: 1; }}
                      50% {{ opacity: 0.68; }} }}
    @media (prefers-reduced-motion: reduce) {{
      .calpulse {{ animation: none !important; }}
    }}
  </style>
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
    grass and stones. One badger sleeps in front of the entrance,
    one sits to the left, and the front-facing badger sits facing
    the reader.

    Version 7: they do things, in plain sight — the sitter scratches
    its neck with a hind paw in two bursts a cycle, tilting its head
    into the scratch (the paw is a small overlay in the scene's flat
    style, resting on the ground between bursts); the front-facing
    badger shifts its weight from side to side with a squash as it
    leans, looking around; the sleeper scrapes its front paw in
    bursts, kicking up dust, and settles lower in two stages before
    easing back. The traced poses are single flattened drawings, so
    the moving paws are overlays matched to the art's colours; each
    badger keeps its own cycle length, so nothing moves in sync.

    Version 8: the front-facing badger digs with one paw in bursts,
    dust kicking back; the sleeper — drawn in a stretched-out pose
    that read as frozen — now lives up to it: both front paws
    scrabble (bigger, alternating) and the whole body stretches
    forward in a slow waking stretch on the same 11 s cycle, paws
    and dust carried inside the stretch group so they track."""
    t = THEMES[theme_name]
    frames = load_badger_frames()
    hill, hill2, sun, grass = scene_scenery(theme_name)
    tufts = "\n".join(
        f'    <g class="sway" style="transform-box:fill-box;transform-origin:50% 100%;animation-delay:{-0.9 * i:.1f}s">'
        f'<path d="M{x} 175 l4 -11 l4 11 l4 -9 l3 9 Z" fill="{grass}" opacity="0.45"/></g>'
        for i, x in enumerate((60, 215, 420, 770))
    )
    firefly_col = "#e3b341" if theme_name == "dark" else "#bf8700"
    dust_col = "#b09a72" if theme_name == "light" else "#8a7350"
    flies = "\n".join(
        f'  <circle class="firefly" cx="{x}" cy="{y}" r="2.2" '
        f'fill="{firefly_col}" style="animation-duration:{dur:.1f}s;animation-delay:{dly:.1f}s"/>'
        for x, y, dur, dly in (
            (120, 96, 7.0, -1.0), (300, 74, 9.0, -4.0), (520, 92, 8.0, -2.5),
            (760, 66, 10.0, -6.0), (845, 110, 7.5, -3.0),
        )
    )
    stars = "\n".join(
        f'  <circle class="twinkle" cx="{x}" cy="{y}" r="1.6" '
        f'fill="{firefly_col}" style="animation-duration:{dur:.1f}s;animation-delay:{dly:.1f}s"/>'
        for x, y, dur, dly in (
            (210, 22, 3.4, 0.0), (388, 14, 4.2, -1.4), (560, 26, 3.8, -2.2),
            (690, 12, 4.6, -0.8), (812, 30, 3.2, -1.9),
        )
    )
    return f"""{svg_open(880, 176)}
  <style>
    .z {{ opacity: 0; animation-name: zfloat; animation-duration: 3.6s;
          animation-timing-function: ease-in-out;
          animation-iteration-count: infinite; }}
    @keyframes zfloat {{ 0% {{ opacity: 0; transform: translateY(0px); }}
                        30% {{ opacity: 0.85; }}
                        100% {{ opacity: 0; transform: translateY(-12px); }} }}
{SUN_CSS}
    .breathe {{ animation-name: breathe; animation-duration: 3.9s;
                animation-timing-function: ease-in-out;
                animation-iteration-count: infinite;
                transform-box: fill-box; transform-origin: 50% 100%; }}
    @keyframes breathe {{ 0%, 100% {{ transform: scaleY(1) translateY(0px); }}
                         50% {{ transform: scaleY(1.028) translateY(-0.8px); }} }}
    .look {{ animation-name: lookb; animation-duration: 6.3s;
             animation-timing-function: ease-in-out;
             animation-iteration-count: infinite;
             transform-box: fill-box; transform-origin: 50% 100%; }}
    @keyframes lookb {{ 0%, 100% {{ transform: rotate(0deg); }}
                       28% {{ transform: rotate(-1.8deg); }}
                       55% {{ transform: rotate(0deg) translateY(-1px); }}
                       78% {{ transform: rotate(1.5deg); }} }}
    .frontshift {{ animation-name: frontshift; animation-duration: 7.3s;
             animation-timing-function: ease-in-out;
             animation-iteration-count: infinite;
             transform-box: fill-box; transform-origin: 50% 100%; }}
    @keyframes frontshift {{ 0%, 100% {{ transform: translate(0px, 0px) rotate(0deg) scale(1, 1); }}
                         18% {{ transform: translate(-2.2px, 0.4px) rotate(-1.6deg) scale(1.012, 0.988); }}
                         38% {{ transform: translate(-1.8px, 0px) rotate(-1.2deg) scale(1.008, 0.992); }}
                         55% {{ transform: translate(0.6px, -0.8px) rotate(0.4deg) scale(0.996, 1.006); }}
                         74% {{ transform: translate(2.2px, 0.4px) rotate(1.6deg) scale(1.012, 0.988); }}
                         90% {{ transform: translate(1.6px, 0px) rotate(1.1deg) scale(1.008, 0.992); }} }}
    .frontbob {{ animation-name: frontbob; animation-duration: 3.1s;
             animation-timing-function: ease-in-out;
             animation-iteration-count: infinite; }}
    @keyframes frontbob {{ 0%, 100% {{ transform: translateY(0px); }}
                         50% {{ transform: translateY(-1.1px); }} }}
    .scratchtilt {{ animation-name: scratchtilt; animation-duration: 9.7s;
             animation-timing-function: ease-in-out;
             animation-iteration-count: infinite;
             transform-box: fill-box; transform-origin: 50% 100%; }}
    @keyframes scratchtilt {{ 0%, 4% {{ transform: rotate(0deg); }}
                         10% {{ transform: rotate(2.2deg); }}
                         12.5% {{ transform: rotate(2.7deg); }}
                         15% {{ transform: rotate(1.9deg); }}
                         17.5% {{ transform: rotate(2.7deg); }}
                         20% {{ transform: rotate(1.9deg); }}
                         22.5% {{ transform: rotate(2.5deg); }}
                         27%, 55% {{ transform: rotate(0deg); }}
                         61% {{ transform: rotate(2.2deg); }}
                         63.5% {{ transform: rotate(2.7deg); }}
                         66% {{ transform: rotate(1.9deg); }}
                         68.5% {{ transform: rotate(2.7deg); }}
                         71% {{ transform: rotate(2deg); }}
                         76%, 100% {{ transform: rotate(0deg); }} }}
    .scratchpaw {{ animation-name: scratchpaw; animation-duration: 9.7s;
             animation-timing-function: ease-in-out;
             animation-iteration-count: infinite;
             transform-box: fill-box; transform-origin: 18% 18%; }}
    @keyframes scratchpaw {{ 0%, 4% {{ transform: rotate(0deg); }}
                         10% {{ transform: rotate(-64deg); }}
                         12.5% {{ transform: rotate(-57deg); }}
                         15% {{ transform: rotate(-66deg); }}
                         17.5% {{ transform: rotate(-57deg); }}
                         20% {{ transform: rotate(-66deg); }}
                         22.5% {{ transform: rotate(-59deg); }}
                         27%, 55% {{ transform: rotate(0deg); }}
                         61% {{ transform: rotate(-64deg); }}
                         63.5% {{ transform: rotate(-57deg); }}
                         66% {{ transform: rotate(-66deg); }}
                         68.5% {{ transform: rotate(-57deg); }}
                         71% {{ transform: rotate(-61deg); }}
                         76%, 100% {{ transform: rotate(0deg); }} }}
    .settle {{ animation-name: settle; animation-duration: 11s;
             animation-timing-function: ease-in-out;
             animation-iteration-count: infinite;
             transform-box: fill-box; transform-origin: 50% 100%; }}
    @keyframes settle {{ 0%, 100% {{ transform: translateY(0px) scaleY(1); }}
                         20% {{ transform: translateY(0.7px) scaleY(0.993); }}
                         48% {{ transform: translateY(0.7px) scaleY(0.993); }}
                         58% {{ transform: translateY(1.5px) scaleY(0.985); }}
                         82% {{ transform: translateY(1.5px) scaleY(0.985); }} }}
    .scrapepaw {{ animation-name: scrapepaw; animation-duration: 11s;
             animation-timing-function: ease-in-out;
             animation-iteration-count: infinite; }}
    .scrapepaw2 {{ animation-name: scrapepaw; animation-duration: 11s;
             animation-timing-function: ease-in-out;
             animation-iteration-count: infinite;
             animation-delay: -0.45s; }}
    @keyframes scrapepaw {{ 0%, 6% {{ transform: translateX(0px); }}
                         8% {{ transform: translateX(-6px); }}
                         9.5% {{ transform: translateX(0px); }}
                         11% {{ transform: translateX(-7px); }}
                         12.5% {{ transform: translateX(0px); }}
                         14% {{ transform: translateX(-6px); }}
                         15.5%, 52% {{ transform: translateX(0px); }}
                         54% {{ transform: translateX(-6px); }}
                         55.5% {{ transform: translateX(0px); }}
                         57% {{ transform: translateX(-7px); }}
                         58.5% {{ transform: translateX(0px); }}
                         60% {{ transform: translateX(-6px); }}
                         61.5%, 100% {{ transform: translateX(0px); }} }}
    .stretch {{ animation-name: stretch; animation-duration: 11s;
             animation-timing-function: ease-in-out;
             animation-iteration-count: infinite;
             transform-box: fill-box; transform-origin: 4% 96%; }}
    @keyframes stretch {{ 0%, 48% {{ transform: scale(1, 1) rotate(0deg); }}
                         58% {{ transform: scale(1.035, 0.978) rotate(0.9deg); }}
                         66% {{ transform: scale(1.04, 0.975) rotate(1deg); }}
                         76%, 100% {{ transform: scale(1, 1) rotate(0deg); }} }}
    .digpaw {{ animation-name: digpaw; animation-duration: 5.9s;
             animation-timing-function: ease-in-out;
             animation-iteration-count: infinite;
             transform-box: fill-box; transform-origin: 80% 20%; }}
    @keyframes digpaw {{ 0%, 6% {{ transform: translateX(0px) rotate(0deg); }}
                         8% {{ transform: translateX(-4.5px) rotate(-5deg); }}
                         10% {{ transform: translateX(0px) rotate(0deg); }}
                         12% {{ transform: translateX(-5px) rotate(-6deg); }}
                         14% {{ transform: translateX(0px) rotate(0deg); }}
                         16% {{ transform: translateX(-4.5px) rotate(-5deg); }}
                         18%, 52% {{ transform: translateX(0px) rotate(0deg); }}
                         54% {{ transform: translateX(-4.5px) rotate(-5deg); }}
                         56% {{ transform: translateX(0px) rotate(0deg); }}
                         58% {{ transform: translateX(-5px) rotate(-6deg); }}
                         60% {{ transform: translateX(0px) rotate(0deg); }}
                         62% {{ transform: translateX(-4.5px) rotate(-5deg); }}
                         64%, 100% {{ transform: translateX(0px) rotate(0deg); }} }}
    .digdust {{ opacity: 0; animation-name: digdust; animation-duration: 5.9s;
             animation-timing-function: ease-out;
             animation-iteration-count: infinite; }}
    @keyframes digdust {{ 0%, 7% {{ opacity: 0; transform: translate(0px, 0px) scale(0.7); }}
                         11% {{ opacity: 0.5; }}
                         17%, 53% {{ opacity: 0; transform: translate(-10px, -3.5px) scale(1.5); }}
                         57% {{ opacity: 0.5; transform: translate(0px, 0px) scale(0.7); }}
                         63%, 100% {{ opacity: 0; transform: translate(-10px, -3.5px) scale(1.5); }} }}
    .digdust2 {{ opacity: 0; animation-name: digdust2; animation-duration: 5.9s;
             animation-timing-function: ease-out;
             animation-iteration-count: infinite; }}
    @keyframes digdust2 {{ 0%, 9% {{ opacity: 0; transform: translate(0px, 0px) scale(0.7); }}
                         13% {{ opacity: 0.45; }}
                         19%, 55% {{ opacity: 0; transform: translate(-8px, -3px) scale(1.4); }}
                         59% {{ opacity: 0.45; transform: translate(0px, 0px) scale(0.7); }}
                         65%, 100% {{ opacity: 0; transform: translate(-8px, -3px) scale(1.4); }} }}
    .scrapedust {{ opacity: 0; animation-name: scrapedust; animation-duration: 11s;
             animation-timing-function: ease-out;
             animation-iteration-count: infinite; }}
    @keyframes scrapedust {{ 0%, 7% {{ opacity: 0; transform: translate(0px, 0px) scale(0.7); }}
                         10% {{ opacity: 0.5; }}
                         16%, 52% {{ opacity: 0; transform: translate(-11px, -4px) scale(1.6); }}
                         55% {{ opacity: 0.5; transform: translate(0px, 0px) scale(0.7); }}
                         62%, 100% {{ opacity: 0; transform: translate(-11px, -4px) scale(1.6); }} }}
    .scrapedust2 {{ opacity: 0; animation-name: scrapedust2; animation-duration: 11s;
             animation-timing-function: ease-out;
             animation-iteration-count: infinite; }}
    @keyframes scrapedust2 {{ 0%, 9% {{ opacity: 0; transform: translate(0px, 0px) scale(0.7); }}
                         12% {{ opacity: 0.45; }}
                         18%, 54% {{ opacity: 0; transform: translate(-9px, -3px) scale(1.5); }}
                         57% {{ opacity: 0.45; transform: translate(0px, 0px) scale(0.7); }}
                         64%, 100% {{ opacity: 0; transform: translate(-9px, -3px) scale(1.5); }} }}
    .sway {{ animation-name: swayb; animation-duration: 4.3s;
             animation-timing-function: ease-in-out;
             animation-iteration-count: infinite; }}
    @keyframes swayb {{ 0%, 100% {{ transform: rotate(-3deg); }}
                       50% {{ transform: rotate(3deg); }} }}
    .firefly {{ opacity: 0; animation-name: firefly;
                animation-timing-function: ease-in-out;
                animation-iteration-count: infinite; }}
    @keyframes firefly {{ 0%, 100% {{ opacity: 0; transform: translate(0px, 0px); }}
                         25% {{ opacity: 0.85; }}
                         50% {{ opacity: 0.25; transform: translate(9px, -7px); }}
                         75% {{ opacity: 0.9; }}
                         90% {{ opacity: 0.1; transform: translate(-6px, -3px); }} }}
    .twinkle {{ animation-name: twinkle; animation-timing-function: ease-in-out;
                animation-iteration-count: infinite; }}
    @keyframes twinkle {{ 0%, 100% {{ opacity: 0.15; }}
                         50% {{ opacity: 0.65; }} }}
    @media (prefers-reduced-motion: reduce) {{
      .z, .sunrays, .sunhalo, .sunray, .suncore, .breathe, .look,
      .frontshift, .frontbob, .digpaw, .digdust, .digdust2,
      .scratchtilt, .scratchpaw, .settle, .stretch, .scrapepaw,
      .scrapepaw2, .scrapedust, .scrapedust2, .sway, .firefly,
      .twinkle {{ animation: none !important; }}
      .z {{ opacity: 0.7; }}
      .firefly {{ opacity: 0.5; }}
    }}
  </style>
  <defs>
{badger_defs(frames)}
{front_defs()}
{burrow_defs()}
  </defs>
  <rect width="880" height="176" fill="{t['bg']}"/>
{sun_markup(72, 36, 15, theme_name, "sun-close")}
{stars}
  <ellipse cx="150" cy="182" rx="330" ry="58" fill="{hill}"/>
  <ellipse cx="730" cy="186" rx="360" ry="62" fill="{hill2}"/>
  <rect x="0" y="118" width="880" height="58" fill="{hill}" opacity="0.55"/>
  {burrow_at(618, 171, 440)}
{tufts}
  <g class="scratchtilt">
    <g class="look">{badger_at(frames, 1, 168, 162, 62)}</g>
    <g transform="translate(170 146)"><g class="scratchpaw">
      <path d="M-5 -4 C2 -2 8 2 13 7 L9 13 C4 9 -2 6 -6 3 Z"
            fill="#77685a"/>
      <ellipse cx="19" cy="13" rx="7.5" ry="4.6"
               transform="rotate(18 19 13)" fill="#524641"/>
      <path d="M23 9.5 l3.5 1 M23.5 13 l3.8 0.6 M22.5 16 l3.2 1.6"
            stroke="#8a7a68" stroke-width="1.1" fill="none"
            stroke-linecap="round"/>
    </g></g>
  </g>
  <g class="frontshift"><g class="frontbob">{front_at(322, 168, 56)}
    <g class="digpaw">
      <path d="M331 155 C335 158 338 161 340 164 L334 168 C332 165 330 161 329 158 Z"
            fill="#77685a"/>
      <ellipse cx="337" cy="165.5" rx="7.5" ry="4.2" fill="#524641"/>
      <path d="M341 162.3 l3.4 0.6 M342 165.5 l3.6 0.2 M341 168.7 l3.3 -0.5"
            stroke="#a08a72" stroke-width="1.1" fill="none"
            stroke-linecap="round"/>
    </g>
    <circle class="digdust" cx="330" cy="167" r="2.8" fill="{dust_col}"/>
    <circle class="digdust2" cx="328" cy="165" r="2" fill="{dust_col}"/>
  </g></g>
  <g class="stretch">
    <g class="settle"><g class="breathe">{badger_at(frames, 3, 618, 169, 120)}</g></g>
    <g class="scrapepaw2">
      <ellipse cx="648" cy="161" rx="8" ry="3.6" fill="#453c36"/>
    </g>
    <g class="scrapepaw">
      <ellipse cx="660" cy="166" rx="10.5" ry="4.6" fill="#524641"/>
      <path d="M666 162.6 l3.8 0.8 M667 166.2 l4 0.3 M666 169.6 l3.8 -0.6"
            stroke="#a08a72" stroke-width="1.1" fill="none"
            stroke-linecap="round"/>
    </g>
    <circle class="scrapedust" cx="652" cy="167" r="3" fill="{dust_col}"/>
    <circle class="scrapedust2" cx="649" cy="165" r="2.2" fill="{dust_col}"/>
  </g>
{flies}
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
            f'<g class="pawp" style="animation-delay:{-i * 0.5:.1f}s">'
            f'<ellipse cx="0" cy="3" rx="5.2" ry="4.2"/>'
            f'<ellipse cx="-6" cy="-3.5" rx="2.1" ry="2.7"/>'
            f'<ellipse cx="-2" cy="-5.5" rx="2.1" ry="2.7"/>'
            f'<ellipse cx="2.5" cy="-5.5" rx="2.1" ry="2.7"/>'
            f'<ellipse cx="6.5" cy="-3.5" rx="2.1" ry="2.7"/></g></g>'
        )
    return f"""{svg_open(880, 32)}
  <style>
    .pawp {{ animation-name: pawp; animation-duration: 6s;
             animation-timing-function: ease-in-out;
             animation-iteration-count: infinite;
             transform-box: fill-box; transform-origin: center; }}
    @keyframes pawp {{ 0%, 100% {{ transform: scale(1); }}
                      50% {{ transform: scale(1.14); }} }}
    @media (prefers-reduced-motion: reduce) {{
      .pawp {{ animation: none !important; }}
    }}
  </style>
{chr(10).join(prints)}
</svg>"""


def marker_svg(theme_name):
    """A tiny badger used as the list marker in the README's details
    sections. Same traced art in both themes — a badger reads on
    either ground."""
    frames = load_badger_frames()
    return f"""{svg_open(34, 18)}
  <style>
    .markbob {{ animation-name: markb; animation-duration: 2.9s;
                animation-timing-function: ease-in-out;
                animation-iteration-count: infinite; }}
    @keyframes markb {{ 0%, 100% {{ transform: translateY(0px); }}
                       50% {{ transform: translateY(-1.1px); }} }}
    @media (prefers-reduced-motion: reduce) {{
      .markbob {{ animation: none !important; }}
    }}
  </style>
  <defs>
{badger_defs(frames)}
  </defs>
  <g class="markbob">{badger_at(frames, 0, 17, 17.5, 33)}</g>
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
        elif item["kind"] == "cloud":
            parts.append(
                '  <circle cx="17" cy="29" r="6" fill="#ffffff"/>\n'
                '  <circle cx="25" cy="22" r="8.5" fill="#ffffff"/>\n'
                '  <circle cx="33" cy="29" r="6" fill="#ffffff"/>\n'
                '  <rect x="11" y="28" width="27" height="7" rx="3.5" '
                'fill="#ffffff"/>'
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
    float_dur = 3.4 + (len(item["name"]) % 3) * 0.55
    float_delay = -(sum(ord(c) for c in item["name"]) % 28) / 10.0
    return f"""{svg_open(104, height)}
  <style>
    .stackicon {{ animation-name: stackf; animation-timing-function: ease-in-out;
                animation-iteration-count: infinite; }}
    @keyframes stackf {{ 0%, 100% {{ transform: translateY(0px); }}
                        50% {{ transform: translateY(-2.4px); }} }}
    @media (prefers-reduced-motion: reduce) {{
      .stackicon {{ animation: none !important; }}
    }}
  </style>
  <rect x="0.5" y="0.5" width="103" height="{height - 1}" rx="10"
        fill="{t['bg']}" stroke="{t['border']}"/>
  <g transform="translate(28 8)">
    <g class="stackicon" style="animation-duration:{float_dur:.2f}s;animation-delay:{float_delay:.1f}s">
{_stack_icon_inner(item, theme_name)}
    </g>
  </g>
{label_els}
</svg>"""


# ---------------------------------------------------------------- main

STILL_OVERRIDE = """
  <style>
    * { animation: none !important; transition: none !important; }
    .pose { opacity: 0; } .p0 { opacity: 1; }
    .bird, .dust, .sheen, .barsheen { opacity: 0; }
    .z { opacity: 0.7; } .firefly { opacity: 0.5; }
  </style>
"""


def stillify(svg_text):
    """A motionless copy of an asset: every animation switched off and
    the run cycle settled on its first pose. Written under
    assets/still/ — STILL.md (the page the Pause pill links to) is
    drawn entirely from these."""
    return svg_text.replace("</svg>", STILL_OVERRIDE + "</svg>")


def sync_now_link(stats, data):
    """Re-aim the link wrapped around the 'now' strip in README.md
    and STILL.md at the project the strip names (v6): the strip is
    redrawn from the most recent push on every run, so its link is
    rewritten here too, and the workflow commits both files with the
    assets. When no project answers, the strip carries the fallback
    line and the link points at the profile's repository list.
    Returns the URL written."""
    now = stats.get("now_project")
    url = f"https://github.com/{data['user']}?tab=repositories"
    if now:
        project = next(
            (p for p in data["projects"] if p["id"] == now["id"]), None)
        if project and project.get("repo"):
            url = f"https://github.com/{project['repo']}"
    pat = re.compile(
        r'(<a href=")[^"]*("><picture><source '
        r'media="\(prefers-color-scheme: dark\)" '
        r'srcset="assets/(?:still/)?now-dark\.svg")')
    for name in ("README.md", "STILL.md"):
        path = os.path.join(ROOT, name)
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
        new = pat.sub(lambda m: m.group(1) + url + m.group(2), text,
                      count=1)
        if new != text:
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(new)
    return url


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
    # Still copies of everything, for STILL.md (kept in the
    # repo, unlinked since the Pause pill was removed in v7).
    for name in list(made):
        with open(os.path.join(ASSETS, name), encoding="utf-8") as fh:
            write(f"still/{name}", stillify(fh.read()))
    now_url = sync_now_link(stats, data)
    print(f"generated {len(made)} assets")
    print("  sites answering:",
          {k: v for k, v in stats["site_up"].items()})
    print("  now:", stats["now_project"]["name"]
          if stats["now_project"] else "fallback line")
    print("  now link:", now_url)
    print("  commits 30d:", stats["commits_30d"],
          "· 12mo:", stats["commits_12mo"],
          "· merged PRs:", stats["merged_prs"],
          "· calendar:", "yes" if stats["contributions"] else "no token/data")


if __name__ == "__main__":
    main()

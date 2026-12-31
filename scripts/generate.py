#!/usr/bin/env python3
"""Render a self-contained Ghostty profile SVG from GitHub GraphQL data."""

# Leshi, edit the two BIO lines and the WORKS list below to update your profile.

import argparse
from datetime import datetime, timezone
import json
from math import sqrt
from pathlib import Path
import sys
from typing import NamedTuple
from xml.sax.saxutils import escape

DEFAULT_OUT_DIR = Path(__file__).resolve().parent.parent / "assets"

# Public profile copy. These are portfolio labels, never repository names from the API.
BIO = ("Leshi Li, CS at ShanghaiTech University", "Games, physical controllers and small tools")
WORKS = (
    ("bop-shop/", "barcode scanner rhythm game"),
    ("por-una-cabeza/", "modified vintage telephone mystery"),
    ("forge/", "anvil hammering rhythm game"),
    ("unmoored/", "tethered co-op platformer"),
)
# Command, baseline, prompt time, typing start, typing end (seconds).
COMMANDS = (
    ("whoami", 69, 0.00, 0.15, 0.70),
    ("ls works/", 145, 1.25, 1.43, 2.00),
    ('git log --since="1y" --stat', 265, 2.85, 3.03, 3.95),
)
CELL = 8
CLIP_PAD = 16  # Also fit the widest tested font if a viewer ignores textLength.
CURSOR = "#d97757"
FONT = "'Maple Mono NF CN', 'SF Mono', Menlo, Consolas, 'DejaVu Sans Mono', 'Liberation Mono', monospace"


class Theme(NamedTuple):
    base: str
    glass: str
    opacity: str
    ink: str
    muted: str
    quiet: str
    accent: str
    branch: str
    blue: str
    idle: str


DARK = Theme("#11100f", "#1b1a18", "0.84", "#eae7dc", "#b0aea5", "#6e6a63",
             "#d97757", "#8ca36e", "#6a9bcc", "#3c3833")
LIGHT = Theme("#e9e6dc", "#faf9f5", "0.85", "#141413", "#6b6860", "#8c887f",
              "#c15f3c", "#5f7347", "#4b7aa8", "#dcd8ce")


def read_activity(path):
    snapshot = json.load(sys.stdin) if path == Path("-") else json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(snapshot, dict):
        raise ValueError("Expected a GitHub GraphQL JSON object with data.user")
    if "errors" in snapshot:
        raise ValueError("GitHub GraphQL snapshot contains errors")
    data = snapshot.get("data")
    user = data.get("user") if isinstance(data, dict) else None
    if not isinstance(user, dict) or not user.get("login"):
        raise ValueError("GitHub GraphQL snapshot is missing data.user or data.user.login")

    calendar = user["contributionsCollection"]["contributionCalendar"]
    weeks = [sum(day["contributionCount"] for day in week["contributionDays"])
             for week in calendar["weeks"]]
    if not weeks or any(count < 0 for count in weeks):
        raise ValueError("Expected a nonempty contribution calendar with nonnegative counts")

    # Skip daily pushes to the profile itself. Older snapshots omit isFork.
    profile = user["login"].lower()
    public = [(datetime.fromisoformat(repo["pushedAt"].replace("Z", "+00:00")), repo["name"])
              for repo in user["repositories"]["nodes"]
              if repo and repo.get("isPrivate") is False and not repo.get("isFork", False)
              and repo.get("pushedAt") and repo.get("name") and repo["name"].lower() != profile]
    if public:
        pushed, name = max(public)
        latest = name if len(name) <= 34 else name[:33] + "…"
        date = pushed.astimezone(timezone.utc).date().isoformat()
    else:
        latest, date = "no public activity", ""
    return int(calendar["totalContributions"]), weeks, latest, date


def command_clips(i, command):
    width = CELL * len(command)
    return f"""<clipPath id="reveal{i}"><rect class="mask type{i}" width="{width+CLIP_PAD}" height="24" y="-17"/></clipPath>
    <clipPath id="cursor{i}"><rect x="0" y="-17" width="{width+24}" height="24"/></clipPath>"""


def definitions(theme):
    dark = theme == DARK
    glint = "#fffaf2" if dark else "#ffffff"
    top, side, foot = (.34, .12, .18) if dark else (.98, .55, .75)
    clips = "\n    ".join(command_clips(i, line[0]) for i, line in enumerate(COMMANDS, 1))
    return f"""<defs>
    <clipPath id="canvas"><rect width="840" height="420" rx="16"/></clipPath>
    {clips}
    <clipPath id="pulse"><rect class="chart" x="64" y="298" width="712" height="26"/></clipPath>
    <filter id="frost" filterUnits="userSpaceOnUse" x="-160" y="-160" width="1160" height="740" color-interpolation-filters="sRGB">
      <feGaussianBlur stdDeviation="52"/>
    </filter>
    <filter id="elevation" x="-10%" y="-20%" width="120%" height="140%" color-interpolation-filters="sRGB">
      <feDropShadow dx="0" dy="6" stdDeviation="8" flood-color="{'#000000' if dark else '#54452f'}" flood-opacity="{.50 if dark else .20}"/>
    </filter>
    <linearGradient id="sheen" x2="100%" y2="100%">
      <stop stop-color="{glint}" stop-opacity="{.08 if dark else .68}"/>
      <stop offset=".53" stop-color="{glint}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="rim" x2="0" y2="100%">
      <stop stop-color="{glint}" stop-opacity="{top}"/>
      <stop offset=".44" stop-color="{glint}" stop-opacity="{side}"/>
      <stop offset="1" stop-color="{glint}" stop-opacity="{foot}"/>
    </linearGradient>
    <linearGradient id="wake">
      <stop stop-color="{CURSOR}" stop-opacity="0"/>
      <stop offset="1" stop-color="{CURSOR}" stop-opacity=".35"/>
    </linearGradient>
    <g id="prompt">
      <text x="48" fill="{theme.accent}" font-weight="bold">~/magstn</text>
      <path transform="translate(124 -10)" d="M2 0a1.75 1.75 0 1 0 0 3.5a1.75 1.75 0 1 0 0-3.5 M2 3.5v4 M2 7.5a1.75 1.75 0 1 0 0 3.5a1.75 1.75 0 1 0 0-3.5 M9 0a1.75 1.75 0 1 0 0 3.5a1.75 1.75 0 1 0 0-3.5 M9 3.5C9 7 2 5 2 7.5" fill="none" stroke="{theme.branch}" stroke-width="1.25"/>
      <text x="142" fill="{theme.branch}">main</text>
      <path d="M186 -9.5l5 5-5 5" fill="none" stroke="{theme.accent}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>
    </g>
  </defs>"""


def glass(theme):
    dark = theme == DARK
    pools = (
        [(98, 66, 182, 119, "#d97757", .32), (730, 48, 200, 100, "#6a9bcc", .28),
         (134, 397, 172, 94, "#8ca36e", .21), (770, 402, 164, 134, "#d97757", .28)]
        if dark else
        [(90, 37, 188, 114, "#d97757", .16), (755, 66, 213, 128, "#6a9bcc", .14),
         (180, 386, 255, 115, "#ffffff", .65), (786, 393, 200, 111, "#d97757", .14)]
    )
    lights = "\n      ".join(
        f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{color}" opacity="{alpha}"/>'
        for x, y, rx, ry, color, alpha in pools
    )
    glint = "#fffaf2" if dark else "#ffffff"
    dots = "".join(f'<circle cx="{x}" cy="36" r="4.6"/>' for x in (36, 52, 68))
    return f"""<g clip-path="url(#canvas)">
    <rect width="840" height="420" fill="{theme.base}"/>
    <g filter="url(#frost)">
      {lights}
    </g>
    <rect x="18" y="18" width="804" height="384" rx="12" fill="{theme.glass}" fill-opacity="{theme.opacity}" filter="url(#elevation)"/>
    <rect x="18" y="18" width="804" height="384" rx="12" fill="url(#sheen)" stroke="url(#rim)"/>
    <path d="M30 19.5H810" stroke="{glint}" stroke-opacity="{.10 if dark else .72}"/>
  </g>
  <g fill="{theme.muted}" opacity="{.42 if dark else .32}">{dots}</g>
  <text x="420" y="40" text-anchor="middle" fill="{theme.quiet}" font-size="11.5">leshi@magstn.dev</text>"""


def motion():
    # Base SVG is the complete card. Only the transient layers use opacity="0".
    rules = []
    for i, (command, _, show, start, end) in enumerate(COMMANDS, 1):
        size = len(command)
        duration = end - start
        cursor_in = show + .14 if show else 0
        first_step = start + duration / size
        # Text is fitted to the same 8px cells as the block. Once typing ends,
        # the clip resets to its full padded width, while the cursor fades in place.
        rules.append(f"""
    @keyframes type{i} {{ from {{ transform:translateX(-{size*CELL+CLIP_PAD}px) }} to {{ transform:translateX(-{CLIP_PAD}px) }} }}
    .type{i} {{ animation:type{i} {duration:.2f}s steps({size},end) {start}s both }}
    .cmd{i} .typing {{ animation:cursor .06s linear {cursor_in:.2f}s both, cursor .08s linear {end:.2f}s reverse forwards }}
    .cmd{i} .trail {{ animation:smear {end-first_step:.6f}s linear {first_step:.6f}s both }}""")
    return """<style>
    text { font-variant-ligatures:none }
    @keyframes enter { from { opacity:0; transform:translateY(3px) } to { opacity:1; transform:none } }
    @keyframes cursor { from { opacity:0 } to { opacity:1 } }
    @keyframes smear { 0%,100% { opacity:0 } 18%,85% { opacity:1 } }
    @keyframes resolve { 0%,100% { opacity:0 } 12%,83% { opacity:1 } }
    @keyframes spin { from { transform:rotate(0deg) } to { transform:rotate(360deg) } }
    @keyframes sweep { from { transform:translateX(-712px) } to { transform:translateX(0) } }
    .out { animation:enter .2s cubic-bezier(.2,.7,.3,1) backwards }
    use.out { animation-duration:.15s }
    .status { animation:resolve .68s linear 4.02s both }
    .rotor { animation:spin .68s linear 4.02s both }
    .chart { animation:sweep .5s cubic-bezier(.25,.5,.5,1) 4.77s backwards }""" + "".join(rules) + """
    .mask { animation-fill-mode:backwards }
    svg:target * { animation:none !important }
    svg:target .typing, svg:target .status { opacity:0 }
    @media (prefers-reduced-motion: reduce) {
      * { animation:none !important }
      .out, .mask, .chart { opacity:1; transform:none }
      .typing, .status { opacity:0 }
    }
  </style>"""


def appear(t):
    return f'class="out" style="animation-delay:{t:.2f}s"'


def command_line(i, command, y, show):
    width = CELL * len(command)
    fade = " " + appear(show) if show else ""
    return f"""<g class="cmd{i}" transform="translate(0 {y})">
    <use xlink:href="#prompt"{fade}/>
    <g transform="translate(206 0)">
      <text clip-path="url(#reveal{i})" textLength="{width}" lengthAdjust="spacing">{escape(command)}</text>
      <g class="typing" opacity="0" clip-path="url(#cursor{i})">
        <g class="type{i}">
          <g transform="translate({width+CLIP_PAD} -11.5)">
            <path class="trail" fill="url(#wake)" d="M-20 5L0 0V14L-20 9Z"/>
            <rect width="8" height="14" fill="{CURSOR}"/>
          </g>
        </g>
      </g>
    </g>
  </g>"""


def activity(theme, total, weeks, latest, date):
    peak = max(weeks)
    active = sum(count > 0 for count in weeks)
    peak_index = weeks.index(peak)
    bars = []
    # Round the absolute coordinates, not the step, to keep both ends pixel aligned.
    for index, count in enumerate(weeks):
        x = 64 + round(703 * index / max(1, len(weeks) - 1))
        height = 3 + round(21 * sqrt(count / peak)) if count else 2
        color = theme.idle
        if count:
            color = theme.accent if index == peak_index else theme.branch
        bars.append(f'<rect x="{x}" y="{323-height}" width="9" height="{height}" rx="1" fill="{color}"/>')
    strip = "\n    ".join(bars)
    return f"""<g class="status" opacity="0" aria-hidden="true">
    <g transform="translate(71 282)">
      <path class="rotor" d="M0-5.5A5.5 5.5 0 1 1-5.5 0" fill="none" stroke="{CURSOR}" stroke-width="1.7" stroke-linecap="round"/>
    </g>
    <text x="86" y="287" fill="{theme.muted}">resolving {len(weeks)} weeks...</text>
  </g>
  <text x="64" y="287" fill="{theme.muted}" {appear(4.72)}><tspan fill="{theme.ink}" font-weight="bold">{total}</tspan> contributions<tspan dx="28" fill="{theme.accent}" font-weight="bold">{peak}</tspan> peak week<tspan dx="28" fill="{theme.ink}" font-weight="bold">{active} / {len(weeks)}</tspan> active weeks</text>
  <g id="weeks" clip-path="url(#pulse)">
    {strip}
  </g>
  <g {appear(5.17)}>
    <text x="64" y="345" fill="{theme.quiet}">latest<tspan dx="12" fill="{theme.ink}">{escape(latest)}</tspan></text>
    <text x="776" y="345" text-anchor="end" fill="{theme.quiet}">{date}</text>
  </g>"""


def render(theme, total, weeks, latest, date):
    commands = [command_line(i, *line[:3]) for i, line in enumerate(COMMANDS, 1)]
    rows = "\n  ".join(
        f'<g {appear(2.12 + i*.14)}><text x="64" y="{167+22*i}" fill="{theme.blue}">{escape(name)}</text>'
        f'<text x="220" y="{167+22*i}">{escape(description)}</text></g>'
        for i, (name, description) in enumerate(WORKS)
    )
    return f"""<svg id="still" xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="840" height="420" viewBox="0 0 840 420" role="img" aria-labelledby="title desc" font-family="{FONT}" font-size="13.5" fill="{theme.ink}">
  <title id="title">{escape(BIO[0])}</title>
  <desc id="desc">{escape(BIO[1])}. {total} GitHub contributions in {len(weeks)} weeks. Peak week with {max(weeks)} contributions.</desc>
  {motion()}
  {definitions(theme)}
  {glass(theme)}
  {commands[0]}
  <text x="64" y="91" {appear(.82)}>{escape(BIO[0])}</text>
  <text x="64" y="113" fill="{theme.muted}" {appear(.96)}>{escape(BIO[1])}</text>
  {commands[1]}
  {rows}
  {commands[2]}
  {activity(theme, total, weeks, latest, date)}
  <g {appear(5.42)}>
    <use xlink:href="#prompt" y="377"/>
    <rect x="206" y="365.5" width="8" height="14" fill="{CURSOR}"/>
  </g>
</svg>
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", nargs="?", type=Path, default=Path("-"),
                        help="GitHub GraphQL JSON file or - for stdin (default)")
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR,
                        help="Output directory (default: ../assets relative to this script)")
    parser.add_argument("--theme", choices=("dark", "light", "both"), default="dark",
                        help="Claude color theme to render (default: dark)")
    args = parser.parse_args()
    activity_data = read_activity(args.snapshot)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    for mode, palette in (("dark", DARK), ("light", LIGHT)):
        if args.theme not in (mode, "both"):
            continue
        target = args.out_dir / f"terminal-{mode}.svg"
        target.write_text(render(palette, *activity_data), encoding="utf-8")
        print(f"Wrote {target.name}")


if __name__ == "__main__":
    main()

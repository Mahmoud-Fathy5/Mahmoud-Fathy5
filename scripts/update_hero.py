#!/usr/bin/env python3
"""Generate dual-theme 16-bit Cairo Dev Desk hero SVGs with live GitHub activity.

Uses only the Python standard library. Automatically fetches recent commits,
latest merged PR, and trailing 39-day contribution heatmap via GitHub's GraphQL
API (when GITHUB_TOKEN is provided) or public REST events as a fallback.
Excludes self-updater bot commits so the PC monitor always reflects real work.
"""

from __future__ import annotations

import json
import os
import re
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from xml.sax.saxutils import escape as xml_escape

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS_DIR = os.path.join(ROOT_DIR, "assets")
GITHUB_USER = os.environ.get("GITHUB_USER", "Mahmoud-Fathy5").strip() or "Mahmoud-Fathy5"
PROFILE_TOKEN = os.environ.get("PROFILE_TOKEN", "").strip()
GITHUB_TOKEN = os.environ.get("GITHUB_TOKEN", "").strip()

FONT_5X7 = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "D": ["####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."],
    "F": ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "M": ["#...#", "##.##", "#.#.#", "#...#", "#...#", "#...#", "#...#"],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "U": ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "Y": ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
    " ": ["...", "...", "...", "...", "...", "...", "..."],
}

THEMES = {
    "dark": {
        "outer_bg": "#0d1117",
        "shell": "#1e2438",
        "shell_hi": "#2f3858",
        "shell_shadow": "#0a0e1a",
        "header_bg": "#0b0f1c",
        "border_outer": "#3b4261",
        "border_inner": "#4cc9f0",
        "corner": "#ffd166",
        "gold": "#ffd166",
        "coral": "#f72585",
        "hdr_text": "#e2e8f0",
        "hdr_cyan": "#4cc9f0",
        "hdr_emerald": "#38ef7d",
        "hdr_gold": "#ffd166",
        "scanline": "#000000",
        "scanline_op": "0.09",
        "wall_bg": "#13192e",
        "wall_stripe": "#18203a",
        "desk_top": "#4a3326",
        "desk_hi": "#664736",
        "desk_edge": "#2e1f17",
        "desk_front": "#1d1411",
        "win_frame": "#2d3550",
        "win_hi": "#4cc9f0",
        "sky_top": "#080c1c",
        "sky_mid": "#151d3a",
        "sky_glow": "#36214f",
        "pyr_lit": "#e09f5e",
        "pyr_shade": "#63382e",
        "desert": "#24192a",
        "monitor_shell": "#252d45",
        "monitor_hi": "#475569",
        "monitor_bg": "#0d1117",
        "chair_bg": "#20283d",
        "chair_hi": "#3b4766",
        "hoodie": "#2d3a5c",
        "hoodie_hi": "#415482",
        "hoodie_sh": "#1b243b",
        "swe_col": "#ffd166",
        "cat_body": "#f4a261",
        "cat_stripe": "#c76f34",
        "cat_hi": "#ffd8a8",
        "cat_pad": "#27304d",
        "lamp_body": "#3b4261",
        "lamp_bulb": "#ffd166",
        "lamp_glow_op": "0.14",
        "lamp_shade": "#f72585",
        "db_top": "#4cc9f0",
        "db_mid": "#1e3a5f",
        "db_side": "#0e223d",
        "title_fill": "#ffd166",
        "is_dark": True,
    },
    "light": {
        "outer_bg": "#ffffff",
        "shell": "#e8e3d5",
        "shell_hi": "#faf7f0",
        "shell_shadow": "#b8b19f",
        "header_bg": "#2b2d42",
        "border_outer": "#2b2d42",
        "border_inner": "#2563eb",
        "corner": "#e11d48",
        "gold": "#b45309",
        "coral": "#e11d48",
        "hdr_text": "#f1f5f9",
        "hdr_cyan": "#38bdf8",
        "hdr_emerald": "#4ade80",
        "hdr_gold": "#fbbf24",
        "scanline": "#2b2d42",
        "scanline_op": "0.03",
        "wall_bg": "#e7e1d0",
        "wall_stripe": "#ded7c4",
        "desk_top": "#a37349",
        "desk_hi": "#c49464",
        "desk_edge": "#734d2c",
        "desk_front": "#593b21",
        "win_frame": "#3b4252",
        "win_hi": "#2563eb",
        "sky_top": "#7dd3fc",
        "sky_mid": "#bae6fd",
        "sky_glow": "#fde68a",
        "pyr_lit": "#f59e0b",
        "pyr_shade": "#92400e",
        "desert": "#fcd34d",
        "monitor_shell": "#334155",
        "monitor_hi": "#64748b",
        "monitor_bg": "#0f172a",
        "chair_bg": "#475569",
        "chair_hi": "#64748b",
        "hoodie": "#1e3a8a",
        "hoodie_hi": "#2563eb",
        "hoodie_sh": "#172554",
        "swe_col": "#fde047",
        "cat_body": "#ea580c",
        "cat_stripe": "#9a3412",
        "cat_hi": "#fdba74",
        "cat_pad": "#cbd5e1",
        "lamp_body": "#475569",
        "lamp_bulb": "#fbbf24",
        "lamp_glow_op": "0.12",
        "lamp_shade": "#e11d48",
        "db_top": "#2563eb",
        "db_mid": "#1d4ed8",
        "db_side": "#1e3a8a",
        "title_fill": "#fbbf24",
        "is_dark": False,
    },
}

DEFAULT_COMMITS = [
    ("ea0a6e5", "feat: 16-bit profile README"),
    ("f3a120b", "feat: 190+ NestJS endpoints"),
    ("9d4e71c", "feat: 6-stage RISC pipeline"),
]

DEFAULT_HEATMAP = [
    [1, 2, 3, 1, 2, 4, 2, 3, 4, 2, 1, 3, 2],
    [2, 3, 4, 2, 1, 3, 4, 2, 3, 4, 3, 2, 4],
    [1, 4, 2, 3, 4, 2, 1, 4, 2, 3, 4, 4, 3],
]


def _clean_msg(msg: str, max_len: int = 34) -> str:
    first = msg.splitlines()[0].strip() if msg else "update"
    first = re.sub(r"\s+", " ", first)
    if len(first) > max_len:
        first = first[: max_len - 1].rstrip() + "…"
    return first


def _is_merge_commit(msg: str) -> bool:
    first = (msg.splitlines()[0] if msg else "").strip().lower()
    return first.startswith("merge pull request") or first.startswith("merge branch")


def _is_bot_commit(msg: str, author: str = "") -> bool:
    low_msg = (msg or "").strip().lower()
    low_auth = (author or "").strip().lower()
    return (
        low_msg.startswith("chore(hero):")
        or "github-actions" in low_auth
        or low_auth == "dependabot[bot]"
    )


def _http_text(url: str) -> str | None:
    headers = {"User-Agent": "Mozilla/5.0"}
    req = urllib.request.Request(url, headers=headers, method="GET")
    try:
        with urllib.request.urlopen(req, timeout=12) as resp:
            return resp.read().decode("utf-8", errors="replace")
    except (urllib.error.URLError, TimeoutError, ValueError) as exc:
        print(f"WARN: Text request failed for {url}: {exc}")
        return None


def _http_json(url: str, data: dict | None = None, token: str = "") -> dict | list | None:
    headers = {
        "User-Agent": "Mahmoud-Fathy5-Hero-Updater",
        "Accept": "application/vnd.github+json",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    body = json.dumps(data).encode("utf-8") if data is not None else None
    method = "POST" if body else "GET"
    req = urllib.request.Request(url, data=body, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=12) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        if token and method == "GET" and exc.code in (401, 403):
            print(f"WARN: Auth HTTP {exc.code} for {url}; retrying without Authorization")
            return _http_json(url, data=None, token="")
        print(f"WARN: Request failed for {url}: {exc}")
        return None
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, ValueError) as exc:
        print(f"WARN: Request failed for {url}: {exc}")
        return None


def fetch_github_activity() -> tuple[list[list[int]], list[tuple[str, str]], str, str, str]:
    """Return (3x13 heatmap matrix, up to 3 (sha7, msg) commits, badge_title, badge_sub, badge_meta)."""
    heatmap = [row[:] for row in DEFAULT_HEATMAP]
    commits: list[tuple[str, str]] = []
    badge_title = "LIVE FEED"
    badge_sub = "ACTIVE"
    badge_meta = "CI: PASS"
    heatmap_loaded = False
    quoted_user = urllib.parse.quote(GITHUB_USER)
    api_token = PROFILE_TOKEN or GITHUB_TOKEN

    # 1) Optional GraphQL path (only when PROFILE_TOKEN is provided; includes private/collab data)
    if PROFILE_TOKEN:
        gql = {
            "query": """
            query($login: String!) {
              user(login: $login) {
                contributionsCollection {
                  contributionCalendar {
                    totalContributions
                    weeks {
                      contributionDays {
                        date
                        contributionCount
                        contributionLevel
                      }
                    }
                  }
                }
                pullRequests(first: 5, orderBy: {field: UPDATED_AT, direction: DESC}, states: MERGED) {
                  nodes {
                    number
                    repository { name }
                  }
                }
                repositories(first: 10, ownerAffiliations: [OWNER, COLLABORATOR], isFork: false, orderBy: {field: PUSHED_AT, direction: DESC}) {
                  nodes {
                    name
                    defaultBranchRef {
                      target {
                        ... on Commit {
                          history(first: 5) {
                            nodes {
                              abbreviatedOid
                              messageHeadline
                              committedDate
                              author { name }
                            }
                          }
                        }
                      }
                    }
                  }
                }
              }
            }
            """,
            "variables": {"login": GITHUB_USER},
        }
        res = _http_json("https://api.github.com/graphql", data=gql, token=PROFILE_TOKEN)
        user_data = (res or {}).get("data", {}).get("user") if isinstance(res, dict) else None
        if user_data:
            cal = user_data.get("contributionsCollection", {}).get("contributionCalendar", {})
            lvl_map = {
                "NONE": 0,
                "FIRST_QUARTILE": 1,
                "SECOND_QUARTILE": 2,
                "THIRD_QUARTILE": 3,
                "FOURTH_QUARTILE": 4,
            }
            days = [d for w in cal.get("weeks", []) for d in w.get("contributionDays", [])]
            if len(days) >= 39:
                tail = days[-39:]
                levels = [lvl_map.get(d.get("contributionLevel", "NONE"), 0) for d in tail]
                heatmap = [
                    [levels[r + c * 3] for c in range(13)]
                    for r in range(3)
                ]
                heatmap_loaded = True
            total = cal.get("totalContributions")
            if isinstance(total, int):
                badge_meta = f"{total:,} CONTRIBS"
            prs = (user_data.get("pullRequests") or {}).get("nodes") or []
            if prs:
                badge_title = f"PR #{prs[0]['number']}"
                badge_sub = "MERGED ✓"

            non_merge: list[tuple[str, str, str]] = []
            merge_fallback: list[tuple[str, str, str]] = []
            for repo in (user_data.get("repositories") or {}).get("nodes") or []:
                ref = repo.get("defaultBranchRef") or {}
                hist = ((ref.get("target") or {}).get("history") or {}).get("nodes") or []
                for c in hist:
                    msg = c.get("messageHeadline", "")
                    auth = (c.get("author") or {}).get("name", "")
                    if _is_bot_commit(msg, auth):
                        continue
                    entry = (c.get("committedDate", ""), c.get("abbreviatedOid", "")[:7], _clean_msg(msg))
                    if _is_merge_commit(msg):
                        merge_fallback.append(entry)
                    else:
                        non_merge.append(entry)
            non_merge.sort(key=lambda x: x[0], reverse=True)
            merge_fallback.sort(key=lambda x: x[0], reverse=True)
            seen = set()
            for _, sha, msg in non_merge + merge_fallback:
                if sha and sha not in seen:
                    seen.add(sha)
                    commits.append((sha, msg))
                if len(commits) >= 3:
                    break

    # 2) Public Contributions Calendar HTML (exact 39-day heatmap + yearly count, zero PAT required)
    if not heatmap_loaded:
        html = _http_text(f"https://github.com/users/{quoted_user}/contributions")
        if html:
            cells = re.findall(r'data-date="(\d{4}-\d{2}-\d{2})"[^>]*?data-level="(\d)"', html)
            if not cells:
                raw_cells = re.findall(r'data-level="(\d)"[^>]*?data-date="(\d{4}-\d{2}-\d{2})"', html)
                cells = [(d, l) for l, d in raw_cells]
            if len(cells) >= 39:
                cells.sort(key=lambda x: x[0])
                tail = cells[-39:]
                levels = [max(0, min(4, int(lvl))) for _, lvl in tail]
                heatmap = [
                    [levels[r + c * 3] for c in range(13)]
                    for r in range(3)
                ]
                heatmap_loaded = True
            m_total = re.search(r"([\d,]+)\s+contributions?\s+in\s+the\s+last\s+year", html, re.I)
            if m_total:
                badge_meta = f"{m_total.group(1)} CONTRIBS"

    # 3) Public Merged PR Search (latest merged PR across owned + collaborator repos)
    if badge_title == "LIVE FEED":
        pr_res = _http_json(
            f"https://api.github.com/search/issues?q=author:{quoted_user}+type:pr+is:merged&sort=updated&order=desc&per_page=5",
            token=api_token,
        )
        items = (pr_res or {}).get("items") if isinstance(pr_res, dict) else None
        if isinstance(items, list) and items:
            items.sort(key=lambda it: it.get("closed_at") or it.get("updated_at") or "", reverse=True)
            top_pr = items[0]
            if top_pr.get("number") is not None:
                badge_title = f"PR #{top_pr['number']}"
                badge_sub = "MERGED ✓"

    # 4) Public Commits Search across owned + collaborator repos (prefers non-merge commits)
    if len(commits) < 3:
        c_res = _http_json(
            f"https://api.github.com/search/commits?q=author:{quoted_user}&sort=author-date&order=desc&per_page=15",
            token=api_token,
        )
        items = (c_res or {}).get("items") if isinstance(c_res, dict) else None
        if isinstance(items, list):
            seen = {s for s, _ in commits}
            non_merge_c: list[tuple[str, str]] = []
            merge_c: list[tuple[str, str]] = []
            for item in items:
                sha = (item.get("sha") or "")[:7]
                cm = item.get("commit") or {}
                msg = cm.get("message") or ""
                auth = (item.get("author") or {}).get("login") or (cm.get("author") or {}).get("name") or ""
                if _is_bot_commit(msg, auth) or not sha or sha in seen:
                    continue
                if _is_merge_commit(msg):
                    merge_c.append((sha, _clean_msg(msg)))
                else:
                    non_merge_c.append((sha, _clean_msg(msg)))
            for sha, msg in non_merge_c + merge_c:
                if sha not in seen:
                    seen.add(sha)
                    commits.append((sha, msg))
                if len(commits) >= 3:
                    break

    # 5) REST latest repo commits fallback if search returned fewer than 3 commits
    if len(commits) < 3:
        repos = _http_json(
            f"https://api.github.com/users/{quoted_user}/repos?sort=pushed&per_page=6",
            token=api_token,
        )
        if isinstance(repos, list):
            seen = {s for s, _ in commits}
            pool: list[tuple[str, str, str]] = []
            for repo in repos:
                if repo.get("fork"):
                    continue
                rname = repo.get("name")
                if not rname:
                    continue
                rc = _http_json(
                    f"https://api.github.com/repos/{quoted_user}/{urllib.parse.quote(rname)}/commits?per_page=4",
                    token=api_token,
                )
                if isinstance(rc, list):
                    for item in rc:
                        sha = (item.get("sha") or "")[:7]
                        cm = item.get("commit") or {}
                        msg = cm.get("message") or ""
                        date = (cm.get("author") or {}).get("date") or ""
                        auth = (item.get("author") or {}).get("login") or (cm.get("author") or {}).get("name") or ""
                        if _is_bot_commit(msg, auth) or not sha or sha in seen:
                            continue
                        pool.append((date, sha, _clean_msg(msg)))
            pool.sort(key=lambda x: x[0], reverse=True)
            for _, sha, msg in pool:
                if sha not in seen:
                    seen.add(sha)
                    commits.append((sha, msg))
                if len(commits) >= 3:
                    break

    # Guarantee 3 lines cleanly
    for d_sha, d_msg in DEFAULT_COMMITS:
        if len(commits) >= 3:
            break
        if d_sha not in {s for s, _ in commits}:
            commits.append((d_sha, d_msg))

    return heatmap, commits[:3], badge_title, badge_sub, badge_meta


def measure_pixel_text(text: str, scale: int) -> int:
    total = 0
    for i, ch in enumerate(text):
        total += len(FONT_5X7[ch][0]) * scale
        if i < len(text) - 1:
            total += scale
    return total


def pixel_text_rects(text: str, x0: int, y0: int, scale: int, fill: str) -> str:
    rects = []
    cx = x0
    for ch in text:
        glyph = FONT_5X7[ch]
        w = len(glyph[0])
        for ry, row in enumerate(glyph):
            col = 0
            while col < w:
                if row[col] == "#":
                    start = col
                    while col < w and row[col] == "#":
                        col += 1
                    rects.append(
                        f'<rect x="{cx + start * scale}" y="{y0 + ry * scale}" width="{(col - start) * scale}" height="{scale}" fill="{fill}"/>'
                    )
                else:
                    col += 1
        cx += (w + 1) * scale
    return "\n    ".join(rects)


def pixel_pyramid(cx: int, base_y: int, steps: int, sw: int, sh: int, lit: str, shade: str) -> str:
    parts = []
    for row in range(steps):
        y = base_y - (steps - row) * sh
        w = (row + 1) * sw
        parts.append(f'<rect x="{cx - w}" y="{y}" width="{w}" height="{sh}" fill="{lit}"/>')
        parts.append(f'<rect x="{cx}" y="{y}" width="{w}" height="{sh}" fill="{shade}"/>')
    parts.append(f'<rect x="{cx - sw}" y="{base_y - steps * sh}" width="{sw}" height="{sh}" fill="#fff3b0" opacity="0.55"/>')
    return "\n    ".join(parts)


def build_hero_svg(
    mode: str,
    heatmap: list[list[int]],
    commits: list[tuple[str, str]],
    badge_title: str,
    badge_sub: str,
    badge_meta: str = "CI: PASS",
) -> str:
    c = THEMES[mode]
    is_dark = c["is_dark"]
    W, H = 900, 400

    title = "MAHMOUD FATHY"
    t_scale = 4
    t_x = (W - measure_pixel_text(title, t_scale)) // 2
    t_y = 42
    t_sh = pixel_text_rects(title, t_x + 2, t_y + 2, t_scale, c["coral"])
    t_fg = pixel_text_rects(title, t_x, t_y, t_scale, c["title_fill"])

    lg = "".join(f'<rect x="{28 + i * 16}" y="11" width="8" height="10" fill="{c["shell_shadow"]}"/>' for i in range(9))
    rg = "".join(f'<rect x="{728 + i * 16}" y="11" width="8" height="10" fill="{c["shell_shadow"]}"/>' for i in range(9))
    wall_stripes = "".join(
        f'<rect x="{36 + i * 44}" y="88" width="2" height="136" fill="{c["wall_stripe"]}" opacity="0.65"/>'
        for i in range(19)
    )

    if is_dark:
        sky_fx = "".join(
            f'<rect x="{x}" y="{y}" width="{s}" height="{s}" fill="{col}">'
            f'<animate attributeName="opacity" values="1;0.18;1" dur="{d}" begin="{b}" repeatCount="indefinite"/></rect>'
            for x, y, s, col, d, b in [
                (82, 114, 2, "#ffd166", "2.1s", "0s"),
                (146, 112, 3, "#4cc9f0", "2.7s", "0.5s"),
                (198, 120, 2, "#fff3b0", "1.9s", "0.9s"),
                (238, 112, 2, "#ffd166", "2.4s", "0.2s"),
                (224, 134, 2, "#4cc9f0", "2.9s", "0.7s"),
            ]
        ) + (
            '<rect x="86" y="126" width="16" height="4" fill="#ffd166"/>'
            '<rect x="82" y="130" width="24" height="6" fill="#ffd166"/>'
            '<rect x="82" y="136" width="24" height="4" fill="#ff9e64"/>'
            '<rect x="82" y="140" width="24" height="2" fill="#151d3a"/>'
            '<rect x="86" y="142" width="16" height="4" fill="#f72585" opacity="0.85"/>'
        )
    else:
        sky_fx = (
            '<rect x="84" y="118" width="22" height="22" fill="#fbbf24"/>'
            '<rect x="80" y="122" width="30" height="14" fill="#fbbf24"/>'
            '<g><rect x="190" y="118" width="30" height="7" fill="#ffffff"/>'
            '<rect x="196" y="112" width="16" height="6" fill="#ffffff"/>'
            '<animateTransform attributeName="transform" type="translate" values="-8 0;10 0;-8 0" dur="14s" repeatCount="indefinite"/></g>'
        )

    pyramids = (
        pixel_pyramid(176, 194, 11, 4, 4, c["pyr_lit"], c["pyr_shade"])
        + pixel_pyramid(128, 194, 7, 4, 4, c["pyr_lit"], c["pyr_shade"])
        + pixel_pyramid(226, 194, 6, 4, 4, c["pyr_lit"], c["pyr_shade"])
    )

    shelf = f"""
    <g id="right-wall-shelf">
      <rect x="668" y="144" width="164" height="6" fill="{c['desk_hi']}"/>
      <rect x="668" y="150" width="164" height="4" fill="{c['desk_edge']}"/>
      <rect x="688" y="154" width="6" height="12" fill="{c['desk_front']}"/>
      <rect x="806" y="154" width="6" height="12" fill="{c['desk_front']}"/>
      <rect x="680" y="132" width="52" height="12" fill="#2563eb"/>
      <rect x="684" y="135" width="42" height="2" fill="#bfdbfe"/>
      <rect x="684" y="122" width="46" height="10" fill="#e11d48"/>
      <rect x="688" y="125" width="36" height="2" fill="#fecdd3"/>
      <rect x="690" y="114" width="36" height="8" fill="#059669"/>
      <rect x="748" y="102" width="38" height="34" fill="{c['win_frame']}"/>
      <rect x="752" y="106" width="30" height="26" fill="#0b1020"/>
      <rect x="758" y="116" width="18" height="2" fill="#38ef7d"/>
      <rect x="764" y="112" width="6" height="10" fill="#4cc9f0"/>
      <rect x="766" y="114" width="2" height="6" fill="#ffd166" class="pulse"/>
      <rect x="798" y="130" width="22" height="14" fill="#c2410c"/>
      <rect x="796" y="128" width="26" height="4" fill="#ea580c"/>
      <rect x="802" y="118" width="14" height="10" fill="#16a34a"/>
      <rect x="806" y="112" width="6" height="8" fill="#22c55e"/>
      <rect x="798" y="122" width="6" height="6" fill="#22c55e"/>
      <rect x="814" y="122" width="6" height="6" fill="#15803d"/>
    </g>"""

    server_fig = (
        '<g id="desk-server-fig">'
        '<rect x="68" y="274" width="54" height="6" fill="#000000" opacity="0.28"/>'
        '<rect x="72" y="206" width="46" height="70" fill="#1e293b"/>'
        '<rect x="72" y="206" width="46" height="3" fill="#475569"/>'
        '<rect x="72" y="206" width="3" height="70" fill="#334155"/>'
        '<rect x="115" y="206" width="3" height="70" fill="#0f172a"/>'
        '<rect x="93" y="196" width="4" height="10" fill="#64748b"/>'
        '<rect x="92" y="192" width="6" height="4" fill="#f72585">'
        '<animate attributeName="opacity" values="1;0.18;1" dur="1.5s" repeatCount="indefinite"/></rect>'
        + "".join(
            f'<rect x="78" y="{214 + i * 12}" width="34" height="8" fill="#0b1020"/>'
            f'<rect x="81" y="{217 + i * 12}" width="12" height="2" fill="#334155"/>'
            f'<rect x="98" y="{217 + i * 12}" width="4" height="3" fill="{col}">'
            f'<animate attributeName="opacity" values="1;0.2;1" dur="{dur}" begin="{beg}" repeatCount="indefinite"/></rect>'
            f'<rect x="105" y="{217 + i * 12}" width="4" height="3" fill="#38ef7d">'
            f'<animate attributeName="opacity" values="0.2;1;0.2" dur="{dur}" begin="{beg}" repeatCount="indefinite"/></rect>'
            for i, (col, dur, beg) in enumerate([
                ("#38ef7d", "1.3s", "0s"),
                ("#4cc9f0", "1.8s", "0.3s"),
                ("#ffd166", "2.1s", "0.6s"),
                ("#f72585", "1.5s", "0.2s"),
                ("#4cc9f0", "1.9s", "0.8s"),
            ])
        )
        + '</g>'
    )

    db_fig = (
        '<g id="desk-db-fig">'
        '<rect x="130" y="274" width="42" height="6" fill="#000000" opacity="0.28"/>'
        + "".join(
            f'<rect x="132" y="{228 + i * 16}" width="38" height="14" fill="{c["db_side"]}"/>'
            f'<rect x="132" y="{226 + i * 16}" width="38" height="6" fill="{c["db_top"]}"/>'
            f'<rect x="135" y="{226 + i * 16}" width="32" height="2" fill="#e0f2fe" opacity="0.6"/>'
            f'<rect x="137" y="{236 + i * 16}" width="4" height="3" fill="#38ef7d">'
            f'<animate attributeName="opacity" values="0.2;1;0.2" dur="1.4s" begin="{i * 0.35}s" repeatCount="indefinite"/></rect>'
            f'<rect x="144" y="{236 + i * 16}" width="12" height="2" fill="{c["db_mid"]}"/>'
            for i in range(3)
        )
        + '</g>'
    )

    hm_cols = ["#161b22", "#0e4429", "#006d32", "#26a641", "#39d353"]
    hm_svg = ""
    for r_idx, row_vals in enumerate(heatmap):
        for c_idx, val in enumerate(row_vals):
            lvl = max(0, min(4, int(val)))
            hx = 344 + c_idx * 10
            hy = 132 + r_idx * 10
            anim = ""
            if lvl > 0 and (r_idx + c_idx) % 5 == 0:
                anim = f'<animate attributeName="opacity" values="1;0.5;1" dur="2.8s" begin="{(c_idx % 4) * 0.4}s" repeatCount="indefinite"/>'
            hm_svg += f'<rect x="{hx}" y="{hy}" width="8" height="8" fill="{hm_cols[lvl]}">{anim}</rect>'

    sha_cols = ["#ffd166", "#4cc9f0", "#38ef7d"]
    commit_texts = ""
    for idx, (sha, msg) in enumerate(commits):
        cy = 176 + idx * 12
        commit_texts += (
            f'<text x="344" y="{cy}" class="mono" font-size="7.5" font-weight="700" fill="{sha_cols[idx]}">{xml_escape(sha)}</text>'
            f'<text x="390" y="{cy}" class="mono" font-size="7.5" fill="#e2e8f0">{xml_escape(msg)}</text>'
        )

    monitor = f"""
    <g id="desk-pc-monitor">
      <rect x="456" y="212" width="24" height="16" fill="{c['monitor_shell']}"/>
      <rect x="424" y="226" width="88" height="6" fill="{c['monitor_hi']}"/>
      <rect x="328" y="106" width="280" height="108" fill="{c['monitor_shell']}"/>
      <rect x="328" y="106" width="280" height="3" fill="{c['monitor_hi']}"/>
      <rect x="334" y="112" width="268" height="96" fill="{c['monitor_bg']}"/>
      <rect x="334" y="112" width="268" height="14" fill="#1e293b"/>
      <rect x="340" y="117" width="4" height="4" fill="#f72585"/>
      <rect x="348" y="117" width="4" height="4" fill="#ffd166"/>
      <rect x="356" y="117" width="4" height="4" fill="#38ef7d"/>
      {hm_svg}
      <rect x="594" y="209" width="6" height="3" fill="#38ef7d" class="blink"/>
      <rect x="582" y="195" width="5" height="7" fill="#38ef7d" class="blink"/>
    </g>
    <text x="368" y="122" class="mono" font-size="7.5" font-weight="700" letter-spacing="0.8" fill="#cbd5e1">GITHUB // @{xml_escape(GITHUB_USER.upper())}</text>
    <text x="486" y="140" class="mono" font-size="7.5" font-weight="700" fill="#39d353">{xml_escape(badge_title)}</text>
    <text x="486" y="150" class="mono" font-size="7.2" font-weight="600" fill="#94a3b8">{xml_escape(badge_sub)}</text>
    <text x="486" y="160" class="mono" font-size="7.2" font-weight="600" fill="#4cc9f0">{xml_escape(badge_meta)}</text>
    {commit_texts}"""

    keyboard = (
        '<rect x="412" y="236" width="112" height="8" fill="#1e293b"/>'
        '<rect x="416" y="238" width="104" height="3" fill="#334155"/>'
        '<rect x="536" y="236" width="16" height="8" fill="#334155"/>'
        '<rect x="542" y="237" width="4" height="3" fill="#4cc9f0"/>'
    )

    # Coffee mug moved CLOSER to Mahmoud (right beside his mouse, x=574!)
    mug = (
        '<rect x="574" y="248" width="16" height="16" fill="#e2e8f0"/>'
        '<rect x="590" y="252" width="4" height="8" fill="#cbd5e1"/>'
        '<rect x="576" y="250" width="12" height="3" fill="#6f4e37"/>'
        '<rect x="578" y="238" width="2" height="6" fill="#cbd5e1" opacity="0.6">'
        '<animate attributeName="y" values="240;230;224" dur="2.4s" repeatCount="indefinite"/>'
        '<animate attributeName="opacity" values="0.7;0.35;0" dur="2.4s" repeatCount="indefinite"/></rect>'
        '<rect x="584" y="236" width="2" height="6" fill="#cbd5e1" opacity="0.6">'
        '<animate attributeName="y" values="238;228;222" dur="2.4s" begin="1.1s" repeatCount="indefinite"/>'
        '<animate attributeName="opacity" values="0.7;0.35;0" dur="2.4s" begin="1.1s" repeatCount="indefinite"/></rect>'
    )

    swe_font = {
        "S": [".###", "#...", ".##.", "...#", "###."],
        "W": ["#...#", "#...#", "#.#.#", "#.#.#", ".#.#."],
        "E": ["####", "#...", "###.", "#...", "####"],
    }
    swe_rects = ""
    px = 4
    total_cols = sum(len(swe_font[ch][0]) for ch in "SWE") + 2  # 4 + 5 + 4 + 2 gaps = 15 cols (60px)
    sx = 418 + (100 - total_cols * px) // 2  # 438, centered inside hoodie x=418..518
    sy = 274
    for ch in "SWE":
        glyph = swe_font[ch]
        for ry, row in enumerate(glyph):
            for rx, bit in enumerate(row):
                if bit == "#":
                    swe_rects += f'<rect x="{sx + rx * px}" y="{sy + ry * px}" width="{px}" height="{px}" fill="{c["swe_col"]}"/>'
        sx += (len(glyph[0]) + 1) * px

    awake_mahmoud = f"""
    <g id="awake-coder">
      <g>
        <rect x="408" y="256" width="16" height="26" fill="{c['hoodie_sh']}"/>
        <rect x="410" y="242" width="14" height="16" fill="{c['hoodie']}"/>
        <rect x="412" y="236" width="12" height="8" fill="#d8a178"/>
        <animateTransform attributeName="transform" type="translate" values="0 0;0 2;0 0" dur="0.55s" repeatCount="indefinite"/>
      </g>
      <g>
        <rect x="512" y="256" width="16" height="26" fill="{c['hoodie_sh']}"/>
        <rect x="512" y="242" width="14" height="16" fill="{c['hoodie']}"/>
        <rect x="512" y="236" width="12" height="8" fill="#d8a178"/>
        <animateTransform attributeName="transform" type="translate" values="0 2;0 0;0 2" dur="0.55s" repeatCount="indefinite"/>
      </g>
      <rect x="418" y="256" width="100" height="54" fill="{c['hoodie']}"/>
      <rect x="424" y="252" width="88" height="6" fill="{c['hoodie_hi']}"/>
      <rect x="440" y="248" width="56" height="14" fill="{c['hoodie_sh']}"/>
      <rect x="446" y="252" width="44" height="8" fill="{c['hoodie_hi']}"/>
      {swe_rects}
      <rect x="442" y="232" width="4" height="8" fill="#b57a54"/>
      <rect x="490" y="232" width="4" height="8" fill="#b57a54"/>
      <rect x="446" y="220" width="44" height="28" fill="#14151c"/>
      <rect x="450" y="216" width="36" height="6" fill="#14151c"/>
      <rect x="450" y="224" width="8" height="4" fill="#2d3145"/>
      <rect x="464" y="220" width="8" height="4" fill="#2d3145"/>
      <rect x="478" y="224" width="8" height="4" fill="#2d3145"/>
      <rect x="456" y="232" width="8" height="4" fill="#2d3145"/>
      <rect x="472" y="232" width="8" height="4" fill="#2d3145"/>
      <rect x="450" y="240" width="8" height="4" fill="#2d3145"/>
      <rect x="464" y="240" width="8" height="4" fill="#2d3145"/>
      <rect x="478" y="240" width="6" height="4" fill="#2d3145"/>
      <rect x="424" y="304" width="88" height="28" fill="{c['chair_bg']}"/>
      <rect x="424" y="304" width="88" height="3" fill="{c['chair_hi']}"/>
      <rect x="414" y="290" width="10" height="38" fill="{c['chair_hi']}"/>
      <rect x="512" y="290" width="10" height="38" fill="{c['chair_hi']}"/>
      <rect x="460" y="332" width="16" height="14" fill="#0f172a"/>
      <rect x="434" y="344" width="68" height="6" fill="#1e293b"/>
    </g>"""

    lamp = f"""
    <g id="desk-lamp">
      <polygon points="784,186 690,276 842,276" fill="{c['lamp_bulb']}" opacity="{c['lamp_glow_op']}"/>
      <rect x="812" y="266" width="32" height="8" fill="{c['lamp_body']}"/>
      <rect x="826" y="206" width="6" height="62" fill="{c['lamp_body']}"/>
      <rect x="788" y="180" width="42" height="6" fill="{c['lamp_body']}"/>
      <rect x="774" y="180" width="24" height="10" fill="{c['lamp_shade']}"/>
      <rect x="770" y="188" width="32" height="6" fill="{c['lamp_shade']}"/>
      <rect x="778" y="192" width="16" height="4" fill="{c['lamp_bulb']}"/>
    </g>"""

    sleeping_cat = f"""
    <g id="sleeping-cat">
      <rect x="680" y="268" width="110" height="10" fill="{c['cat_pad']}"/>
      <rect x="684" y="270" width="102" height="6" fill="{c['border_inner']}" opacity="0.22"/>
      <g>
        <rect x="762" y="262" width="18" height="8" fill="{c['cat_stripe']}"/>
        <rect x="774" y="256" width="8" height="8" fill="{c['cat_body']}"/>
        <animateTransform attributeName="transform" type="rotate" values="0 762 266;-5 762 266;0 762 266" dur="4.2s" repeatCount="indefinite"/>
      </g>
      <g>
        <rect x="714" y="242" width="52" height="28" fill="{c['cat_body']}"/>
        <rect x="720" y="236" width="40" height="8" fill="{c['cat_body']}"/>
        <rect x="726" y="238" width="28" height="4" fill="{c['cat_hi']}"/>
        <rect x="728" y="242" width="6" height="12" fill="{c['cat_stripe']}"/>
        <rect x="742" y="242" width="6" height="14" fill="{c['cat_stripe']}"/>
        <rect x="756" y="244" width="6" height="10" fill="{c['cat_stripe']}"/>
        <animateTransform attributeName="transform" type="translate" values="0 0;0 -3.2;0 0" dur="3.0s" calcMode="spline" keySplines="0.42 0 0.58 1;0.42 0 0.58 1" repeatCount="indefinite"/>
      </g>
      <rect x="692" y="246" width="26" height="22" fill="{c['cat_body']}"/>
      <rect x="692" y="240" width="6" height="6" fill="{c['cat_body']}"/>
      <rect x="694" y="242" width="3" height="4" fill="#ffb4a2"/>
      <rect x="710" y="240" width="6" height="6" fill="{c['cat_body']}"/>
      <rect x="711" y="242" width="3" height="4" fill="#ffb4a2"/>
      <rect x="696" y="256" width="6" height="2" fill="#1e1b24"/>
      <rect x="706" y="256" width="6" height="2" fill="#1e1b24"/>
      <rect x="703" y="259" width="3" height="2" fill="#e56b6f"/>
      <rect x="688" y="264" width="12" height="6" fill="{c['cat_hi']}"/>
      <rect x="708" y="264" width="10" height="6" fill="{c['cat_hi']}"/>
    </g>
    <text x="704" y="226" class="mono" font-size="10.5" font-weight="700" fill="{c['hdr_gold']}">
      z
      <animate attributeName="y" values="228;208;196" dur="3.0s" repeatCount="indefinite"/>
      <animate attributeName="opacity" values="0;1;0" dur="3.0s" repeatCount="indefinite"/>
    </text>"""

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="hero-t-{mode} hero-d-{mode}">
  <title id="hero-t-{mode}">Mahmoud Fathy — 16-Bit Cairo Dev Desk</title>
  <desc id="hero-d-{mode}">Animated retro pixel dev desk scene with a small left window showing Cairo pyramids, blinking server and database figurines, a central PC showing live GitHub contributions and recent commits, Mahmoud typing in an SWE hoodie, coffee mug nearby, and a curled-up breathing sleeping cat.</desc>
  <defs>
    <linearGradient id="winSky-{mode}" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{c['sky_top']}"/>
      <stop offset="65%" stop-color="{c['sky_mid']}"/>
      <stop offset="100%" stop-color="{c['sky_glow']}"/>
    </linearGradient>
    <clipPath id="winClip-{mode}">
      <rect x="64" y="106" width="200" height="98"/>
    </clipPath>
    <pattern id="hscan-{mode}" width="4" height="4" patternUnits="userSpaceOnUse">
      <rect width="4" height="2" fill="{c['scanline']}" fill-opacity="{c['scanline_op']}"/>
    </pattern>
  </defs>
  <style>
    .mono {{ font-family: ui-monospace, SFMono-Regular, "SF Mono", Menlo, Consolas, "Liberation Mono", monospace; }}
    @keyframes blinkDot {{ 0%, 49% {{ opacity: 1; }} 50%, 100% {{ opacity: 0.22; }} }}
    .blink {{ animation: blinkDot 1.2s steps(1, end) infinite; }}
    @keyframes pulseSoft {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.4; }} }}
    .pulse {{ animation: pulseSoft 2.2s ease-in-out infinite; }}
    @media (prefers-reduced-motion: reduce) {{
      .blink, .pulse {{ animation: none !important; opacity: 1 !important; }}
      animate, animateTransform {{ display: none !important; }}
    }}
  </style>
  <rect width="{W}" height="{H}" fill="{c['outer_bg']}"/>
  <g shape-rendering="crispEdges">
    <rect x="16" y="16" width="872" height="376" fill="{c['shell_shadow']}"/>
    <rect x="8" y="24" width="888" height="360" fill="{c['shell_shadow']}"/>
    <rect x="12" y="8" width="876" height="376" fill="{c['shell']}"/>
    <rect x="4" y="16" width="892" height="360" fill="{c['shell']}"/>
    <rect x="12" y="8" width="876" height="4" fill="{c['shell_hi']}"/>
    {lg}{rg}
    <rect x="196" y="9" width="508" height="18" fill="{c['header_bg']}"/>
    <rect x="196" y="9" width="10" height="18" fill="{c['coral']}"/>
    <rect x="694" y="9" width="10" height="18" fill="{c['win_hi']}"/>
    <rect x="30" y="34" width="840" height="338" fill="{c['border_outer']}"/>
    <rect x="34" y="38" width="832" height="330" fill="{c['border_inner']}"/>
    <rect x="36" y="40" width="828" height="326" fill="{c['wall_bg']}"/>
    <rect x="30" y="34" width="6" height="6" fill="{c['corner']}"/>
    <rect x="864" y="34" width="6" height="6" fill="{c['corner']}"/>
    <rect x="30" y="366" width="6" height="6" fill="{c['corner']}"/>
    <rect x="864" y="366" width="6" height="6" fill="{c['corner']}"/>
    <rect x="36" y="38" width="828" height="50" fill="{c['header_bg']}"/>
    <rect x="36" y="86" width="828" height="2" fill="{c['border_inner']}" opacity="0.6"/>
    {wall_stripes}
    {t_sh}
    {t_fg}
  </g>
  <text x="450" y="22" text-anchor="middle" class="mono" font-size="10.5" font-weight="700" letter-spacing="2" fill="{c['hdr_text']}">DEV-CART // REV 2026  ·  {xml_escape(GITHUB_USER.upper())}</text>
  <text x="450" y="82" text-anchor="middle" class="mono" font-size="9" font-weight="700" letter-spacing="2.2" fill="{c['hdr_cyan']}">SOFTWARE ENGINEER  ·  BACKEND · SYSTEMS · AI</text>
  <g shape-rendering="crispEdges">
    <rect x="58" y="100" width="212" height="110" fill="{c['win_frame']}"/>
    <rect x="62" y="104" width="204" height="102" fill="{c['win_hi']}" opacity="0.55"/>
    <g clip-path="url(#winClip-{mode})">
      <rect x="64" y="106" width="200" height="98" fill="url(#winSky-{mode})"/>
      {sky_fx}
      <rect x="64" y="194" width="200" height="10" fill="{c['desert']}"/>
      {pyramids}
      <polygon points="88,106 118,106 64,196 64,148" fill="#ffffff" opacity="0.06"/>
    </g>
    <rect x="162" y="106" width="4" height="98" fill="{c['win_frame']}"/>
    <rect x="54" y="206" width="220" height="6" fill="{c['win_hi']}" opacity="0.5"/>
  </g>
  <g shape-rendering="crispEdges">{shelf}</g>
  <g shape-rendering="crispEdges">
    <rect x="36" y="222" width="828" height="4" fill="{c['desk_hi']}"/>
    <rect x="36" y="226" width="828" height="66" fill="{c['desk_top']}"/>
    <rect x="36" y="292" width="828" height="6" fill="{c['desk_edge']}"/>
    <rect x="36" y="298" width="828" height="68" fill="{c['desk_front']}"/>
  </g>
  <g shape-rendering="crispEdges">
    {server_fig}
    {db_fig}
    {lamp}
    {sleeping_cat}
    {monitor}
    {keyboard}
    {mug}
    {awake_mahmoud}
  </g>
  <rect x="36" y="40" width="828" height="326" fill="url(#hscan-{mode})" pointer-events="none"/>
  <rect x="36" y="350" width="828" height="18" fill="{c['header_bg']}" opacity="0.96" shape-rendering="crispEdges"/>
  <text x="52" y="362" class="mono" font-size="9.5" font-weight="700" letter-spacing="1.1" fill="{c['hdr_text']}">LOC: CAIRO, EG</text>
  <text x="450" y="362" text-anchor="middle" class="mono" font-size="9.5" font-weight="700" letter-spacing="1.1" fill="{c['hdr_text']}">CAIRO UNIVERSITY · COMP. ENG</text>
  <text x="848" y="362" text-anchor="end" class="mono" font-size="9.5" font-weight="700" letter-spacing="1.1" fill="{c['hdr_emerald']}">4 CARTRIDGES LOADED</text>
</svg>
"""


def validate_svg(path: str, content: str) -> None:
    root = ET.fromstring(content)
    low = content.lower()
    assert "<script" not in low, f"Forbidden <script> in {path}"
    assert "@import" not in low, f"Forbidden @import in {path}"
    assert "gpa" not in low, f"Forbidden GPA in {path}"
    assert "3.87" not in low, f"Forbidden 3.87 in {path}"
    for el in root.iter():
        kt = el.attrib.get("keyTimes")
        if kt is not None:
            pts = [float(x) for x in kt.split(";")]
            vals = el.attrib.get("values", "").split(";")
            assert pts[0] == 0.0 and pts[-1] == 1.0, f"Invalid keyTimes {kt} in {path}"
            assert len(pts) == len(vals), f"keyTimes/values mismatch in {path}"


def main() -> None:
    os.makedirs(ASSETS_DIR, exist_ok=True)
    heatmap, commits, badge_title, badge_sub, badge_meta = fetch_github_activity()
    print(f"Hero data | badge={badge_title!r} / {badge_sub!r} / {badge_meta!r} | commits={commits}")
    for mode in ("dark", "light"):
        svg = build_hero_svg(mode, heatmap, commits, badge_title, badge_sub, badge_meta)
        validate_svg(f"hero-{mode}.svg", svg)
        out = os.path.join(ASSETS_DIR, f"hero-{mode}.svg")
        with open(out, "w", encoding="utf-8") as f:
            f.write(svg)
        print(f"WROTE: {out} ({os.path.getsize(out)} B)")


if __name__ == "__main__":
    main()

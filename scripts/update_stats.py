#!/usr/bin/env python3
"""Refresh the self-hosted GitHub signal card.

The card is rendered as a committed SVG, so the README never depends on a
third-party image host at view time. The script uses public GitHub data plus a
public contributions API. If a live request fails, the last good snapshot is
rendered and the workflow keeps the previous asset unchanged.

Environment:
    GH_USERNAME   GitHub login (default: 1022thiruvarshan-CTRL)
    GITHUB_TOKEN  Optional token for higher REST API rate limits
"""

from __future__ import annotations

import html
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

USERNAME = os.environ.get("GH_USERNAME", "1022thiruvarshan-CTRL").strip() or "1022thiruvarshan-CTRL"
DISPLAY_NAME = "THIRU"
TOKEN = (os.environ.get("GITHUB_TOKEN") or "").strip()
ROOT = Path(__file__).resolve().parent.parent
SNAPSHOT_PATH = ROOT / "data" / "github_snapshot.json"
OUTPUT_PATH = ROOT / "assets" / "github-signal.svg"
TIMEOUT = 25

API_HEADERS = {
    "Accept": "application/vnd.github+json",
    "X-GitHub-Api-Version": "2022-11-28",
    "User-Agent": "thiru-profile-signal-updater",
}
if TOKEN:
    API_HEADERS["Authorization"] = f"Bearer {TOKEN}"

# Headers for non-GitHub services. The GitHub token must never be sent to the
# public contributions API or any other third-party host.
PUBLIC_HEADERS = {
    "Accept": "application/json",
    "User-Agent": "thiru-profile-signal-updater",
}


def request_json(url: str, headers: dict[str, str] | None = None) -> object:
    request = urllib.request.Request(url, headers=headers or API_HEADERS)
    with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
        return json.loads(response.read().decode("utf-8"))


def load_snapshot() -> dict | None:
    if not SNAPSHOT_PATH.exists():
        return None
    try:
        data = json.loads(SNAPSHOT_PATH.read_text(encoding="utf-8"))
        if isinstance(data, dict) and data.get("contributions"):
            return data
    except (OSError, ValueError) as exc:
        print(f"warning: could not read snapshot: {exc}", file=sys.stderr)
    return None


def fetch_profile_and_repos() -> tuple[dict, list[dict]]:
    user = request_json(f"https://api.github.com/users/{urllib.parse.quote(USERNAME)}")
    if not isinstance(user, dict) or "login" not in user:
        raise ValueError("unexpected user response from GitHub")

    repos: list[dict] = []
    for page in range(1, 4):
        batch = request_json(
            f"https://api.github.com/users/{urllib.parse.quote(USERNAME)}/repos"
            f"?per_page=100&page={page}&sort=updated&type=owner"
        )
        if not isinstance(batch, list):
            break
        repos.extend(repo for repo in batch if isinstance(repo, dict))
        if len(batch) < 100:
            break
    return user, repos


def fetch_languages(repos: list[dict]) -> list[dict]:
    totals: dict[str, int] = {}
    checked = 0
    # The special profile repository holds the README and automation, not
    # project code. Keep it (and a .github community repo) out of the mix.
    excluded = {USERNAME.lower(), ".github"}
    for repo in repos:
        name = str(repo.get("name", "")).lower()
        if name in excluded:
            continue
        if repo.get("fork") or repo.get("archived"):
            continue
        languages_url = repo.get("languages_url")
        if not languages_url:
            continue
        checked += 1
        if checked > 60:
            break
        try:
            languages = request_json(str(languages_url))
        except (urllib.error.URLError, ValueError, TimeoutError) as exc:
            print(f"warning: languages skipped for {repo.get('name')}: {exc}", file=sys.stderr)
            continue
        if not isinstance(languages, dict):
            continue
        for name, byte_count in languages.items():
            if isinstance(byte_count, int) and byte_count > 0:
                totals[str(name)] = totals.get(str(name), 0) + byte_count

    total_bytes = sum(totals.values())
    if not total_bytes:
        return []
    rows = [
        {
            "name": name,
            "bytes": byte_count,
            "percent": round((byte_count / total_bytes) * 100, 1),
        }
        for name, byte_count in totals.items()
    ]
    rows.sort(key=lambda item: item["bytes"], reverse=True)
    return rows[:6]


def iter_dates(first: date, last: date):
    cursor = first
    while cursor <= last:
        yield cursor
        cursor += timedelta(days=1)


def fetch_contributions(today: date) -> dict:
    encoded = urllib.parse.quote(USERNAME)
    url = f"https://github-contributions-api.jogruber.de/v4/{encoded}?y=all"
    payload = request_json(url, PUBLIC_HEADERS)
    if not isinstance(payload, dict) or not isinstance(payload.get("contributions"), list):
        raise ValueError("unexpected contributions response")

    days: dict[date, int] = {}
    for item in payload["contributions"]:
        if not isinstance(item, dict):
            continue
        try:
            day = date.fromisoformat(str(item.get("date")))
            count = int(item.get("count", 0))
        except (ValueError, TypeError):
            continue
        if day <= today and count >= 0:
            days[day] = count

    if not days:
        raise ValueError("no contribution days returned")

    total = sum(days.values())
    active_dates = sorted(day for day, count in days.items() if count > 0)
    active_set = set(active_dates)

    longest = 0
    running = 0
    previous: date | None = None
    for day in active_dates:
        running = running + 1 if previous and day == previous + timedelta(days=1) else 1
        longest = max(longest, running)
        previous = day

    cursor = today if today in active_set else today - timedelta(days=1)
    current = 0
    while cursor in active_set:
        current += 1
        cursor -= timedelta(days=1)

    best_day = max(days.items(), key=lambda item: (item[1], item[0])) if days else None
    keep_from = today - timedelta(days=420)
    calendar_days = [
        {"date": day.isoformat(), "count": days.get(day, 0)}
        for day in iter_dates(keep_from, today)
    ]

    return {
        "total": total,
        "active_days": len(active_set),
        "current_streak": current,
        "longest_streak": longest,
        "best_day": {"date": best_day[0].isoformat(), "count": best_day[1]} if best_day else None,
        "calendar": calendar_days,
    }


def save_snapshot(snapshot: dict) -> None:
    SNAPSHOT_PATH.parent.mkdir(parents=True, exist_ok=True)
    SNAPSHOT_PATH.write_text(
        json.dumps(snapshot, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )


def number(value: object) -> str:
    try:
        return f"{int(value):,}"
    except (TypeError, ValueError):
        return "0"


def plural(value: int, singular: str, plural_word: str | None = None) -> str:
    return singular if value == 1 else (plural_word or singular + "s")


def parse_iso_day(value: str) -> date:
    return date.fromisoformat(value[:10])


MONTHS_SHORT = ("JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC")


def month_label(day: date) -> str:
    return MONTHS_SHORT[day.month - 1]


def short_date(day: date) -> str:
    return f"{day.day:02d} {MONTHS_SHORT[day.month - 1]}"


def build_streak_grid(snapshot: dict, today: date) -> str:
    day_counts = {
        parse_iso_day(day["date"]): int(day["count"])
        for day in snapshot["contributions"].get("calendar", [])
        if isinstance(day, dict) and day.get("date")
    }

    week_start = today - timedelta(days=(today.weekday() + 1) % 7)
    grid_start = week_start - timedelta(weeks=52)
    cell = 12
    gap = 3
    x0 = 92
    y0 = 421
    elements: list[str] = []
    month_markers: list[str] = []
    last_month: str | None = None
    last_marker_x = -100

    for week in range(53):
        column_date = grid_start + timedelta(weeks=week)
        if column_date.day <= 7 and month_label(column_date) != last_month:
            x = x0 + week * (cell + gap)
            if x - last_marker_x > 44:
                month_markers.append(
                    f'<text x="{x}" y="407" font-size="10" letter-spacing="1.2" fill="#5F6678" '
                    f'font-family="\'Cascadia Code\', Consolas, monospace">{month_label(column_date)}</text>'
                )
                last_marker_x = x
            last_month = month_label(column_date)

        for weekday in range(7):
            day = column_date + timedelta(days=weekday)
            if day > today:
                continue
            count = day_counts.get(day, 0)
            x = x0 + week * (cell + gap)
            y = y0 + weekday * (cell + gap)
            if count <= 0:
                fill = "#16161F"
                stroke = "#1E1E2A"
            elif count == 1:
                fill = "#6D4FD0"
                stroke = "#8766F2"
            elif count <= 3:
                fill = "#8B5CF6"
                stroke = "#A78BFA"
            elif count <= 6:
                fill = "#A78BFA"
                stroke = "#C4B5FD"
            else:
                fill = "#C4B5FD"
                stroke = "#EDE9FE"
            elements.append(
                f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="2.5" '
                f'fill="{fill}" stroke="{stroke}" stroke-opacity=".55" stroke-width=".7">'
                f'<title>{day.isoformat()}: {count} {plural(count, "contribution")}</title></rect>'
            )

    for index, label in ((1, "MON"), (3, "WED"), (5, "FRI")):
        y = y0 + index * (cell + gap) + 9
        elements.append(
            f'<text x="76" y="{y}" text-anchor="end" font-size="9" letter-spacing=".8" '
            f'fill="#51586A" font-family="\'Cascadia Code\', Consolas, monospace">{label}</text>'
        )

    return "".join(month_markers) + "".join(elements)


def render_signal(snapshot: dict) -> str:
    today = datetime.now(timezone.utc).date()
    generated = snapshot.get("generated_at", "")
    try:
        generated_dt = datetime.fromisoformat(generated.replace("Z", "+00:00")).astimezone(timezone.utc)
    except (TypeError, ValueError):
        generated_dt = datetime.now(timezone.utc)

    contributions = snapshot.get("contributions", {})
    total = int(contributions.get("total", 0) or 0)
    current = int(contributions.get("current_streak", 0) or 0)
    longest = int(contributions.get("longest_streak", 0) or 0)
    active_days = int(contributions.get("active_days", 0) or 0)
    best_day = contributions.get("best_day") or {}
    best_day_date = best_day.get("date")
    best_day_count = int(best_day.get("count", 0) or 0)

    profile = snapshot.get("profile", {})
    public_repos = int(profile.get("public_repos", 0) or 0)
    followers = int(profile.get("followers", 0) or 0)
    following = int(profile.get("following", 0) or 0)
    languages = snapshot.get("languages") or []

    total_sub = "the first signal" if total == 1 else ("start with one commit" if total == 0 else "public activity")
    repo_sub = (
        "ready for build 001"
        if public_repos == 0
        else ("the first public node" if public_repos == 1 else "shared with the world")
    )
    current_sub = "day" if current == 1 else "days"
    longest_sub = "day" if longest == 1 else "days"
    best_detail = (
        f"{short_date(parse_iso_day(best_day_date))} · {best_day_count} {plural(best_day_count, 'contribution')}"
        if best_day_date
        else "No activity yet"
    )

    month_labels = build_streak_grid(snapshot, today)
    languages_panel = ""
    if languages:
        # Five rows fit the panel; if there are more languages, keep the top
        # four and group the remainder under "Other".
        visible = languages[:5]
        if languages[5:]:
            visible = languages[:4]
            remaining = languages[4:]
            other_bytes = sum(int(item.get("bytes", 0)) for item in remaining)
            other_percent = round(sum(float(item.get("percent", 0)) for item in remaining), 1)
            visible.append({"name": "Other", "bytes": other_bytes, "percent": other_percent})

        colors = ["#A78BFA", "#60A5FA", "#818CF8", "#C4B5FD", "#7DD3FC", "#94A3B8"]
        bar_x = 984
        bar_y = 408
        bar_w = 364
        bar_h = 12
        bar_parts: list[str] = []
        cursor = bar_x
        for index, item in enumerate(visible):
            width = round(bar_w * (float(item.get("percent", 0)) / 100))
            if index == len(visible) - 1:
                width = max(0, bar_x + bar_w - cursor)
            if width <= 0:
                continue
            bar_parts.append(
                f'<rect x="{cursor}" y="{bar_y}" width="{width}" height="{bar_h}" fill="{colors[index % len(colors)]}"/>'
            )
            cursor += width

        rows: list[str] = []
        for index, item in enumerate(visible):
            y = 462 + index * 34
            pct = float(item.get("percent", 0))
            name = html.escape(str(item.get("name", "Unknown"))[:24])
            rows.append(
                f'<circle cx="996" cy="{y - 4}" r="4" fill="{colors[index % len(colors)]}"/>'
                f'<text x="1010" y="{y}" font-size="13" fill="#C8CBD5" '
                f'font-family="\'Segoe UI\', Arial, sans-serif">{name}</text>'
                f'<text x="1348" y="{y}" text-anchor="end" font-size="12" fill="#7C8497" '
                f'font-family="\'Cascadia Code\', Consolas, monospace">{pct:.1f}%</text>'
            )

        languages_panel = (
            f'<rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="6" fill="#171720"/>'
            f'<g clip-path="url(#langBarClip)">{"".join(bar_parts)}</g>'
            f'{"".join(rows)}'
            f'<text x="984" y="632" font-size="10" letter-spacing="1.2" fill="#565D6E" '
            f'font-family="\'Cascadia Code\', Consolas, monospace">BYTES ACROSS PROJECT REPOSITORIES</text>'
        )
    else:
        languages_panel = f"""
        <rect x="984" y="392" width="364" height="198" rx="13" fill="#0A0A11" stroke="#232331" stroke-dasharray="4 5"/>
        <g font-family="'Cascadia Code', Consolas, monospace" text-anchor="middle">
          <text x="1166" y="445" font-size="19" fill="#8B5CF6" letter-spacing="2">&lt;/&gt;</text>
          <text x="1166" y="486" font-size="15" fill="#D8D2EA" font-family="'Segoe UI', Arial, sans-serif">Awaiting the first project.</text>
          <text x="1166" y="512" font-size="11.5" fill="#697185" font-family="'Segoe UI', Arial, sans-serif">Language data fills this panel automatically</text>
          <text x="1166" y="531" font-size="11.5" fill="#697185" font-family="'Segoe UI', Arial, sans-serif">from project repository byte counts.</text>
        </g>
        <text x="984" y="632" font-size="10" letter-spacing="1.2" fill="#565D6E" font-family="'Cascadia Code', Consolas, monospace">NO LANGUAGE DATA / YET</text>
        """

    snapshot_line = (
        f"{generated_dt.day:02d} {MONTHS_SHORT[generated_dt.month - 1]} {generated_dt.year} / "
        f"{generated_dt.hour:02d}:{generated_dt.minute:02d} UTC"
    )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1440" height="780" viewBox="0 0 1440 780" fill="none" role="img" aria-labelledby="signal-title signal-desc">
  <title id="signal-title">GitHub statistics and contribution activity for {html.escape(USERNAME)}</title>
  <desc id="signal-desc">{number(total)} {plural(total, "contribution")}, a current streak of {number(current)} {current_sub}, {number(public_repos)} public {plural(public_repos, "repository", "repositories")}, and a last-12-month contribution calendar. Updated {html.escape(snapshot_line)}.</desc>
  <defs>
    <linearGradient id="signalBg" x1="40" y1="0" x2="1400" y2="780" gradientUnits="userSpaceOnUse">
      <stop stop-color="#08080E"/>
      <stop offset=".52" stop-color="#07070C"/>
      <stop offset="1" stop-color="#080B12"/>
    </linearGradient>
    <radialGradient id="signalViolet" cx="0" cy="0" r="1" gradientTransform="translate(155 0) rotate(47) scale(550 500)" gradientUnits="userSpaceOnUse">
      <stop stop-color="#7C3AED" stop-opacity=".14"/>
      <stop offset="1" stop-color="#7C3AED" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="signalBlue" cx="0" cy="0" r="1" gradientTransform="translate(1385 780) rotate(-139) scale(500 340)" gradientUnits="userSpaceOnUse">
      <stop stop-color="#2563EB" stop-opacity=".1"/>
      <stop offset="1" stop-color="#2563EB" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="signalBorder" x1="60" y1="0" x2="1380" y2="780" gradientUnits="userSpaceOnUse">
      <stop stop-color="#8B5CF6" stop-opacity=".38"/>
      <stop offset=".52" stop-color="#323241" stop-opacity=".5"/>
      <stop offset="1" stop-color="#60A5FA" stop-opacity=".3"/>
    </linearGradient>
    <pattern id="signalDots" width="28" height="28" patternUnits="userSpaceOnUse">
      <circle cx="1.2" cy="1.2" r="1.2" fill="#A78BFA" fill-opacity=".09"/>
    </pattern>
    <clipPath id="langBarClip"><rect x="984" y="408" width="364" height="12" rx="6"/></clipPath>
    <style>
      .mono {{ font-family: 'Cascadia Code', 'SFMono-Regular', Consolas, monospace; }}
      .sans {{ font-family: 'Segoe UI', Inter, Helvetica, Arial, sans-serif; }}
      .label {{ font-family: 'Cascadia Code', 'SFMono-Regular', Consolas, monospace; letter-spacing: 2.2px; }}
    </style>
  </defs>

  <rect width="1440" height="780" rx="24" fill="url(#signalBg)"/>
  <rect width="1440" height="780" rx="24" fill="url(#signalDots)"/>
  <rect width="1440" height="780" rx="24" fill="url(#signalViolet)"/>
  <rect width="1440" height="780" rx="24" fill="url(#signalBlue)"/>
  <rect x=".75" y=".75" width="1438.5" height="778.5" rx="23.25" stroke="url(#signalBorder)" stroke-width="1.5"/>

  <g class="label" font-size="11">
    <text x="56" y="53" fill="#A78BFA">GITHUB SIGNAL / 001</text>
    <text x="1384" y="53" text-anchor="end" fill="#697185">PUBLIC DATA · {html.escape(snapshot_line)}</text>
    <path d="M56 72h104" stroke="#8B5CF6" stroke-opacity=".55"/>
  </g>

  <text x="56" y="112" class="sans" font-size="36" font-weight="650" fill="#F5F2FF">The signal so far.</text>
  <text x="56" y="140" class="sans" font-size="14" fill="#737B8D">A transparent snapshot of the public profile. No inflated numbers. No private repository details.</text>

  <g class="sans">
    <rect x="56" y="168" width="320" height="126" rx="15" fill="#0C0C14" stroke="#232331"/>
    <rect x="56" y="168" width="3" height="126" rx="1.5" fill="#8B5CF6"/>
    <text x="82" y="200" class="label" font-size="10" fill="#7F8699">TOTAL CONTRIBUTIONS</text>
    <text x="82" y="255" font-size="48" font-weight="700" fill="#F6F2FF">{number(total)}</text>
    <text x="82" y="277" font-size="12" fill="#7C8497">{total_sub}</text>
    <text x="350" y="200" text-anchor="end" class="mono" font-size="10" fill="#3F4657">01</text>

    <rect x="392" y="168" width="320" height="126" rx="15" fill="#0C0C14" stroke="#232331"/>
    <rect x="392" y="168" width="3" height="126" rx="1.5" fill="#60A5FA"/>
    <text x="418" y="200" class="label" font-size="10" fill="#7F8699">CURRENT STREAK</text>
    <text x="418" y="249" font-size="38" font-weight="700" fill="#F6F2FF">{number(current)} <tspan font-size="18" fill="#9AA1B2">{current_sub.upper()}</tspan></text>
    <text x="418" y="277" font-size="12" fill="#7C8497">in motion</text>
    <text x="686" y="200" text-anchor="end" class="mono" font-size="10" fill="#3F4657">02</text>

    <rect x="728" y="168" width="320" height="126" rx="15" fill="#0C0C14" stroke="#232331"/>
    <rect x="728" y="168" width="3" height="126" rx="1.5" fill="#A78BFA"/>
    <text x="754" y="200" class="label" font-size="10" fill="#7F8699">LONGEST STREAK</text>
    <text x="754" y="249" font-size="38" font-weight="700" fill="#F6F2FF">{number(longest)} <tspan font-size="18" fill="#9AA1B2">{longest_sub.upper()}</tspan></text>
    <text x="754" y="277" font-size="12" fill="#7C8497">personal best</text>
    <text x="1022" y="200" text-anchor="end" class="mono" font-size="10" fill="#3F4657">03</text>

    <rect x="1064" y="168" width="320" height="126" rx="15" fill="#0C0C14" stroke="#232331"/>
    <rect x="1064" y="168" width="3" height="126" rx="1.5" fill="#94A3B8"/>
    <text x="1090" y="200" class="label" font-size="10" fill="#7F8699">PUBLIC REPOSITORIES</text>
    <text x="1090" y="255" font-size="48" font-weight="700" fill="#F6F2FF">{number(public_repos)}</text>
    <text x="1090" y="277" font-size="12" fill="#7C8497">{repo_sub}</text>
    <text x="1358" y="200" text-anchor="end" class="mono" font-size="10" fill="#3F4657">04</text>
  </g>

  <g>
    <rect x="56" y="318" width="876" height="360" rx="18" fill="#0B0B12" stroke="#20202D"/>
    <text x="84" y="354" class="label" font-size="10" fill="#A78BFA">ACTIVITY / CONTRIBUTION CALENDAR</text>
    <text x="84" y="375" class="mono" font-size="10" fill="#60687B">LAST 53 WEEKS · PUBLIC PROFILE</text>
    {month_labels}
    <circle cx="925" cy="367" r="3" fill="#8B5CF6"/>
    <text x="916" y="371" text-anchor="end" class="mono" font-size="9" fill="#60687B">AUTO-SYNCED / DAILY</text>

    <g>
      <path d="M84 535h820" stroke="#222230"/>
      <text x="84" y="565" class="label" font-size="9" fill="#5F6678">ACTIVE DAYS</text>
      <text x="84" y="596" font-size="25" font-weight="650" fill="#EDE9FE" class="sans">{number(active_days)}</text>
      <text x="84" y="617" font-size="11" fill="#6D7485" class="sans">since joining GitHub</text>

      <text x="306" y="565" class="label" font-size="9" fill="#5F6678">BUSIEST DAY</text>
      <text x="306" y="596" font-size="19" font-weight="600" fill="#EDE9FE" class="sans">{html.escape(best_detail)}</text>
      <text x="306" y="617" font-size="11" fill="#6D7485" class="sans">visible contribution count</text>

      <text x="916" y="565" text-anchor="end" class="label" font-size="9" fill="#5F6678">CALENDAR KEY</text>
      <g transform="translate(738 581)">
        <rect x="0" y="0" width="11" height="11" rx="2.3" fill="#16161F" stroke="#1E1E2A"/>
        <rect x="23" y="0" width="11" height="11" rx="2.3" fill="#6D4FD0"/>
        <rect x="48" y="0" width="11" height="11" rx="2.3" fill="#8B5CF6"/>
        <rect x="73" y="0" width="11" height="11" rx="2.3" fill="#A78BFA"/>
        <rect x="98" y="0" width="11" height="11" rx="2.3" fill="#C4B5FD"/>
        <text x="119" y="9.5" font-size="9" fill="#5F6678" class="mono">LESS → MORE</text>
      </g>
    </g>
  </g>

  <g>
    <rect x="948" y="318" width="436" height="360" rx="18" fill="#0B0B12" stroke="#20202D"/>
    <text x="976" y="354" class="label" font-size="10" fill="#A78BFA">LANGUAGE INDEX</text>
    <text x="976" y="375" class="mono" font-size="10" fill="#60687B">PROJECT REPOSITORY MIX</text>
    {languages_panel}
    <path d="M976 651h380" stroke="#222230"/>
  </g>

  <g class="mono" font-size="9" letter-spacing="1.3">
    <path d="M56 714h1328" stroke="#242432"/>
    <text x="56" y="741" fill="#565D6E">SOURCE / PUBLIC GITHUB DATA</text>
    <text x="720" y="741" text-anchor="middle" fill="#565D6E">NEXT SYNC / AUTOMATED</text>
    <text x="1384" y="741" text-anchor="end" fill="#565D6E">GITHUB.COM/{html.escape(USERNAME)}</text>
    <text x="56" y="762" fill="#3B4353">FOLLOWERS {number(followers)}   /   FOLLOWING {number(following)}   /   LAST UPDATED {html.escape(snapshot_line)}</text>
  </g>
</svg>
"""


def main() -> int:
    today = datetime.now(timezone.utc).date()
    snapshot = load_snapshot() or {}
    now = datetime.now(timezone.utc)
    previous_generated_at = snapshot.get("generated_at")

    user: dict | None = None
    repos: list[dict] = []
    try:
        user, repos = fetch_profile_and_repos()
        print(f"profile loaded: public_repos={user.get('public_repos')}")
    except (urllib.error.URLError, TimeoutError, ValueError) as exc:
        print(f"warning: profile API unavailable: {exc}", file=sys.stderr)

    contributions: dict | None = None
    try:
        contributions = fetch_contributions(today)
        print(
            f"contributions loaded: total={contributions['total']} "
            f"current={contributions['current_streak']} longest={contributions['longest_streak']}"
        )
    except (urllib.error.URLError, TimeoutError, ValueError) as exc:
        print(f"warning: contributions API unavailable: {exc}", file=sys.stderr)

    if user is not None:
        languages = fetch_languages(repos)
        profile = {
            "html_url": user.get("html_url") or f"https://github.com/{USERNAME}",
            "public_repos": int(user.get("public_repos", len([r for r in repos if not r.get("fork")])) or 0),
            "followers": int(user.get("followers", 0) or 0),
            "following": int(user.get("following", 0) or 0),
        }
    else:
        languages = snapshot.get("languages", [])
        profile = snapshot.get("profile", {})

    live_contributions = contributions is not None
    live_profile = user is not None
    if contributions is None:
        contributions = snapshot.get("contributions")
    if contributions is None:
        print("error: no contribution snapshot available; refusing to invent statistics", file=sys.stderr)
        return 1

    # Only move the displayed "last updated" clock forward when both live
    # sources succeeded. A failed fetch keeps the last verified timestamp.
    generated_at = (
        now.isoformat().replace("+00:00", "Z")
        if live_contributions and live_profile
        else (previous_generated_at or now.isoformat().replace("+00:00", "Z"))
    )

    snapshot = {
        "username": USERNAME,
        "display_name": DISPLAY_NAME,
        "generated_at": generated_at,
        "profile": profile,
        "contributions": contributions,
        "languages": languages,
    }
    save_snapshot(snapshot)
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_text(render_signal(snapshot), encoding="utf-8")
    print(f"wrote {OUTPUT_PATH.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

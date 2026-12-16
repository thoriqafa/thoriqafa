#!/usr/bin/env python3
"""
Generate kartu statistik GitHub sebagai SVG.

Semua kartu memakai tema yang sama dengan kartu statis di assets/
(hero, about, stack, projects): kartu gelap #0a0c10, border #1e232c,
aksen merah #f87171, font monospace, dan lebar penuh (viewBox 840).
"""

import os
from datetime import datetime, timedelta, timezone
from xml.sax.saxutils import escape

from github_data import get_stats_data


ASSETS_DIR = "assets"
STATS_SVG = os.path.join(ASSETS_DIR, "github-stats.svg")
STREAK_SVG = os.path.join(ASSETS_DIR, "github-streak.svg")
ACTIVITY_SVG = os.path.join(ASSETS_DIR, "github-activity.svg")

CARD_WIDTH = 840
CARD_PADDING = 24
HEADER_TOP = 50

CARD_BG = "#0a0c10"
CARD_BORDER = "#1e232c"
CELL_BG = "#0b0d12"
CELL_BORDER = "#1d222b"
TEXT = "#e6edf3"
TEXT_SOFT = "#c9d1d9"
MUTED = "#8b949e"
FAINT = "#6e7681"
ACCENT = "#f87171"
ACCENT_STRONG = "#ef4444"
ACCENT_DEEP = "#dc2626"
ACCENT_DARK = "#7f1d1d"
ACCENT_DARKEST = "#3b0a0e"
LEVEL_0 = "#14171f"

CELL_WIDTH = 256
CELL_HEIGHT = 76
CELL_GAP = 12

# Grid activity: 53 kolom x 7 baris, sel 11px + jarak 3px.
ACTIVITY_CELL = 11
ACTIVITY_GAP = 3
ACTIVITY_STEP = ACTIVITY_CELL + ACTIVITY_GAP
ACTIVITY_LEFT = 56
ACTIVITY_COLUMNS = 53
ACTIVITY_TOP = 62
ACTIVITY_COLORS = (
    LEVEL_0,
    ACCENT_DARKEST,
    ACCENT_DARK,
    ACCENT_DEEP,
    ACCENT,
)

STYLE = (
    "  <style>.mono { font-family: ui-monospace, SFMono-Regular, Menlo, "
    "Monaco, Consolas, monospace; }</style>"
)


def utcnow():
    return datetime.now(timezone.utc)


def format_number(number):
    """Angka ringkas untuk kartu statistik (1.2k, 3.4M)."""
    if number >= 1_000_000:
        return f"{number / 1_000_000:.1f}M".replace(".0M", "M")
    if number >= 1_000:
        return f"{number / 1_000:.1f}k".replace(".0k", "k")
    return str(number)


def format_exact(number):
    """Angka lengkap dengan pemisah ribuan, untuk teks yang masih muat."""
    return f"{number:,}"


# ============================================================
# CARD SHELL
# ============================================================

def card_open(width, height, title, subtitle, right_text=None, aria_label=""):
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        f'width="100%" role="img" aria-label="{escape(aria_label or title)}">\n'
        f"{STYLE}\n"
        f'  <rect width="{width}" height="{height}" rx="10" fill="{CARD_BG}" '
        f'stroke="{CARD_BORDER}"/>\n'
        f'  <rect x="{CARD_PADDING}" y="20" width="10" height="10" rx="2" '
        f'fill="{ACCENT_STRONG}"/>\n'
        f'  <text x="{CARD_PADDING + 18}" y="29" class="mono" font-size="13" '
        f'font-weight="700" fill="{TEXT}">{escape(title)}</text>\n'
        f'  <text x="{CARD_PADDING + 18 + len(title) * 8 + 12}" y="29" class="mono" '
        f'font-size="11.5" fill="{FAINT}">{escape(subtitle)}</text>\n'
    )

    if right_text:
        svg += (
            f'  <text x="{width - CARD_PADDING}" y="29" text-anchor="end" '
            f'class="mono" font-size="10" fill="{FAINT}">{escape(right_text)}</text>\n'
        )

    return svg


def card_close(svg):
    return svg + "</svg>"


def metric_cell(x, y, label, value, color, unit=""):
    unit_markup = (
        f'<tspan font-size="12" fill="{MUTED}" dx="6">{escape(unit)}</tspan>'
        if unit else ""
    )

    return (
        f'  <rect x="{x}" y="{y}" width="{CELL_WIDTH}" height="{CELL_HEIGHT}" '
        f'rx="8" fill="{CELL_BG}" stroke="{CELL_BORDER}"/>\n'
        f'  <text x="{x + 18}" y="{y + 28}" class="mono" font-size="10" '
        f'letter-spacing="0.8" fill="{FAINT}">{escape(label.upper())}</text>\n'
        f'  <text x="{x + 18}" y="{y + 58}" class="mono" font-size="26" '
        f'font-weight="700" fill="{color}">{escape(str(value))}{unit_markup}</text>\n'
    )


# ============================================================
# STATS CARD
# ============================================================

STATS_METRICS = (
    ("Total Stars", "total_stars", ACCENT),
    ("Total Forks", "total_forks", TEXT),
    ("Followers", "followers", ACCENT),
    ("Following", "following", MUTED),
    ("Repositories", "total_repos", ACCENT),
    ("Contributions", "total_contributions", ACCENT_STRONG),
    ("Commits", "total_commits", ACCENT_DEEP),
    ("Pull Requests", "total_prs", ACCENT),
    ("Issues", "total_issues", MUTED),
)

STATS_COLUMNS = 3


def generate_stats_svg(data):
    username = data.get("username") or ""
    rows = (len(STATS_METRICS) + STATS_COLUMNS - 1) // STATS_COLUMNS
    height = (
        HEADER_TOP
        + rows * CELL_HEIGHT
        + (rows - 1) * CELL_GAP
        + 20
    )
    updated = utcnow().strftime("%Y-%m-%d")

    svg = card_open(
        CARD_WIDTH,
        height,
        "stats",
        f"gh api users/{username}" if username else "gh api users/me",
        f"Updated {updated} UTC",
        f"GitHub statistics for {username}",
    )

    for index, (label, key, color) in enumerate(STATS_METRICS):
        column = index % STATS_COLUMNS
        row = index // STATS_COLUMNS
        x = CARD_PADDING + column * (CELL_WIDTH + CELL_GAP)
        y = HEADER_TOP + row * (CELL_HEIGHT + CELL_GAP)

        svg += metric_cell(x, y, label, format_number(data.get(key, 0)), color)

    return card_close(svg)


# ============================================================
# STREAK CARD
# ============================================================

def generate_streak_svg(data):
    height = HEADER_TOP + CELL_HEIGHT + 20
    updated = utcnow().strftime("%Y-%m-%d")

    metrics = (
        ("Current Streak", data.get("current_streak", 0), "days", ACCENT),
        ("Longest Streak", data.get("longest_streak", 0), "days", ACCENT_STRONG),
        ("Total Contributions", data.get("total_contributions", 0), "", TEXT),
    )

    svg = card_open(
        CARD_WIDTH,
        height,
        "streak",
        "git log --since=1.year | wc -l",
        f"Updated {updated} UTC",
        f"Contribution streak for {data.get('username') or 'user'}",
    )

    for index, (label, value, unit, color) in enumerate(metrics):
        x = CARD_PADDING + index * (CELL_WIDTH + CELL_GAP)
        svg += metric_cell(x, HEADER_TOP, label, format_number(value), color, unit)

    return card_close(svg)


# ============================================================
# ACTIVITY CARD
# ============================================================

WEEKDAY_LABELS = {1: "Mon", 3: "Wed", 5: "Fri"}


def quantile_thresholds(counts):
    """
    Ambang batas intensitas berbasis kuartil dari kontribusi non-nol, supaya
    sebaran warna tetap informatif walau jumlah kontribusinya kecil.
    """
    non_zero = sorted(count for count in counts if count > 0)

    if not non_zero:
        return None

    length = len(non_zero)

    return (
        non_zero[length // 4],
        non_zero[length // 2],
        non_zero[(3 * length) // 4],
    )


def intensity_level(count, thresholds):
    if count <= 0 or not thresholds:
        return 0

    for level, threshold in enumerate(thresholds, start=1):
        if count <= threshold:
            return level

    return 4


def build_weeks(days_by_date, end_date, start_date):
    """
    Susun grid 53 kolom x 7 baris yang sejajar dengan hari Minggu, jadi baris
    ke-0 selalu Minggu dan label hari tidak pernah bergeser.
    """
    days_since_sunday = (end_date.weekday() + 1) % 7
    last_sunday = end_date - timedelta(days=days_since_sunday)
    first_sunday = last_sunday - timedelta(days=(ACTIVITY_COLUMNS - 1) * 7)

    weeks = []
    cursor = first_sunday

    while cursor <= last_sunday:
        week = []

        for offset in range(7):
            day = cursor + timedelta(days=offset)

            if day < start_date or day > end_date:
                week.append(None)
            else:
                week.append((day, days_by_date.get(day.isoformat(), 0)))

        weeks.append(week)
        cursor += timedelta(days=7)

    return weeks


def month_labels(weeks, minimum_gap=36):
    """
    Label bulan diletakkan pada kolom yang memuat tanggal 1, dan dilewati kalau
    terlalu rapat dengan label sebelumnya supaya tidak bertumpuk.
    """
    labels = []
    last_x = None

    for column, week in enumerate(weeks):
        first_of_month = None

        for entry in week:
            if entry and entry[0].day == 1:
                first_of_month = entry[0]
                break

        if first_of_month is None:
            continue

        x = ACTIVITY_LEFT + column * ACTIVITY_STEP

        if last_x is None or x - last_x >= minimum_gap:
            labels.append((x, first_of_month.strftime("%b")))
            last_x = x

    return labels


def generate_activity_svg(data):
    days = data.get("contribution_days") or []

    if not days:
        return generate_empty_activity_svg(data.get("username"))

    today = utcnow().date()
    start_date = today - timedelta(days=364)
    days_by_date = {entry["date"]: entry["count"] for entry in days}

    thresholds = quantile_thresholds(entry["count"] for entry in days)
    weeks = build_weeks(days_by_date, today, start_date)

    grid_height = 7 * ACTIVITY_STEP - ACTIVITY_GAP
    footer_y = ACTIVITY_TOP + grid_height + 22
    height = footer_y + 18

    total = data.get("total_contributions", 0)
    suffix = "" if total == 1 else "s"

    svg = card_open(
        CARD_WIDTH,
        height,
        "activity",
        "gh contribution calendar --last-year",
        f"{format_exact(total)} contribution{suffix} in the last year",
        f"Contribution activity for {data.get('username') or 'user'}",
    )

    for x, month in month_labels(weeks):
        svg += (
            f'  <text x="{x}" y="{HEADER_TOP - 2}" class="mono" font-size="9" '
            f'fill="{FAINT}">{escape(month)}</text>\n'
        )

    for row, label in WEEKDAY_LABELS.items():
        y = ACTIVITY_TOP + row * ACTIVITY_STEP + ACTIVITY_CELL - 2
        svg += (
            f'  <text x="{ACTIVITY_LEFT - 10}" y="{y}" text-anchor="end" '
            f'class="mono" font-size="9" fill="{FAINT}">{label}</text>\n'
        )

    for column, week in enumerate(weeks):
        for row, entry in enumerate(week):
            if entry is None:
                continue

            day, count = entry
            x = ACTIVITY_LEFT + column * ACTIVITY_STEP
            y = ACTIVITY_TOP + row * ACTIVITY_STEP
            level = intensity_level(count, thresholds)

            svg += (
                f'  <rect x="{x}" y="{y}" width="{ACTIVITY_CELL}" '
                f'height="{ACTIVITY_CELL}" rx="2" fill="{ACTIVITY_COLORS[level]}">'
            )

            if count:
                plural = "s" if count != 1 else ""
                svg += (
                    "<title>"
                    f"{count} contribution{plural} "
                    f"on {day.strftime('%b')} {day.day}, {day.year}"
                    "</title>"
                )

            svg += "</rect>\n"

    svg += (
        f'  <text x="{ACTIVITY_LEFT}" y="{footer_y}" class="mono" font-size="9" '
        f'fill="{FAINT}">Less</text>\n'
    )

    legend_x = ACTIVITY_LEFT + 34

    for level in range(5):
        svg += (
            f'  <rect x="{legend_x + level * 15}" y="{footer_y - 9}" '
            f'width="{ACTIVITY_CELL}" height="{ACTIVITY_CELL}" rx="2" '
            f'fill="{ACTIVITY_COLORS[level]}" />\n'
        )

    svg += (
        f'  <text x="{legend_x + 5 * 15 + 4}" y="{footer_y}" class="mono" '
        f'font-size="9" fill="{FAINT}">More</text>\n'
    )

    return card_close(svg)


def generate_empty_activity_svg(username):
    height = 150
    updated = utcnow().strftime("%Y-%m-%d")

    svg = card_open(
        CARD_WIDTH,
        height,
        "activity",
        "gh contribution calendar --last-year",
        f"Updated {updated} UTC",
        f"No contribution activity available for {username}",
    )

    svg += (
        f'  <text x="{CARD_WIDTH / 2:.0f}" y="{HEADER_TOP + 50}" '
        f'text-anchor="middle" class="mono" font-size="11.5" fill="{MUTED}">'
        "No contribution data available</text>\n"
    )

    return card_close(svg)


# ============================================================
# ENTRY POINT
# ============================================================

def save_svg(path, content):
    os.makedirs(os.path.dirname(path), exist_ok=True)

    with open(path, "w", encoding="utf-8") as file:
        file.write(content)

    print(f"Saved: {path}")


def main():
    print("Fetching GitHub data...")
    data = get_stats_data()

    print("Generating GitHub Statistics card...")
    save_svg(STATS_SVG, generate_stats_svg(data))

    print("Generating Contribution Streak card...")
    save_svg(STREAK_SVG, generate_streak_svg(data))

    print("Generating Contribution Activity card...")
    save_svg(ACTIVITY_SVG, generate_activity_svg(data))

    print("All charts generated successfully!")


if __name__ == "__main__":
    main()

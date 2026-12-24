"""Render profile totals. No network access or account credentials needed."""

from datetime import date
import json
import os
from pathlib import Path
import xml.etree.ElementTree as ET


# Stars are current totals for public, non-fork repositories owned by this user.
# Other measures are year-to-date. Commits use GitHub author search, while
# contributions use GitHub's own calendar and do not equal the sum of the rows.
ROWS = (
    ("stars", "Stars earned", "M10 1.8 12.6 7l5.8.8-4.2 4.1 1 5.8-5.2-2.8-5.2 2.8 1-5.8-4.2-4.1L7.4 7Z"),
    ("commits", "Commits", "M1 10h4m10 0h4M15 10a5 5 0 1 1-10 0 5 5 0 1 1 10 0Z"),
    ("prs", "Pull requests", "M5 7v6m2-8a2 2 0 1 1-4 0 2 2 0 1 1 4 0Zm0 10a2 2 0 1 1-4 0 2 2 0 1 1 4 0Zm10 0a2 2 0 1 1-4 0 2 2 0 1 1 4 0ZM15 13V8q0-3-3-3h-2m2-2-2 2 2 2"),
    ("issues", "Issues opened", "M18 10A8 8 0 1 1 2 10a8 8 0 1 1 16 0ZM10 6v4m0 3v.2"),
    ("repos", "Repos with commits", "M4 15V4q0-2 2-2h10v13H6a2 2 0 0 0 0 4h10M4 15v2M8 6h4"),
)


def render(data):
    fields = {"date", "contributions", *(row[0] for row in ROWS)}
    if not isinstance(data, dict) or set(data) != fields:
        raise ValueError("Expected exactly the profile metrics and date")
    day = date.fromisoformat(data["date"])
    for key in fields - {"date"}:
        if type(data[key]) is not int or not 0 <= data[key] <= 99_999_999:
            raise ValueError(f"Invalid count for {key}")
    if data["repos"] > data["commits"]:
        raise ValueError("More repositories than commits")
    stamp = day.isoformat()
    desc = ", ".join(f"{label}: {data[key]}" for key, label, _ in ROWS)
    parts = [f"""<svg xmlns="http://www.w3.org/2000/svg" width="486" height="178" viewBox="0 0 486 178" role="img" aria-labelledby="title desc">
  <title id="title">LinXi · GitHub · {stamp}</title>
  <desc id="desc">Current stars and {day.year} activity through {stamp}. {desc}. GitHub calendar contributions: {data['contributions']}.</desc>
  <style>
    text {{ font: 14px 'Segoe UI', Arial, sans-serif; fill: #424951 }}
    .icon {{ fill: none; stroke: #ac813c; stroke-width: 1.7; stroke-linejoin: round; stroke-linecap: round }}
    .count {{ text-anchor: end; font-weight: 600 }}
    .total {{ font-size: 34px; font-weight: 600 }}
    .note {{ font-size: 12px; fill: #606871 }}
    @media (prefers-color-scheme: dark) {{
      text {{ fill: #d1d7df }}
      .icon {{ stroke: #d4ae6a }}
      .note {{ fill: #aab4c1 }}
    }}
  </style>"""]
    for index, (key, label, path) in enumerate(ROWS):
        parts.append(f"""  <g transform="translate(12 {20 + index * 29})">
    <path class="icon" d="{path}"/>
    <text x="32" y="15">{label}</text>
    <text x="238" y="15" class="count">{data[key]:,}</text>
  </g>""")
    parts.append(f"""  <path d="M277 23V155" stroke="#bd9956" opacity=".38"/>
  <g text-anchor="middle" transform="translate(382 0)">
    <text y="43" class="note">{day.year} GitHub activity</text>
    <text y="84" class="total">{data['contributions']:,}</text>
    <text y="107">Contributions</text>
    <path d="M-22 123H22" stroke="#bd9956" stroke-width="1.6"/>
    <text y="146" class="note">As of {stamp}</text>
  </g>
</svg>
""")
    svg = "\n".join(parts)
    ET.fromstring(svg)
    return svg


if __name__ == "__main__":
    result = render(json.loads(os.environ["PROFILE_SNAPSHOT"]))
    target = Path(__file__).resolve().parents[1] / "assets" / "github-stats.svg"
    target.write_text(result, encoding="utf-8", newline="\n")

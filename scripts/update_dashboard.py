import re
import urllib.request
from pathlib import Path

DASHBOARD_URL = (
    "https://github-readme-insight-terminal-asci.vercel.app/svg/dashboard"
    "?user=diretrix-git&theme=windows"
)

BRAILLE_ART = """⣇⣿⠘⣿⣿⣿⡿⡿⣟⣟⢟⢟⢝⠵⡝⣿⡿⢂⣼⣿⣷⣌⠩⡫⡻⣝⠹⢿⣿⣷
⡆⣿⣆⠱⣝⡵⣝⢅⠙⣿⢕⢕⢕⢕⢝⣥⢒⠅⣿⣿⣿⡿⣳⣌⠪⡪⣡⢑⢝⣇
⡆⣿⣿⣦⠹⣳⣳⣕⢅⠈⢗⢕⢕⢕⢕⢕⢈⢆⠟⠋⠉⠁⠉⠉⠁⠈⠼⢐⢕⢽
⡗⢰⣶⣶⣦⣝⢝⢕⢕⠅⡆⢕⢕⢕⢕⢕⣴⠏⣠⡶⠛⡉⡉⡛⢶⣦⡀⠐⣕⢕
⡝⡄⢻⢟⣿⣿⣷⣕⣕⣅⣿⣔⣕⣵⣵⣿⣿⢠⣿⢠⣮⡈⣌⠨⠅⠹⣷⡀⢱⢕
⡝⡵⠟⠈⢀⣀⣀⡀⠉⢿⣿⣿⣿⣿⣿⣿⣿⣼⣿⢈⡋⠴⢿⡟⣡⡇⣿⡇⡀⢕
⡝⠁⣠⣾⠟⡉⡉⡉⠻⣦⣻⣿⣿⣿⣿⣿⣿⣿⣿⣧⠸⣿⣦⣥⣿⡇⡿⣰⢗⢄
⠁⢰⣿⡏⣴⣌⠈⣌⠡⠈⢻⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣬⣉⣉⣁⣄⢖⢕⢕⢕
⡀⢻⣿⡇⢙⠁⠴⢿⡟⣡⡆⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣷⣵⣵⣿
⡻⣄⣻⣿⣌⠘⢿⣷⣥⣿⠇⣿⣿⣿⣿⣿⣿⠛⠻⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿
⣷⢄⠻⣿⣟⠿⠦⠍⠉⣡⣾⣿⣿⣿⣿⣿⣿⢸⣿⣦⠙⣿⣿⣿⣿⣿⣿⣿⣿⠟
⡕⡑⣑⣈⣻⢗⢟⢞⢝⣻⣿⣿⣿⣿⣿⣿⣿⠸⣿⠿⠃⣿⣿⣿⣿⣿⣿⡿⠁⣠
⡝⡵⡈⢟⢕⢕⢕⢕⣵⣿⣿⣿⣿⣿⣿⣿⣿⣿⣶⣶⣿⣿⣿⣿⣿⠿⠋⣀⣈⠙
⡝⡵⡕⡀⠑⠳⠿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⠿⠛⢉⡠⡲⡫⡫⡪⡣""".strip().splitlines()

BIT_POS = [
    (0, 0, 0x01),
    (0, 1, 0x02),
    (0, 2, 0x04),
    (1, 0, 0x08),
    (1, 1, 0x10),
    (1, 2, 0x20),
    (0, 3, 0x40),
    (1, 3, 0x80),
]


def build_braille_group() -> str:
    start_x = 55.5
    start_y = 126.0
    pitch_x = 1.72
    pitch_y = 1.95
    dot_size = 1.28

    dots = []
    for row_idx, line in enumerate(BRAILLE_ART):
        for col_idx, ch in enumerate(line):
            code = ord(ch)
            if 0x2800 <= code <= 0x28FF:
                mask = code - 0x2800
                for dx, dy, bit in BIT_POS:
                    if mask & bit:
                        x = round(start_x + (col_idx * 2 + dx) * pitch_x, 2)
                        y = round(start_y + (row_idx * 4 + dy) * pitch_y, 2)
                        dots.append(
                            f'<rect x="{x}" y="{y}" width="{dot_size}" height="{dot_size}" rx="0.64"/>'
                        )
    return '<g class="p0" fill="#f5e1e6">\n' + "\n".join(dots) + "\n</g>"


def main() -> None:
    req = urllib.request.Request(
        DASHBOARD_URL,
        headers={"User-Agent": "diretrix-git-dashboard-updater"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        svg = resp.read().decode("utf-8")

    cat_patterns = [
        r"<text[^>]*>/\\_/\\</text>\n?",
        r"<text[^>]*>\( o\.o \)</text>\n?",
        r"<text[^>]*>&gt; \^ &lt;</text>\n?",
        r"<text[^>]*>/\|   \|\\</text>\n?",
        r"<text[^>]*>\(_\|   \|_\)</text>\n?",
        r"<text[^>]*>~ meow ~</text>\n?",
    ]
    for pat in cat_patterns:
        svg = re.sub(pat, "", svg)

    braille_group = build_braille_group()
    svg = svg.replace(
        '<g transform="translate(0 8.5)">',
        '<g transform="translate(0 8.5)">\n' + braille_group,
        1,
    )

    Path("dashboard.svg").write_text(svg, encoding="utf-8")


if __name__ == "__main__":
    main()

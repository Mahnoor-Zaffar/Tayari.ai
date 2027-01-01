"""Draws architecture-light.svg and architecture-dark.svg. Run: python assets/readme/architecture.py"""

from pathlib import Path

THEMES = {
    "light": {
        "ink": "#1f2328",
        "dim": "#59636e",
        "box": "#ffffff",
        "line": "#8c959f",
        "zone": "#f6f8fa",
        "edge": "#d1d9e0",
        "hot": "#4f46e5",
        "hotbox": "#eef2ff",
    },
    "dark": {
        "ink": "#f0f6fc",
        "dim": "#9198a1",
        "box": "#0d1117",
        "line": "#7d8590",
        "zone": "#151b23",
        "edge": "#3d444d",
        "hot": "#8b93ff",
        "hotbox": "#1c1f3d",
    },
}

# x, y, width, height, title, subtitle lines, on the interview-turn path
BOXES = [
    (
        30,
        95,
        170,
        324,
        "Browser",
        ["Next.js 15, React 19", "", "interview room", "code editor", "reports"],
        True,
    ),
    (330, 95, 150, 84, "Session socket", ["auth, owner check,", "10 messages/s"], True),
    (510, 95, 150, 84, "Session manager", ["state machine,", "in memory"], True),
    (690, 95, 150, 84, "Orchestrator", ["next question,", "token and cost caps"], True),
    (330, 215, 150, 84, "REST API", ["accounts, interviews,", "reports, code"], False),
    (
        510,
        215,
        150,
        84,
        "Evaluation jobs",
        ["APScheduler,", "retries, validation"],
        False,
    ),
    (690, 215, 150, 84, "Model gateway", ["model routing,", "usage records"], True),
    (330, 335, 150, 84, "Voice relay", ["speech to text,", "text to speech"], False),
    (690, 335, 150, 84, "Code judge", ["5 runs at a time,", "7 languages"], False),
    (
        970,
        215,
        200,
        84,
        "OpenAI / OpenRouter",
        ["interviewer and", "evaluator models"],
        True,
    ),
    (
        970,
        335,
        200,
        84,
        "Docker sandbox",
        ["no network, read-only,", "memory and process caps"],
        False,
    ),
    (970, 455, 200, 64, "Deepgram", ["live transcription"], False),
    (
        330,
        575,
        210,
        84,
        "PostgreSQL 17",
        ["records, session events,", "job queue, AI usage"],
        False,
    ),
    (560, 575, 140, 84, "Redis 7", ["revoked tokens,", "rate limits"], False),
    (720, 575, 150, 84, "Object storage", ["résumés and", "job descriptions"], False),
]

# points, on the interview-turn path, two-way, label, label position
ARROWS = [
    ([(200, 137), (330, 137)], True, True, "WebSocket", (256, 128)),
    ([(200, 257), (330, 257)], False, False, "HTTPS", (256, 248)),
    ([(200, 377), (330, 377)], False, True, "audio", (256, 368)),
    ([(480, 137), (510, 137)], True, False, "", None),
    ([(660, 137), (690, 137)], True, False, "", None),
    ([(765, 179), (765, 215)], True, False, "", None),
    ([(840, 257), (970, 257)], True, False, "", None),
    ([(585, 179), (585, 215)], False, False, "on finish", (620, 202)),
    ([(660, 257), (690, 257)], False, False, "", None),
    ([(405, 299), (405, 317), (765, 317), (765, 335)], False, False, "", None),
    ([(840, 377), (970, 377)], False, False, "", None),
    ([(405, 419), (405, 487), (970, 487)], False, True, "", None),
    ([(435, 520), (435, 575)], False, False, "", None),
    ([(630, 520), (630, 575)], False, False, "", None),
    ([(795, 520), (795, 575)], False, False, "", None),
]


def text(
    x: float, y: float, size: int, fill: str, content: str, extra: str = ""
) -> str:
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" {extra}>{content}</text>'


def rect(x: int, y: int, w: int, h: int, radius: int, fill: str, stroke: str) -> str:
    size = f'x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}"'
    return f'<rect {size} fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>'


def arrow(path: str, name: str, colour: str, width: float, both: bool = False) -> str:
    start = f' marker-start="url(#{name})"' if both else ""
    return f'<path d="{path}" fill="none" stroke="{colour}" stroke-width="{width}" marker-end="url(#{name})"{start}/>'


def marker(name: str, colour: str) -> str:
    box = 'viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7"'
    return f'<marker id="{name}" {box} orient="auto-start-reverse"><path d="M0 0L8 4L0 8z" fill="{colour}"/></marker>'


def draw(t: dict[str, str]) -> str:
    middle, bold = 'text-anchor="middle"', 'font-weight="600"'
    out = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 690" role="img"',
        " font-family=\"-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif\">",
        "<title>Tayari.ai architecture: a browser, one FastAPI process, its data stores and outside services</title>",
        f"<defs>{marker('normal', t['line'])}{marker('turn', t['hot'])}</defs>",
        rect(300, 36, 570, 484, 14, t["zone"], t["edge"]),
        text(324, 70, 17, t["ink"], "FastAPI, one process", bold),
        text(
            846, 70, 14, t["dim"], "live interviews stay in memory", 'text-anchor="end"'
        ),
    ]
    for points, hot, both, label, at in ARROWS:
        path = "M" + "L".join(f"{x} {y}" for x, y in points)
        name, colour, width = (
            ("turn", t["hot"], 2.5) if hot else ("normal", t["line"], 1.5)
        )
        out.append(arrow(path, name, colour, width, both))
        if at:
            out.append(text(*at, 13, t["dim"], label, middle))
    for x, y, w, h, title, lines, hot in BOXES:
        out.append(
            rect(
                x,
                y,
                w,
                h,
                9,
                *((t["hotbox"], t["hot"]) if hot else (t["box"], t["edge"])),
            )
        )
        centre, top = x + w / 2, y + h / 2 - len(lines) * 9 + 4
        out.append(text(centre, top, 16, t["ink"], title, f"{middle} {bold}"))
        out += [
            text(centre, top + 20 + i * 17, 13, t["dim"], line, middle)
            for i, line in enumerate(lines)
        ]
    out += [
        arrow("M30 630H62", "turn", t["hot"], 2.5),
        text(72, 635, 14, t["dim"], "one interview turn"),
        "</svg>",
    ]
    return "\n".join(out) + "\n"


for theme, colours in THEMES.items():
    Path(__file__).with_name(f"architecture-{theme}.svg").write_text(
        draw(colours), encoding="utf-8"
    )

"""Generate the profile README's SVG assets (light + dark) into ../assets.

Run:  uv run --no-project --with pillow python scripts/build_assets.py
(needs Pillow for text measurement and the macOS system fonts)

Every visual is a static, self-hosted SVG, so nothing on the profile depends
on a third-party stats service. Edit the DATA sections and re-run to update.

Layout and drawing code adapted from Sajjad P. Savoji's profile generator
(github.com/SajjadPSavoji/SajjadPSavoji, MIT licence, see LICENSE-build-assets).

Refresh the numbers with
  gh search prs --author Kirat0201 --merged --limit 200 --json repository
  gh api repos/OWNER/REPO --jq .stargazers_count
and count non-blank lines of tracked source files in a shallow clone.
"""
import re
from pathlib import Path
from html import escape
from PIL import ImageFont

OUT = Path(__file__).resolve().parent.parent / "assets"
OUT.mkdir(exist_ok=True)

SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', 'Noto Sans', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace"

THEMES = {
    "dark": dict(card="#151b23", card2="#10161e", border="#2a313c", text="#e6edf3", muted="#9198a1",
                 faint="#363d47", grid="#1f2630", chip="#1b2330", track="#262d37",
                 blue="#7aa2ff", teal="#3fd0c9", amber="#f2b552", coral="#ff8f7a",
                 green="#6fd08c",
                 b1="#6f97ff", b2="#93b2ff", b3="#b9cdff", b4="#dfe8ff", wash="#eef3ff"),
    "light": dict(card="#f6f8fa", card2="#ffffff", border="#d1d9e0", text="#1f2328", muted="#59636e",
                  faint="#c8d1da", grid="#e3e8ee", chip="#ffffff", track="#e3e8ee",
                  blue="#3657d6", teal="#0b8a83", amber="#b26a00", coral="#c4472f",
                  green="#2c8a4b",
                  b1="#2f54d1", b2="#5677e0", b3="#87a0ec", b4="#b3c4f4", wash="#e9effd"),
}

# ---------------------------------------------------------------- helpers
_FONTS = {}


def tw(text, size, bold=False, mono=False):
    """Approximate rendered width; padded so wider fonts (Segoe UI) still fit."""
    key = (size, bold, mono)
    if key not in _FONTS:
        if mono:
            _FONTS[key] = ImageFont.truetype("/System/Library/Fonts/Menlo.ttc", size * 4)
        else:
            _FONTS[key] = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", size * 4, index=1 if bold else 0)
    return _FONTS[key].getlength(text) / 4 * (1.0 if mono else 1.06)


def wrap(text, size, width, bold=False):
    lines, cur = [], ""
    for word in text.split():
        trial = f"{cur} {word}".strip()
        if tw(trial, size, bold) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    lines.append(cur)
    return lines


def svg(w, h, body, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-label="{escape(title)}"><title>{escape(title)}</title>{body}</svg>\n')


def t(x, y, s, size, fill, weight=400, mono=False, anchor="start", ls=None):
    fam = MONO if mono else SANS
    lsp = f' letter-spacing="{ls}"' if ls is not None else ""
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-family="{fam}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill}" text-anchor="{anchor}"{lsp}>{escape(s)}</text>')


RADIUS = 12  # one radius for every card, tile and panel


def tchip(x, y, label, c, hue, size=12, h=25):
    """The one chip style: neutral fill, outline tinted with the hue, text in the text colour."""
    w = tw(label, size) + 20
    s = (f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="{h}" rx="{h/2}" fill="{c["chip"]}" '
         f'stroke="{c[hue]}" stroke-opacity="0.5"/>'
         + t(x + w / 2, y + h / 2 + size * 0.36, label, size, c["text"], 500, anchor="middle"))
    return s, w


def write(name, theme, content):
    (OUT / f"{name}-{theme}.svg").write_text(content)


# ================================================================ DATA
NAME = "Harkirat Singh"
KICKER = "CS UNDERGRAD  ·  THAPAR UNIVERSITY, INDIA"
ROLE = "I build AI agents and MCP servers"
BANNER_TEXT = ("Mostly the plumbing agents need: MCP servers that research with citations, "
               "local-first assistants, and fixes merged into Claude-Mem and T3 Code.")
BANNER_CHIPS = [("MCP servers", "blue"), ("AI agents", "green"), ("Open source", "teal"),
                ("TypeScript", "coral"), ("Python", "amber"), ("Security tooling", "blue")]
# the loop the banner network animates: how an agent answers with evidence
BANNER_FLOW = ["ask", "route", "tool", "cite"]
BANNER_LOOP = "review"

HIGHLIGHTS = [
    ("55", "amber", "PRs merged into other people's repos",
     "44 into Claude-Mem, 7 into Stocky and 4 into T3 Code."),
    ("121k", "blue", "stars on Claude-Mem",
     "The agent-memory project where most of my fixes landed: search, file history, Gemini hooks."),
    ("36", "coral", "MCP tools in INDUSS",
     "Company research from public filings, with validation, citations and valuation."),
    ("8.44", "teal", "CGPA at Thapar",
     "B.E. Computer Science, Thapar Institute of Engineering and Technology, class of 2027."),
]

# (key, name, kicker, owner, description, visual, language, footer facts)
PROJECTS = [
    ("induss", "INDUSS Research MCP", "MCP · RESEARCH AGENT", "Kirat0201",
     "An MCP research backend: the LLM reasons, the server fetches, validates, cites and "
     "calculates.",
     ("flow", "ONE RESEARCH CALL",
      [("Route", "pick source"), ("Extract", "filings"), ("Validate", "figures"), ("Cite", "report")], None),
     "TypeScript", ["17.8k lines", "36 tools"]),
    ("sshsentry", "SSHSentry", "SECURITY · LOG ANALYSIS", "Kirat0201",
     "Finds SSH brute-force attempts in Linux auth logs and exports the threats as CSV or JSON.",
     ("terminal", "zsh",
      [("python generate_test_logs.py", "sample log"), ("python ssh_sentry.py --file auth.log", "flag IPs"),
       ("python ssh_sentry.py ... --output both", "csv + json")]),
     "Python", ["878 lines", "stdlib only", "Apache-2.0"]),
    ("mathdotconnect", "MathDotConnect", "LEARNING TOOLS · WEB", "Kirat0201",
     "An equation explorer with the story behind each formula, a live unit circle and a personal "
     "notebook.",
     ("flow", "ONE VISIT",
      [("Search", "8 equations"), ("Explore", "unit circle"), ("Save", "favorites"), ("Export", "JSON")], None),
     "JavaScript", ["2.4k lines", "no deps"]),
    ("upstream", "Upstream fixes", "OPEN SOURCE · MERGED PRS", "upstream",
     "Bugs fixed and features added in tools I use every day, each landed as a reviewed PR.",
     ("bars", "MERGED PULL REQUESTS",
      [("claude-mem", 44, ""), ("stocky", 7, ""), ("t3code", 4, "")], 50),
     "TypeScript", ["55 merged PRs"]),
]
LANG_DOT = {"Python": "#3572A5", "TypeScript": "#3178c6", "JavaScript": "#f1e05a"}  # GitHub's colours

EXPERIENCE = [
    ("Oct 2026 – now", "Wajo.ai", "Fellow", "green",
     "Run Fo's MCP-connected agent workflows end to end and send structured product feedback to "
     "Wajo's founding team.", "agent workflows"),
    ("Jan – Mar 2026", "crumbles.dev", "Software Development Intern", "coral",
     "Built a Python MCP agent for incident-response knowledge and wired the OpenAI API into JIRA "
     "for structured incident summaries.", "MCP · OpenAI · JIRA"),
    ("2023 – 2024", "GDSC Thapar", "Technical Core", "teal",
     "Built and maintained the society's websites and reusable components with the technical team.",
     "web team"),
]

STACK = [
    ("Languages", "blue", ["TypeScript", "JavaScript", "Python", "Java", "C++", "SQL"]),
    ("Web", "green", ["React", "Next.js", "HTML", "CSS", "Responsive UI"]),
    ("Backend & APIs", "coral", ["Node.js", "Express", "REST", "MCP", "OAuth", "Gmail API", "Slack API"]),
    ("Data", "amber", ["PostgreSQL", "SQLite", "MongoDB", "Redis", "BullMQ"]),
    ("Tools", "teal", ["Git", "GitHub", "Claude Code", "Codex", "OpenAI API"]),
]

# (index, repo, stars label, merged PRs, what I did there, hue)
OSS_TOP = [
    (1, "thedotmack/claude-mem", "121k", 44,
     "Memory, search and file-history fixes, Gemini CLI hooks, and verified memory examples.", "blue"),
    (2, "pingdotgg/t3code", "86k", 4,
     "Git safety (no silent detached HEAD), symlinked commits, preview tab cleanup.", "coral"),
]

# (file, label, icon file or None, how to colour it)
LINKS = [
    ("linkedin", "LinkedIn", "linkedin", None),
    ("leetcode", "LeetCode", "leetcode", "ink"),
    ("portfolio", "Portfolio", "github", "ink"),
]


# ================================================================ DRAWING
def banner(c, theme):
    W, H = 880, 320
    hues = ["blue", "teal", "coral", "amber"]
    b = [f'<defs>'
         f'<linearGradient id="bgg" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{c["card"]}"/>'
         f'<stop offset="1" stop-color="{c["card2"]}"/></linearGradient>'
         f'<radialGradient id="glow" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="{c["blue"]}" '
         f'stop-opacity="{0.16 if theme == "dark" else 0.08}"/><stop offset="1" stop-color="{c["blue"]}" '
         f'stop-opacity="0"/></radialGradient>'
         f'<clipPath id="clip"><rect x="1" y="1" width="{W-2}" height="{H-2}" rx="{RADIUS}"/></clipPath>'
         f'</defs>',
         f'<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="{RADIUS}" fill="url(#bgg)" stroke="{c["border"]}"/>',
         f'<g clip-path="url(#clip)">']
    for gx in range(580, W, 22):
        for gy in range(22, H, 22):
            b.append(f'<circle cx="{gx}" cy="{gy}" r="1.2" fill="{c["grid"]}"/>')
    b.append(f'<circle cx="725" cy="150" r="170" fill="url(#glow)"/>')
    layers = [[88, 133, 178], [66, 110, 156, 200], [66, 110, 156, 200], [110, 156]]
    xs = [622, 692, 762, 832]
    nodes = [[(xs[i], y) for y in ys] for i, ys in enumerate(layers)]
    for i in range(len(nodes) - 1):
        for (x1, y1) in nodes[i]:
            for (x2, y2) in nodes[i + 1]:
                b.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c["faint"]}" stroke-width="1"/>')
    routes = [[(0, 0), (1, 1), (2, 2), (3, 1)], [(0, 2), (1, 3), (2, 1), (3, 0)], [(0, 1), (1, 0), (2, 3), (3, 1)]]
    for k, r in enumerate(routes):
        pts = [nodes[l][n] for l, n in r]
        d = "M" + " L".join(f"{x},{y}" for x, y in pts)
        hue = ["blue", "coral", "amber"][k]
        b.append(f'<path d="{d}" fill="none" stroke="{c[hue]}" stroke-width="1.6" opacity="0.5"/>')
        dur = 3.2 + k * 0.7
        b.append(f'<circle r="3.2" fill="{c[hue]}"><animateMotion dur="{dur}s" repeatCount="indefinite" '
                 f'begin="{k * 0.9}s" path="{d}"/><animate attributeName="opacity" values="0;1;1;0" '
                 f'dur="{dur}s" begin="{k * 0.9}s" repeatCount="indefinite"/></circle>')
    for li, layer in enumerate(nodes):
        hue = hues[li]
        for ni, (x, y) in enumerate(layer):
            b.append(f'<circle cx="{x}" cy="{y}" r="7" fill="{c["card"]}" stroke="{c[hue]}" stroke-width="1.8"/>')
            b.append(f'<circle cx="{x}" cy="{y}" r="2.6" fill="{c[hue]}"><animate attributeName="opacity" '
                     f'values="0.35;1;0.35" dur="3s" begin="{(li * 0.45 + ni * 0.2) % 3:.2f}s" '
                     f'repeatCount="indefinite"/></circle>')
    for li, lab in enumerate(BANNER_FLOW):
        b.append(t(xs[li], 236, lab, 11.5, c[hues[li]], 600, True, "middle"))
    for li in range(3):
        b.append(t((xs[li] + xs[li + 1]) / 2, 236, "→", 11.5, c["muted"], 400, True, "middle"))
    y0, yb = 246, 266
    b.append(f'<path d="M{xs[3]},{y0} V{yb} H{xs[0]} V{y0 + 2}" fill="none" stroke="{c["muted"]}" '
             f'stroke-width="0.6" stroke-linejoin="round"/>')
    b.append(f'<path d="M{xs[0] - 3},{y0 + 6} L{xs[0]},{y0 + 2} L{xs[0] + 3},{y0 + 6}" fill="none" '
             f'stroke="{c["muted"]}" stroke-width="0.6" stroke-linecap="round" stroke-linejoin="round"/>')
    b.append(t((xs[0] + xs[3]) / 2, yb + 16, BANNER_LOOP, 11.5, c["muted"], 600, True, "middle"))
    b.append('</g>')
    x0 = 44
    b.append(f'<rect x="{x0}" y="38" width="8" height="8" rx="2" fill="{c["b1"]}"/>')
    b.append(t(x0 + 16, 46, KICKER, 12, c["muted"], 600, True, ls=1.1))
    b.append(t(x0 - 2, 94, NAME, 40, c["text"], 700, ls=-0.6))
    b.append(t(x0, 126, ROLE, 18, c["blue"], 600))
    lines = wrap(BANNER_TEXT, 15, 490)
    assert len(lines) <= 3, lines
    for i, line in enumerate(lines):
        b.append(t(x0, 160 + i * 22, line, 15, c["muted"]))
    x, y = x0, 160 + len(lines) * 22 + 6
    for i, (lab, hue) in enumerate(BANNER_CHIPS):
        if i == 3:  # two even rows of three
            x, y = x0, y + 34
        s, w = tchip(x, y, lab, c, hue, size=12, h=26)
        b.append(s)
        x += w + 8
        assert x < 580, lab
    assert y + 26 < H - 14, f"banner chips overflow: {y}"
    write("banner", theme, svg(W, H, "".join(b), f"{NAME}. {ROLE}. " + BANNER_TEXT))


def highlights(c, theme):
    W, H, gap = 880, 180, 12
    tw_ = (W - gap * 3) / 4
    b = []
    for i, (num, hue, head, body) in enumerate(HIGHLIGHTS):
        x = i * (tw_ + gap)
        b.append(f'<rect x="{x + 0.5}" y="0.5" width="{tw_ - 1}" height="{H - 1}" rx="{RADIUS}" fill="{c["card"]}" '
                 f'stroke="{c["border"]}"/>')
        b.append(f'<rect x="{x + 18}" y="18" width="24" height="3" rx="1.5" fill="{c[hue]}"/>')
        b.append(t(x + 18, 56, num, 30, c[hue], 700, ls=-0.5))
        hl = wrap(head, 13, tw_ - 34, bold=True)
        for j, line in enumerate(hl):
            b.append(t(x + 18, 80 + j * 17, line, 13, c["text"], 700))
        y0 = 80 + len(hl) * 17 + 4
        bl = wrap(body, 12, tw_ - 34)
        assert y0 + (len(bl) - 1) * 16 < H - 14, (head, bl)
        for j, line in enumerate(bl):
            b.append(t(x + 18, y0 + j * 16, line, 12, c["muted"]))
    write("highlights", theme, svg(W, H, "".join(b), "Highlights. " + " ".join(
        f"{n} {h}: {d}" for n, _, h, d in HIGHLIGHTS)))


def viz_panel(c, x, y, w, h, spec):
    """The inset panel holding a card's visual: one box inside the card, never deeper."""
    kind, title = spec[0], spec[1]
    b = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{c["card2"]}" stroke="{c["border"]}"/>']
    px, pw = x + 14, w - 28
    if kind != "terminal":
        b.append(t(px, y + 20, title, 10, c["muted"], 600, True, ls=0.6))
    if kind == "bars":
        rows, scale = spec[2], spec[3]
        top, bottom = y + 32, y + h - 10
        rh = (bottom - top) / len(rows)
        lab_w = max(tw(r[0], 10.5, mono=True) for r in rows) + 12
        track_w = pw - lab_w - 40
        best = max(r[1] for r in rows)
        for i, (lab, v, _) in enumerate(rows):
            cy = top + rh * i + rh / 2
            bh = min(8, rh * 0.45)
            b.append(t(px, cy + 3.6, lab, 10.5, c["text"], 500, True))
            b.append(f'<rect x="{px + lab_w:.1f}" y="{cy - bh/2:.1f}" width="{track_w:.1f}" height="{bh:.1f}" '
                     f'rx="{bh/2:.1f}" fill="{c["track"]}"/>')
            fill = c["b1"] if v == best else c["b3"]
            b.append(f'<rect x="{px + lab_w:.1f}" y="{cy - bh/2:.1f}" width="{track_w * v / scale:.1f}" '
                     f'height="{bh:.1f}" rx="{bh/2:.1f}" fill="{fill}"/>')
            val = f"{v}" if isinstance(v, int) else f"{v:.1f}"
            b.append(t(px + pw, cy + 3.8, val, 11, c["text"], 700, anchor="end"))
    elif kind == "flow":
        steps, loop = spec[2], spec[3]
        n, gap = len(steps), 14
        nw = (pw - gap * (n - 1)) / n
        nh = 46
        ny = y + 36 if loop else y + 28 + (h - 28 - nh) / 2
        for i, (name, sub) in enumerate(steps):
            nx = px + i * (nw + gap)
            last = i == n - 1
            b.append(f'<rect x="{nx:.1f}" y="{ny}" width="{nw:.1f}" height="{nh}" rx="8" fill="{c["card"]}" '
                     f'stroke="{c["b1"] if last else c["border"]}"/>')
            b.append(t(nx + nw / 2, ny + 20, name, 11.5, c["text"], 700, anchor="middle"))
            assert tw(sub, 9.5, mono=True) < nw - 6, sub
            b.append(t(nx + nw / 2, ny + 35, sub, 9.5, c["muted"], 400, True, "middle"))
            if not last:
                ax = nx + nw + 3
                b.append(f'<path d="M{ax:.1f},{ny + nh/2} h{gap - 8}" stroke="{c["b2"]}" stroke-width="1.5"/>'
                         f'<path d="M{ax + gap - 9:.1f},{ny + nh/2 - 3.5} l4,3.5 l-4,3.5" fill="none" '
                         f'stroke="{c["b2"]}" stroke-width="1.5"/>')
        if loop:  # optional dashed loop from the last step back to the second
            x2 = px + 1 * (nw + gap) + nw / 2
            x4 = px + 3 * (nw + gap) + nw / 2
            ly = ny + nh + 12
            b.append(f'<path d="M{x4:.1f},{ny + nh} V{ly} H{x2:.1f} V{ny + nh + 4}" fill="none" '
                     f'stroke="{c["b2"]}" stroke-width="1.5" stroke-dasharray="3 3"/>')
            b.append(t((x2 + x4) / 2, ly - 3, loop, 9.5, c["muted"], 400, True, "middle"))
    elif kind == "terminal":
        lines = spec[2]
        for k in range(3):
            b.append(f'<circle cx="{px + 4 + k * 13}" cy="{y + 15}" r="4" fill="{c["faint"]}"/>')
        b.append(t(x + w / 2, y + 19, title, 10, c["muted"], 500, True, "middle"))
        b.append(f'<line x1="{x}" y1="{y + 27}" x2="{x + w}" y2="{y + 27}" stroke="{c["border"]}"/>')
        rh = (h - 36) / len(lines)
        for i, (cmd, note) in enumerate(lines):
            ly = y + 27 + rh * i + rh / 2 + 4
            b.append(t(px, ly, "$", 11, c["b1"], 700, True))
            b.append(t(px + 14, ly, cmd, 11, c["text"], 500, True))
            b.append(t(px + pw, ly, f"# {note}", 10.5, c["muted"], 400, True, "end"))
            assert tw(cmd, 11, mono=True) + tw(f"# {note}", 10.5, mono=True) + 24 < pw, cmd
    return "".join(b)


def card(c, theme, key, name, kicker, owner, desc, spec, lang, facts):
    W, H = 432, 292
    b = [f'<defs><clipPath id="cc"><rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="{RADIUS}"/></clipPath>'
         f'<linearGradient id="tb" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{c["b1"]}"/>'
         f'<stop offset="1" stop-color="{c["wash"]}"/></linearGradient></defs>',
         f'<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="{RADIUS}" fill="{c["card"]}" stroke="{c["border"]}"/>',
         f'<rect x="0" y="0" width="{W}" height="4" fill="url(#tb)" clip-path="url(#cc)"/>']
    b.append(t(22, 34, kicker, 11, c["b1"], 700, True, ls=0.8))
    b.append(t(W - 22, 34, owner, 11, c["muted"], 400, True, "end"))
    b.append(t(22, 66, name, 22, c["text"], 700, ls=-0.3))
    lines = wrap(desc, 13.5, W - 44)
    assert len(lines) <= 2, (name, lines)
    for i, line in enumerate(lines):
        b.append(t(22, 92 + i * 19, line, 13.5, c["muted"]))
    b.append(viz_panel(c, 22, 128, W - 44, 118, spec))
    fy = H - 20
    b.append(f'<circle cx="26" cy="{fy - 4}" r="4.5" fill="{LANG_DOT[lang]}"/>')
    b.append(t(36, fy, lang, 12, c["muted"]))
    b.append(t(W - 22, fy, "  ·  ".join(facts), 12, c["text"], 600, anchor="end"))
    write(f"card-{key}", theme, svg(W, H, "".join(b), f"{name}: {desc} ({', '.join(facts)})"))


def timeline(c, theme):
    W, row = 880, 84
    H = 24 + row * len(EXPERIENCE)
    lx = 150
    b = [f'<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="{RADIUS}" fill="{c["card"]}" stroke="{c["border"]}"/>']
    for i in range(len(EXPERIENCE) - 1):
        y1, y2 = 40 + i * row, 40 + (i + 1) * row
        b.append(f'<line x1="{lx}" y1="{y1}" x2="{lx}" y2="{y2}" stroke="{c[EXPERIENCE[i + 1][3]]}" '
                 f'stroke-width="2" opacity="0.55"/>')
    for i, (when, org, role, hue, desc, hl) in enumerate(EXPERIENCE):
        y = 40 + i * row
        b.append(t(lx - 22, y + 5, when, 12, c["muted"], 500, True, "end"))
        assert tw(when, 12, mono=True) < lx - 34, when
        if i == 0:
            b.append(f'<circle cx="{lx}" cy="{y}" r="11" fill="{c[hue]}" opacity="0.2">'
                     f'<animate attributeName="r" values="7;13;7" dur="2.6s" repeatCount="indefinite"/></circle>')
        b.append(f'<circle cx="{lx}" cy="{y}" r="6" fill="{c["card"]}" stroke="{c[hue]}" stroke-width="2.4"/>')
        b.append(f'<text x="{lx + 24}" y="{y + 6}" font-family="{SANS}" font-size="17" fill="{c["text"]}">'
                 f'<tspan font-weight="700">{escape(org)}</tspan>'
                 f'<tspan fill="{c["muted"]}" font-weight="400">  ·  {escape(role)}</tspan></text>')
        s, w = tchip(0, 0, hl, c, hue, size=11.5, h=24)
        b.append(f'<g transform="translate({W - 24 - w:.1f},{y - 12})">{s}</g>')
        assert lx + 24 + tw(org, 17, True) + tw(f"  ·  {role}", 17) < W - 30 - w, org
        lines = wrap(desc, 13, W - lx - 24 - 30)
        assert len(lines) <= 2, (org, lines)
        for j, line in enumerate(lines):
            b.append(t(lx + 24, y + 28 + j * 18, line, 13, c["muted"]))
    write("experience", theme, svg(W, H, "".join(b), "Experience: " + ", ".join(
        f"{r} at {o} ({w})" for w, o, r, *_ in EXPERIENCE)))


def toolbox(c, theme):
    W, row = 880, 44
    H = 28 + row * len(STACK)
    b = [f'<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="{RADIUS}" fill="{c["card"]}" stroke="{c["border"]}"/>']
    for i, (cat, hue, items) in enumerate(STACK):
        y = 20 + i * row
        b.append(f'<rect x="26" y="{y + 5}" width="4" height="15" rx="2" fill="{c[hue]}"/>')
        b.append(t(42, y + 16.5, cat, 13, c["text"], 600))
        x = 190
        for it in items:
            s_, w = tchip(x, y, it, c, hue)
            b.append(s_)
            x += w + 8
        assert x < W - 16, (cat, x)
    write("toolbox", theme, svg(W, H, "".join(b), "Toolbox: " + "; ".join(
        f"{k}: {', '.join(v)}" for k, _, v in STACK)))


def oss_row(c, theme, idx, repo, stars, prs, blurb, hue):
    """One wide row per upstream project: repo, stars, merged-PR count, what I did."""
    W, H = 880, 76
    b = [f'<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="{RADIUS}" fill="{c["card"]}" stroke="{c["border"]}"/>',
         f'<rect x="22" y="22" width="4" height="32" rx="2" fill="{c[hue]}"/>']
    b.append(t(40, 34, repo, 16, c["text"], 700))
    b.append(t(40 + tw(repo, 16, True) + 12, 34, f"★ {stars}", 13, c["amber"], 600))
    b.append(t(40, 56, blurb, 13, c["muted"]))
    s, w = tchip(0, 0, f"{prs} merged PR{'s' if prs != 1 else ''}", c, hue, size=12, h=26)
    b.append(f'<g transform="translate({W - 24 - w:.1f},{H / 2 - 13})">{s}</g>')
    assert 40 + tw(blurb, 13) < W - 40 - w, repo
    write(f"oss-top-{idx}", theme, svg(W, H, "".join(b), f"{repo}: {stars} stars, {prs} merged PRs. {blurb}"))


def icon(name, x, y, size, c, tone):
    src = (OUT / "icons" / f"{name}.svg").read_text()
    vb = re.search(r'viewBox="([^"]+)"', src).group(1)
    inner = re.sub(r"^<svg[^>]*>|</svg>\s*$", "", src.strip())
    inner = re.sub(r"<title>.*?</title>", "", inner)
    if tone == "ink":
        # a black mark takes the text colour, so it reads on both themes
        inner = re.sub(r'fill="#0{3}(0{3})?"', f'fill="{c["text"]}"', inner)
        inner = f'<g fill="{c["text"]}">{inner}</g>'
    colour = f' color="{c[tone]}"' if tone in ("blue", "teal", "amber", "coral", "green") else ""
    return (f'<svg x="{x}" y="{y}" width="{size}" height="{size}" viewBox="{vb}"{colour} '
            f'preserveAspectRatio="xMidYMid meet">{inner}</svg>')


def link_button(c, theme, key, label, ic, tone):
    H, pad, isz, gap = 34, 13, 16, 8
    lw = tw(label, 13, True)
    W = round(pad + isz + gap + lw + pad)
    b = [f'<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="8" fill="{c["card"]}" stroke="{c["border"]}"/>']
    b.append(icon(ic, pad, (H - isz) / 2, isz, c, tone))
    b.append(t(pad + isz + gap, H / 2 + 4.6, label, 13, c["text"], 600))
    write(f"link-{key}", theme, svg(W, H, "".join(b), label))


for theme, c in THEMES.items():
    for l in LINKS:
        link_button(c, theme, *l)
    banner(c, theme)
    highlights(c, theme)
    for p in PROJECTS:
        card(c, theme, *p)
    timeline(c, theme)
    toolbox(c, theme)
    for o in OSS_TOP:
        oss_row(c, theme, *o)
print("wrote", len(list(OUT.glob("*.svg"))), "svgs to", OUT)

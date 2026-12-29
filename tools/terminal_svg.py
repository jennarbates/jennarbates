"""Draw the profile header as an SVG of Jenna's terminal: Ghostty with Gruvbox Dark Hard, the IBM 3270
font (embedded), her Starship prompt, a short note about her printed by `cat about.txt`, and her
projects listed by `ls`.

The terminal is cut into strips, one per project row and one each above and below them, so each
project row can be a link: GitHub can't link part of an image. The script writes the strips to
terminal/ and the README that stacks them.

Usage: python tools/terminal_svg.py

The font is IBM 3270 from https://github.com/rbanffy/3270font (release v3.0.1), under the license in
tools/LICENSE-3270.txt.
"""
import base64
import html
from pathlib import Path
from typing import List, Optional, Tuple

# Gruvbox Dark Hard, from her Ghostty config.
BACKGROUND = "#1d2021"
FOREGROUND = "#ebdbb2"
GRAY = "#928374"
YELLOW = "#fabd2f"
GREEN = "#b8bb26"
BLUE = "#83a598"  # Gruvbox's bright blue, the color ls gives folders.

FONT_SIZE = 19
# 3270-Regular advances every glyph 1080 units of a 2000-unit em.
CHARACTER_WIDTH = FONT_SIZE * 1080 / 2000
LINE_HEIGHT = 25
PADDING = 28
CORNER_RADIUS = 16
PROFILE = "https://github.com/jennarbates/"
REPO = Path(__file__).resolve().parent.parent
COLUMNS = 92
TEXT_COLUMNS = 84  # Where the note wraps; shorter than the window, for reading.

# The note, one string per paragraph. Text between *asterisks* is highlighted in yellow.
NOTE = [
    "*hi, i'm Jenna!*",
    "right now i'm really into managing a bunch of *layers of AI agents*. i have one chat that keeps track "
    "of all my other chats, i use Claude for the stuff that actually needs a big model, and everything "
    "else goes to *small local models that i own and tune myself*. sometimes i have Claude act as an "
    "orchestrator for all of my local models. i'm a pretty firm believer that people should have a bunch "
    "of *small models that are really good at their one thing*, instead of relying on one company's giant "
    "model to be okay at everything. it's way cheaper too!",
    "the *interdisciplinary side of computer science* is a big deal to me. i think it's "
    "super important to get people from many different academic and life backgrounds to participate in "
    "tech and give their input and put in their creativity. at the *makerspace* i work at, i try really "
    "hard to have a bunch of *multidisciplinary workshops and talks* and have people get involved in tech "
    "from many different majors and colleges. i believe that as a makerspace we shouldn't try to compete "
    "with the tech focused universities that spend billions and billions of dollars on their makerspaces "
    "because we just don't have that ability, but that we should be focusing on the fact that we are a "
    "really good public school that has a lot of really good programs in all kinds of fields. i want to "
    "hone in on that and really use it to our advantage.",
    "if you're scared about AI and the job market, remember, the market is *way bigger than the "
    "standard tech stuff*.",
]

PROJECTS = [
    ("Orchestration/", "how i manage all my layers of AI agents"),
    ("StratigraphyGenerator/", "drawings of trench walls turned into 3D geological models"),
    ("GoalManagement/", "a daily workbook that adapts to the day"),
    ("parlaplay/", "language games in Italian and Chinese"),
    ("Presentations/", "slide decks"),
    ("dotfiles/", "this terminal: Ghostty, Starship, Neovim, Gruvbox, IBM 3270"),
]
# Visitors get a 404 from a private repository, so these rows aren't links.
PRIVATE_REPOS = {"Orchestration", "GoalManagement", "Presentations"}
NAME_COLUMNS = 25  # Where the descriptions start, past the longest folder name.

# A line is a list of (column, text, color, bold).
Segment = Tuple[int, str, str, bool]


def prompt(directory: str, branch: Optional[str], command: str) -> List[List[Segment]]:
    """Her Starship prompt: three lines in box-drawing characters, the success block on the right."""
    middle: List[Segment] = [(0, "│", GRAY, True), (2, f"[ {directory} ]", YELLOW, True)]
    if branch:
        column = 2 + len(directory) + 4
        middle += [(column, " via ", FOREGROUND, False), (column + 5, f"GIT: {branch}", GREEN, True)]
    last: List[Segment] = [(0, "└─>", GRAY, True), (COLUMNS - 2, "█", GREEN, True)]
    if command:
        last.insert(1, (4, command, FOREGROUND, False))
    return [[(0, "┌───────────────────", GRAY, True)], middle, last]


def wrapped(paragraph: str) -> List[List[Segment]]:
    """Word-wrap a paragraph at TEXT_COLUMNS, keeping each word's color: yellow and bold between
    *asterisks*, the normal text color elsewhere."""
    parts = paragraph.split("*")
    assert len(parts) % 2 == 1, f"Unpaired * in: {paragraph}"
    # Splitting on * puts the highlighted parts at the odd indexes.
    runs = [(text, YELLOW, True) if index % 2 else (text, FOREGROUND, False) for index, text in enumerate(parts)]
    words = [(word, color, bold) for text, color, bold in runs for word in text.split(" ") if word]
    lines: List[List[Segment]] = [[]]
    column = 0
    for word, color, bold in words:
        # Punctuation glued to a highlighted word (like the "." after a run) needs no space before it.
        gap = 0 if column == 0 or word[0] in ".,;:" else 1
        # Punctuation glued to the word before stays on its line; the window has room past TEXT_COLUMNS.
        if gap and column + gap + len(word) > TEXT_COLUMNS:
            lines.append([])
            column, gap = 0, 0
        lines[-1].append((column + gap, word, color, bold))
        column += gap + len(word)
    return lines


def main() -> None:
    """Write the strips to terminal/ and the README that stacks them, each project strip linked to its repo."""
    lines = prompt("~", None, "cat about.txt") + [[]]
    for paragraph in NOTE:
        lines += wrapped(paragraph) + [[]]
    lines += prompt("~/projects", None, "ls") + [[]]
    first_project = len(lines)
    lines += [[(0, name, BLUE, True), (NAME_COLUMNS, description, FOREGROUND, False)]
              for name, description in PROJECTS]
    bottom_lines = [[]] + prompt("~/Orchestration", "main", "")

    font = base64.b64encode((REPO / "tools" / "3270-Regular.woff").read_bytes()).decode()
    license_text = (REPO / "tools" / "LICENSE-3270.txt").read_text(encoding="utf-8").replace("--", "- -")
    folder = REPO / "terminal"
    folder.mkdir(exist_ok=True)

    def write(name: str, strip_lines: List[List[Segment]], top: bool, bottom: bool, cursor_line: Optional[int]) -> str:
        """Write one strip, padded and rounded only on the terminal's outer edges, and return its path."""
        with open(folder / name, "w", encoding="utf-8", newline="\n") as file:
            file.write(strip(strip_lines, top, bottom, cursor_line, font, license_text))
        return f"terminal/{name}"

    # GitHub keeps the align attribute. align="left" floats each strip, so the strips stack flush instead of
    # sitting on lines of text, which leave a gap under each one. GitHub's page styles clear the floats after.
    rows = [f'<img src="{write("top.svg", lines[:first_project], True, False, None)}" width="100%" align="left" '
            f'alt="{html.escape(alt_text(), quote=True)}">']
    for (name, description), line in zip(PROJECTS, lines[first_project:]):
        repo = name.rstrip("/")
        image = write(f"{repo}.svg", [line], False, False, None)
        row = (f'<img src="{image}" width="100%" align="left" '
               f'alt="{html.escape(f"{repo}: {description}", quote=True)}">')
        rows.append(row if repo in PRIVATE_REPOS else f'<a href="{PROFILE}{repo}">{row}</a>')
    rows.append(f'<img src="{write("bottom.svg", bottom_lines, False, True, len(bottom_lines) - 1)}" '
                f'width="100%" align="left" alt="">')
    # One HTML block, so GitHub's markdown doesn't split the strips into separate paragraphs.
    with open(REPO / "README.md", "w", encoding="utf-8", newline="\n") as file:
        file.write("<div>\n" + "\n".join(rows) + "\n</div>\n")


def alt_text() -> str:
    """The note as plain text, for screen readers and anyone whose images don't load."""
    return "My terminal, in Gruvbox colors and the IBM 3270 font. " + " ".join(NOTE).replace("*", "")


def strip(lines: List[List[Segment]], top: bool, bottom: bool, cursor_line: Optional[int], font: str,
          license_text: str) -> str:
    """One strip of the terminal as SVG. Only the terminal's top and bottom edges get padding and round corners,
    so stacked strips meet without a seam."""
    width = round(PADDING * 2 + COLUMNS * CHARACTER_WIDTH)
    top_padding = PADDING if top else 0
    height = top_padding + len(lines) * LINE_HEIGHT + (PADDING if bottom else 0)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
           f"<!-- The embedded font is IBM 3270 (3270-Regular), redistributed under its license:\n{license_text}\n-->",
           "<style>",
           f'@font-face{{font-family:"IBM 3270";src:url(data:font/woff;base64,{font}) format("woff")}}',
           # Ghostty's font-thicken, imitated with a thin stroke in the text's own color.
           f'text{{font-family:"IBM 3270",monospace;font-size:{FONT_SIZE}px;white-space:pre;stroke-width:.35px}}',
           "text.bold{stroke-width:.9px}",
           "@keyframes blink{50%{opacity:0}}.cursor{animation:blink 1.1s steps(1) infinite}",
           "</style>",
           f'<rect width="{width}" height="{height}" rx="{CORNER_RADIUS if top or bottom else 0}" fill="{BACKGROUND}"/>']
    # Square off the corners on an edge that meets another strip.
    if top and not bottom:
        out.append(f'<rect y="{height - CORNER_RADIUS}" width="{width}" height="{CORNER_RADIUS}" fill="{BACKGROUND}"/>')
    if bottom and not top:
        out.append(f'<rect width="{width}" height="{CORNER_RADIUS}" fill="{BACKGROUND}"/>')
    for number, segments in enumerate(lines):
        y = top_padding + (number + 0.75) * LINE_HEIGHT
        for column, text, color, bold in segments:
            x = PADDING + column * CHARACTER_WIDTH
            css_class = ' class="bold"' if bold else ""
            out.append(f'<text x="{x:.2f}" y="{y:.2f}" fill="{color}" stroke="{color}"{css_class}>{html.escape(text)}</text>')
    if cursor_line is not None:
        cursor_x = PADDING + 4 * CHARACTER_WIDTH
        cursor_y = top_padding + cursor_line * LINE_HEIGHT + 3
        out.append(f'<rect class="cursor" x="{cursor_x:.2f}" y="{cursor_y}" width="{CHARACTER_WIDTH:.2f}" '
                   f'height="{LINE_HEIGHT - 4}" fill="{FOREGROUND}"/>')
    out.append("</svg>")
    return "\n".join(out) + "\n"


main()

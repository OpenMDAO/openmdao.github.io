"""Full-screen review of publication candidates (curses): accept or reject each paper with one key."""

import curses
import locale
import re
import unicodedata
import webbrowser

HELP = "a accept  r reject  space/→ next  ← back  u undo  o open  b BibTeX  ↑↓ scroll  q save & quit"


def review(items, save):
    """Review (id, record) pairs one at a time, setting record["decision"] to "accept", "reject" or None.

    save() is called after every change, so nothing is lost if the review is interrupted.
    """
    locale.setlocale(locale.LC_ALL, "")  # without it curses miscounts the width of non-ASCII text
    curses.wrapper(lambda screen: _Review(screen, items, save).run())


def _segments(text, attr, highlight):
    """Split text with **marked** words into (text, attr) segments."""
    parts = re.split(r"\*\*(.+?)\*\*", unicodedata.normalize("NFC", text))
    return [(part, highlight if i % 2 else attr) for i, part in enumerate(parts) if part]


def _width(text):
    """Terminal cells the text takes: combining marks take none, East Asian wide characters two."""
    return sum(0 if unicodedata.combining(c) else 2 if unicodedata.east_asian_width(c) in "WF" else 1 for c in text)


def _wrap(segments, width, indent="", indent_attr=0):
    """Word-wrap (text, attr) segments to lines of (text, attr) segments, each line prefixed with indent."""
    plain = "".join(text for text, _ in segments)
    attrs = [attr for text, attr in segments for _ in text]
    room = max(width - len(indent), 10)
    spans, start, end = [], None, None
    for m in re.finditer(r"\S+", plain):
        s, e = m.span()
        while _width(plain[s:e]) > room:  # a word longer than the line
            if start is not None:
                spans.append((start, end))
                start = None
            spans.append((s, s + room))
            s += room
        if start is None:
            start, end = s, e
        elif _width(plain[start:e]) <= room:
            end = e
        else:
            spans.append((start, end))
            start, end = s, e
    if start is not None:
        spans.append((start, end))
    lines = []
    for s, e in spans or [(0, 0)]:
        line = []
        for i in range(s, e):
            if line and line[-1][1] == attrs[i]:
                line[-1] = (line[-1][0] + plain[i], attrs[i])
            else:
                line.append((plain[i], attrs[i]))
        lines.append([(indent, indent_attr)] + line if indent else line)
    return lines


class _Review:
    def __init__(self, screen, items, save):
        self.screen, self.items, self.save = screen, items, save
        self.index = next((i for i, (_, r) in enumerate(items) if not r.get("decision")), 0)
        self.scroll, self.show_bib, self.message = 0, False, ""
        try:
            curses.curs_set(0)
        except curses.error:
            pass
        curses.set_escdelay(25)
        self.accept_attr = self.reject_attr = self.highlight = self.link = curses.A_BOLD
        if curses.has_colors():
            curses.start_color()
            curses.use_default_colors()
            for n, color in enumerate((curses.COLOR_GREEN, curses.COLOR_RED, curses.COLOR_YELLOW, curses.COLOR_CYAN), 1):
                curses.init_pair(n, color, -1)
            self.accept_attr = curses.color_pair(1) | curses.A_BOLD
            self.reject_attr = curses.color_pair(2) | curses.A_BOLD
            self.highlight = curses.color_pair(3) | curses.A_BOLD
            self.link = curses.color_pair(4) | curses.A_UNDERLINE

    def run(self):
        while True:
            self.draw()
            key = self.screen.get_wch()
            self.message = ""
            if key in ("q", "Q"):
                return
            if key in ("a", "r"):
                self.decide("accept" if key == "a" else "reject")
            elif key == "u":
                self.items[self.index][1]["decision"] = None
                self.save()
            elif key in (" ", "n", "\n", curses.KEY_RIGHT):
                self.move(1)
            elif key in ("p", curses.KEY_LEFT, curses.KEY_BACKSPACE, "\x7f"):
                self.move(-1)
            elif key == "o":
                webbrowser.open(self.items[self.index][1]["link"])
                self.message = "Opened in your browser."
            elif key == "b":
                self.show_bib = not self.show_bib
            elif key in ("j", curses.KEY_DOWN):
                self.scroll += 1
            elif key in ("k", curses.KEY_UP):
                self.scroll = max(self.scroll - 1, 0)
            elif key == curses.KEY_NPAGE:
                self.scroll += self.screen.getmaxyx()[0] - 3
            elif key == curses.KEY_PPAGE:
                self.scroll = max(self.scroll - (self.screen.getmaxyx()[0] - 3), 0)

    def decide(self, decision):
        self.items[self.index][1]["decision"] = decision
        self.save()
        later = [i for i in range(self.index + 1, len(self.items)) if not self.items[i][1].get("decision")]
        earlier = [i for i in range(self.index) if not self.items[i][1].get("decision")]
        if later or earlier:
            self.index, self.scroll = (later or earlier)[0], 0
        else:
            self.message = "Every paper has a decision. Press q to save and quit."

    def move(self, step):
        new = min(max(self.index + step, 0), len(self.items) - 1)
        if new == self.index:
            self.message = "This is the last paper." if step > 0 else "This is the first paper."
        self.index, self.scroll = new, 0 if new != self.index else self.scroll

    def body(self, width):
        _, rec = self.items[self.index]
        lines = []

        def add(text, attr=0, indent=""):
            lines.extend(_wrap(_segments(text, attr, self.highlight), width, indent, curses.A_DIM))

        # a tool named in the title is highlighted there, not repeated as a quote
        title_hit = next((h for h in rec["hits"] if h.replace("**", "") == rec["title"]), None)
        quotes = [h for h in rec["hits"] if h is not title_hit]
        add(title_hit or rec["title"], curses.A_BOLD)
        add(", ".join(rec["authors"]) or "unknown authors")
        add(f"{rec['venue'] or 'unknown venue'} · {rec['year']} · {rec['type']}", curses.A_DIM)
        add(rec["link"], self.link)
        add(f"Found because it {' and '.join(rec['sources'])}.", curses.A_DIM)
        lines.append([])
        decision = rec.get("decision")
        if decision:
            add("✓ ACCEPTED" if decision == "accept" else "✗ REJECTED", self.accept_attr if decision == "accept" else self.reject_attr)
            lines.append([])
        if quotes:
            add("Where the abstract names the tool:", curses.A_UNDERLINE)
            for hit in quotes:
                lines.append([])
                add(hit, 0, "│ ")
        elif title_hit:
            add("The title names the tool. OpenAlex has no abstract: press o to open the paper and check.", self.highlight)
        else:
            add("OpenAlex has no abstract for this paper. Press o to open it and check whether it uses OpenMDAO.", self.highlight)
        if self.show_bib:
            lines.append([])
            add("BibTeX added on accept:", curses.A_UNDERLINE)
            for line in rec["bibtex"].splitlines():
                lead = line[: len(line) - len(line.lstrip())]
                lines.extend(_wrap([(line.strip(), curses.A_DIM)], width, lead))
        return lines

    def put(self, y, x, text, attr=0):
        height, width = self.screen.getmaxyx()
        if 0 <= y < height and x < width:
            try:
                self.screen.addnstr(y, x, text, width - x, attr)
            except curses.error:
                pass  # writing into the bottom-right corner

    def draw(self):
        self.screen.erase()
        height, width = self.screen.getmaxyx()
        decisions = [r.get("decision") for _, r in self.items]
        status = (
            f" Paper {self.index + 1} of {len(self.items)}   ✓ {decisions.count('accept')} accepted"
            f"   ✗ {decisions.count('reject')} rejected   {decisions.count(None)} to review "
        )
        self.put(0, 0, status.ljust(width), curses.A_REVERSE)
        lines = self.body(width - 4)
        room = max(height - 3, 1)
        self.scroll = min(self.scroll, max(len(lines) - room, 0))
        for row, line in enumerate(lines[self.scroll : self.scroll + room]):
            x = 2
            for text, attr in line:
                self.put(row + 2, x, text, attr)
                x += _width(text)
        if len(lines) > room:
            more = f" {self.scroll + 1}–{min(self.scroll + room, len(lines))} of {len(lines)} lines "
            self.put(1, max(width - len(more) - 1, 0), more, curses.A_DIM)
        self.put(height - 1, 0, (" " + (self.message or HELP)).ljust(width), curses.A_REVERSE)
        self.screen.refresh()

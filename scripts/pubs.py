"""Shared helpers for the publications scripts: BibTeX loading and text normalisation."""

import json
import os
import re
import time
import unicodedata
import urllib.error
import urllib.request
from pathlib import Path
from urllib.parse import quote

import bibtexparser
from bibtexparser.model import Entry
from bibtexparser.middlewares.names import parse_single_name_into_parts, split_multiple_persons_names
from pylatexenc.latex2text import LatexNodes2Text

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "scripts" / "data"
USER_AGENT = "openmdao-site-build (https://openmdao.github.io)"

# Optional OpenAlex API key (https://openalex.org/settings/api). Without one, requests share a small daily budget
# and results cannot be paged past the first 200. URLs carrying the key must never be printed.
OPENALEX_KEY = os.environ.get("OPENALEX_API_KEY", "").strip()

MONTHS = [
    "january", "february", "march", "april", "may", "june",
    "july", "august", "september", "october", "november", "december",
]  # fmt: skip

# Entry type -> the field that names the venue.
VENUE_FIELD = {"article": "journal", "inproceedings": "booktitle", "phdthesis": "school", "mastersthesis": "school"}

# Sites that put the full text behind a login; their links are never used as a free copy.
ACCOUNT_REQUIRED = re.compile(r"researchgate\.net|academia\.edu")

# File-sharing services: anyone can upload anything there, so a copy on them is never used as a free copy.
FILE_SHARING = re.compile(r"dropbox\.com|dropboxusercontent\.com")

# Publisher pages that are normally behind a paywall, so a link to them is not a free copy.
PAYWALLED = re.compile(r"(^|[/.])doi\.org|arc\.aiaa\.org|sciencedirect\.com|ieeexplore\.ieee\.org|asmedigitalcollection\.asme\.org|onlinelibrary\.wiley\.com")

_latex = LatexNodes2Text()


def clean(value) -> str:
    """Decode LaTeX, drop case-protecting braces and collapse whitespace."""
    text = str(value or "")
    try:
        text = _latex.latex_to_text(text)
    except Exception:  # unparseable LaTeX: fall back to the raw text
        text = text.replace("\\&", "&")
    return unicodedata.normalize("NFC", re.sub(r"\s+", " ", text.replace("{", "").replace("}", "")).strip())


def plain(value) -> str:
    """Strip braces and whitespace only; for URLs and DOIs, where LaTeX decoding would mangle ~ _ % &."""
    return re.sub(r"\s+", "", str(value or "").replace("{", "").replace("}", "").replace("\\&", "&"))


def norm(value) -> str:
    return re.sub(r"[^a-z0-9]+", " ", clean(value).lower()).strip()


def norm_doi(value) -> str:
    doi = plain(value)
    doi = re.sub(r"^https?://(dx\.)?doi\.org/", "", doi, flags=re.I)
    return re.sub(r"^doi:", "", doi, flags=re.I).strip()


def is_doi(value) -> bool:
    return bool(re.match(r"^10\.\d{4,9}/", value or ""))


def _unwrap(value: str) -> str:
    value = value.strip()
    while len(value) >= 2 and (
        (value[0] == "{" and value[-1] == "}") or (value[0] == '"' and value[-1] == '"')
    ):
        if value[0] == "{" and not _balanced(value[1:-1]):
            break
        value = value[1:-1].strip()
    return value


def _balanced(text: str) -> bool:
    depth = 0
    for ch in text:
        depth += ch == "{"
        depth -= ch == "}"
        if depth < 0:
            return False
    return depth == 0


class Bib:
    """One BibTeX entry with lowercase field names and the raw text of every value."""

    def __init__(self, entry: Entry):
        self.key = entry.key
        self.type = entry.entry_type.lower()
        self.raw_fields = {f.key.lower(): str(f.value) for f in entry.fields}
        self.fields = {name: _unwrap(value) for name, value in self.raw_fields.items()}
        self.raw = entry.raw

    def get(self, name: str) -> str:
        return self.fields.get(name, "")

    def text(self, name: str) -> str:
        return clean(self.get(name))

    def link(self, name: str) -> str:
        return plain(self.get(name))

    def authors(self) -> list[str]:
        names = []
        for raw in split_multiple_persons_names(self.get("author")):
            parts = parse_single_name_into_parts(raw, strict=False)
            joined = " ".join(" ".join(p) for p in (parts.first, parts.von, parts.last, parts.jr))
            if joined.strip():
                names.append(clean(joined))
        return names

    def month(self) -> int:
        value = self.text("month").lower().rstrip(".")
        if value.isdigit():
            return int(value) if 1 <= int(value) <= 12 else 0
        for i, name in enumerate(MONTHS):
            if len(value) >= 3 and value[:3] == name[:3]:
                return i + 1
        return 0


def parse_bibtex(text: str, strict: bool = False) -> tuple[list[Bib], list[str]]:
    """Parse BibTeX text. Returns (entries, error messages). Never executes anything in the input.

    Entries with a repeated field or key are kept (the first value wins) unless strict, where they are errors.
    """
    library = bibtexparser.parse_string(text)
    entries = [Bib(e) for e in library.entries]
    errors = []
    for block in library.failed_blocks:
        recovered = getattr(block, "ignore_error_block", None)
        if isinstance(recovered, Entry) and not strict:
            entries.append(Bib(recovered))
            continue
        duplicates = getattr(block, "duplicate_keys", None)
        if duplicates:
            errors.append("These fields appear more than once: " + ", ".join(f"`{k}`" for k in sorted(duplicates)) + ".")
        else:
            start = " ".join(str(getattr(block, "raw", "")).split())[:60]
            errors.append(f"Could not read the entry starting `{start}`. Check that braces are balanced and every field ends with a comma.")
    return entries, errors


def load_all() -> list[tuple[str, Bib]]:
    """Every entry in scripts/data/*.bib, as (file name, entry), in file order."""
    out = []
    for path in sorted(DATA.glob("*.bib")):
        entries, _ = parse_bibtex(path.read_text(encoding="utf8"))
        out.extend((path.name, e) for e in entries)
    return out


def fetch(url: str, headers: dict | None = None, timeout: float = 20) -> tuple[int | None, bytes]:
    """GET a URL following redirects. Returns (status, body); status is None when there was no response."""
    request = urllib.request.Request(url, headers=headers or {})
    try:
        with urllib.request.urlopen(request, timeout=timeout) as res:
            return res.status, res.read()
    except urllib.error.HTTPError as err:
        return err.code, b""
    except Exception:
        return None, b""


def check_url(url: str, tries: int = 3) -> str | None:
    """None when the page loads, otherwise the reason it does not. Only the response headers are needed."""
    why = "no response"
    for i in range(tries):
        request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; openmdao-site-check)"})
        try:
            with urllib.request.urlopen(request, timeout=20):
                return None
        except urllib.error.HTTPError as err:
            # 403/429 usually means bot protection on an otherwise live page
            if err.code in (403, 429):
                return None
            why = f"HTTP {err.code}"
            if err.code in (404, 410):
                break
        except Exception:
            why = "no response"
        time.sleep(1.5 * (i + 1))
    return why


def api_json(url: str, timeout: float = 30):
    """GET a JSON API with retries on rate limiting and server errors; None on failure. OpenAlex requests carry the API key."""
    if OPENALEX_KEY and url.startswith("https://api.openalex.org/"):
        url += ("&" if "?" in url else "?") + "api_key=" + quote(OPENALEX_KEY, safe="")
    for i in range(4):
        status, body = fetch(url, {"User-Agent": USER_AGENT, "Accept": "application/json"}, timeout=timeout)
        if status is None or status == 429 or status >= 500:
            time.sleep(1.5 * (i + 1))
            continue
        if status >= 400:
            return None
        try:
            return json.loads(body)
        except ValueError:
            return None
    return None

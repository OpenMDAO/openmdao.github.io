#!/usr/bin/env python3
"""Finds papers that use OpenMDAO and are not on the publications page yet, for a maintainer to review.

A paper is a candidate only when its title or abstract names OpenMDAO or a tool built on it: a paper that merely
cites OpenMDAO (for example as an alternative it did not use) is not. Candidates come from OpenAlex, as papers
that cite the OpenMDAO framework or tool papers (SEEDS) plus papers whose title or abstract names an OpenMDAO tool.
Papers already in scripts/data/*.bib, and those in scripts/data/rejected.json, are skipped.

After the search a full-screen review shows one paper at a time: accept or reject it with one key. Quitting the
review adds accepted papers to the BibTeX files and rejected ones to scripts/data/rejected.json. Decisions are saved as
they are made, so an interrupted review can be continued with --review. The list is also written to
scripts/candidates/candidates.md for reading.
Set OPENALEX_API_KEY for more than 200 results per query and a larger daily budget.

Usage: python scripts/find_publications.py [--since YEAR] [--no-review]
       python scripts/find_publications.py --review               # review the last list again, without searching
       python scripts/find_publications.py --accept ID [ID ...]   # or decide without the review screen
       python scripts/find_publications.py --reject ID [ID ...]   # never suggest these again
  ID is the DOI (or the OpenAlex id, for papers without one) shown for each candidate.
"""

import argparse
import json
import re
import sys
import unicodedata
from datetime import date
from urllib.parse import quote

from pubs import DATA, MONTHS, OPENALEX_KEY, ROOT, api_json, is_doi, load_all, norm, norm_doi

OUT_DIR = ROOT / "scripts" / "candidates"
CANDIDATES_FILE = OUT_DIR / "candidates.json"
MARKDOWN_FILE = OUT_DIR / "candidates.md"
REJECTED_FILE = DATA / "rejected.json"
PUBLISHED = ROOT / "src" / "data" / "publications.json"

# Papers that describe OpenMDAO or a tool built on it. A paper that uses the tool almost always cites one of these.
SEEDS = {
    "10.1007/s00158-019-02211-z": "OpenMDAO (2019)",
    "10.2514/6.2010-9101": "OpenMDAO (2010)",
    "10.21105/joss.02809": "Dymos",
    "10.3390/aerospace6080087": "pyCycle",
    "10.1007/s00158-018-1912-8": "OpenAeroStruct",
}

# Names that show a paper uses OpenMDAO, checked against the title and abstract of papers that cite a seed paper.
TOOLS = re.compile(r"\b(openmdao|dymos|pycycle|openaerostruct|openconcept|mphys|aviary|wisdem)\b", re.I)
# Names nobody else uses, which count even when the paper cites no seed paper. The others need the citation:
# "DYMOS" is also a reactor code, a structural-identification code and a video model, "MPhys" is a physical mass
# and a degree, an aviary is a bird enclosure, and WISDEM is a common word in other languages.
UNIQUE_TOOLS = ["openmdao", "pycycle", "openaerostruct", "openconcept"]

# OpenAlex work types worth listing; errata, datasets, peer reviews and the like are not.
TYPES = {"article", "conference-paper", "preprint", "dissertation", "software-paper", "book-chapter", "review"}
FIELDS = "id,doi,display_name,publication_year,publication_date,type,abstract_inverted_index,authorships,primary_location,biblio"


def works(filters):
    """Every OpenAlex work matching the filters. Without an API key only the first 200 can be read."""
    out, cursor = [], "*"
    while cursor:
        page = f"&cursor={cursor}" if OPENALEX_KEY else ""
        r = api_json(f"https://api.openalex.org/works?filter={filters}&per-page=200&select={FIELDS}{page}")
        if r is None:
            sys.exit("OpenAlex request failed (rate limit or daily budget?). Try again later, or set OPENALEX_API_KEY.")
        out += r["results"]
        if not OPENALEX_KEY:
            if r["meta"]["count"] > len(out):
                print(f"  only the first {len(out)} of {r['meta']['count']} read: set OPENALEX_API_KEY to read them all")
            break
        cursor = r["meta"].get("next_cursor") if r["results"] else None
    return out


def abstract(work):
    index = work.get("abstract_inverted_index") or {}
    words = {pos: word for word, positions in index.items() for pos in positions}
    return " ".join(words[i] for i in sorted(words))


def ident(work):
    doi = norm_doi(work.get("doi") or "")
    return doi.lower() if is_doi(doi) else work["id"].rsplit("/", 1)[-1]


def venue(work):
    return ((work.get("primary_location") or {}).get("source") or {}).get("display_name") or ""


def mentions(text):
    """The sentences that name a tool, with the name in bold."""
    sentences = re.split(r"(?<=[.!?])\s+", text)
    return [TOOLS.sub(lambda m: f"**{m[0]}**", s) for s in sentences if TOOLS.search(s)]


def known():
    """DOIs and normalized titles of papers already listed or rejected."""
    dois, titles = set(), set()
    for _, b in load_all():
        if b.get("doi"):
            dois.add(norm_doi(b.get("doi")).lower())
        titles.add(norm(b.get("title")))
    if PUBLISHED.exists():  # also has DOIs the build looked up for entries without one
        for p in json.loads(PUBLISHED.read_text(encoding="utf8")):
            if p.get("doi"):
                dois.add(p["doi"].lower())
            titles.add(norm(p["title"]))
    rejected = read_json(REJECTED_FILE)
    return dois | set(rejected), titles | {norm(t) for t in rejected.values()}


def read_json(path):
    return json.loads(path.read_text(encoding="utf8")) if path.exists() else {}


def bib_escape(text):
    return re.sub(r"([&%#])", r"\\\1", text or "").replace("{", "").replace("}", "")


def bibtex(work, key):
    authors = [a["author"]["display_name"] for a in work.get("authorships") or []]
    year = work.get("publication_year")
    source = venue(work)
    kind = work.get("type")
    if kind == "dissertation":
        institutions = [i["display_name"] for a in work.get("authorships") or [] for i in a.get("institutions") or []]
        entry_type, venue_field, source = "phdthesis", "school", (institutions or [source])[0]
    elif kind in ("conference-paper", "book-chapter"):
        entry_type, venue_field = "inproceedings", "booktitle"
        # OpenAlex names AIAA forums without the year: "AIAA SCITECH Forum" -> "AIAA SciTech 2026 Forum"
        m = re.fullmatch(r"AIAA (\w+) Forum", source)
        if m:
            source = f"AIAA {'SciTech' if m[1].lower() == 'scitech' else m[1]} {year} Forum"
    else:
        entry_type, venue_field = "article", "journal"
        if kind == "preprint" and "arxiv" in source.lower():
            source = "arXiv preprint"
    fields = [
        ("author", " and ".join(authors)),
        ("title", work.get("display_name")),
        (venue_field, source),
        ("year", str(year)),
    ]
    month = int((work.get("publication_date") or "0000-00")[5:7] or 0)
    biblio = work.get("biblio") or {}
    pages = "--".join(p for p in (biblio.get("first_page"), biblio.get("last_page")) if p)
    lines = [f"@{entry_type}{{{key},"]
    lines += [f"  {name} = {{{bib_escape(value)}}}," for name, value in fields]
    if month:
        lines.append(f"  month = {MONTHS[month - 1]},")
    for name, value in (("volume", biblio.get("volume")), ("number", biblio.get("issue")), ("pages", pages)):
        if value:
            lines.append(f"  {name} = {{{bib_escape(value)}}},")
    doi = norm_doi(work.get("doi") or "")
    if is_doi(doi):
        lines.append(f"  doi = {{{doi}}},")
    lines[-1] = lines[-1].rstrip(",")
    return "\n".join(lines + ["}"])


def citation_key(work, taken):
    authors = work.get("authorships") or []
    last = authors[0]["author"]["display_name"].split()[-1] if authors else "Anon"
    last = re.sub(r"[^A-Za-z]", "", unicodedata.normalize("NFKD", last).encode("ascii", "ignore").decode()) or "Anon"
    base = f"{last}{work.get('publication_year')}"
    key, suffix = base, iter("abcdefghijklmnopqrstuvwxyz")
    while key.lower() in taken:
        key = base + next(suffix)
    taken.add(key.lower())
    return key


def find(since):
    found = {}  # ident -> (work, set of sources)

    def add(work, source):
        if work.get("type") in TYPES and work.get("display_name"):
            found.setdefault(ident(work), (work, set()))[1].add(source)

    date_filter = f"from_publication_date:{since}-01-01"
    for doi, label in SEEDS.items():
        seed = api_json(f"https://api.openalex.org/works/doi:{quote(doi, safe='/')}?select=id")
        if not seed:
            print(f"could not look up the {label} paper; skipping it")
            continue
        print(f"papers citing {label} ...")
        for w in works(f"cites:{seed['id'].rsplit('/', 1)[-1]},{date_filter}"):
            add(w, f"cites {label}")
    print("papers naming OpenMDAO ...")
    for w in works(f"title_and_abstract.search:{quote(' OR '.join(UNIQUE_TOOLS))},{date_filter}"):
        add(w, "names OpenMDAO or a tool")

    dois, titles = known()
    named, no_abstract, seen_titles = [], [], set()
    # published versions before preprints, so a preprint of a paper already found is dropped as a duplicate
    for key, (w, sources) in sorted(found.items(), key=lambda kv: kv[1][0]["type"] == "preprint"):
        title = norm(w["display_name"])
        if key in dois or title in titles or title in seen_titles:
            continue
        seen_titles.add(title)
        text = abstract(w)
        hits = mentions(w["display_name"]) + mentions(text)
        cites = any(s.startswith("cites ") for s in sources)
        if hits and not cites and not re.search("|".join(UNIQUE_TOOLS), w["display_name"] + " " + text, re.I):
            continue  # an ambiguous name, such as MPhys, in a paper that does not cite OpenMDAO
        if hits:
            named.append((w, sources, hits, bool(TOOLS.search(w["display_name"]))))
        elif not text:
            no_abstract.append((w, sources))
    named.sort(key=lambda c: (not c[3], -(c[0].get("publication_year") or 0), c[0]["display_name"]))
    no_abstract.sort(key=lambda c: (-(c[0].get("publication_year") or 0), c[0]["display_name"]))
    return named, no_abstract


def record(w, sources, hits, taken):
    """What the review needs to know about a candidate."""
    doi = norm_doi(w.get("doi") or "")
    return {
        "title": w["display_name"],
        "authors": [a["author"]["display_name"] for a in w.get("authorships") or []],
        "venue": venue(w),
        "year": w.get("publication_year"),
        "type": w["type"],
        "link": f"https://doi.org/{doi}" if is_doi(doi) else w["id"],
        "sources": sorted(sources),
        "hits": hits[:4],
        "bibtex": bibtex(w, citation_key(w, taken)),
        "decision": None,
    }


def write(since, named, no_abstract):
    taken = {b.key.lower() for _, b in load_all()}
    previous = read_json(CANDIDATES_FILE).get("candidates", {})
    candidates = {}
    for w, sources, hits, _ in named:
        candidates[ident(w)] = record(w, sources, hits, taken)
    for w, sources in no_abstract:
        candidates[ident(w)] = record(w, sources, [], taken)
    for i, c in candidates.items():  # keep decisions from an earlier review that were not applied yet
        c["decision"] = previous.get(i, {}).get("decision")
    data = {"since": since, "generated": str(date.today()), "candidates": candidates}
    save(data)
    print(f"{len(named)} candidates, {len(no_abstract)} without an abstract: see {MARKDOWN_FILE.relative_to(ROOT)}")
    return data


def save(data):
    OUT_DIR.mkdir(exist_ok=True)
    CANDIDATES_FILE.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf8")
    MARKDOWN_FILE.write_text(markdown(data), encoding="utf8")


def markdown(data):
    named = [(i, c) for i, c in data["candidates"].items() if c["hits"]]
    no_abstract = [(i, c) for i, c in data["candidates"].items() if not c["hits"]]
    lines = [
        f"# Publication candidates since {data['since']}",
        "",
        f"Generated {data['generated']} by `pixi run find-publications`. Review them with",
        "`pixi run find-publications -- --review`, or accept and reject papers by ID:",
        "",
        "    pixi run find-publications -- --accept <ID> [<ID> ...]",
        "    pixi run find-publications -- --reject <ID> [<ID> ...]",
        "",
        f"## Name OpenMDAO or a tool in the title or abstract ({len(named)})",
        "",
        "Check that the paper uses the tool and does not only mention it.",
    ]

    def header(n, i, c):
        authors = ", ".join(c["authors"][:4]) + (" et al" if len(c["authors"]) > 4 else "")
        decision = {"accept": " (accepted, not applied yet)", "reject": " (rejected, not applied yet)"}.get(c["decision"], "")
        return [
            "",
            f"### {n}. {c['title']}{decision}",
            "",
            f"{authors}. *{c['venue'] or 'unknown venue'}*, {c['year']} ({c['type']}).",
            f"ID `{i}`, {c['link']}, found because it {' and '.join(c['sources'])}.",
        ]

    for n, (i, c) in enumerate(named, 1):
        lines += header(n, i, c) + ["", *[f"> {h}" for h in c["hits"]]]
    lines += [
        "",
        f"## No abstract available ({len(no_abstract)})",
        "",
        "These cite OpenMDAO, but OpenAlex has no abstract to check. Open the paper to see whether it uses OpenMDAO.",
    ]
    for n, (i, c) in enumerate(no_abstract, 1):
        lines += header(n, i, c)
    return "\n".join(lines) + "\n"


def load():
    data = read_json(CANDIDATES_FILE)
    if "candidates" not in data:
        sys.exit("No candidates yet: run `pixi run find-publications` first.")
    return data


def decide(ids, decision):
    data = load()
    for raw in ids:
        i = norm_doi(raw)
        i = i.lower() if is_doi(i) else i
        if i not in data["candidates"]:
            sys.exit(f"`{raw}` is not in the last list of candidates.")
        data["candidates"][i]["decision"] = decision
    apply(data)


def bib_file(entry_text):
    year = int(re.search(r"year = \{(\d{4})\}", entry_text)[1])
    if year >= 2023:
        return DATA / "OpenMDAO_2023plus.bib"
    if entry_text.startswith(("@phdthesis", "@mastersthesis")):
        return DATA / "OpenMDAO_thesis.bib"
    return DATA / ("OpenMDAO_conference.bib" if entry_text.startswith("@inproceedings") else "OpenMDAO_journal.bib")


def apply(data):
    """Add accepted candidates to the BibTeX files and rejected ones to rejected.json, and drop both from the list."""
    rejected = read_json(REJECTED_FILE)
    accepted = 0
    for i, c in list(data["candidates"].items()):
        if c["decision"] == "accept":
            path = bib_file(c["bibtex"])
            path.write_text(path.read_text(encoding="utf8").rstrip() + "\n\n" + c["bibtex"] + "\n", encoding="utf8")
            print(f"added to {path.name}: {c['title']}")
            accepted += 1
        elif c["decision"] == "reject":
            rejected[i] = c["title"]
            print(f"rejected: {c['title']}")
        else:
            continue
        del data["candidates"][i]
    if len(rejected) != len(read_json(REJECTED_FILE)):
        REJECTED_FILE.write_text(json.dumps(dict(sorted(rejected.items())), indent=1, ensure_ascii=False) + "\n", encoding="utf8")
    save(data)
    left = len(data["candidates"])
    print(f"{left} candidate{'s' if left != 1 else ''} left to review" + (" (`pixi run find-publications -- --review`)" if left else ""))
    if accepted:
        print("Check the new BibTeX entries (venue names, capitalization), then run `pixi run build-publications`.")


def review(data):
    from review_tui import review as run_review

    # drop papers added to the BibTeX files (or rejected) since the search
    dois, titles = known()
    listed = [i for i, c in data["candidates"].items() if i in dois or norm(c["title"]) in titles]
    for i in listed:
        del data["candidates"][i]
    if listed:
        save(data)
        print(f"{len(listed)} candidate{'s are' if len(listed) != 1 else ' is'} already listed and left out of the review")
    items = list(data["candidates"].items())
    if not items:
        print("Nothing to review.")
        return
    try:
        run_review(items, lambda: save(data))
    except KeyboardInterrupt:
        print("Review interrupted. Your decisions are saved: `pixi run find-publications -- --review` continues.")
        return
    apply(data)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--since", type=int, default=date.today().year - 1, help="earliest publication year (default: last year)")
    group.add_argument("--review", action="store_true", help="review the last list of candidates again, without searching")
    group.add_argument("--accept", nargs="+", metavar="ID")
    group.add_argument("--reject", nargs="+", metavar="ID")
    parser.add_argument("--no-review", action="store_true", help="only write the list, without opening the review")
    args = parser.parse_args()
    if args.accept:
        decide(args.accept, "accept")
    elif args.reject:
        decide(args.reject, "reject")
    elif args.review:
        review(load())
    else:
        if not OPENALEX_KEY:
            print("OPENALEX_API_KEY is not set: results are limited to 200 per query")
        data = write(args.since, *find(args.since))
        if not args.no_review and sys.stdin.isatty() and sys.stdout.isatty():
            review(data)


if __name__ == "__main__":
    main()

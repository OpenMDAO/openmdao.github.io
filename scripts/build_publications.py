#!/usr/bin/env python3
"""Builds src/data/publications.json from scripts/data/*.bib and looks up free, legal copies of each paper
(arXiv, NASA NTRS, OSTI, university repositories, open-access journals) through the OpenAlex API.
Lookups are cached in scripts/data/oa-cache.json so reruns are cheap and offline-friendly.
Research-group publication lists (MDO Lab, BYU FLOW Lab, RPI Optimal Design Lab) are the last fallback for a free copy.
Manual fixes go in scripts/data/overrides.json: { "<bibkey>": { "url": "...", "label": "..." } | { "url": null } }
Entries with a verified link (cache[key]["final"]) are not touched on reruns; only entries without a link are looked up again.

Usage: python scripts/build_publications.py [--recheck] [--refresh]
  --recheck  re-verify that the already-resolved links are still reachable
  --refresh  redo every lookup from scratch
"""

import html as htmllib
import json
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import quote

from pubs import ACCOUNT_REQUIRED, DATA, PAYWALLED, ROOT, check_url, fetch, is_doi, load_all, norm, norm_doi

OUT = ROOT / "src/data/publications.json"
CACHE_FILE = DATA / "oa-cache.json"
OVERRIDES_FILE = DATA / "overrides.json"
GROUP_FILE = DATA / "group-index.json"
REFRESH = "--refresh" in sys.argv
RECHECK = REFRESH or "--recheck" in sys.argv
CONCURRENCY = 6
USER_AGENT = "openmdao-site-build (https://openmdao.github.io)"


def read_json(path, default):
    return json.loads(path.read_text(encoding="utf8")) if path.exists() else default


cache = read_json(CACHE_FILE, {})
overrides = read_json(OVERRIDES_FILE, {})

# Host -> how trustworthy it is as a free copy. Lower rank wins.
HOST_RANK = [
    (re.compile(r"arxiv\.org"), 0, "arXiv"),
    (re.compile(r"ntrs\.nasa\.gov"), 0, "NASA NTRS"),
    (re.compile(r"osti\.gov"), 0, "OSTI"),
    (
        re.compile(
            r"deepblue\.lib\.umich\.edu|hdl\.handle\.net|smartech\.gatech|escholarship|dspace|repository|eprints"
            r"|orbit\.dtu|hal\.science|hal\.archives|researchgate"
        ),
        1,
        "Repository",
    ),
    (
        re.compile(
            r"mdpi\.com|copernicus\.org|frontiersin|plos|springeropen|biomedcentral|nature\.com/articles"
            r"|aip\.scitation|iopscience|aerospace"
        ),
        2,
        "Open access",
    ),
]
BAD_HOST = re.compile(ACCOUNT_REQUIRED.pattern + r"|sci-hub|semanticscholar\.org/reader")


def describe(url):
    for pattern, rank, label in HOST_RANK:
        if pattern.search(url):
            return rank, label
    return 3, "Open access"


def api_json(url):
    for i in range(4):
        status, body = fetch(url, {"User-Agent": USER_AGENT, "Accept": "application/json"}, timeout=30)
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


def best_location(work):
    candidates = []
    for loc in (work or {}).get("locations") or []:
        pdf, landing = loc.get("pdf_url"), loc.get("landing_page_url")
        if not (pdf or landing):
            continue
        url = pdf or landing
        rank, label = describe(landing or pdf)
        # OpenAlex doesn't flag NTRS/Deep Blue copies as OA, so trust known repositories either way
        if BAD_HOST.search(url) or not (loc.get("is_oa") or rank <= 1):
            continue
        if re.search(r"doi\.org", url) and not loc.get("is_oa"):
            continue
        candidates.append({"url": url, "pdf": pdf, "rank": rank, "label": label})
    candidates.sort(key=lambda c: c["rank"])
    return candidates[0] if candidates else None


# Research-group publication lists that host or link author copies.
# Each parser returns {title, doi, url} for papers with a copy.
def strip_tags(text):
    return htmllib.unescape(re.sub(r"<[^>]+>", " ", text))


def parse_mdolab(page):
    out = []
    for block in page.split("<li><!-- Citation -->")[1:]:
        if ">PDF</a>" not in block:
            continue
        key = re.search(r"@\w+\{([^,]+),", block)
        if not key:
            continue
        title = re.search(r"title = \{([^\n]*)\},\n", block)
        doi = re.search(r"doi = \{([^}]*)\}", block)
        out.append(
            {
                "title": title and title[1],
                "doi": doi and doi[1],
                "url": f"https://mdolab.engin.umich.edu/bibliography/{key[1]}.html",
            }
        )
    return out


def parse_byu(page):
    out = []
    for block in page.split("<li><span id=")[1:]:
        pdf = re.search(r'<a href="([^"]*)">\[PDF\]', block)
        # many [PDF] links just point back at the DOI; those are not a free copy
        if not pdf or "doi.org" in pdf[1]:
            continue
        title = re.search(r"title = \{([\s\S]*?)\},?\n", block)
        doi = re.search(r"doi = \{([^}]*)\}", block)
        out.append({"title": title and title[1], "doi": doi and doi[1], "url": htmllib.unescape(pdf[1])})
    return out


def parse_rpi(page):
    out = []
    for m in re.finditer(r'<a href="([^"]+)"[^>]*>\s*[“"]([\s\S]*?)[,”"]*\s*</a>', page):
        if "dropbox" in m[1] or re.search(r"\.pdf(\?|$)", m[1]):
            out.append({"title": strip_tags(m[2]), "url": htmllib.unescape(m[1])})
    return out


GROUP_SOURCES = [
    ("MDO Lab", "https://mdolab.engin.umich.edu/publications", parse_mdolab),
    ("BYU FLOW Lab", "https://flow.byu.edu/publications/", parse_byu),
    ("RPI Optimal Design Lab", "http://www.optimaldesignlab.com/publications/", parse_rpi),
]


def group_index():
    """DOI/title -> copy, per group; cached in scripts/data/group-index.json (--refresh rebuilds it)."""
    if not REFRESH and GROUP_FILE.exists():
        return read_json(GROUP_FILE, {})
    index = {}
    for name, page, parse in GROUP_SOURCES:
        index[name] = {"byDoi": {}, "byTitle": {}}
        status, body = fetch(page, {"User-Agent": USER_AGENT}, timeout=60)
        if status is None or status >= 400:
            print(f"could not read {name} publications: {'no response' if status is None else f'HTTP {status}'}")
            continue
        for item in parse(body.decode("utf8", errors="replace")):
            if item.get("doi"):
                index[name]["byDoi"][norm_doi(item["doi"]).lower()] = item["url"]
            if item.get("title"):
                index[name]["byTitle"][norm(item["title"])] = item["url"]
    GROUP_FILE.write_text(json.dumps(index, indent=1, ensure_ascii=False), encoding="utf8")
    return index


groups = group_index()


def group_copy(e):
    for label, idx in groups.items():
        url = (is_doi(e["doi"]) and idx["byDoi"].get(e["doi"].lower())) or idx["byTitle"].get(norm(e["title"]))
        if url:
            return {"url": url, "landing": url, "label": label}
    return None


def lookup(entry, force=False):
    key = entry["key"]
    if not force and not REFRESH and "openalex" in cache.get(key, {}):
        return cache[key]
    work = None
    if entry["doi"] and is_doi(entry["doi"]):
        work = api_json(f"https://api.openalex.org/works/doi:{quote(entry['doi'], safe='')}")
    if not work:
        q = quote(re.sub(r"[^\w\s-]", " ", entry["title"]), safe="")
        year = entry["year"]
        r = api_json(
            f"https://api.openalex.org/works?search={q}&per-page=5&filter=publication_year:{year - 1}-{year + 1}"
        )
        for w in (r or {}).get("results") or []:
            a, b = norm(w.get("title") or ""), norm(entry["title"])
            if a == b or (len(a) > 20 and (a.startswith(b[:40]) or b.startswith(a[:40]))):
                work = w
                break
    loc = best_location(work)
    result = {
        "openalex": work.get("id") if work else None,
        "doi": norm_doi(work["doi"]) if work and work.get("doi") else None,
        "oa": (
            {"url": loc["pdf"] if loc["pdf"] and loc["rank"] <= 1 else loc["url"], "landing": loc["url"], "label": loc["label"]}
            if loc
            else None
        ),
    }
    cache[entry["key"]] = result
    return result


def ntrs_fallback(entry):
    q = quote('"' + entry["title"].replace('"', "") + '"', safe="")
    r = api_json(f"https://ntrs.nasa.gov/api/citations/search?q={q}&page.size=5")
    hit = next((c for c in (r or {}).get("results") or [] if norm(c.get("title")) == norm(entry["title"])), None)
    if not hit:
        return None
    url = f"https://ntrs.nasa.gov/citations/{hit['id']}"
    return {"url": url, "landing": url, "label": "NASA NTRS"}


def arxiv_fallback(entry):
    q = quote('ti:"' + re.sub(r"\s+", " ", re.sub(r"[^\w\s-]", " ", entry["title"])) + '"', safe="")
    status, body = fetch(
        f"https://export.arxiv.org/api/query?search_query={q}&max_results=3", {"User-Agent": USER_AGENT}
    )
    if status is None or status >= 400:
        return None
    for m in re.finditer(r"<entry>([\s\S]*?)</entry>", body.decode("utf8", errors="replace")):
        title = re.search(r"<title>([\s\S]*?)</title>", m[1])
        ident = re.search(r"<id>(.*?)</id>", m[1])
        if ident and norm(title[1] if title else "") == norm(entry["title"]):
            return {"url": ident[1].replace("http:", "https:"), "landing": ident[1], "label": "arXiv"}
    return None


def osti_fallback(entry):
    r = api_json(f"https://www.osti.gov/api/v1/records?title={quote(entry['title'], safe='')}&rows=5")
    hit = next((c for c in r if norm(c.get("title")) == norm(entry["title"])), None) if isinstance(r, list) else None
    if not hit or not hit.get("osti_id"):
        return None
    url = f"https://www.osti.gov/biblio/{hit['osti_id']}"
    return {"url": url, "landing": url, "label": "OSTI"}


def load_entries():
    entries = []
    for _, b in load_all():
        try:
            year = int(b.text("year"))
        except ValueError:
            continue  # malformed entry (no year); a complete duplicate exists elsewhere
        if not year:
            continue
        # Publication-kind badge. Subject badges (aeronautics, energy, ...) can be appended to `badges` later.
        if b.type == "mastersthesis":
            kind = "thesis"
        elif "thesis" in b.type:
            kind = "dissertation"
        elif "article" in b.type:
            kind = "journal"
        else:
            kind = "conference"
        entries.append(
            {
                "key": b.key,
                "badges": [kind],
                "title": b.text("title"),
                "authors": b.authors(),
                "venue": b.text("journal") or b.text("booktitle") or b.text("school"),
                "year": year,
                "month": b.month(),
                "volume": b.text("volume"),
                "number": b.text("number"),
                "pages": b.text("pages"),
                "doi": norm_doi(b.get("doi")) if b.get("doi") else "",
                "bibUrl": b.link("pdf") or b.link("url"),
            }
        )
    return entries


def dedupe(entries):
    """The .bib files overlap: drop repeats (same DOI, or same title) and make the remaining keys unique."""

    def score(e):
        return (4 if e["doi"] else 0) + (2 if e["year"] else 0) + len(e["authors"]) * 0.01 + (1 if e["volume"] else 0)

    by_id = {}
    for e in entries:
        ident = f"doi:{e['doi'].lower()}" if is_doi(e["doi"]) else f"title:{norm(e['title'])}"
        prev = by_id.get(ident)
        if not prev or score(e) > score(prev):
            by_id[ident] = e
    by_title = {}
    for e in by_id.values():
        t = norm(e["title"])
        prev = by_title.get(t)
        if not prev or score(e) > score(prev):
            by_title[t] = e
    print(f"{len(entries)} entries, {len(by_title)} after removing duplicates")
    used, out = set(), []
    for e in by_title.values():
        k, i = e["key"], 2
        while k in used:
            k, i = f"{e['key']}-{i}", i + 1
        used.add(k)
        out.append({**e, "key": k})
    return out


def submitted_copy(e):
    """The free copy given in the BibTeX entry's own url/pdf field, when it is usable and loads."""
    url = e["bibUrl"]
    # links to the previous openmdao.org site (uploaded PDFs) are not carried over
    if not url or "openmdao.org" in url or BAD_HOST.search(url) or PAYWALLED.search(url) or check_url(url) is not None:
        return None
    rank, label = describe(url)
    return {"url": url, "landing": url, "label": label if rank < 3 else "Full text"}


def resolve(e):
    known = cache.get(e["key"], {}).get("final")
    ov = overrides.get(e["key"])
    if ov:
        # manual overrides are trusted as written
        e["openAccess"] = {"url": ov["url"], "label": ov.get("label") or "Full text"} if ov.get("url") else None
    elif known and not RECHECK and (not e["bibUrl"] or known["url"] == e["bibUrl"]):
        e["openAccess"] = known
    else:
        # the link given in the BibTeX entry wins; otherwise look one up (entries that already have a link only get here with --recheck)
        oa = submitted_copy(e)
        if not oa and known and not RECHECK:
            oa = dict(known)
        if not oa:
            found = lookup(e, force=not known)
            oa = dict(known) if known else found["oa"]
            if not oa:
                oa = ntrs_fallback(e) or arxiv_fallback(e) or osti_fallback(e)
                if oa:
                    cache[e["key"]] = {**found, "oa": oa}
            if not oa:
                oa = group_copy(e)
            if oa and check_url(oa["url"]) is not None:
                print(f"\nunreachable, dropping: {e['key']} {oa['url']}")
                oa = group_copy(e)
        e["openAccess"] = {"url": oa["url"], "label": oa["label"]} if oa else None
    record = dict(cache.get(e["key"], {}))
    record.pop("final", None)
    if e["openAccess"]:
        record["final"] = e["openAccess"]
    cache[e["key"]] = record
    doi = record.get("doi")
    if not is_doi(e["doi"]) and doi and is_doi(doi):
        e["doi"] = doi
    e["doiUrl"] = f"https://doi.org/{e['doi']}" if is_doi(e["doi"]) else None


def main():
    entries = dedupe(load_entries())
    done = 0

    def work(e):
        nonlocal done
        resolve(e)
        done += 1
        print(f"\r{done}/{len(entries)}   ", end="", flush=True)

    with ThreadPoolExecutor(CONCURRENCY) as pool:
        list(pool.map(work, entries))
    print()

    CACHE_FILE.write_text(json.dumps(cache, indent=2, ensure_ascii=False), encoding="utf8")
    entries.sort(key=lambda e: (-e["year"], -e["month"], e["title"].casefold()))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(entries, indent=1, ensure_ascii=False) + "\n", encoding="utf8")

    missing = [e for e in entries if not e["openAccess"]]
    print(f"{len(entries) - len(missing)} with a free copy, {len(missing)} without")
    for e in missing:
        print(f"  no free copy: {e['key']} ({e['year']}) {e['doiUrl'] or '[no DOI]'} :: {e['title'][:70]}")


if __name__ == "__main__":
    main()

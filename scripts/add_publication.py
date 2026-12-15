#!/usr/bin/env python3
"""Validates a BibTeX entry submitted through the "New publication" issue form and appends it to
scripts/data/OpenMDAO_submitted.bib. The entry is only parsed, never executed.

Usage: python scripts/add_publication.py --body-file issue.md [--message-file comment.md]
  --body-file     the issue body (or a plain .bib file)
  --message-file  where to write a Markdown report for the issue comment
Exit status: 0 when the entry was added, 1 when it was rejected (the report says why).
"""

import argparse
import json
import os
import re
import sys
from datetime import date
from urllib.parse import quote, urlparse

from pubs import ACCOUNT_REQUIRED, DATA, FILE_SHARING, PAYWALLED, ROOT, VENUE_FIELD, check_url, fetch, is_doi, load_all, norm, norm_doi, parse_bibtex

TARGET = DATA / "OpenMDAO_submitted.bib"
MONTH_NAME = re.compile(r"^(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*$", re.I)
KEY_FORMAT = re.compile(r"^[A-Za-z][A-Za-z0-9_:-]*$")
DOI_FORMAT = re.compile(r"^10\.\d{4,9}/\S+$")

errors: list[str] = []
warnings: list[str] = []
message_file = None


def report(message: str) -> None:
    print(message)
    if message_file:
        with open(message_file, "w", encoding="utf8") as f:
            f.write(message + "\n")


def fail() -> None:
    lines = ["**This entry could not be added.** Please fix the following and edit the issue; it is checked again on every edit.", ""]
    lines += [f"- {e}" for e in errors]
    if warnings:
        lines += ["", "Also worth a look:", *[f"- {w}" for w in warnings]]
    report("\n".join(lines))
    sys.exit(1)


def extract_bibtex(body: str) -> str:
    """The issue form puts the entry under a "### BibTeX entry" heading, usually inside a code fence."""
    m = re.search(r"(?:^|\n)###\s+BibTeX entry\s*\n([\s\S]*?)(?=\n###\s|$)", body, re.I)
    section = m[1] if m else body
    return "\n".join(line for line in section.split("\n") if not re.match(r"^\s*```", line)).strip()


def missing_comma(raw_value: str) -> bool:
    """True when a field value runs on into the next field, i.e. a `=` follows outside any braces or quotes."""
    depth, quoted = 0, False
    for ch in raw_value:
        if ch == '"' and depth == 0:
            quoted = not quoted
        elif quoted:
            continue
        elif ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
        elif ch == "=" and depth == 0:
            return True
    return False


def doi_resolves(doi: str):
    """True or False when doi.org knows the DOI, None when it could not be reached."""
    status, body = fetch(f"https://doi.org/api/handles/{quote(doi, safe='/')}", timeout=20)
    if status == 404:
        return False
    if status == 200:
        try:
            return json.loads(body).get("responseCode") == 1
        except ValueError:
            return None
    return None


def main() -> None:
    global message_file
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--body-file", required=True)
    parser.add_argument("--message-file")
    args = parser.parse_args()
    message_file = args.message_file

    with open(args.body_file, encoding="utf8") as f:
        text = extract_bibtex(f.read())
    if not text:
        errors.append("No BibTeX entry was found in the issue.")
        fail()

    entries, syntax_errors = parse_bibtex(text, strict=True)
    errors.extend(f"BibTeX syntax error: {e}" for e in syntax_errors)
    if errors:
        fail()
    if len(entries) != 1:
        errors.append(f"Expected exactly one BibTeX entry but found {len(entries)}. Submit one paper per issue.")
    if errors:
        fail()

    entry = entries[0]
    for name, value in entry.raw_fields.items():
        if missing_comma(value):
            errors.append(f"The `{name}` field runs into the next one. Is there a comma missing after its closing brace?")
    if errors:
        fail()
    venue_field = VENUE_FIELD.get(entry.type)
    if not venue_field:
        errors.append(
            f"Entry type `@{entry.type}` is not supported. Use `@article`, `@inproceedings`, `@phdthesis` or `@mastersthesis`."
        )
    elif not entry.text(venue_field):
        errors.append(f"`@{entry.type}` entries need a `{venue_field}` field.")
    if not KEY_FORMAT.match(entry.key):
        errors.append(
            f"The citation key `{entry.key}` should start with a letter and use only letters, digits, `_`, `-` or `:` (for example `Smith2026`)."
        )
    if not entry.authors():
        errors.append("Missing `author`. List multiple authors as `First Last and First Last`.")
    if not entry.text("title"):
        errors.append("Missing `title`.")
    year = entry.text("year")
    if not re.fullmatch(r"\d{4}", year) or not 1950 <= int(year) <= date.today().year + 1:
        errors.append("`year` must be a four-digit year, for example `2026`.")
    month = entry.text("month")
    if month and not MONTH_NAME.match(month) and not re.fullmatch(r"(1[0-2]|[1-9])", month):
        errors.append("`month` must be a month name or abbreviation such as `jan` or `june`.")

    doi = norm_doi(entry.get("doi")) if entry.get("doi") else ""
    if not entry.get("doi"):
        warnings.append("No `doi` was given. A DOI lets us find the paper and a free copy automatically.")
    elif not DOI_FORMAT.match(doi):
        errors.append(f"`doi` should look like `10.2514/1.J061234` (got `{entry.text('doi')}`).")
    links = []
    for field in ("url", "pdf"):
        if not entry.get(field):
            continue
        value = entry.link(field)
        host = urlparse(value).hostname or "" if re.fullmatch(r"https://\S+", value) else ""
        if not host:
            errors.append(f"`{field}` must be a full https:// link.")
        elif "." not in host or re.fullmatch(r"[\d.]+", host):
            errors.append(f"`{field}` must point to a public website.")
        elif ACCOUNT_REQUIRED.search(host):
            warnings.append(
                f"The `{field}` link is not used as a free copy: ResearchGate and Academia.edu need an account to read the paper."
            )
        elif FILE_SHARING.search(host):
            warnings.append(f"The `{field}` link is not used as a free copy: file-sharing links such as Dropbox are not accepted.")
        elif PAYWALLED.search(host):
            warnings.append(f"The `{field}` link is not used as a free copy: it points to a publisher page that is usually behind a paywall.")
        else:
            links.append((field, value))

    existing = [e for _, e in load_all()]
    if any(e.key == entry.key for e in existing):
        errors.append(f"The citation key `{entry.key}` is already in use. Choose another, for example `{entry.key}b`.")
    if doi and any(e.get("doi") and norm_doi(e.get("doi")).lower() == doi.lower() for e in existing):
        errors.append(f"A publication with DOI `{doi}` is already listed.")
    if entry.text("title") and any(norm(e.get("title")) == norm(entry.get("title")) for e in existing):
        errors.append("A publication with this title is already listed.")

    # Check that the DOI resolves and that the links load, so a typo does not end up on the site.
    if is_doi(doi) and DOI_FORMAT.match(doi):
        found = doi_resolves(doi)
        if found is False:
            errors.append(f"The DOI `{doi}` does not exist at doi.org. Check it for typos.")
        elif found is None:
            warnings.append(f"Could not check the DOI `{doi}` at doi.org just now.")
    for field, url in links:
        why = check_url(url)
        if why:
            errors.append(f"The `{field}` link {url} could not be loaded ({why}).")
    if errors:
        fail()

    previous = TARGET.read_text(encoding="utf8").rstrip() if TARGET.exists() else ""
    TARGET.write_text((previous + "\n\n" if previous else "") + entry.raw.strip() + "\n", encoding="utf8")

    report(
        "\n".join(
            [
                f"**Entry `{entry.key}` passed the checks.** It is added to `{TARGET.relative_to(ROOT)}` in a pull request. "
                "It appears on the website when a maintainer merges that pull request.",
                *(["", *[f"- {w}" for w in warnings]] if warnings else []),
            ]
        )
    )
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf8") as f:
            f.write(f"key={entry.key}\n")


if __name__ == "__main__":
    main()

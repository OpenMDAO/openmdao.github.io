#!/usr/bin/env node
// Validates a BibTeX entry submitted through the "New publication" issue form and appends it to
// scripts/data/OpenMDAO_submitted.bib. The entry is only parsed, never executed.
// Usage: node scripts/add-publication.mjs --body-file issue.md [--message-file comment.md]
//   --body-file     the issue body (or a plain .bib file)
//   --message-file  where to write a Markdown report for the issue comment
// Exit status: 0 when the entry was added, 1 when it was rejected (the report says why).
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { parse } from '@retorquere/bibtex-parser';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const DATA = path.join(ROOT, 'scripts/data');
const TARGET = path.join(DATA, 'OpenMDAO_submitted.bib');

const arg = (name) => {
  const i = process.argv.indexOf(name);
  return i >= 0 ? process.argv[i + 1] : undefined;
};
const bodyFile = arg('--body-file');
const messageFile = arg('--message-file');
if (!bodyFile) {
  console.error('usage: add-publication.mjs --body-file <file> [--message-file <file>]');
  process.exit(2);
}

// Entry type -> the field that names the venue; these are the types build-publications.mjs understands.
const VENUE_FIELD = { article: 'journal', inproceedings: 'booktitle', phdthesis: 'school', mastersthesis: 'school' };
const MONTHS = /^(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*$/i;

const first = (v) => (Array.isArray(v) ? v[0] : v);
const text = (v) =>
  String(first(v) ?? '')
    .replace(/[{}]/g, '')
    .replace(/\s+/g, ' ')
    .trim();
const norm = (s) =>
  text(s)
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, ' ')
    .trim();
const normDoi = (d) =>
  text(d)
    .replace(/^https?:\/\/(dx\.)?doi\.org\//i, '')
    .replace(/^doi:/i, '')
    .toLowerCase();

// The issue form puts the entry under a "### BibTeX entry" heading, usually inside a code fence.
function extractBibtex(body) {
  const section = /(?:^|\n)###\s+BibTeX entry\s*\n([\s\S]*?)(?=\n###\s|$)/i.exec(body)?.[1] ?? body;
  return section
    .split('\n')
    .filter((line) => !/^\s*```/.test(line))
    .join('\n')
    .trim();
}

const errors = [];
const warnings = [];
const fail = () => {
  const lines = [
    '**This entry could not be added.** Please fix the following and edit the issue; it is checked again on every edit.',
    '',
  ];
  lines.push(...errors.map((e) => `- ${e}`));
  if (warnings.length) lines.push('', 'Also worth a look:', ...warnings.map((w) => `- ${w}`));
  report(lines.join('\n'));
  process.exit(1);
};
function report(message) {
  console.log(message);
  if (messageFile) fs.writeFileSync(messageFile, message + '\n');
}

const input = extractBibtex(fs.readFileSync(bodyFile, 'utf8'));
if (!input) {
  errors.push('No BibTeX entry was found in the issue.');
  fail();
}

const parsed = parse(input, {});
for (const e of parsed.errors) errors.push(`BibTeX syntax error: ${e.error}`);
if (parsed.entries.length !== 1) {
  errors.push(`Expected exactly one BibTeX entry but found ${parsed.entries.length}. Submit one paper per issue.`);
}
if (errors.length) fail();

const entry = parsed.entries[0];
const type = entry.type.toLowerCase();
const fl = entry.fields;

const venueField = VENUE_FIELD[type];
if (!venueField) {
  errors.push(
    `Entry type \`@${entry.type}\` is not supported. Use \`@article\`, \`@inproceedings\`, \`@phdthesis\` or \`@mastersthesis\`.`
  );
} else if (!text(fl[venueField])) {
  errors.push(`\`@${type}\` entries need a \`${venueField}\` field.`);
}
if (!/^[A-Za-z][A-Za-z0-9_:-]*$/.test(entry.key)) {
  errors.push(
    `The citation key \`${entry.key}\` should start with a letter and use only letters, digits, \`_\`, \`-\` or \`:\` (for example \`Smith2026\`).`
  );
}
if (!(fl.author ?? []).length) errors.push('Missing `author`. Use `Given Family and Given Family` form.');
if (!text(fl.title)) errors.push('Missing `title`.');
const year = Number(text(fl.year));
if (!/^\d{4}$/.test(text(fl.year)) || year < 1950 || year > new Date().getFullYear() + 1) {
  errors.push('`year` must be a four-digit year, for example `2026`.');
}
if (fl.month && !MONTHS.test(text(fl.month)) && !/^(1[0-2]|[1-9])$/.test(text(fl.month))) {
  errors.push('`month` must be a month name or abbreviation such as `jan` or `june`.');
}

const doi = fl.doi ? normDoi(fl.doi) : '';
if (!fl.doi) warnings.push('No `doi` was given. A DOI lets us find the paper and a free copy automatically.');
else if (!/^10\.\d{4,9}\/\S+$/.test(doi))
  errors.push(`\`doi\` should look like \`10.2514/1.J061234\` (got \`${text(fl.doi)}\`).`);
const links = [];
for (const f of ['url', 'pdf']) {
  if (!fl[f]) continue;
  const value = text(fl[f]);
  let host = '';
  try {
    host = /^https:\/\/\S+$/.test(value) ? new URL(value).hostname : '';
  } catch {
    // reported below
  }
  if (!host) errors.push(`\`${f}\` must be a full https:// link.`);
  else if (!host.includes('.') || /^[\d.]+$/.test(host)) errors.push(`\`${f}\` must point to a public website.`);
  else links.push({ field: f, url: value });
}

// Compare with what is already published.
const existing = [];
for (const f of fs.readdirSync(DATA).filter((n) => n.endsWith('.bib'))) {
  const { entries } = parse(fs.readFileSync(path.join(DATA, f), 'utf8'), { errorHandler: () => {} });
  existing.push(...entries);
}
if (existing.some((e) => e.key === entry.key)) {
  errors.push(`The citation key \`${entry.key}\` is already in use. Choose another, for example \`${entry.key}b\`.`);
}
if (doi && existing.some((e) => e.fields.doi && normDoi(e.fields.doi) === doi)) {
  errors.push(`A publication with DOI \`${doi}\` is already listed.`);
}
if (text(fl.title) && existing.some((e) => norm(e.fields.title) === norm(fl.title))) {
  errors.push('A publication with this title is already listed.');
}

// Check that the DOI resolves and that the links load, so a typo does not end up on the site.
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
async function reachable(url) {
  let why = 'no response';
  for (let i = 0; i < 3; i++) {
    try {
      const res = await fetch(url, {
        redirect: 'follow',
        headers: { 'User-Agent': 'Mozilla/5.0 (compatible; openmdao-site-check)' },
        signal: AbortSignal.timeout(20000),
      });
      await res.body?.cancel();
      // 403/429 usually means bot protection on an otherwise live page
      if (res.status < 400 || res.status === 403 || res.status === 429) return null;
      why = `HTTP ${res.status}`;
      if (res.status === 404 || res.status === 410) break;
    } catch {
      why = 'no response';
    }
    await sleep(1500 * (i + 1));
  }
  return why;
}
async function doiResolves(d) {
  try {
    const res = await fetch(`https://doi.org/api/handles/${encodeURI(d)}`, { signal: AbortSignal.timeout(20000) });
    if (res.status === 404) return false;
    if (res.ok) return (await res.json()).responseCode === 1;
  } catch {
    // doi.org unreachable: cannot tell
  }
  return null;
}

if (/^10\.\d{4,9}\/\S+$/.test(doi)) {
  const ok = await doiResolves(doi);
  if (ok === false) errors.push(`The DOI \`${doi}\` does not exist at doi.org. Check it for typos.`);
  else if (ok === null) warnings.push(`Could not check the DOI \`${doi}\` at doi.org just now.`);
}
for (const { field, url } of links) {
  const why = await reachable(url);
  if (why) errors.push(`The \`${field}\` link ${url} could not be loaded (${why}).`);
}
if (errors.length) fail();

const previous = fs.existsSync(TARGET) ? fs.readFileSync(TARGET, 'utf8').trimEnd() : '';
fs.writeFileSync(TARGET, (previous ? previous + '\n\n' : '') + entry.input.trim() + '\n');

report(
  [
    `**Entry \`${entry.key}\` passed the checks.** It is added to \`${path.relative(ROOT, TARGET)}\` in a pull request. It appears on the website when a maintainer merges that pull request.`,
    ...(warnings.length ? ['', ...warnings.map((w) => `- ${w}`)] : []),
  ].join('\n')
);
if (process.env.GITHUB_OUTPUT) fs.appendFileSync(process.env.GITHUB_OUTPUT, `key=${entry.key}\n`);

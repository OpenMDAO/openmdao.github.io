#!/usr/bin/env node
// Builds src/data/publications.json from scripts/data/*.bib and looks up free,
// legal copies of each paper (arXiv, NASA NTRS, OSTI, university repositories,
// open-access journals) through the OpenAlex API. Lookups are cached in
// scripts/data/oa-cache.json so reruns are cheap and offline-friendly.
// Research-group publication lists (MDO Lab, BYU FLOW Lab, RPI Optimal Design Lab) are the last fallback for a free copy.
// Manual fixes go in scripts/data/overrides.json: { "<bibkey>": { "url": "...", "label": "..." } | { "url": null } }
// Entries with a verified link (cache[key].final) are not touched on reruns; only entries without a link are looked up again.
// Usage: node scripts/build-publications.mjs [--recheck] [--refresh]
//   --recheck  re-verify that the already-resolved links are still reachable
//   --refresh  redo every lookup from scratch
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { parse } from '@retorquere/bibtex-parser';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const DATA = path.join(ROOT, 'scripts/data');
const OUT = path.join(ROOT, 'src/data/publications.json');
const CACHE_FILE = path.join(DATA, 'oa-cache.json');
const OVERRIDES_FILE = path.join(DATA, 'overrides.json');
const refresh = process.argv.includes('--refresh');
const recheck = refresh || process.argv.includes('--recheck');
const CONCURRENCY = 6;

const GROUP_FILE = path.join(DATA, 'group-index.json');

const cache = fs.existsSync(CACHE_FILE) ? JSON.parse(fs.readFileSync(CACHE_FILE, 'utf8')) : {};
const overrides = fs.existsSync(OVERRIDES_FILE) ? JSON.parse(fs.readFileSync(OVERRIDES_FILE, 'utf8')) : {};

const MONTHS = [
  'january',
  'february',
  'march',
  'april',
  'may',
  'june',
  'july',
  'august',
  'september',
  'october',
  'november',
  'december',
];
const clean = (s = '') => String(s).replace(/[{}]/g, '').replace(/\\&/g, '&').replace(/\s+/g, ' ').trim();
const norm = (s) =>
  clean(s)
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, ' ')
    .trim();
const normDoi = (d) =>
  clean(d)
    .replace(/^https?:\/\/(dx\.)?doi\.org\//i, '')
    .replace(/^doi:/i, '')
    .trim();
const isDoi = (d) => /^10\.\d{4,9}\//.test(d);

// Host -> how trustworthy it is as a free copy. Lower rank wins.
const HOST_RANK = [
  [/arxiv\.org/, 0, 'arXiv'],
  [/ntrs\.nasa\.gov/, 0, 'NASA NTRS'],
  [/osti\.gov/, 0, 'OSTI'],
  [
    /deepblue\.lib\.umich\.edu|hdl\.handle\.net|smartech\.gatech|escholarship|dspace|repository|eprints|orbit\.dtu|hal\.science|hal\.archives|researchgate/,
    1,
    'Repository',
  ],
  [
    /mdpi\.com|copernicus\.org|frontiersin|plos|springeropen|biomedcentral|nature\.com\/articles|aip\.scitation|iopscience|aerospace/,
    2,
    'Open access',
  ],
];
const BAD_HOST = /researchgate\.net|academia\.edu|sci-hub|semanticscholar\.org\/reader/;

function describe(url) {
  for (const [re, rank, label] of HOST_RANK) if (re.test(url)) return { rank, label };
  return { rank: 3, label: 'Open access' };
}

async function oaFetch(url) {
  for (let i = 0; i < 4; i++) {
    let res;
    try {
      res = await fetch(url, {
        headers: { 'User-Agent': 'openmdao-site-build (https://openmdao.github.io)', Accept: 'application/json' },
        signal: AbortSignal.timeout(30000),
      });
    } catch {
      await new Promise((r) => setTimeout(r, 1500 * (i + 1)));
      continue;
    }
    if (res.status === 429 || res.status >= 500) {
      await new Promise((r) => setTimeout(r, 1500 * (i + 1)));
      continue;
    }
    if (!res.ok) return null;
    try {
      return await res.json();
    } catch {
      return null;
    }
  }
  return null;
}

function bestLocation(work) {
  const locs = (work?.locations ?? []).filter((l) => l.pdf_url || l.landing_page_url);
  const cands = locs
    .map((l) => {
      const url = l.pdf_url || l.landing_page_url;
      return { url, pdf: l.pdf_url, oaFlag: l.is_oa, ...describe(l.landing_page_url || l.pdf_url) };
    })
    // OpenAlex doesn't flag NTRS/Deep Blue copies as OA, so trust known repositories either way
    .filter((c) => !BAD_HOST.test(c.url) && (c.oaFlag || c.rank <= 1))
    .filter((c) => !/doi\.org/.test(c.url) || c.oaFlag);
  cands.sort((a, b) => a.rank - b.rank);
  return cands[0] ?? null;
}

// Research-group publication lists that host or link author copies. Each parser returns { title, doi, url } for papers with a copy.
const decodeEntities = (t) =>
  t
    .replace(/&amp;/g, '&')
    .replace(/&quot;/g, '"')
    .replace(/&#39;/g, "'");
const stripTags = (t) => decodeEntities(t.replace(/<[^>]+>/g, ' '));
const GROUP_SOURCES = [
  {
    name: 'MDO Lab',
    page: 'https://mdolab.engin.umich.edu/publications',
    parse(html) {
      const out = [];
      for (const block of html.split('<li><!-- Citation -->').slice(1)) {
        if (!block.includes('>PDF</a>')) continue;
        const key = /@\w+\{([^,]+),/.exec(block)?.[1];
        if (!key) continue;
        out.push({
          title: /title = \{([^\n]*)\},\n/.exec(block)?.[1],
          doi: /doi = \{([^}]*)\}/.exec(block)?.[1],
          url: `https://mdolab.engin.umich.edu/bibliography/${key}.html`,
        });
      }
      return out;
    },
  },
  {
    name: 'BYU FLOW Lab',
    page: 'https://flow.byu.edu/publications/',
    parse(html) {
      const out = [];
      for (const block of html.split('<li><span id=').slice(1)) {
        const pdf = /<a href="([^"]*)">\[PDF\]/.exec(block)?.[1];
        // many [PDF] links just point back at the DOI; those are not a free copy
        if (!pdf || /doi\.org/.test(pdf)) continue;
        out.push({
          title: /title = \{([\s\S]*?)\},?\n/.exec(block)?.[1],
          doi: /doi = \{([^}]*)\}/.exec(block)?.[1],
          url: decodeEntities(pdf),
        });
      }
      return out;
    },
  },
  {
    name: 'RPI Optimal Design Lab',
    page: 'http://www.optimaldesignlab.com/publications/',
    parse(html) {
      const out = [];
      for (const m of html.matchAll(/<a href="([^"]+)"[^>]*>\s*[“"]([\s\S]*?)[,”"]*\s*<\/a>/g)) {
        if (/dropbox/.test(m[1]) || /\.pdf(\?|$)/.test(m[1]))
          out.push({ title: stripTags(m[2]), url: decodeEntities(m[1]) });
      }
      return out;
    },
  },
];

// DOI/title -> copy, per group; cached in scripts/data/group-index.json (--refresh rebuilds it).
async function groupIndex() {
  if (!refresh && fs.existsSync(GROUP_FILE)) return JSON.parse(fs.readFileSync(GROUP_FILE, 'utf8'));
  const index = {};
  for (const src of GROUP_SOURCES) {
    index[src.name] = { byDoi: {}, byTitle: {} };
    try {
      const res = await fetch(src.page, {
        headers: { 'User-Agent': 'openmdao-site-build (https://openmdao.github.io)' },
        signal: AbortSignal.timeout(60000),
      });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      for (const { title, doi, url } of src.parse(await res.text())) {
        if (doi) index[src.name].byDoi[normDoi(doi).toLowerCase()] = url;
        if (title) index[src.name].byTitle[norm(title)] = url;
      }
    } catch (err) {
      console.warn(`could not read ${src.name} publications: ${err.message}`);
    }
  }
  fs.writeFileSync(GROUP_FILE, JSON.stringify(index, null, 1));
  return index;
}
const groups = await groupIndex();
const groupCopy = (e) => {
  for (const [label, idx] of Object.entries(groups)) {
    const url = (isDoi(e.doi) && idx.byDoi[e.doi.toLowerCase()]) || idx.byTitle[norm(e.title)];
    if (url) return { url, landing: url, label };
  }
  return null;
};

async function lookup(entry, force = false) {
  const key = entry.key;
  if (!force && !refresh && cache[key]?.openalex !== undefined) return cache[key];
  let work = null;
  if (entry.doi && isDoi(entry.doi)) {
    work = await oaFetch(`https://api.openalex.org/works/doi:${encodeURIComponent(entry.doi)}`);
  }
  if (!work) {
    const q = encodeURIComponent(entry.title.replace(/[^\w\s-]/g, ' '));
    const r = await oaFetch(
      `https://api.openalex.org/works?search=${q}&per-page=5&filter=publication_year:${entry.year - 1}-${entry.year + 1}`
    );
    work = (r?.results ?? []).find((w) => {
      const a = norm(w.title ?? ''),
        b = norm(entry.title);
      return a === b || (a.length > 20 && (a.startsWith(b.slice(0, 40)) || b.startsWith(a.slice(0, 40))));
    });
  }
  const loc = bestLocation(work);
  const result = {
    openalex: work?.id ?? null,
    doi: work?.doi ? normDoi(work.doi) : null,
    oa: loc ? { url: loc.pdf && loc.rank <= 1 ? loc.pdf : loc.url, landing: loc.url, label: loc.label } : null,
  };
  cache[key] = result;
  return result;
}

async function ntrsFallback(entry) {
  const q = encodeURIComponent(`"${clean(entry.title).replace(/"/g, '')}"`);
  const r = await oaFetch(`https://ntrs.nasa.gov/api/citations/search?q=${q}&page.size=5`);
  const hit = (r?.results ?? []).find((c) => norm(c.title) === norm(entry.title));
  if (!hit) return null;
  const url = `https://ntrs.nasa.gov/citations/${hit.id}`;
  return { url, landing: url, label: 'NASA NTRS' };
}

async function arxivFallback(entry) {
  const q = encodeURIComponent(
    `ti:"${clean(entry.title)
      .replace(/[^\w\s-]/g, ' ')
      .replace(/\s+/g, ' ')}"`
  );
  const res = await fetch(`https://export.arxiv.org/api/query?search_query=${q}&max_results=3`);
  if (!res.ok) return null;
  const xml = await res.text();
  for (const m of xml.matchAll(/<entry>([\s\S]*?)<\/entry>/g)) {
    const title = /<title>([\s\S]*?)<\/title>/.exec(m[1])?.[1] ?? '';
    const id = /<id>(.*?)<\/id>/.exec(m[1])?.[1];
    if (id && norm(title) === norm(entry.title))
      return { url: id.replace('http:', 'https:'), landing: id, label: 'arXiv' };
  }
  return null;
}

async function ostiFallback(entry) {
  const r = await oaFetch(`https://www.osti.gov/api/v1/records?title=${encodeURIComponent(clean(entry.title))}&rows=5`);
  const hit = (Array.isArray(r) ? r : []).find((c) => norm(c.title ?? '') === norm(entry.title));
  if (!hit?.osti_id) return null;
  const url = `https://www.osti.gov/biblio/${hit.osti_id}`;
  return { url, landing: url, label: 'OSTI' };
}

async function reachable(url) {
  for (let i = 0; i < 3; i++) {
    try {
      const res = await fetch(url, {
        method: 'GET',
        redirect: 'follow',
        headers: { 'User-Agent': 'Mozilla/5.0 (compatible; openmdao-site-build)' },
        signal: AbortSignal.timeout(20000),
      });
      // 403/429 usually means bot protection on an otherwise live page
      if (res.status < 400 || res.status === 403 || res.status === 429) return true;
      if (res.status === 404 || res.status === 410) return false;
    } catch {
      // network error or timeout: retry
    }
    await new Promise((r) => setTimeout(r, 2000 * (i + 1)));
  }
  return false;
}

const files = fs
  .readdirSync(DATA)
  .filter((f) => f.endsWith('.bib'))
  .sort();
const entries = [];
for (const f of files) {
  const { entries: es } = parse(fs.readFileSync(path.join(DATA, f), 'utf8'), { errorHandler: () => {} });
  for (const e of es) {
    const fl = e.fields;
    const authors = (fl.author ?? []).map((a) =>
      clean([a.firstName, a.vonPart, a.lastName, a.suffix].filter(Boolean).join(' '))
    );
    // Publication-kind badge. Subject badges (aeronautics, energy, ...) can be appended to `badges` later.
    const kind = /mastersthesis/i.test(e.type)
      ? 'thesis'
      : /thesis/i.test(e.type)
        ? 'dissertation'
        : /article/i.test(e.type)
          ? 'journal'
          : 'conference';
    const year = Number(clean(fl.year));
    if (!year) continue; // malformed entry (no year); a complete duplicate exists elsewhere
    const month = MONTHS.indexOf(clean(fl.month ?? '').toLowerCase());
    entries.push({
      key: e.key,
      badges: [kind],
      title: clean(fl.title),
      authors,
      venue: clean(fl.journal ?? fl.booktitle ?? fl.school ?? ''),
      year,
      month: month >= 0 ? month + 1 : 0,
      volume: clean(fl.volume ?? ''),
      number: clean(fl.number ?? ''),
      pages: clean(fl.pages ?? ''),
      doi: fl.doi ? normDoi(Array.isArray(fl.doi) ? fl.doi[0] : fl.doi) : '',
      bibUrl: clean(fl.pdf ?? fl.url ?? ''),
    });
  }
}
// The three .bib files overlap: drop repeats (same DOI, or same title) and make the remaining keys unique.
const score = (e) => (e.doi ? 4 : 0) + (e.year ? 2 : 0) + e.authors.length * 0.01 + (e.volume ? 1 : 0);
const byId = new Map();
for (const e of entries) {
  const id = isDoi(e.doi) ? `doi:${e.doi.toLowerCase()}` : `title:${norm(e.title)}`;
  const prev = byId.get(id);
  if (!prev || score(e) > score(prev)) byId.set(id, e);
}
const titles = new Map();
for (const e of [...byId.values()]) {
  const t = norm(e.title);
  const prev = titles.get(t);
  if (!prev || score(e) > score(prev)) titles.set(t, e);
}
const deduped = [...titles.values()];
console.log(`${entries.length} entries, ${deduped.length} after removing duplicates`);
entries.length = 0;
const used = new Set();
for (const e of deduped) {
  let k = e.key,
    i = 2;
  while (used.has(k)) k = `${e.key}-${i++}`;
  used.add(k);
  entries.push({ ...e, key: k });
}

const toOpenAccess = (oa) => (oa ? { url: oa.url, label: oa.label } : null);

async function resolve(e) {
  const known = cache[e.key]?.final;
  const ov = overrides[e.key];
  if (ov) {
    // manual overrides are trusted as written
    e.openAccess = ov.url ? { url: ov.url, label: ov.label ?? 'Full text' } : null;
  } else if (known && !recheck) {
    e.openAccess = known;
  } else {
    // entries that already have a link only get here with --recheck; the rest are looked up again
    const found = await lookup(e, !known);
    let oa = known ? { ...known } : found.oa;
    if (!oa) {
      oa = (await ntrsFallback(e)) ?? (await arxivFallback(e)) ?? (await ostiFallback(e));
      if (oa) cache[e.key] = { ...found, oa };
    }
    // Only keep the bib's own pdf link when it's on a genuinely open host (not our old openmdao.org copy)
    if (
      !oa &&
      e.bibUrl &&
      !/openmdao\.org/.test(e.bibUrl) &&
      !BAD_HOST.test(e.bibUrl) &&
      describe(e.bibUrl).rank <= 2
    ) {
      oa = { url: e.bibUrl, landing: e.bibUrl, label: describe(e.bibUrl).label };
    }
    if (!oa) oa = groupCopy(e);
    if (oa && !(await reachable(oa.url))) {
      console.warn(`\nunreachable, dropping: ${e.key} ${oa.url}`);
      oa = groupCopy(e);
    }
    e.openAccess = toOpenAccess(oa);
  }
  cache[e.key] = { ...cache[e.key], final: e.openAccess ?? undefined };
  const doi = cache[e.key].doi;
  if (!isDoi(e.doi) && doi && isDoi(doi)) e.doi = doi;
  e.doiUrl = isDoi(e.doi) ? `https://doi.org/${e.doi}` : null;
}

let done = 0;
const queue = [...entries];
await Promise.all(
  Array.from({ length: CONCURRENCY }, async () => {
    for (let e; (e = queue.shift());) {
      await resolve(e);
      process.stdout.write(`\r${++done}/${entries.length}   `);
    }
  })
);
console.log();

fs.writeFileSync(CACHE_FILE, JSON.stringify(cache, null, 2));
entries.sort((a, b) => b.year - a.year || b.month - a.month || a.title.localeCompare(b.title));
fs.mkdirSync(path.dirname(OUT), { recursive: true });
fs.writeFileSync(OUT, JSON.stringify(entries, null, 1) + '\n');

const missing = entries.filter((e) => !e.openAccess);
console.log(`${entries.length - missing.length} with a free copy, ${missing.length} without`);
for (const e of missing)
  console.log(`  no free copy: ${e.key} (${e.year}) ${e.doiUrl ?? '[no DOI]'} :: ${e.title.slice(0, 70)}`);

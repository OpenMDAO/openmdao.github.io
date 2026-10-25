#!/usr/bin/env node
// One-off importer: pulls published posts/pages from the live WordPress REST API
// (https://openmdao.org) and writes Markdown + downloaded images into this repo.
// Usage: node scripts/import-wp.mjs [--posts] [--pages]
import fs from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import * as cheerio from 'cheerio';
import TurndownService from 'turndown';
import { gfm } from 'turndown-plugin-gfm';

const ORIGIN = 'https://openmdao.org';
// The host's Mod Security rule rejects the default curl/node user agent with a 406.
const UA =
  'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const POST_DIR = path.join(ROOT, 'src/data/post');
const PAGE_DIR = path.join(ROOT, 'src/pages');
const IMG_DIR = path.join(ROOT, 'src/assets/images/blog');

// Pages to convert to Markdown pages: wp id -> output slug. The home page, Publications,
// Install and What-is-OpenMDAO are hand-built in src/pages.
const PAGES = {
  872450: 'docs_index',
  1254: 'openmdao_docs',
  872352: 'dymos-documentation',
  872070: 'newdocs_list',
  1225: 'twodocs_list',
  52: 'archive',
  438547: 'conceptual-demos-openmdao-2-x',
  872125: 'openmdao-timeline-of-success-and-failure',
};

const get = async (url, tries = 3) => {
  for (let i = 0; i < tries; i++) {
    const res = await fetch(url, { headers: { 'User-Agent': UA } });
    if (res.ok) return res;
    if (i === tries - 1) throw new Error(`${res.status} ${url}`);
  }
};
const getJson = async (url) => (await get(url)).json();

const slugs = { posts: new Map(), pages: new Map() };
const warnings = [];

const toLocal = (u) => {
  try {
    const url = new URL(u, ORIGIN);
    if (!/^(www\.)?openmdao\.org$/.test(url.hostname)) return null;
    return url;
  } catch {
    return null;
  }
};

const IMG_EXT = /\.(png|jpe?g|gif|webp|svg|avif)$/i;

async function download(u, slug) {
  const url = new URL(u, ORIGIN);
  const base = decodeURIComponent(url.pathname.split('/').pop()).replace(/[^\w.-]+/g, '_');
  const rel = path.join(slug, base);
  const dest = path.join(IMG_DIR, rel);
  try {
    await fs.access(dest);
  } catch {
    const res = await get(url.toString().replace(/^http:/, 'https:'));
    await fs.mkdir(path.dirname(dest), { recursive: true });
    await fs.writeFile(dest, Buffer.from(await res.arrayBuffer()));
  }
  return { rel: rel.split(path.sep).join('/'), dest };
}

function rewriteLink(href) {
  const url = toLocal(href);
  if (!url) return href;
  const p = url.pathname.replace(/\/+$/, '');
  const q = url.searchParams;
  const id = q.get('p') || q.get('page_id');
  if (id) {
    if (slugs.posts.has(id)) return `/${slugs.posts.get(id)}/`;
    if (slugs.pages.has(id)) return rewriteLink(`${ORIGIN}/${slugs.pages.get(id)}/`);
  }
  const seg = p.split('/').filter(Boolean);
  if (seg.length === 0) return '/';
  if (seg.length === 1) {
    const s = seg[0];
    if (slugs.posts.has(`slug:${s}`)) return `/${s}/${url.hash}`;
    const map = {
      news: '/blog/',
      publications: '/publications/',
      downloads: '/#getting-started',
      'what-is-openmdao': '/what-is-openmdao/',
    };
    if (map[s]) return map[s] + url.hash;
    if (Object.values(PAGES).includes(s)) return `/${s}/${url.hash}`;
  }
  return href.replace(/^http:/, 'https:');
}

function makeTurndown() {
  const td = new TurndownService({
    headingStyle: 'atx',
    codeBlockStyle: 'fenced',
    bulletListMarker: '-',
    emDelimiter: '*',
  });
  td.use(gfm);
  td.addRule('keepEmbeds', {
    filter: ['iframe', 'video', 'audio'],
    replacement: (_c, node) => `\n\n${node.outerHTML}\n\n`,
  });
  td.addRule('figure', {
    filter: 'figure',
    replacement: (content) => `\n\n${content.trim()}\n\n`,
  });
  td.addRule('figcaption', {
    filter: 'figcaption',
    replacement: (content) => `\n*${content.trim()}*\n`,
  });
  td.addRule('pre', {
    filter: (node) => node.nodeName === 'PRE',
    replacement: (_c, node) => {
      const code = node.textContent.replace(/\n$/, '');
      return `\n\n\`\`\`\n${code}\n\`\`\`\n\n`;
    },
  });
  return td;
}

async function convert(html, slug) {
  const $ = cheerio.load(`<div id="root">${html}</div>`, null, false);
  $('script, style, noscript, .sharedaddy, .jp-relatedposts').remove();

  $('[class*="wp-block-"]').each((_, el) => {
    // Gutenberg wrapper classes carry no meaning in Markdown
    $(el).removeAttr('style');
  });

  // [caption] shortcodes survive as plain text in some old posts
  let inner = $('#root')
    .html()
    .replace(/\[caption[^\]]*\]/g, '')
    .replace(/\[\/caption\]/g, '')
    .replace(/\[(?:embed|gallery|do_widget|download-folder|youtube)[^\]]*\](?:[^[]*\[\/(?:embed|youtube)\])?/g, '');
  const $2 = cheerio.load(`<div id="root">${inner}</div>`, null, false);

  // Download images, unwrap links that only point at a full-size copy of the same image
  const imgs = $2('img').toArray();
  for (const el of imgs) {
    const $el = $2(el);
    const src = $el.attr('src');
    const local = src && toLocal(src);
    if (local && IMG_EXT.test(local.pathname)) {
      try {
        const { rel } = await download(src, slug);
        $el.attr('src', `~/assets/images/blog/${rel}`);
      } catch (e) {
        warnings.push(`image failed: ${src} (${e.message})`);
      }
    }
    $el.removeAttr('srcset');
    $el.removeAttr('sizes');
    const parent = $el.parent('a');
    const ph = parent.attr('href');
    if (parent.length && ph && IMG_EXT.test(ph.split('?')[0])) parent.replaceWith($el);
  }

  $2('a[href]').each((_, el) => {
    const $el = $2(el);
    $el.attr('href', rewriteLink($el.attr('href')));
  });

  let md = makeTurndown().turndown($2('#root').html());
  // Local images use ~/ alias; make them relative to the markdown file instead
  return md.replace(/\n{3,}/g, '\n\n').trim() + '\n';
}

const yaml = (v) => JSON.stringify(v);
const decode = (s) => cheerio.load(`<p>${s}</p>`)('p').text();

async function importPosts() {
  const posts = [];
  for (let page = 1; ; page++) {
    const res = await get(`${ORIGIN}/wp-json/wp/v2/posts?per_page=100&page=${page}&_embed=wp:featuredmedia,wp:term`);
    posts.push(...(await res.json()));
    if (page >= Number(res.headers.get('x-wp-totalpages') || 1)) break;
  }
  console.log(`fetched ${posts.length} posts`);
  for (const p of posts) {
    slugs.posts.set(String(p.id), p.slug);
    slugs.posts.set(`slug:${p.slug}`, p.slug);
  }
  await fs.mkdir(POST_DIR, { recursive: true });
  for (const f of await fs.readdir(POST_DIR))
    if (f.endsWith('.md') || f.endsWith('.mdx')) await fs.rm(path.join(POST_DIR, f));

  for (const p of posts) {
    const body = (await convert(p.content.rendered, p.slug)).replace(
      /~\/assets\/images\/blog\//g,
      '../../assets/images/blog/'
    );
    const terms = (p._embedded?.['wp:term'] ?? []).flat();
    const cats = terms
      .filter((t) => t.taxonomy === 'category' && t.slug !== 'uncategorized')
      .map((t) => decode(t.name));
    const tags = terms.filter((t) => t.taxonomy === 'post_tag').map((t) => decode(t.name));
    let image;
    const media = p._embedded?.['wp:featuredmedia']?.[0];
    if (media?.source_url) {
      try {
        const { rel } = await download(media.source_url, p.slug);
        image = `~/assets/images/blog/${rel}`;
      } catch (e) {
        warnings.push(`featured image failed for ${p.slug}: ${e.message}`);
      }
    }
    const excerpt = decode(p.excerpt.rendered.replace(/<[^>]+>/g, ' '))
      .replace(/\s+/g, ' ')
      .replace(/\s*(\[…\]|…|\.\.\.)?\s*(Continue reading|Read more).*$/i, '')
      .replace(/\s*\[…\]$/, '')
      .trim();
    const fm = [
      '---',
      `title: ${yaml(decode(p.title.rendered))}`,
      `publishDate: ${p.date_gmt}Z`,
      p.modified_gmt !== p.date_gmt ? `updateDate: ${p.modified_gmt}Z` : null,
      excerpt ? `excerpt: ${yaml(excerpt.slice(0, 280))}` : null,
      image ? `image: ${yaml(image)}` : null,
      cats[0] ? `category: ${yaml(cats[0])}` : null,
      tags.length ? `tags: ${yaml(tags)}` : null,
      '---',
    ].filter(Boolean);
    await fs.writeFile(path.join(POST_DIR, `${p.slug}.md`), `${fm.join('\n')}\n\n${body}`);
  }
}

async function importPages() {
  await fs.mkdir(PAGE_DIR, { recursive: true });
  for (const [id, slug] of Object.entries(PAGES)) {
    slugs.pages.set(id, slug);
  }
  for (const [id, slug] of Object.entries(PAGES)) {
    const p = await getJson(`${ORIGIN}/wp-json/wp/v2/pages/${id}`);
    const body = (await convert(p.content.rendered, `page-${slug}`)).replace(
      /~\/assets\/images\/blog\//g,
      '~/assets/images/blog/'
    );
    const title = decode(p.title.rendered);
    const fm = ['---', `layout: '~/layouts/MarkdownLayout.astro'`, `title: ${yaml(title)}`, '---'];
    await fs.writeFile(path.join(PAGE_DIR, `${slug}.md`), `${fm.join('\n')}\n\n${body}`);
    console.log(`page ${slug}`);
  }
}

const args = new Set(process.argv.slice(2));
const all = !args.has('--posts') && !args.has('--pages');
// Post slugs are needed for link rewriting even when only pages are converted.
if (args.has('--pages') && !args.has('--posts')) {
  const r = await getJson(`${ORIGIN}/wp-json/wp/v2/posts?per_page=100&_fields=id,slug`);
  const r2 = await getJson(`${ORIGIN}/wp-json/wp/v2/posts?per_page=100&page=2&_fields=id,slug`);
  for (const p of [...r, ...r2]) {
    slugs.posts.set(String(p.id), p.slug);
    slugs.posts.set(`slug:${p.slug}`, p.slug);
  }
}
if (all || args.has('--pages')) for (const [id, slug] of Object.entries(PAGES)) slugs.pages.set(id, slug);
if (all || args.has('--posts')) await importPosts();
if (all || args.has('--pages')) await importPages();
if (warnings.length) console.log('\nWarnings:\n' + warnings.join('\n'));

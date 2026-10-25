# openmdao.github.io

Source of the [OpenMDAO](https://openmdao.org) website, a static site built with [Astro](https://astro.build) and the [AstroWind](https://github.com/arthelokyo/astrowind) template, deployed to GitHub Pages.

## Development

    npm install
    npm run dev      # http://localhost:4321
    npm run build    # static output in dist/
    npm run check    # astro check, eslint, prettier

## Content

- Blog posts: `src/data/post/*.md` (imported from the old WordPress site; add new ones in the same format).
- Pages: `src/pages/` (`index.astro`, `what-is-openmdao.md`, `publications.astro`, and imported documentation index pages).
- Navigation: `src/navigation.ts`. Site settings: `src/config.yaml`.

## Publications

`src/pages/publications.astro` renders `src/data/publications.json`, which is generated from the BibTeX files in `scripts/data/`:

    node scripts/build-publications.mjs            # uses scripts/data/oa-cache.json for lookups
    node scripts/build-publications.mjs --refresh  # redo all lookups

For each paper the script looks for a free, legal copy (OpenAlex, NASA NTRS, arXiv, OSTI, university repositories, open-access journals) and checks that the link is reachable. No PDFs are stored in this repository. Fix individual entries in `scripts/data/overrides.json`:

    { "<bibkey>": { "url": "https://...", "label": "Author copy" } }   // set a link
    { "<bibkey>": { "url": null } }                                   // force no free link

## WordPress import

`scripts/import-wp.mjs` was used once to pull posts and pages from the live WordPress site. Re-running it overwrites `src/data/post`.

## License

Apache 2.0 for OpenMDAO content; the AstroWind template is MIT licensed (see `LICENSE.md`).

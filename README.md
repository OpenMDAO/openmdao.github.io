# openmdao.github.io

Source of the [OpenMDAO](https://openmdao.org) website, a static site built with [Astro](https://astro.build) and the [AstroWind](https://github.com/arthelokyo/astrowind) template, deployed to GitHub Pages.

## Development

    npm install
    npm run dev      # http://localhost:4321
    npm run build    # static output in dist/
    npm run check    # astro check, eslint, prettier

## Content

- Blog: disabled (`apps.blog.isEnabled: false` in `src/config.yaml`). News, questions and announcements live in [GitHub Discussions](https://github.com/OpenMDAO/OpenMDAO/discussions); `/blog` and `/news` redirect there. The imported WordPress posts were removed from the tree and remain in git history.
- Pages: `src/pages/` (`index.astro`, `what-is-openmdao.md`, `publications.astro`, and imported documentation index pages).
- Navigation: `src/navigation.ts`. Site settings: `src/config.yaml`.

## Publications

`src/pages/publications.astro` renders `src/data/publications.json`, which is generated from the BibTeX files in `scripts/data/`:

    pixi run publications                    # only looks up papers that have no link yet (seconds)
    pixi run publications -- --recheck       # also re-verify the links we already have
    pixi run publications -- --refresh       # redo every lookup from scratch

Each paper gets a badge for its kind (journal, conference, thesis, dissertation) from its BibTeX entry type. The page can be filtered by badge, and the selection is kept in the URL (`?badges=journal,conference`). Further badge groups, such as subject matter, can be added to the `groups` list in `publications.astro` and to each entry's `badges` array.

For each paper the script looks for a free, legal copy (OpenAlex, NASA NTRS, arXiv, OSTI, university repositories, open-access journals) and checks that the link is reachable. As a last resort it uses the publication lists of the MDO Lab (Michigan), BYU FLOW Lab and RPI Optimal Design Lab, which are scraped once into `scripts/data/group-index.json` (`--refresh` rebuilds it). Resolved links are remembered in `scripts/data/oa-cache.json`. No PDFs are stored in this repository. Fix individual entries in `scripts/data/overrides.json`:

    { "<bibkey>": { "url": "https://...", "label": "Author copy" } }   // set a link
    { "<bibkey>": { "url": null } }                                   // force no free link

## WordPress import

`scripts/import-wp.mjs` was used once to pull posts and pages from the live WordPress site. Re-running it would recreate `src/data/post`, which is intentionally empty now.

## License

Apache 2.0 for OpenMDAO content; the AstroWind template is MIT licensed (see `LICENSE.md`).

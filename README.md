# openmdao.github.io

Source of the [OpenMDAO](https://openmdao.org) website, a static site built with [Astro](https://astro.build) and the [AstroWind](https://github.com/arthelokyo/astrowind) template, deployed to GitHub Pages.

## Development

    npm install
    npm run dev      # http://localhost:4321
    npm run build    # static output in dist/
    npm run check    # astro check, eslint, prettier

## Deployment

The `main` branch holds the source only. The site is published from the `gh-pages` branch, which contains nothing but the contents of `dist/`:

    pixi run deploy               # builds, then commits dist/ to the local gh-pages branch
    git push --force origin gh-pages   # publishes it

The `Deploy to GitHub Pages` workflow (`.github/workflows/deploy.yml`) runs `pixi run deploy` on every push to `main` and can be started by hand from the Actions tab (Run workflow); inside GitHub Actions the script also pushes `gh-pages`. `pixi run deploy` replaces the local `gh-pages` branch with a single new commit, so the push needs `--force`. In the repository settings, set Pages to deploy from the `gh-pages` branch, `/ (root)` folder.

## Content

- News, questions and announcements: [GitHub Discussions](https://github.com/OpenMDAO/OpenMDAO/discussions). `/blog` and `/news` redirect there.
- Pages: `src/pages/` (`index.astro`, `what-is-openmdao.md`, `publications.astro`, and imported documentation index pages). See [Editing the home page](#editing-the-home-page).
- Navigation: `src/navigation.ts`. Site settings: `src/config.yaml`.

## Editing the home page

`src/pages/index.astro` is built from two kinds of content:

- **Markdown text sections**, edited as plain Markdown in `src/data/home/`:

  | File                               | Section                       |
  | ---------------------------------- | ----------------------------- |
  | `src/data/home/more-info.md`       | Looking for more info?        |
  | `src/data/home/cite.md`            | Cite us                       |
  | `src/data/home/getting-started.md` | Getting started with OpenMDAO |

- **Components and data in `index.astro`**: the hero, the "Why use OpenMDAO?" cards (the `items` list passed to `Features2`) and the "Featured applications" grid (the `applications` array at the top of the file, with images in `src/assets/images/home/`).

To change the wording, links, repository list, citation or install command, edit the Markdown file and nothing else. Run `npm run dev` to see the result.

How the Markdown files are used:

- `index.astro` imports each file as a component (`import { Content as Cite } from '~/data/home/cite.md'`) and renders it inside a `WidgetWrapper` that supplies the section's `Headline` (the `<h2>` title). The title therefore lives in `index.astro`, not in the Markdown. Start headings inside the Markdown files at `###`.
- The Markdown is rendered inside a `prose` wrapper (Tailwind Typography), which gives links, lists, headings and code blocks their styling. Fenced code blocks are syntax-highlighted, so give them a language (` ```bash `, ` ```bibtex `).
- These files are not pages and not a content collection, so they get no URL of their own and need no frontmatter.
- Link to other pages of this site with a root-relative URL (`[publications](/publications/)`) and to anything else with the full URL.
- `npm run check` runs Prettier over the Markdown files; `npx prettier --write src/data/home` fixes formatting.

To add a section, create `src/data/home/<name>.md`, import it in `index.astro`, and add a block next to the others:

    <WidgetWrapper id="my-section">
      <Headline title="My section" />
      <div class={proseClass}><MySection /></div>
    </WidgetWrapper>

The `id` becomes the anchor (`/#my-section`), and the header or footer can link to it in `src/navigation.ts`.

## Publications

`src/pages/publications.astro` renders `src/data/publications.json`, which is generated from the BibTeX files in `scripts/data/`:

    pixi run publications                    # only looks up papers that have no link yet (seconds)
    pixi run publications -- --recheck       # also re-verify the links we already have
    pixi run publications -- --refresh       # redo every lookup from scratch

Each paper gets a badge for its kind (journal, conference, thesis, dissertation) from its BibTeX entry type. The page can be filtered by badge, and the selection is kept in the URL (`?badges=journal,conference`). Further badge groups, such as subject matter, can be added to the `groups` list in `publications.astro` and to each entry's `badges` array.

For each paper the script looks for a free, legal copy (OpenAlex, NASA NTRS, arXiv, OSTI, university repositories, open-access journals) and checks that the link is reachable. As a last resort it uses the publication lists of the MDO Lab (Michigan), BYU FLOW Lab and RPI Optimal Design Lab, which are scraped once into `scripts/data/group-index.json` (`--refresh` rebuilds it). Resolved links are remembered in `scripts/data/oa-cache.json`. No PDFs are stored in this repository. Fix individual entries in `scripts/data/overrides.json`:

    { "<bibkey>": { "url": "https://...", "label": "Author copy" } }   // set a link
    { "<bibkey>": { "url": null } }                                   // force no free link

## License

Apache 2.0 for OpenMDAO content; the AstroWind template is MIT licensed (see `LICENSE.md`).

# openmdao.github.io

Source of the [OpenMDAO](https://openmdao.org) website, a static site built with [Astro](https://astro.build) and the [AstroWind](https://github.com/arthelokyo/astrowind) template, deployed to GitHub Pages.

## Suggest a publication

If a paper, thesis or conference paper used OpenMDAO and is missing from the [publications page](https://openmdao.github.io/publications/), anyone with a GitHub account can add it:

1. Open the [New publication form](https://github.com/OpenMDAO/openmdao.github.io/issues/new?template=new-publication.yml).
2. Get a BibTeX entry for the paper. The publisher's page, Google Scholar ("Cite" then "BibTeX") and Zotero all export one.
3. Paste that single entry into the **BibTeX entry** box and submit the issue.

The entry must be an `@article`, `@inproceedings`, `@phdthesis` or `@mastersthesis` with `author`, `title`, `year` and the venue (`journal`, `booktitle` or `school`). Adding the `doi` is strongly recommended, because it lets the site find a free copy of the paper. If you know a legal free copy (author version, institutional repository, arXiv, NASA NTRS), put its link in `url` or `pdf` and the page will link to it (if the link loads). Links to ResearchGate and Academia.edu are not used, because reading a paper there requires an account. For example:

    @article{Smith2026,
      author = {Jane Q. Smith and John Doe},
      title = {Gradient-Based Design of a Hybrid-Electric Aircraft with OpenMDAO},
      journal = {Journal of Aircraft},
      year = {2026},
      doi = {10.2514/1.C037000}
    }

A bot checks the entry within a minute or so. If something is wrong, for example a missing field, a typo in the DOI, a link that does not load or a paper that is already listed, it comments on your issue with what to fix. Edit the issue to correct it and the check runs again. When the entry passes, the bot opens a pull request for a maintainer to review, and the paper appears on the website once that is merged. [Adding a publication](#adding-a-publication) below describes what happens behind the scenes.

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

`src/pages/publications.astro` renders `src/data/publications.json`, which is generated by `scripts/build_publications.py` (Python, run through pixi) from the BibTeX files in `scripts/data/`. Titles and venues are shown with the capitalisation used in the BibTeX entry:

    pixi run publications                    # only looks up papers that have no link yet (seconds)
    pixi run publications -- --recheck       # also re-verify the links we already have
    pixi run publications -- --refresh       # redo every lookup from scratch

Each paper gets a badge for its kind (journal, conference, thesis, dissertation) from its BibTeX entry type. The page can be filtered by badge, and the selection is kept in the URL (`?badges=journal,conference`). Further badge groups, such as subject matter, can be added to the `groups` list in `publications.astro` and to each entry's `badges` array.

For each paper the script uses the free copy given in the entry's `url` or `pdf` field when that link loads (links to ResearchGate and Academia.edu, which need an account, and to paywalled publisher pages are skipped). Otherwise it looks for a free, legal copy (OpenAlex, NASA NTRS, arXiv, OSTI, university repositories, open-access journals) and checks that the link is reachable. As a last resort it uses the publication lists of the MDO Lab (Michigan), BYU FLOW Lab and RPI Optimal Design Lab, which are scraped once into `scripts/data/group-index.json` (`--refresh` rebuilds it). Resolved links are remembered in `scripts/data/oa-cache.json`. No PDFs are stored in this repository. Fix individual entries in `scripts/data/overrides.json`:

    { "<bibkey>": { "url": "https://...", "label": "Author copy" } }   // set a link
    { "<bibkey>": { "url": null } }                                   // force no free link

The OpenAlex lookups work without an API key, but then share a small daily budget with everyone on the same network. Set `OPENALEX_API_KEY` (a free key from https://openalex.org/settings/api) in your shell, and as a repository secret of the same name for the deploy workflow. The key is never printed or stored.

### Finding new publications

    pixi run find-publications                    # search papers from last year onward, then review them
    pixi run find-publications -- --since 2020    # or from an earlier year
    pixi run find-publications -- --review        # continue reviewing the last list, without searching
    pixi run find-publications -- --no-review     # only write the list
    pixi run find-publications -- --accept <ID> [<ID> ...]   # decide without the review screen
    pixi run find-publications -- --reject <ID> [<ID> ...]

`scripts/find_publications.py` asks OpenAlex for papers that cite the OpenMDAO, Dymos, pyCycle or OpenAeroStruct papers, and for papers whose title or abstract names OpenMDAO, pyCycle, OpenAeroStruct or OpenConcept. Citing OpenMDAO is not enough: a candidate's title or abstract must name OpenMDAO or a tool built on it, so papers that mention it only in passing are left out. Names that other fields also use (Dymos, MPhys, Aviary, WISDEM) only count in papers that cite one of those papers. Papers already in the BibTeX files, or listed in `scripts/data/rejected.json`, are skipped. Without an API key each query stops at 200 results.

After the search a full-screen review (`scripts/review_tui.py`, built on Python's `curses`) shows one paper at a time: its authors, venue, link and the abstract sentences that name the tool, so you can check that the paper really uses it. Papers that cite OpenMDAO but have no abstract in OpenAlex come last; press `o` to open them. Keys: `a` accept, `r` reject, `space`/`→` next, `←` back, `u` undo, `o` open the paper in the browser, `b` show the BibTeX, `↑`/`↓` scroll, `q` save and quit. Decisions are saved as you make them, so after Ctrl-C (or with `--review` later) you can carry on where you stopped.

Quitting applies the decisions. Accepted papers get their generated BibTeX appended to `scripts/data/OpenMDAO_2023plus.bib`, or for older papers to the journal, conference or thesis file. Review those entries (venue names, capitalisation) before committing, then run `pixi run publications`. Rejected papers go to `scripts/data/rejected.json` so they are not suggested again; commit that file too. Undecided papers stay in the list for the next `--review`. The list is also written to `scripts/candidates/candidates.md` (not committed) for reading, and `--accept`/`--reject` take the IDs shown there (usually the DOI).

### Adding a publication

Anyone can suggest a paper with the **New publication** issue form (Issues → New issue). It asks for one BibTeX entry and explains which fields are used. The `Add publication` workflow then:

1. validates the entry (supported type, required fields, no duplicate key, DOI or title), checks that the DOI exists at doi.org and that any `url` or `pdf` link loads, and comments on the issue with anything to fix; the check runs again each time the issue is edited,
2. appends a valid entry to `scripts/data/OpenMDAO_submitted.bib` and opens a pull request (branch `publication/issue-<n>`) that closes the issue when merged. The pull request changes only the BibTeX file.

Nothing reaches the site until a maintainer merges that pull request. The push to `main` then runs the deploy workflow, which sees that a `.bib` file changed, runs `pixi run publications` (this looks up a free copy of the new paper), commits the refreshed `src/data/publications.json` and `scripts/data/oa-cache.json` back to `main`, and publishes the site. If two submissions are open at once, the second pull request conflicts after the first is merged; edit its issue (or close and reopen it) to regenerate the branch from the current `main`.

The same check can be run by hand with `pixi run add-publication -- --body-file entry.bib`; it appends to `scripts/data/OpenMDAO_submitted.bib`, so discard that change afterwards. The workflows need Settings → Actions → General → "Allow GitHub Actions to create and approve pull requests" to be enabled, and `main` must allow the `github-actions` bot to push (if it cannot, the site is still deployed with the new data, but the refreshed data files are not committed).

## License

Apache 2.0 for OpenMDAO content; the AstroWind template is MIT licensed (see `LICENSE.md`).

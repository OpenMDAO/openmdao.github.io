# openmdao.github.io

Source of the [OpenMDAO website](https://openmdao.github.io), a static site built with [Astro](https://astro.build) on the [AstroWind](https://github.com/arthelokyo/astrowind) template and published with GitHub Pages.

## Suggest a publication

If a paper or thesis that uses OpenMDAO is missing from the [publications page](https://openmdao.github.io/publications/), anyone with a GitHub account can add it:

1. Open the [New publication form](https://github.com/OpenMDAO/openmdao.github.io/issues/new?template=new-publication.yml).
2. Paste one BibTeX entry for the paper (Google Scholar, Zotero and publisher pages all export one) and submit.

Use `@article`, `@inproceedings`, `@phdthesis` or `@mastersthesis` with `author`, `title`, `year` and the venue (`journal`, `booktitle` or `school`). Include the `doi` if there is one. If you know a legal free copy (author version, university repository, arXiv, NASA NTRS), put its link in `url`.

A bot checks the entry within a minute or so and comments on the issue if anything needs fixing; edit the issue and it checks again. A valid entry becomes a pull request, and the paper appears on the site once a maintainer merges it.

## Development

Everything runs through [pixi](https://pixi.sh), which provides the pinned Node.js and Python, so you don't need either installed.

    pixi run install    # once, and again after package-lock.json changes
    pixi run dev        # http://localhost:4321, reloads as you edit
    pixi run check      # type checks, ESLint and Prettier: run before committing
    pixi run fix        # fix ESLint and Prettier issues
    pixi run build      # static site in dist/
    pixi run preview    # serve dist/

## Where things are

| To change                                                              | Edit                                                                    |
| ---------------------------------------------------------------------- | ----------------------------------------------------------------------- |
| Home page text: "Looking for more info?", "Cite us", "Getting started" | `src/data/home/*.md` (plain Markdown)                                   |
| Home page header, "Why use OpenMDAO?" cards, featured applications     | `src/pages/index.astro` (images in `src/assets/images/home/`)           |
| What is OpenMDAO?                                                      | `src/pages/what-is-openmdao.astro` (the text is at the top of the file) |
| The diagram on that page                                               | `src/components/widgets/MdaoSpectrum.astro`                             |
| Header and footer links                                                | `src/navigation.ts`                                                     |
| Site title, description and other settings                             | `src/config.yaml`                                                       |
| Logo (light and dark versions)                                         | `src/assets/branding/`                                                  |
| Which papers are listed                                                | the BibTeX files in `scripts/data/` (see [Publications](#publications)) |

In the home page Markdown files, the section title comes from `index.astro`, so start any headings at `###`. Link to pages of this site with a root-relative URL such as `/publications/`.

## Publications

The publications page is generated from the BibTeX files in `scripts/data/`. Three tasks work with them:

| Task                          | What it does                                                                                                                                    | Who runs it                                                               |
| ----------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------- |
| `pixi run find-publications`  | Searches for papers that use OpenMDAO and aren't listed yet, lets you accept or reject each one, and adds the accepted ones to the BibTeX files | A maintainer, from time to time                                           |
| `pixi run add-publication`    | Checks an entry submitted through the issue form and adds it to `scripts/data/OpenMDAO_submitted.bib`                                           | The `Add publication` workflow                                            |
| `pixi run build-publications` | Turns the BibTeX files into `src/data/publications.json`, the data the page shows, with a DOI link and a free copy for each paper               | The deploy workflow, after any `.bib` change, or you, to preview the page |

In short: **find** and **add** change which papers are listed, and **build** turns that list into the page.

### Finding new papers

    pixi run find-publications                   # papers from last year onward
    pixi run find-publications -- --since 2020   # or from an earlier year
    pixi run find-publications -- --review       # carry on with an interrupted review

A paper only qualifies when its title or abstract names OpenMDAO or a tool built on it, so papers that merely cite OpenMDAO are left out. The review screen shows one paper at a time with the sentences that name the tool, and lists its keys along the bottom. Quitting adds accepted papers to the BibTeX files and rejected ones to `scripts/data/rejected.json`, so neither comes up again. Check the new entries (venue names, capitalisation), run `pixi run build-publications`, and commit the BibTeX files, `rejected.json` and the rebuilt data. The search rules and other options are described at the top of `scripts/find_publications.py`.

Set `OPENALEX_API_KEY` (a free key from https://openalex.org/settings/api) in your shell. Without it, searches stop at 200 results per query and share a small daily allowance with everyone on your network. The deploy workflow reads a repository secret of the same name.

### Submitted papers

The `Add publication` workflow checks each issue-form submission (supported type, required fields, a DOI that exists, links that load, not already listed), comments on the issue with anything to fix, and opens a pull request that changes only `scripts/data/OpenMDAO_submitted.bib`. When it's merged, the deploy workflow rebuilds the publications data, commits it back to `main` and publishes the site. The workflows need "Allow GitHub Actions to create and approve pull requests" (Settings → Actions → General), and `main` must let the `github-actions` bot push.

### Free copies

`build-publications` links each paper to a free, legal copy when it can find one: the entry's own `url` or `pdf`, then OpenAlex, NASA NTRS, arXiv, OSTI, university repositories, open-access journals and a few research groups' publication lists. Copies on ResearchGate, Academia.edu, Dropbox and paywalled publisher pages are never used, and no PDFs are stored in this repository. Results are cached in `scripts/data/oa-cache.json`: add `-- --recheck` to re-verify the links, or `-- --refresh` to look everything up again. To set or remove one paper's link by hand, add it to `scripts/data/overrides.json`:

    { "<bibkey>": { "url": "https://...", "label": "Author copy" } }   // use this link
    { "<bibkey>": { "url": null } }                                   // no free link

## Deployment

Every push to `main` runs the `Deploy to GitHub Pages` workflow: it rebuilds the publications data if a `.bib` file changed, builds the site and publishes it to the `gh-pages` branch, which GitHub Pages serves (Settings → Pages: deploy from the `gh-pages` branch, `/ (root)`). To publish by hand, run `pixi run deploy` and then `git push --force origin gh-pages`.

## License

Apache 2.0 for OpenMDAO content; the AstroWind template is MIT licensed (see `LICENSE.md`).

---
layout: '~/layouts/MarkdownLayout.astro'
title: 'Documentation'
---

## Live documentation

Each project publishes documentation for its current release and development version, kept up to date as the project evolves.

- [OpenMDAO](https://openmdao.github.io/OpenMDAO)
- [Dymos](https://openmdao.github.io/dymos/)
- [Aviary](https://openmdao.github.io/Aviary/)

## Archived documentation

Documentation for older releases is not hosted online. Instead, every GitHub release of OpenMDAO and Dymos includes its documentation as a downloadable `.tar.gz` asset, which you can view locally.

1. Open the release list for [OpenMDAO](https://github.com/OpenMDAO/OpenMDAO/releases) or [Dymos](https://github.com/OpenMDAO/dymos/releases) and find the version you want.
2. From that release's **Assets**, download the archive named `<project>-<version>-docs.tar.gz`, for example `openmdao-3.45.2-docs.tar.gz`.
3. Extract it, then serve the extracted folder with Python's built-in web server:

   ```bash
   tar -xzf openmdao-3.45.2-docs.tar.gz
   cd openmdao-3.45.2-docs
   python -m http.server
   ```

4. Open [http://localhost:8000](http://localhost:8000) in a browser.

Aviary releases will start publishing documentation archives the same way.

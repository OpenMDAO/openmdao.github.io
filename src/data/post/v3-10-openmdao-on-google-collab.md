---
title: "V3.10 – OpenMDAO on Google Collab!"
publishDate: 2021-07-16T13:18:20Z
updateDate: 2024-06-25T14:29:59Z
excerpt: "We revamped our docs based on jupyter notebooks, so you can run all our docs code on Google Collab. Just look for the rocket-ship icon in the upper right corner of a docs page! That will take you to a"
category: "News"
---

We revamped our docs based on jupyter notebooks, so you can run all our docs code on Google Collab. Just look for the rocket-ship icon in the upper right corner of a docs page!

![](../../assets/images/blog/v3-10-openmdao-on-google-collab/image-1024x385.png)

That will take you to a live notebook of the same docs page so you can try things out in your browser without installing anything locally. Check out the [paraboliod optimization example running in the cloud.](https://colab.research.google.com/github/OpenMDAO/OpenMDAO/blob/master/openmdao/docs/openmdao_book/basic_user_guide/single_disciplinary_optimization/first_optimization.ipynb)

## New features and APIs

V3.10 has a lot of new features, APIs, and some important deprecations. You can get all the details in the [release notes,](https://github.com/OpenMDAO/OpenMDAO/blob/3.10.0/release_notes.md) but here are the highlights.

-   Major redesign of the APIs for distributed components and variables. See [POEM\_046](https://github.com/OpenMDAO/POEMs/blob/master/POEM_046.md) for a lot of details. You now specify `distributed` independently on each variable.
-   We now use `val` everywhere (before there was a mix of `val` and `value`. The older keyword has been deprecated, which gives you a chance to update before the 4.0 release. See [POEM\_050](https://github.com/OpenMDAO/POEMs/blob/master/POEM_050.md).
-   An error is raised if you run `check_partials` and the same settings are used for both the approximated derivatives and the check.  
    Note: We found a surprising number of cases where this was happening. The check is useless in this case. So You might get an new error, but you should be glad that you’re finding what is effectively a bug in your code.
-   You can now use “fancy” indices (i.e. multi-dimensional slices) for constraints
-   There is a new flag called `under_finite_difference` in components to tell you when you’re being finite-differenced (mirrors the existing `under_complex_step` flag)

## New Logo

Have you noticed out new logo? Feel free to stamp it on any thing you like!

![OpenMDAO Logo](../../assets/images/blog/v3-10-openmdao-on-google-collab/openmdao_main_logo.png)

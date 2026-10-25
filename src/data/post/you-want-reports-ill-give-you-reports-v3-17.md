---
title: "You want reports? I’ll give you reports — V3.17"
publishDate: 2022-03-22T18:56:57Z
updateDate: 2024-06-25T14:29:58Z
excerpt: "OpenMDAO can produce a bunch of very useful report like the N2 diagram, and the scaling report. However, we noticed that a lot of users didn’t know they existed, or did know but didn’t think to generate them during development/debugging."
category: "News"
---

OpenMDAO can produce a bunch of very useful report like the [N2 diagram](https://openmdao.org/newdocs/versions/3.17.0/features/model_visualization/n2_basics/n2_basics.html), and the [scaling report](https://openmdao.org/newdocs/versions/3.17.0/features/model_visualization/view_scaling_report.html). However, we noticed that a lot of users didn’t know they existed, or did know but didn’t think to generate them during development/debugging. So we’ve decided to automatically make as many reports as we can.

There are a bunch of [user controllable settings](https://openmdao.org/newdocs/versions/3.17.0/features/model_visualization/reports_system.html) you can configure to get the exact reports you want, set where they get stored, or turn them off completely.

There are now also some new ipython widets that you can use to build sort-of-gui like things, and to more quickly [plot the results of your case databases](https://openmdao.org/newdocs/versions/3.17.0/features/model_visualization/case_viewer_driver_cases.html).

![](../../assets/images/blog/you-want-reports-ill-give-you-reports-v3-17/case_viewer_area.png)

Check out all the details in the [release notes](https://github.com/OpenMDAO/OpenMDAO/blob/9a5228a963fb85b74926f33e51f8663d768de086/release_notes.md)

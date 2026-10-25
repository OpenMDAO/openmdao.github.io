---
layout: '~/layouts/MarkdownLayout.astro'
title: "OpenMDAO Timeline of Success and Failure"
---

# OpenMDAO Development History

2015

June 1

OpenMDAO V1 initial release

[The V1 docs](https://openmdao.readthedocs.io/en/1.7.3/) system was rebuilt along with the framework code. We made a new logo too!

We provided a [conversion guide for upgrading from V0 to V1](https://openmdao.readthedocs.io/en/1.2.0/conversion-guide/conversion.html). It required extensive changes to user code. Most user waited over 1 year to make the update.

![](~/assets/images/blog/page-openmdao-timeline-of-success-and-failure/newlogo_resized1.png)

April 1

Final release of OpenMDAO V0

Despite working on a total V1 rewrite starting in 2014, we continued a few minor development tasks on version 0 t0 support existing users and fix minor bugs through early 2015.

![](~/assets/images/blog/page-openmdao-timeline-of-success-and-failure/Screen-Shot-2021-07-22-at-10.17.33-PM.png)

2014

June 1

5x faster design of a wind-turbine in OpenMDAO V0 with analytic derivatives

![](~/assets/images/blog/page-openmdao-timeline-of-success-and-failure/wt_perspective_blade.png)

[This paper](/publications/#gray2014derivatives) showed that wind turbine design with with OpenMDAO V0 analytic derivative approach offered significant compute time savings, despite the algorithm being non-scalable.  
Most of the algorithms in this paper ultimately got discarded in the V1 rewrite.

2013

March 1

UofM MDO Lab published new approach to MDO framework with derivatives

![](~/assets/images/blog/page-openmdao-timeline-of-success-and-failure/cadre4.jpg)[This paper](https://doi.org/10.2514/6.2013-1599) provided the fundamental methods that showed OpenMDAO V0 was a dead end.  
The dense-matrix approach OpenMDAO had taken would not scale up to high-fidelity problems.

2012

April 1

First OpenMDAO papers to use derivatives

![](~/assets/images/blog/page-openmdao-timeline-of-success-and-failure/Screen-Shot-2021-07-23-at-1.02.14-PM.png)2012 AIAA MDO conference:

1.  [“A Standard Platform for Testing and Comparison of MDAO Architectures”](/publications/#Gray2012)
2.  [“Calculation of Sensitivity Derivatives in an MDAO Framework”](/publications/#openmdao_derivatives)

Papers failed to attract any outside users!

2010

March 1

Initial OpenMDAO Release

![](~/assets/images/blog/page-openmdao-timeline-of-success-and-failure/Screen-Shot-2021-07-22-at-10.17.33-PM.png)The [first docs](https://openmdao.org/releases/0.0.1/docs/) are still online!

2007

September 1

OpenMDAO project starts

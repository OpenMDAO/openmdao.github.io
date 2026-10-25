---
title: "OpenMDAO V2.10, now get ready for V3.0"
publishDate: 2020-02-27T20:17:13Z
updateDate: 2024-06-25T14:30:04Z
excerpt: "OpenMDAO V2.10 is out in the wild now. You can see the docs here. This will be the last major release of OpenMDAO V2.X. In other words, there will be no V2.11. This is an important release for two reasons:"
category: "News"
---

OpenMDAO V2.10 is out in the wild now. You can see the docs [here](https://openmdao.org/twodocs/versions/2.10.0/index.html). This will be the last major release of OpenMDAO V2.X. In other words, there will be no V2.11.

This is an important release for two reasons:

1.  Lots of good new stuff is in there. Check out the [release notes](https://github.com/OpenMDAO/OpenMDAO/blob/8f86a8a7cf435451eec98014d09b410818961d48/release_notes.txt) for full details, but here are some highlights:
    -   Refactor of the *AkimaSplineComp* and *BsplineComp* into a single [*SplineComp*](https://openmdao.org/twodocs/versions/2.10.0/features/building_blocks/components/spline_comp.html)
    -   Improvements/slight tweaks to reverse-mode derivatives for distributed components
    -   There is a plugin system now (a simple one, but you gotta start somewhere)
    -   The N2 viewer now works for models that run in parallel
2.  This release is intended to be a bridge to V3.0. That means that all or the things that are currently deprecated will be actually removed in V3.0. So to get ready for that update, what you need to do is first upgrade to V2.10, then modify your models to get rid of all the deprecation warnings. Then you should be ready to change to V3.0.

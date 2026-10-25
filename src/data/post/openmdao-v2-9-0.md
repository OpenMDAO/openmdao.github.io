---
title: "OpenMDAO V2.9.0"
publishDate: 2019-10-01T20:08:25Z
updateDate: 2024-06-25T14:30:06Z
excerpt: "The V2.9 release is live now, and it is a fairly substantial release. Most of the stuff is subtle changes or under the hood improvements, but taken as a whole there is a lot in this release. See the release"
category: "News"
---

The V2.9 release is live now, and it is a fairly substantial release. Most of the stuff is subtle changes or under the hood improvements, but taken as a whole there is a lot in this release.  
  
See the [release notes](https://github.com/OpenMDAO/OpenMDAO/blob/4d7a31b2bb39674e2be0d6a13cbe22de3f5353af/release_notes.txt) for full details, but here are some highlights:

-   Metamodel visualization via the `openmdao mm_view` command line tool [(you really should check this one out!)](https://openmdao.org/twodocs/versions/2.9.0/features/model_visualization/meta_model_basics.html)
-   A whole bunch of small solver improvements
-   Modest improvements to the CaseRecorder functionality to make it work just like the problem interface (e.g. get\_val and set\_val methods)
-   Efficiency improvements in reverse mode data transfers and derivatives solves with the DirectSolver
-   Big efficiency improvements to StructuredMetaModel

There are also a few backwards incompatible api changes as well. We’ve deprecated things wherever we could to (hopefully) make it as painless as possible for you all.

---
title: "Announcing OpenMDAO V3.13"
publishDate: 2021-10-08T15:26:41Z
updateDate: 2024-06-25T14:29:59Z
excerpt: "OpenMDAO V3.13.0 is live. You can read the release notes for complete details, but there are a few key changes worth highlighting: There are some minor improvements to the way OpenMDAO computes relative step sizes. Full details in POEM 051,"
category: "News"
---

OpenMDAO V3.13.0 is live. You can read the [release notes](https://github.com/OpenMDAO/OpenMDAO/blob/a7058cece66ed81d919e0acc4667501a95dd2ce6/release_notes.md) for complete details, but there are a few key changes worth highlighting:

There are some minor improvements to the way OpenMDAO computes relative step sizes. Full details in [POEM 051](https://github.com/OpenMDAO/POEMs/blob/master/POEM_051.md), but in short you can now ask for step sizes for array variables on a per element basis or from an avg array value. The old method has been kept as well for backwards compatibility, though it is deprecated and will be removed in a later version.

[POEMS 053](https://github.com/OpenMDAO/POEMs/blob/master/POEM_051.md) and [054](https://github.com/OpenMDAO/POEMs/blob/master/POEM_054.md) summarize a change to the way `src_indices` work. It’s a bit subtle, so I encourage you to read the POEMS. The key take away though is that `src_indices` behavior now matches what numpy does with array indexing. This is a backwards incompatible change, though you can can check for its impact by using OpenMDAO V3.12 which will give you a clear deprecation warning.

Another small tidibit: We’re starting to [work on on speeding up the interpolation routines](https://github.com/OpenMDAO/OpenMDAO/pull/2285). We’re not done yet, but we have some early progress. Check out the `akima1d` and `trilinear` interpolation methods if you’re looking for speedier table lookups.

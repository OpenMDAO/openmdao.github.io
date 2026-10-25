---
title: "OpenMDAO V3.3.0 released"
publishDate: 2020-09-04T21:16:13Z
updateDate: 2024-06-25T14:30:02Z
excerpt: "OpenMDAO V3.3.0 is live. You can read the release notes for full details, but the major new feature in this release is the ability to query for input/output metadata from within the configure method. This introspection feature allows you to"
category: "News"
---

OpenMDAO V3.3.0 is live. You can read the [release notes](https://github.com/OpenMDAO/OpenMDAO/blob/5557c1a2ba5608c2236e1c3a4e388ac94a8bc930/release_notes.md) for full details, but the major new feature in this release is the ability to query for input/output metadata from within [the configure method](https://openmdao.org/twodocs/versions/3.3.0/features/core_features/grouping_components/configure_method.html?highlight=get_io_metadata). This introspection feature allows you to build much more reactive groups that can update themselves based on data from their children. For example, you can look at the size of an output in one component, then create tell some other component to create an input of the same size.

With this update, you now have a lot of flexibility in the way you build models. Groups now have two key methods that are used in model building `setup` and `configure`. `setup` is a top-down recursion where you can construct your model hierarchy. `configure` is a bottom-up recursion where you can inspect your children and then make changes to the I/O of other children accordingly.  
  
We’ll be making good use of this new feature in a new version of Dymos in the very near future! We hope you find the feature useful too.

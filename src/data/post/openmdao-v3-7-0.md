---
title: "OpenMDAO V3.7.0"
publishDate: 2021-02-12T01:29:49Z
updateDate: 2024-06-25T14:30:00Z
excerpt: "Here is the next monthly installment of your favorite show: OpenMDAO Gets New Features On this episode: Release notes for V3.7.0 Register your own functions to be used with ExecComp debugging methods give nicely formatted output in Jupyter notebooks ExecComp"
category: "News"
---

Here is the next monthly installment of your favorite show: **OpenMDAO Gets New Features**  

On this episode:

-   [Release notes for V3.7.0](https://github.com/OpenMDAO/OpenMDAO/blob/3.7.0/release_notes.md)
-   [Register your own functions to be used with ExecComp](https://openmdao.org/twodocs/versions/latest/features/building_blocks/components/exec_comp.html#registering-user-functions)
-   debugging methods give nicely formatted output in Jupyter notebooks
-   ExecComp now shows the equations in the info panel for the N2
-   Bug fixes for parallel solvers

## User Defined ExecComp Functions

You can now add register own functions to be used in ExecComp. They can be complex-stepped for derivatives just like normal (or you can mark them as requiring finite-difference instead of you prefer). One of the nice things this will let you do is quickly compose a component that chains several methods together. You can read our thinking on details in [POEM 39](https://github.com/OpenMDAO/POEMs/blob/master/POEM_039.md). Here are the [docs for user function registration](https://openmdao.org/twodocs/versions/latest/features/building_blocks/components/exec_comp.html#registering-user-functions). If you try this out and have any feedback, don’t hesitate to let the dev team know!

## N2 viewer Improvements

If you haven’t looked closely at the N2 for a while you might have missed a number of small improvements over the last few releases. The info tool can be used on components and variables to see values, units, and other metadata. New in V3.7, if you get the info for an exec-comp, you can see the equations that were used to define it.

![](../../assets/images/blog/openmdao-v3-7-0/Screen-Shot-2021-02-11-at-2.31.52-PM.png)
*The info tool for the N2 viewer give a lot of detail on both components and variables*

You can also show/hide the solver hierarchy and highlight the design variables/constraints/objective as well.

![](../../assets/images/blog/openmdao-v3-7-0/Screen-Shot-2021-02-11-at-2.37.55-PM-1024x853.png)
*Show or hide the solver hierarchy, and highlight the driver variables*

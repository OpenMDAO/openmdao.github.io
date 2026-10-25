---
title: "OpenMDAO v1.7.0"
publishDate: 2016-06-30T20:37:23Z
updateDate: 2024-06-25T14:30:10Z
excerpt: "OpenMDAO v1.7.0 is now available! Feel free to ask questions on our Stack Overflow tag if you experience any difficulties. Here are the release notes for 1.7.0: OpenMDAO Version 1.7.0 Alpha Release Notes June 30, 2016 Backwards-Incompatible Change: 1. ‘fd_options’"
category: "News"
---

OpenMDAO v1.7.0 is now available!

Feel free to ask questions on our [Stack Overflow tag](http://stackoverflow.com/questions/tagged/openmdao) if you experience any difficulties.

Here are the release notes for 1.7.0:  
OpenMDAO Version 1.7.0 Alpha Release Notes  
June 30, 2016

Backwards-Incompatible Change:  
1\. ‘fd\_options’ is now ‘deriv\_options’ in systems.  
2\. New ‘type’ option allows the user to select between analytic, finite difference, or complex step.  
3\. The ‘force\_fd’ option is no longer needed because of type.  
4\. The ‘complex\_step’ choice has been removed from the ‘form’ option.  
5\. The ‘step\_type’ option is now ‘step\_calc’.  
6\. New explicit options ‘check\_type’, ‘check\_form’, ‘check\_step\_calc’, and ‘check\_step\_size’  
allow you to control the fd check during check\_partial\_derivatives.  
7\. Old code will still work, but will raise deprecation warnings.

Features:  
\* NAS access component  
\* The output of check\_partial\_derivatives has been modified so that absolute or  
relative errors that exceed a tolerance are flagged with a ‘\*’.  
The tolerances can be specified via call arguments.  
\* User can now specify a scaler on any residual by specifying a resid\_scaler during add\_state.  
OpenMDAO see the residual divided by this number.  
\* A new Model Structure Viewer has been added for viewing the data dependency of your model.  
\* Updated our Kriging surrogate model based on Sci-kit learn’s Kriging module.  
\* Added support for parallel DOEs using multiprocessing.  
\* Converted NREL Tutorial from OpenMDAO 0.1x to OpenMDAO 1.x  
\* The default Line Search for the Newton solver is now None.  
The Backtracking Line Search has been overhauled to use the Armijo-Goldstein for termination.

Bugs fixes:  
\* Fixed a bug in the lower limiting for state variables.  
\* Fixed a bug in the KSP solver related to relevance reduction.  
\* Fixed a bug in fd partials checking.  
\* Fixed a bug in Radians to Degrees unit conversion.  
\* Fixed a bug in Newton Backtracking to ignore pass\_by\_obj variables.  
\* Fixed where using \`abs\` in ExecComp expression gave bad derivatives.

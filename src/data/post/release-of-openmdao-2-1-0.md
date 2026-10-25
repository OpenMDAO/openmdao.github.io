---
title: "Release of OpenMDAO 2.1.0"
publishDate: 2017-12-08T14:48:53Z
updateDate: 2024-06-25T14:30:09Z
excerpt: "OpenMDAO 2.1.0 was released today. Documentation for this version can be found here. If you have any trouble with the release, feel free to contact us for support via our Stack Overflow tag, “openmdao.” Here are the release notes for"
category: "News"
---

OpenMDAO 2.1.0 was released today. Documentation for this version can be found [here](https://openmdao.org/twodocs/versions/2.1.0/index.html). If you have any trouble with the release, feel free to contact us for support via our [Stack Overflow tag](https://stackoverflow.com/search?q=openmdao), “openmdao.”

Here are the release notes for 2.1.0:

New Features:  
————-  
– Configure setup hook allowing changing of solver settings after hierarchy tree is instantiated.  
– Component metadata system for specifying init\_args with error checking.  
– Parallel Groups were added.  
– Units Reference added to the docs.  
– Case recording now records all variables by default.  
– \`openmdao\` console script that can activate useful debugging features  
(e.g. view\_model) without editing the run script.  
– Scipy COBYLA optimizer converts des var bounds to constraints (the algorithm doesn’t natively handle bounds)  
– StructuredMetaModel component offers a simple spline interpolation routine for structured data.

Backwards-Compatible API Changes:  
———————————–  
– \`NonlinearRunOnce\` changed \`NonLinearRunOnce\` for consistency (old class deprecated).  
– \`types\_\` argument to \`self.metadata.declare\` changed to \`types\`. (old argument deprecated).  
– \`types\` and \`values\` arguments to \`self.metadata.declare\`  
– \`BalanceComp\` has a \`use\_mult\` argument to control if it has a \`mult\` input, defaulting to false  
(the mult input isn’t used most of the time)  
– Renamed \`MetaModel\` to \`UnstructuredMetaModel\` and \`MultiFiMetaModel\` to \`UnStructuredMultiFiMetaModel\`

Backwards-Incompatible API Changes:  
———————————–  
– Case Recording options API updated with \`.recording\_options\` attribute on Driver, Solver, and System classes  
– \`get\_subsystem\` changed to a private method, removed from public API of System.  
– \`check\_partials\` now has a \`method\` argument that controls which type of check.

Bug Fixes:  
———–  
– Improved error msg on a corner case for when user doesn’t declare a partial derivative.  
– Fixed docs embedding bug when \`<>\` included in the output text.

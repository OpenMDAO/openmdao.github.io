---
title: "OpenMDAO v 1.3.0 is Released!"
publishDate: 2015-11-04T16:44:01Z
updateDate: 2024-06-25T14:30:11Z
excerpt: "OpenMDAO v 1.3.0 is now available. API Change: We changed our minor version to 1.3.0 due to a minor API change. The function named `jacobian` has been changed everywhere to the clearer, more descriptive, more correct `linearize`. Use of `jacobian`"
category: "News"
---

OpenMDAO v 1.3.0 is now available.

API Change:  
We changed our minor version to 1.3.0 due to a minor API change. The function named \`jacobian\` has been changed everywhere to the clearer, more descriptive, more correct \`linearize\`. Use of \`jacobian\` is deprecated, please change your files accordingly to avoid tons of warning and, eventually, bitter disappointment.

As always, even though we are still in alpha, we apologize if our API changes  
cause any problems. Even though this change should be a quick search and replace, feel free to ask questions on our [Stack Overflow tag](http://stackoverflow.com/questions/tagged/openmdao) if you experience any difficulties.

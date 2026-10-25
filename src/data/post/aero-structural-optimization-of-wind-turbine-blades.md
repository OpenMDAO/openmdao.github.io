---
title: "Aero-Structural Optimization of Wind Turbine Blades"
publishDate: 2014-04-01T13:44:49Z
updateDate: 2024-06-25T14:30:15Z
excerpt: "A team of researchers from the Technical University of Denmark, F. Zahle, D. Verelst, F. Bertagnolio, and C. Bak, are using OpenMDAO to perform an aero-structural optimization of wind turbine blades. Their goal is to design airfoils that are more effective"
category: "News"
---

A team of researchers from the [Technical University of Denmark](http://www.vindenergi.dtu.dk/english "DTU Wind Energy Lab"), F. Zahle, D. Verelst, F. Bertagnolio, and C. Bak,  are using OpenMDAO to perform an aero-structural optimization of wind turbine blades. Their goal is to design airfoils that are more effective over the varied wind conditions seen by wind turbines in real-world conditions. They performed an airfoil optimization that considered aerodynamics at multiple wind conditions with clean and rough blade surfaces. They also considered the structural needs of the blades in order to retain structural integrity. Aerodynamics computations are handled by [XFOIL](http://web.mit.edu/drela/Public/web/xfoil/ "Xfoil ") or their in-house CFD code, EllipSys2D, and the structural calculations are handled by [BECAS](http://www.becas.dtu.dk "BECAS"). OpenMDAO is managing the interdisciplinary coupling between the aerodynamics and the structures and is facilitating the switching between XFOIL and EllipSys2D. The researchers have made a nice animation of the optimization process.

<iframe loading="lazy" title="airfoil" width="620" height="465" src="https://www.youtube.com/embed/ghqV6DiBptE?feature=oembed" frameborder="0" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen=""></iframe>

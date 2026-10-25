---
layout: '~/layouts/MarkdownLayout.astro'
title: 'What is OpenMDAO?'
---

OpenMDAO is an open-source high-performance computing platform for systems analysis and multidisciplinary optimization, written in Python. It enables you to decompose your models, making them easier to build and maintain, while still solving them in a tightly coupled manner with efficient parallel numerical methods.

OpenMDAO provides a library of sparse solvers and optimizers designed to work with its distributed-memory, sparse data-passing scheme. OpenMDAO ships with a numpy data-passing implementation that lets you get up and running quickly and provides efficient operation for serial execution. It also comes with an MPI-based implementation that will let you run in parallel on your multi-core processor and high performance computing (HPC) environments.

![The OpenMDAO spectrum](../assets/images/about/openmdao_spectrum.png)

OpenMDAO works with both gradient-free (e.g., genetic algorithm, particle swarm) and gradient-based optimization methods. But what really makes OpenMDAO special is its automatic analytic multidisciplinary derivatives, which can be used to compute system-level gradients for Newton solvers and/or gradient-based optimizers. You provide analytic derivatives for each of your components, and OpenMDAO will solve the chain-rule across your entire model, to compute system level gradients. This lets you solve large non-linear optimizations, like a [cubesat design optimization](/publications/#gray2014derivatives) with over 25,000 design variables using adjoint derivatives.

Of course, you don't have to provide analytic derivatives for all components. OpenMDAO will finite-difference components that are missing them and then compute semi-analytic multidisciplinary derivatives. Semi-analytic derivatives offer a fast and easy way to gain a lot of computational efficiency. For example, they gave a 5x reduction in compute cost for an [aero-structural wind turbine optimization](/publications/#gray2014derivatives). This allows OpenMDAO to bridge the gap between traditional systems analysis and large-scale multidisciplinary optimization.

![Aero-structural wind turbine optimization](../assets/images/about/wt_perspective.png)

## What does MDAO stand for?

Multidisciplinary Design Analysis and Optimization.

MDAO is also commonly referred to as Multidisciplinary Design Optimization (MDO). The two terms are synonymous. In general this refers to the practice of optimization around complex systems models, built up of many analysis blocks linked together, which have coupling relationships that need to be converged with a solver.

## Who's working on OpenMDAO?

OpenMDAO is developed at the [NASA Glenn Research Center](https://www.nasa.gov/glenn/), with funding from the Transformational Tools and Technologies Project. NASA's interest in the OpenMDAO project stems from the growing need to solve large-scale design optimizations to study unconventional aerospace concepts. The OpenMDAO team is currently working on problems involving [cubesat design and mission planning](/publications/#gray2014derivatives), wind turbine design and wind farm layout, and unconventional aircraft concepts like hybrid electric propulsion, boundary layer ingestion for aircraft, and optimal aircraft trajectories. We also did some interesting work on conceptual sizing for the [Hyperloop vacuum train concept](/hyperloop-in-openmdao/).

![Surface points over a map of McMurdo Station](../assets/images/about/allpts_gearth_mcmurdo.png)

## Open source

OpenMDAO is released under the [Apache V. 2.0 license](http://www.apache.org/licenses/LICENSE-2.0). This is a very permissive license that places almost no restrictions on how you can use OpenMDAO. It's a non-viral license, which means that proprietary software can be integrated without needing to be open source itself.

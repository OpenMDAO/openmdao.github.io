---
title: "A new FREE text book on MDO!"
publishDate: 2022-07-13T23:46:24Z
updateDate: 2024-06-25T14:29:58Z
excerpt: "Professors Martins and Ning have published a new text book on multidisciplinary design optimization, and they’ve generously decided to give the digital version away for free! There are good lessons on Problem formulation (Section 1.2), comparisons of gradient-based and gradient-f"
category: "News"
---

![](../../assets/images/blog/a-new-free-text-book-on-mdo/image-1024x527.png)

Professors Martins and Ning have published a [new text book](https://www.amazon.com/Engineering-Design-Optimization-Joaquim-Martins/dp/1108833411) on multidisciplinary design optimization, and they’ve generously decided to give the [digital version away for free](https://mdobook.github.io)!

There are good lessons on Problem formulation (Section 1.2), comparisons of gradient-based and gradient-free algorithms (Sections 1.4.1-1.4.3), and overview of numerical solver algorithms (Section 3.6), and a great introduction to various MDO concepts (Section 13) — including an introduction to the MAUD equations that underpin OpenMDAO (Section 13.2.6). If you want to learn more about some of the various techniques for taking derivatives of your numerical models, I highly recommend Chapter 6.

They’ve provide code and examples from the textbook in a [companion github repo](https://github.com/mdobook/resources). You [can learn more about how AD works](https://github.com/mdobook/resources/tree/main/exercises/ad_mydual), [test out surrogate modeling methods](https://github.com/mdobook/resources/tree/main/exercises/surrogate), or [try out a 10 bar truss example](https://github.com/mdobook/resources/tree/main/exercises/tenbartruss).

They also have a [set of lectures](https://www.youtube.com/playlist?list=PLj6pNSgoumyfNUw0T_dOv5g6QzDf6tHmq) based on the content of the book free on youtube

It takes a lot of work to put a text book like this together, and its a true service to the community to offer the digital version for free. If you find it useful in your work, you can thank the authors by citing their book:

```
@book{mdobook,
author = {Martins, Joaquim R. R. A. and Ning, Andrew},
title = {Engineering Design Optimization},
isbn = {9781108833417},
publisher = {Cambridge University Press},
month = {Jan},
year = {2022}
}

```

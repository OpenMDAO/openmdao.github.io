---
title: "POEM 039: User Functions in ExecComp"
publishDate: 2020-12-03T15:53:47Z
updateDate: 2024-06-25T14:30:00Z
excerpt: "There is a new POEM (Proposal for OpenMDAO EnhanceMent) on the street. POEMS are the way that any new feature is vetted before being implemented. Developers and users are all welcome to propose POEMS! Also, we value any user input"
category: "News"
---

There is a new POEM (Proposal for OpenMDAO EnhanceMent) on the street. POEMS are the way that any new feature is vetted before being implemented. Developers and users are all welcome to propose POEMS! Also, we value any user input on POEMS before they are implemented. So please hop over to the proposal for [POEM 039](https://github.com/JustinSGray/POEMs/blob/poem_039/POEM_039.md) and feel free to leave any comments you like (or submit suggested modifications as a PR of your own).

[POEM 039](https://github.com/JustinSGray/POEMs/blob/poem_039/POEM_039.md) would enable users to register their own functions to the [ExecComp](https://openmdao.org/twodocs/versions/3.4.1/features/building_blocks/components/exec_comp.html), so they can use them in a simplified and streamlined manner without the boilerplate of writing their own component wrapper.

Here is an example of how it could work:

```
def aero_forces(rho, v, CD, CL, S)
    q = 0.5 * rho * v**2
    lift = q * CL * S
    drag = q * CD * S
    return lift, drag

om.ExecComp.register('aero_forces', aero_forces)

om.ExecComp('L,D = aero_forces(rho, v, CD, CL, S)', 
             rho={'units': 'kg/m**3'},
             v={'units': 'm/s'},
             S={'units': 'm**2'},
             lift={'units': 'N'},
             drag={'units': 'N'}, 
             vectorized=True, shape_by_conn=True, has_diag_partials=True
            )
```

Also included is a small addition to make it easier to set up ExecComps to have [I/O sized by connection.](https://openmdao.org/twodocs/versions/3.4.1/features/experimental/dynamic_shapes.html) This will reduce the amount of boiler plate you need to set up ExecComps with vectorized I/O.

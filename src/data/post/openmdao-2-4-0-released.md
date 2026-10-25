---
title: "OpenMDAO 2.4.0 Released!"
publishDate: 2018-08-01T21:06:03Z
updateDate: 2024-06-25T14:30:08Z
excerpt: "Release Notes for OpenMDAO 2.4.0 August 1, 2018 New Features: ————– – Better error message when upper and lower have the wrong shape for add_design_var and add_constraint methods. – pyOptSparseDriver now runs the initial condition for ALPSO and NSGA-II optimizers."
category: "News"
---

Release Notes for OpenMDAO 2.4.0

August 1, 2018

New Features:  
————–  
– Better error message when upper and lower have the wrong shape for add\_design\_var and add\_constraint methods.  
– pyOptSparseDriver now runs the initial condition for ALPSO and NSGA-II optimizers.  
– Normalization in EQConstraintComp and BalanceComp is now optional.

– New Components in the standard library:  
– VectorMagnitudeComp

– New Solvers in the standard library:  
– BroydenSolver

– New CaseRecording/CaseReading Features:  
– .load\_case() method lets you pull values from a case back into the problem.  
– Updated the Case recording format for better performance.  
– User can call .record\_iteration() to save specific cases.  
Recording options for this method are separate from driver/solver options.  
This is so you can record one (or more) cases manually with \*ALL\* the variables in it if you want to.

Backwards-Incompatible API Changes:  
————————————  
– The input and output vectors are now put into read-only modes within certain component methods.  
NOTE: This REALLY REALLY should not break anyone’s models, but it is technically a backwards-incompatible change…  
If you were changing values in these arrays when you shouldn’t have been, you’re going to get an error now.  
Fix it… the new error is enforcing correct behavior.  
If it was working before, you got lucky.

Bug Fixes:  
————  
– Various small bug fixes to check\_partials and check\_totals.  
– ArmijoGoldstein linesearch iteration counter works correctly now.  
– The record\_derivatives recorder\_option now actually does something!

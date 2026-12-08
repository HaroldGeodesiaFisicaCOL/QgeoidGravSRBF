# QgeoidGravSRBF documentation

QgeoidGravSRBF fits a regional gravity field using spherical radial basis functions (SRBFs). The workflow reduces gravity observations, estimates SRBF coefficients with variance component estimation (VCE), and evaluates the restored height anomaly and its propagated standard deviation.

| Guide | Contents |
| --- | --- |
| [Installation](installation.md) | Local wheel installation and external modeling dependencies |
| [Colorado tutorial](colorado.md) | Reproduce the example and collect numerical checkpoints |
| [Workflow reference](api/workflow.md) | Configure and run a regional model from residuals or original observations |
| [Observation reference](api/observations.md) | Gravity units, normal gravity, and the terrestrial and airborne Remove stages |
| [Model reference](api/models.md) | ICGEM downloads, topography, and the reference grids |
| [Computation reference](api/compute.md) | Reuter centres, design matrices, variance component estimation and restoration |
| [Spectral kernels](api/kernels.md) | Supported (B_n) profiles, parameters, and examples |

![Published Colorado quasigeoid result](Imagenes/QgeoidCOLO2026.png)

Colorado result from the project archive. See the tutorial for the status of the numerical reproduction.

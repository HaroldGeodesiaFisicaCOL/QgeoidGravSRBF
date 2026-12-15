# Mathematical method

The workflow estimates a regional disturbing potential from residual gravity disturbances and restores the background signal to obtain a height anomaly. This page describes the operators used by the current implementation. For configuration and file formats, see the [workflow reference](api/workflow.md).

## 1. Reduce the gravity observations

Let $g$ be observed gravity, $\varphi$ geodetic latitude, and $h$ ellipsoidal height in metres. The Remove stage computes the normal gravity on the ellipsoid and continues it to the observation height:

$$
\begin{aligned}
\gamma_0(\varphi)
 &=
\frac{a\gamma_a\cos^2\varphi+b\gamma_b\sin^2\varphi}
{\sqrt{a^2\cos^2\varphi+b^2\sin^2\varphi}},\\
\gamma(\varphi,h)
 &=
\gamma_0(\varphi)
\left[1-\frac{2h}{a}(1+f+m-2f\sin^2\varphi)
+\frac{3h^2}{a^2}\right],\\
\delta g &= g-\gamma(\varphi,h).
\end{aligned}
$$

Here $a,b$ are the ellipsoid semi-axes, $f$ is the flattening, $m$ is the normal-gravity rotation parameter, and $\gamma_a,\gamma_b$ are the normal-gravity values at the equator and pole. When the user provides an existing disturbance, the calculation starts at $\delta g$. The terrestrial example uses

$$
y_{\mathrm{terr}} =
\delta g-\delta g_{\mathrm{GGM}}-
\left(\delta g_{\mathrm{topo,upper}}-\delta g_{\mathrm{topo,lower}}\right)
-\delta g_{\mathrm{ERTM}}.
$$

The airborne example uses the same global and topographic difference structure, with its own bands and without the ERTM gravity grid. Its optional line filter uses weights proportional to $\exp[-b_g(1-\cos\psi_{ij})]$, where $\psi_{ij}$ is the angular separation along a flight line and $b_g$ is derived from the filter width. The observation tables store residuals in mGal. The adjustment divides by $10^5$ to obtain m/s².

## 2. Construct the SRBF operators

Let $a,b$ denote the semi-axes used by the kernel code, $r_i$ the evaluation radius, and $\theta_{ij}$ the angular distance from evaluation point $i$ to Reuter centre $j$. The code evaluates

$$
\begin{aligned}
r_i &= \frac{ab}{\sqrt{a^2\sin^2\varphi_i+b^2\cos^2\varphi_i}}+h_i,\\
\varphi_i' &= \arctan\bigl((b/a)^2\tan\varphi_i\bigr),\\
\cos\theta_{ij} &= \sin\varphi_i'\sin\varphi_j'
+\cos\varphi_i'\cos\varphi_j'\cos(\ell_i-\ell_j).
\end{aligned}
$$

With $P_n$ the Legendre polynomial of degree $n$ and $N$ the inclusive SRBF maximum degree, the implemented gravity operator $A$ and potential operator $B$ are

$$
\begin{aligned}
A_{ij} &= \frac{1}{4\pi}\sum_{n=0}^N
(2n+1)(n+1)B^{(g)}_n
\frac{a^{n+1}}{r_i^{n+2}}P_n(\cos\theta_{ij}),\\
B_{ij} &= \frac{1}{4\pi}\sum_{n=0}^N
(2n+1)B^{(T)}_n
\left(\frac{a}{r_i}\right)^{n+1}P_n(\cos\theta_{ij}).
\end{aligned}
$$

Rows follow the order of the relevant observation or pixel table, and columns follow the Reuter centres. The gravity weights $B^{(g)}_n$ can differ between observation groups. The [kernel reference](api/kernels.md) documents the weights, including the finite expansion used for Abel–Poisson and the Colorado CuP convention.

For $T_{rr}$ and $T_{rrr}$, multiply each degree of the potential series by $(n+1)(n+2)/r_i^2$ and $-(n+1)(n+2)(n+3)/r_i^3$, respectively. See the [derivation and numerical checks](api/design_matrix.md). These additional matrices are available independently of the two-group adjustment below.

## 3. Estimate the coefficients

For group $g$, use design matrix $A_g$, observation vector $y_g$, and variance component $s_g^2$. Let $\mu$ be the coefficient prior and $s_\mu^2$ its variance component. The normal system in VCE is

$$
\begin{aligned}
N_{\mathrm{VCE}} &= \sum_g A_g^\mathsf{T} A_g/s_g^2+I/s_\mu^2,\\
b_{\mathrm{VCE}} &= \sum_g A_g^\mathsf{T} y_g/s_g^2+\mu/s_\mu^2,\\
\hat d &= N_{\mathrm{VCE}}^{-1}b_{\mathrm{VCE}}.
\end{aligned}
$$

The code solves the linear system and estimates trace terms using random sign vectors. It updates the variance components using $\lVert A_g\hat d-y_g\rVert_2^2/r_g$ and $\lVert\hat d-\mu\rVert_2^2/r_\mu$, where the effective redundancies $r_g,r_\mu$ subtract the corresponding estimated trace from the group size or coefficient count. The CLI uses a zero prior. Its stopping test compares the changes in the first observation variance and the prior variance. The VCE covariance output is the inverse of the normal matrix associated with the returned solution.

For the L-curve case, the code first scales the data weights by the first group variance and then solves

$$
\begin{aligned}
M &= \sum_g (s_1^2/s_g^2) A_g^\mathsf{T}A_g,&
b &= \sum_g (s_1^2/s_g^2) A_g^\mathsf{T} y_g,\\
(M+\lambda I)\hat d_\lambda &= b,&
C_{d,\lambda} &= s_1^2(M+\lambda I)^{-1}.
\end{aligned}
$$

The search compares the log of the stacked residual norm with the log of the coefficient norm. For spline coordinates $x(t),y(t)$ with $t=\log\lambda$, the curvature calculation uses $\lvert x'y''-y'x''\rvert/(x'^2+y'^2)^{3/2}$. The search evaluates a coarse sweep and then a finer sweep around its selected interval.

## 4. Restore the height anomaly and propagate uncertainty

Let $T_{\mathrm{res}}=B\hat d$, and let $T_{\mathrm{ref}}$ be the sum of the restored global and differential topographic disturbing potentials, all in m²/s². The Restore stage initializes normal gravity at $h$, then evaluates it at $h-\zeta$ on subsequent iterations:

$$
\zeta^{(k+1)} =
\frac{T_{\mathrm{res}}+T_{\mathrm{ref}}}
{\gamma_{\mathrm{SI}}(\varphi,h-\zeta^{(k)})}
+\zeta_{\mathrm{ERTM}}.
$$

Here $\gamma_{\mathrm{SI}}$ is in m/s² and $\zeta_{\mathrm{ERTM}}$ is the interpolated height anomaly in metres. Iteration stops when the maximum absolute change reaches the configured tolerance or the iteration limit.

For a row $B_i$, the parameter covariance $C_d$ gives the propagated potential uncertainty. The code then converts it to height units and, if enabled, applies the degree-zero correction:

$$
\begin{aligned}
\sigma_{T,i} &= \sqrt{B_i C_d B_i^\mathsf{T}},\\
\sigma_{\zeta,i} &= \sigma_{T,i}/\gamma_{\mathrm{SI},i},\\
\zeta_{\mathrm{final},i} &= \zeta_i-(W_0-U_0)/\gamma_{\mathrm{SI},i}.
\end{aligned}
$$

The final two operations use the normal gravity stored by the uncertainty stage. That stage uses $h-\zeta$, with the special case $-\zeta$ where the SRTM height is zero. The uncertainty raster quantifies the propagated coefficient covariance. It does not combine independent errors from the restored background models or the terrain inputs.

## 5. Interpret the validation

The [Colorado comparison](colorado.md#full-area-comparison-at-srbf-degree-720) uses 549 SRBF centres and evaluates 65,341 pixels on the one-arc-minute grid. The checkout and the published wheel shared the prepared observation residuals and the Restore expansions. Agreement measures reproducibility of the adjustment and restoration for that configuration. External accuracy would require comparison with independent observations.

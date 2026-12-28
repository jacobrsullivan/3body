# Note 01 — Linear stability of a periodic orbit from the Fourier coefficients of its linearised field: Hill's method, Krein theory, effective static generators

Written 24 December 2026 for candidates C1, C2, C3 and C4 of `CHARTER.md`. Units G = 1.
Companion script: `notes/01_hill_floquet_checks.py` (numpy + scipy; `.env/bin/python notes/01_hill_floquet_checks.py [1..6]`). Every number marked "check n" below is printed by that script. No novelty claim is made.

## 0. Conventions and evidence tags

- Linear system `z' = A(t) z`, `A(t+T) = A(t)`, `W = 2 pi / T` (written Omega in formulas quoted from sources).
- Fourier coefficients `A(t) = sum_k A_k exp(i k W t)`, `A_k = (1/T) int_0^T A(t) exp(-i k W t) dt`. Real A gives `A_{-k} = conj(A_k)`.
- `Phi(t)` fundamental matrix with `Phi(0) = I`; monodromy `M = Phi(T)`; multipliers `rho_j = eig(M)`; exponents `mu_j` with `rho_j = exp(mu_j T)`, defined modulo `i W`. Stability angle `nu = arg(rho) / 2 pi`.
- Tags: **[FT]** full text opened and the passage read; **[ABS]** abstract only; **[REC]** bibliographic record only; **[MEM]** from memory, not checked; **[DERIVED]** my derivation, shown; **[NUM n]** verified by running check n of the companion script. A full reference list with DOI status is in section R.

## A. Hill's method

### A1. The scalar case (Hill 1886; Whittaker and Watson)

- Hill's 1886 paper on the lunar perigee is the origin of the method. **[REC]** for the paper itself (Acta Math. 8, 1-36); what follows about it is from the sources that describe it.
- Whittaker and Watson, sections 19.41-19.42 (3rd ed. 1920, pp. 413-417), treat `u'' + (theta_0 + 2 sum_{n>=1} theta_n cos 2nz) u = 0` with solution `exp(mu z) sum_n b_n exp(2niz)`. The recurrence is `(mu + 2ni)^2 b_n + sum_m theta_m b_{n-m} = 0`. After dividing row n by `theta_0 - 4n^2`, Hill's determinant `Delta(i mu)` has entries **[FT]**

  ```
  A_mm = ((i mu - 2m)^2 - theta_0) / (4m^2 - theta_0),     A_mn = -theta_{m-n} / (4m^2 - theta_0)   (m != n)
  ```

  Verbatim: "We shall now obtain an extremely simple expression for Hill's determinant, namely Delta(i mu) = Delta(0) - sin^2(pi i mu / 2) cosec^2(pi sqrt(theta_0) / 2)", and "The roots of Hill's determinantal equation are therefore the roots of the equation sin^2(pi i mu / 2) = Delta(0) . sin^2(pi sqrt(theta_0) / 2)." **[FT]**
- The same pages state: "The determinant [A_m,n] is only conditionally convergent", and "It was shewn by Hill that ... a remarkably good approximation to the value of mu could be obtained by considering only the three central rows and columns of his determinant." **[FT]** The proof is a Liouville argument: an absolutely convergent variant `Delta_1` is even, periodic in mu, meromorphic with known simple poles, and tends to 1 as `Re mu -> +-infinity`. **[FT]**
- Verified here for theta = (1.7, 0.45, -0.2): `Delta(0) sin^2(pi sqrt(theta_0)/2)` from the truncated determinant agrees with `(1 - tr M / 2)/2` from direct integration to 1.7e-8 at N = 80; the error falls as N^-3. **[NUM 2]**
- Bolotin and Treschev give the equivalent statement for `x'' = a(t) x`, `a(t) = sum a_k exp(ikt)` (period 2 pi): `(rho + 1/rho - 2) / (exp(2 pi) + exp(-2 pi) - 2) = det H`, `H = ((k^2 delta_jk + a_{k-j}) / (k^2 + 1))`, and add: "Hill computed det H approximately replacing H by a 3 x 3 matrix"; "Hill's argument was not rigorous because he did not prove convergence ... Several years later Poincare explained an exact meaning of the Hill determinant and presented a rigorous proof". **[FT]**

### A2. First-order systems: the Hill matrix

Insert the Floquet form `z = exp(mu t) sum_k p_k exp(i k W t)` into `z' = A(t) z`: **[DERIVED]**

```
sum_m ( A_{k-m} - i k W delta_km I ) p_m = mu p_k ,     k in Z            (H p = mu p)
```

- `H` is the bi-infinite block matrix with blocks `H_km = A_{k-m} - i k W delta_km I_n`. It is the Fourier representation of the operator `-d/dt + A(t)` on T-periodic functions.
- If `(mu, p)` is an eigenpair, the shifted vector `(S_l p)_k = p_{k-l}` is an eigenvector with eigenvalue `mu - i l W`. So the spectrum of H is the lattice `{ mu_j + i l W : j = 1..n, l in Z }`: each Floquet exponent appears once per Brillouin strip. **[DERIVED]**; the same redundancy relation is Guillot et al. 2020 eq. (22), `s_l = alpha_n + i h omega`. **[FT]**
- Truncation: keep `|k|, |m| <= N`, giving `H_N` of size `n(2N+1)`. This is the Fourier-Floquet-Hill method in the language of Deconinck and Kutz 2006, with their Floquet parameter set to zero and their spectral parameter equal to our exponent. Their abstract: "We use a spectrally accurate method for the computation of the spectrum of the maximal extension of the operator ... The numerical component of the method is limited to (i) choosing the size of the matrices to be used, and (ii) an eigenvalue solver, such as the QR algorithm." **[FT, preprint abstract and opening of section 4 only, read as page images; body not read]**. Curtis and Deconinck: "As shown in [6], Hill's method is exact for constant-coefficient problems." **[FT]**
- Lifted-dynamics reading: with `u_k(t) = z(t) exp(-i k W t)`, the infinite vector u obeys `u' = H u` exactly, `u_k(0) = z(0)` for all k and `z(t) = u_0(t)`. **[DERIVED]** This is the basis of the sorting-free formula of Bayer and Leine 2023, eqs (35)-(37): `M ~ C exp(H_N T) W`, with W the column of identity blocks and C the selector of the central block. **[FT]** Verified: error 2.1e-3, 3.3e-8, 1.3e-12 at N = 8, 16, 32 on a 4 x 4 test system. **[NUM 1]**
- Hamiltonian structure survives truncation. If `A = J S(t)` with S real symmetric, write `calJ = I (x) J`. Then `calJ H_N` is Hermitian at every N, so the spectrum of `H_N` is exactly symmetric under `mu -> -conj(mu)`. **[DERIVED]**: `calJ H = -calS - i W calJ calN`, where `calS_km = S_{k-m}` is Hermitian and `calN = diag(k)` commutes with `calJ`. **[NUM 1]** (anti-Hermitian defect 0, symmetry mismatch 2.7e-13).

### A3. What converges, and how fast

What is proved, as far as I could read:

1. **No spurious limits on compact sets.** Curtis and Deconinck 2010, Theorem 9: a bounded sequence of eigenvalues of the truncations can only accumulate on the true spectrum. Abstract: "We show the method does not produce any spurious approximations, and that for self-adjoint operators, the method converges in a restricted sense. ... Finally, for certain self-adjoint operators, we prove that the rate of convergence of Hill's method to the least eigenvalue is faster than any polynomial power." Proved for scalar operators `d^p/dx^p + lower order` with smooth coefficients; the authors write "Our methods of analysis used apply to the system case". **[FT, preprint dated 12 Feb 2009]**
2. **Convergence in location and multiplicity, non-self-adjoint systems.** Johnson and Zumbrun 2012, Corollary 3.9: "the eigenvalues of L_{sigma,J} ... approach the eigenvalues of L_sigma in location and multiplicity as J -> infinity, uniformly on |lambda| <= R". The proof shows that the 2-modified Fredholm determinants of the truncations converge locally uniformly to an analytic function whose zeros are the eigenvalues. On rates: "our methods do not readily appear to yield a rate." **[FT, arXiv:1009.3908]**
3. **Rates.** Tanaka and Murashige 2014, Theorem 3.4, self-adjoint operators of order p with coefficients analytic in the strip `|Im x| < d`, period L: `|lambda - lambda_N| <= C_2 N^(p+1/2) exp(-2 pi (d - eps) N / L)`; for C-infinity coefficients, faster than any power. **[FT, arXiv:1205.3308]** Trogdon 2024 gives a framework with rates and notes of Johnson-Zumbrun "Rates are not obtained in this paper" and "The extension of the current work to systems of equations is straightforward." **[FT, arXiv:2305.14319]**
4. **First-order systems `z' = A(t) z` specifically.** Zhou, Hagiwara and Araki 2004 is the reference cited for this case by Guillot et al., Lazarus and Thomas, and Curtis and Deconinck ("Special mention should be made with regards to [24]"). **[REC]**: I did not obtain it. Bayer and Leine summarise: "For sufficiently large N_u, it is proven that the candidates with minimal imaginary part in modulus converge to the true Floquet exponents [26]." **[FT; their reference 26 not resolved]**
5. Adapting item 2 to first order **[DERIVED, sketch]**: Johnson and Zumbrun precondition with `(d^2/dx^2 - 1)^-1`; for `d/dt + nu - A` the right preconditioner is `(d/dt + c)^-1`, as in Hu and Wang (A5). Then `(d/dt + nu - A)(d/dt + c)^-1 = I - K(nu)`, where K has Fourier blocks `(A_{k-m} + (c - nu) delta_km) / (i m W + c)`. K is Hilbert-Schmidt for A in L^2, its truncations converge in Hilbert-Schmidt norm, the preconditioner is diagonal and invertible, and the zeros of `det_2(I - K_N(nu))` are the eigenvalues of `H_N`. Hurwitz's theorem then gives convergence in location and multiplicity on bounded sets.

Rate observed here (no theorem read for the non-self-adjoint first-order case):

- 4 x 4 system with harmonics `|k| <= 3`: multiplier error 6.8e-3, 2.5e-5, 2.4e-7, 4.9e-12 at N = 4, 6, 8, 12. **[NUM 1]**
- Figure-eight: `||K_k||_2 ~ exp(-0.443 k)`, i.e. analytic strip half-width d = 0.446 time units = 0.0705 T. Errors of the stability angles fall by a factor of about 250 per 6 harmonics between N = 12 and N = 24, i.e. about `exp(-0.92 N)`, roughly twice the coefficient decay exponent; 10 digits at N = 36. **[NUM 5]**

### A4. Recognising the useful eigenvalues

A truncation returns `n(2N+1)` eigenvalues for n exponents. The ones near the edge `|Im mu| ~ N W` are not converged: at N = 16 the 8 eigenvalues of smallest `|Im|` sit on the exact lattice to 7e-14, mid-spectrum ones to 2e-8, the last 8 miss by 0.57. **[NUM 1]** Selection rules:

1. **Strip rule.** Keep the n eigenvalues of smallest `|Im mu|` (those in `|Im mu| <= W/2`). Eigenvalue-based; attributed to Zhou et al. by Guillot et al. **[FT for the attribution]**. Ambiguous when a multiplier is near -1.
2. **Centroid rule** (Lazarus and Thomas 2010; Guillot et al. 2020 eq. (26)). For eigenvector `Q_l` with harmonic blocks `p_l^(h)` compute `w_l = sum_h h ||p_l^(h)|| / sum_h ||p_l^(h)||` and keep the n with `-1/2 <= w_l < 1/2`. Guillot et al.: "Currently, there is no rigorous mathematical proof on the convergence of this sorting method". **[FT]** It may return the copy `mu + i W` of an exponent; the multiplier is the same. **[NUM 5]**
3. **Lattice test.** A converged `mu` has its copies `mu +- i W, mu +- 2 i W` in the same spectrum to tolerance; edge eigenvalues do not. **[DERIVED from A2; NUM 1]**
4. **N-doubling.** Keep eigenvalues that move less than the tolerance between N and a larger N. Items 1 and 2 of A3 guarantee this is meaningful on bounded sets.
5. **Tail test.** The selected eigenvector must have small blocks at `|h|` near N; the tail size estimates the error. **[DERIVED]**
6. **Hamiltonian symmetry.** Exponents come in `(mu, -mu, conj(mu), -conj(mu))`; real A and symmetric truncation keep both symmetries exactly (A2).
7. **Sorting-free.** `M ~ C exp(H_N T) W` (A2), at the cost of slower convergence than rule 1 or 2 (3e-8 against 3e-12 at N = 16). **[NUM 1]**

On the figure-eight rules 1 and 2 give the same non-trivial angles to 10 digits from N = 36. **[NUM 5]**

### A5. Determinant identities for systems

**First order (Hu and Wang 2016, Theorem 1.1).** For `x' = D(t) x`, `x(0) = S x(T)`, S orthogonal, `gamma_D` the fundamental solution: **[FT, arXiv:1504.01815]**

```
det[ (d/dt - D + nu I_n)(d/dt + P0)^-1 ] = (-1)^n |C(S)| exp(-n nu T/2) exp(-(1/2) int_0^T tr D dt) det( S gamma_D(T) - exp(nu T) I_n )
```

- `P0` is the orthogonal projection onto `ker(S - I)`; `C(S) = T^-k0 / det[(S - I)|_W]`, `W = ker(S - I)^perp`, `k0 = dim ker(S - I)`; for S = I, `C(S) = T^-n`. **[FT]**
- The left side is a conditional Fredholm determinant: the limit of determinants on the Fourier modes `|k| <= N` (their Remark 1.2: the operator "is not a trace class operator, but a Hilbert-Schmidt operator"). They note "When the period T = 1, the Hill-type formula was obtained by Denk [1]." **[FT]**
- In Hill-matrix form for S = I **[DERIVED from the theorem; NUM 1]**:

  ```
  lim_{N->inf} det(nu I - H_N) / prod_{k=1..N} (k W)^(2n)  =  (-1)^n T^-n exp(-n nu T/2) exp(-(1/2) int_0^T tr A dt) det(M - exp(nu T) I)
  ```

  Scalar check with A = 0: both sides equal `(2/T) sinh(nu T/2)`. Numerically the relative error is 2.0e-2, 1.0e-2, 5.0e-3, 2.5e-3, 1.2e-3 at N = 8, 16, 32, 64, 128: convergence is only O(1/N), while the central eigenvalues of the same `H_N` are already at 1e-12 by N = 12. Do not use this form of the determinant for numbers.
- For Hamiltonian A (`tr A = 0`, `n = 2d`), with `rho = exp(nu T)`: `rho^-d det(M - rho I) = T^(2d) lim det(nu I - H_N) / prod (kW)^(4d)`. This is the shape of Bolotin and Treschev's general formula `rho^-m det(P - rho I) = sigma (-1)^m beta det H_rho` (their eq. 1.5). **[FT]**

**Second order, ratio form.** For `q'' + K(t) q = 0` with K a d x d matrix, `K = sum K_k exp(ikWt)`, let `kappa_j = eig(K_0)` and

```
Delta_N(nu) = det_{|k|,|m|<=N} [ delta_km I + (1 - delta_km) ((nu + i k W)^2 I + K_0)^-1 K_{k-m} ]

lim_{N->inf} Delta_N(nu) = rho^-d det(M - rho I_2d) / prod_{j=1..d} ( rho + 1/rho - 2 cos( sqrt(kappa_j) T ) ),     rho = exp(nu T)
```

- **[DERIVED]** by the Whittaker-Watson argument: both sides are meromorphic in nu with period `i W`, have the same zeros (the exponents) and the same poles (exponents of the constant system `q'' + K_0 q = 0`), and tend to 1 as `Re nu -> +-infinity`; the quotient is entire, periodic and bounded, hence 1. Multiplicities are handled generically and then by continuity. For `kappa_j < 0` the cosine is a cosh.
- **[NUM 2]**: d = 3, three values of nu, relative error 1.5e-3, 1.7e-4, 2.1e-5, 2.6e-6, 3.3e-7 at N = 4..64, i.e. O(N^-3).
- Denk 1995 proves the matrix-valued result for even F in `y'' + F(x) y = 0`: the exponents "are precisely the zeros of an infinite determinant", which is "a polynomial in cos(pi nu) with degree k" (Theorem 5.1). **[FT; the constants in the theorem are illegible in the scan I read]**

**Use for the index.** Bolotin and Treschev: "If det H != 0, we have sign det H = (-1)^ind H, where ind H is the Morse index of the periodic trajectory", and "the inequality det(P - I) < 0 implies the existence of a real multiplier rho > 1". For autonomous systems with symmetry both sides vanish and a reduced formula `det(P~ - I) = sigma^perp (-1)^(m-k) beta^perp det H^perp` is needed. **[FT]** This is the route to candidate C4.

## B. Hamiltonian linear periodic systems: Krein theory and parametric resonance

### B1. Strong stability

- Definitions (Chang, Long and Wang 2019): "a matrix gamma is called stable if sup_n ||gamma^n|| < infinity"; "A symplectic matrix gamma is called strongly stable if there exists a neighborhood of gamma in the space of symplectic matrix containing only stable symplectic matrices"; eigenvalues "come in 4-tuple like {lambda, 1/lambda, conj(lambda), 1/conj(lambda)} and hence it is stable iff it is diagonalizable and all its eigenvalues stay on the unit circle". **[FT, arXiv:1710.07940]**
- Theorem (same source): "The characterization of strong stability was firstly formulated by Krein [Kre50, Kre51], and later independently by Moser [Mos58], as stated in the following: a symplectic matrix gamma is strongly stable iff it is stable and all its eigenvalues are Krein definite." An eigenvalue on the unit circle is Krein positive (negative) definite if the form `(x, y)_G`, `G = -sqrt(-1) J`, is positive (negative) definite on its invariant subspace. **[FT]**
- Krein-Gelfand-Lidskii form (Chung, Cheon and Qin 2020): "a linear Hamiltonian system is strongly stable if and only if all the multipliers lie on the unit circle, and no multipliers of different signature collide"; "A necessary and sufficient condition for the onset of instability is that two multipliers with opposite Krein signatures collide"; "in the neighborhood of a Krein collision with opposite signatures, there always exists an unstable periodic Hamiltonian". **[FT, arXiv:1909.08807]** Primary sources: Krein 1950; Gelfand and Lidskii 1955; Yakubovich and Starzhinskii 1975. **[REC]**
- Direction of motion (Lalonde and McDuff 1997, Lemma 2.6, "Krein"): "Under a positive flow simple eigenvalues on S^1 labelled with +1 must move anti-clockwise and those labelled with -1 must move clockwise"; "the splitting number of +-1 is always 0." **[FT, arXiv:dg-ga/9606006]**

### B2. Krein signature in practice

- For an eigenvector `v` of M with `|rho| = 1`: `kappa = sign( v^dagger (-i J) v )` (convention of Chung et al., eq. 36-37). `conj(rho)` carries the opposite sign. **[FT]**
- From a Hill eigenvector: for a Floquet solution `z = exp(i s t) p(t)` the form `z^dagger (-iJ) z = p^dagger (-iJ) p` is constant in time, so `kappa = sign sum_k p_k^dagger (-iJ) p_k`. **[DERIVED]** (Parseval).
- Multipliers can leave the unit circle only through a collision: at +1 or -1 (a pair meets its own conjugate, always opposite signature), or at `exp(+-i theta)` between two pairs of opposite signature (complex quadruplet). Same-signature collisions are harmless. **[FT for the statements in B1; the list is their consequence]**
- Figure-eight, `z = (q, p)`, `J = [[0, I], [-I, 0]]`: `exp(+2 pi i 0.29809)` has `kappa = +`, `exp(+2 pi i 0.00842)` has `kappa = -`. **[NUM 5]** So in the upper half plane the two non-trivial multipliers have opposite signatures. Distances to the dangerous collisions, in units of 2 pi: 0.0084 (to +1), 0.2019 (to -1), 0.2897 (the two meeting each other).

### B3. Parametric resonance and first-order tongue widths

Natural mechanical form, `q'' + (K_0 + eps K_1(t)) q = 0`, `K_0 = diag(w_j^2) > 0`, `K_1 = sum_k K^(k) exp(i k W t)` real symmetric. **[DERIVED]** by first-order averaging with `q_j = a_j exp(i w_j t) + c.c.`:

```
sum resonance   k W = w_i + w_j + delta :   s^2 = eps^2 |K^(k)_ij|^2 / (4 w_i w_j) - delta^2 / 4
     unstable for  |delta| < eps |K^(k)_ij| / sqrt(w_i w_j) ,   maximal growth rate  eps |K^(k)_ij| / (2 sqrt(w_i w_j))
     (i = j gives the simple resonance k W = 2 w_i:  |delta| < eps |K^(k)_ii| / w_i)
     width in W:  |W - (w_i + w_j)/k| < eps |K^(k)_ij| / (k sqrt(w_i w_j))
difference resonance   k W = w_i - w_j + delta :   s^2 = -eps^2 |K^(k)_ij|^2 / (4 w_i w_j) - delta^2/4 < 0   (no first-order tongue)
```

- **[NUM 3]**: `w = (1, 1.7)`, `K_1 = C cos W t` with `C_12 = 0.8`; numeric half-width / predicted = 1.0000 and growth / predicted = 1.0000 at eps = 0.02, 0.01, 0.005; centre shift O(eps^2); difference resonance growth -3e-16.
- Check against the Mathieu case `x'' + w0^2 (1 + h cos W t) x = 0`: `K^(1) = w0^2 h / 2`, giving `|W - 2 w0| < h w0 / 2`, the Landau-Lifshitz section 27 result. **[MEM]** for the attribution.
- Source for the multi-degree-of-freedom first approximation: Hsu 1963, abstract: "a first-approximation analysis is carried out and criteria for instability are derived explicitly." **[ABS]** The formula above is my derivation, not copied from Hsu. Yakubovich and Starzhinskii vol. 2 treats the same topic. **[REC]**

General Hamiltonian form, `z' = J (S_0 + eps S_1(t)) z`, modes `J S_0 v_a = i s_a v_a` with signed frequencies `s_a`, Krein numbers `n_a = v_a^dagger (-iJ) v_a`. Resonance `s_a - s_b = k W + delta`, coupling `G = v_a^dagger S_1^(k) v_b`: **[DERIVED]**

```
s^2 = - eps^2 |G|^2 / (n_a n_b) - delta^2 / 4        unstable only if n_a n_b < 0,  then  |delta| < 2 eps |G| / sqrt(|n_a n_b|)
```

- Uses `v_a^dagger J` as left eigenvector of `J S_0`. For an oscillator `n_a = 2 s_a`, which reproduces the first block (a sum resonance pairs `+w_i` with `-w_j`).
- This is the Krein-Gelfand-Lidskii statement at first order: `s_a - s_b = k W` means the two multipliers coincide, and a tongue opens only for opposite signatures.
- Limit for the three-body use: it needs a stable base system. The time average of the tidal field is not one (D1, C6), so the base must be another orbit of a family, or a relative equilibrium.

## C. Effective static generators

### C1. Floquet-Magnus (stroboscopic)

Blanes, Casas, Oteo and Ros 2009, section 3.2: `Y(t) = exp(Lambda(t)) exp(t F)`, `Lambda(t+T) = Lambda(t)`, `F = sum F_n`, with "F_n = Omega_n(T)/T, for all n" and **[FT, arXiv:0810.5488]**

```
F_1 = (1/T) int_0^T A(x) dx ,      Lambda_1(t) = int_0^t A(x) dx - t F_1 ,      F_2 = (1/2T) int_0^T [A(x) + F_1, Lambda_1(x)] dx
Omega_2(T) = (1/2) int_0^T dt1 int_0^t1 dt2 [A_1, A_2]
Omega_3(T) = (1/6) int_0^T dt1 int_0^t1 dt2 int_0^t2 dt3 ( [A_1,[A_2,A_3]] + [[A_1,A_2],A_3] )          (A_i = A(t_i))
```

In Fourier coefficients, starting time t0 **[DERIVED from the F_2 integral above; agrees with Eckardt and Anisimovas eq. (109) after H -> i hbar A; not separately tested numerically]**:

```
F_1 = A_0
F_2[t0] = (i/W) sum_{m>=1} (1/m) [A_m, A_-m]  +  (i/W) sum_{m!=0} (1/m) exp(i m W t0) [A_0, A_m]
```

The second sum depends on t0. Eckardt and Anisimovas: for any finite order >= 2 the spectrum of the truncated Floquet-Magnus Hamiltonian "possesses an artifactual dependence on t0, or equivalently on the driving phase." **[FT, arXiv:1502.06477]**

### C2. Van Vleck / high-frequency expansion (t0-independent)

Sources, with `H(t) = sum_m exp(i m omega t) H_m`: Eckardt and Anisimovas 2015 eqs (86)-(89); Bukov, D'Alessio and Polkovnikov 2015 eq. (46): **[FT]**

```
H_eff^(0) = H_0 ,     H_eff^(1) = (1/hbar W) sum_{l>=1} (1/l) [H_l, H_-l] ,
H_eff^(2) = (1/hbar^2 W^2) sum_{l!=0} ( [H_-l,[H_0,H_l]] / (2 l^2) + sum_{l'!=0,l} [H_-l',[H_{l'-l},H_l]] / (3 l l') )
```

With `A = -(i/hbar) H`, `F = -(i/hbar) H_eff` this becomes **[DERIVED conversion; NUM 4]**:

```
F^(1) = A_0
F^(2) = (i/W) sum_{m>=1} (1/m) [A_m, A_-m]
F^(3) = -(1/W^2) sum_{m!=0} ( [A_-m,[A_0,A_m]] / (2 m^2) + sum_{m'!=0,m} [A_-m',[A_{m'-m},A_m]] / (3 m m') )
```

- **[NUM 4]**: random real 4 x 4 A with harmonics 1 and 2; the error of the spectrum of `F^(1)`, `F^(1)+F^(2)`, `F^(1)+F^(2)+F^(3)` against `log(M)/T` falls by factors 2.0, 4.1, 8.3 per doubling of W, as it should for errors of order W^-1, W^-2, W^-3.
- Commutators of Hamiltonian matrices are Hamiltonian, so every truncation generates a symplectic flow. **[DERIVED]**
- Classical reading (Bukov et al.): "the equivalent ME expansion can be obtained by substituting the commutators between the operators with the Poisson brackets ... there is no formal Floquet theorem for classical non-linear systems. Nevertheless, there is a well-defined classical limit for the high frequency expansion". **[FT, arXiv:1407.4803]**

### C3. Convergence

- Magnus series for `log Phi(T)`, hence for `F = Omega(T)/T`: Blanes et al., Theorem 9: the series "converges in the interval t in [0, T) such that int_0^T ||A(s)|| ds < pi and the sum Omega(t) satisfies exp Omega(t) = Y(t)", with the 2-norm. **[FT]**
- Floquet-Magnus series with periodic `Lambda(t)`: "absolute convergence of the Floquet-Magnus series is ensured at least if int_0^T ||A(t)|| dt < xi_F = 0.20925" (their eq. 138). **[FT]**
- Both are sufficient conditions only. For the van Vleck form, Bukov et al.: "To present date, little is known about the convergence of the High-Frequency Expansion (HFE) ... there are no rigorous statements available so far." **[FT]**

### C4. Kapitza, Paul trap, rotating saddle as special cases

For `A = [[0, I], [-K(t), 0]]` all `A_m` with `m != 0` are strictly lower block triangular, so `F^(2) = 0` and the double sum in `F^(3)` vanishes. **[DERIVED; NUM 4]** (defect 4e-16):

```
F^(1) + F^(2) + F^(3) = [[0, I], [-K_eff, 0]] ,
K_eff = K_0 + (1/W^2) sum_{m!=0} K_m K_-m / m^2  =  K_0 + (2/W^2) sum_{m>=1} ( (Re K_m)^2 + (Im K_m)^2 ) / m^2
```

- The correction is positive semidefinite: to this order the oscillating part of a stiffness matrix always adds stiffness. It equals the time average of `Wt(t)^2`, with `Wt` the zero-mean antiderivative of the oscillating part of K: the Kapitza / ponderomotive pseudo-potential (Landau and Lifshitz section 30 **[MEM]**; Kapitza 1951 **[REC]**).
- Paul trap / Mathieu `x'' + (a - 2q cos 2 tau) x = 0`: `K_eff = a + q^2/2`. At a = 0.03, q = 0.2 this gives beta = 0.2236; exact 0.2258. **[NUM 4]** Paul 1990 is the standard reference. **[REC]**
- The pseudo-potential first appears at third order of the first-order-system expansion. Krondorfer et al. 2026: "the third-order expansion gives the first nontrivial correction for the Kapitza pendulum." **[FT, arXiv:2507.02736]**
- Rotating saddle `K(t) = k [[cos 2wt, sin 2wt], [sin 2wt, -cos 2wt]]`, `W = 2w`: `K_0 = 0` and the formula gives the isotropic `K_eff = (k^2 / 4w^2) I`. **[DERIVED]** Kirillov and Levi study the next-order effect, a "hidden Coriolis-like force". **[FT, abstract of arXiv:1509.06703]**

### C5. Is gravitational orbital stability described as dynamic stabilisation in the literature?

Yes for the triangular Lagrange points; not found for general three-body periodic orbits.

- Kirillov and Levi 2017 (arXiv:1509.06703, section 3): "In celestial mechanics the rotating saddle equations describe linear stability of the triangular Lagrange libration points L4 and L5 in the restricted circular three-body problem [20, 21]. By this reason, the classical work by Gascheau of 1843 may be considered as the first one that established stability conditions for a particle on a rotating saddle". They cite Bialynicki-Birula, Kalinski and Eberly 1994 and Alfriend 1970 for it. **[FT]**
- Bialynicki-Birula, Kalinski and Eberly 1994, "Lagrange equilibrium points in celestial mechanics and nonspreading wave packets for strongly driven Rydberg electrons". **[REC]** (title and record only).
- Carey et al. 2026 (arXiv:2504.04095): "Such dynamic stabilization is a central feature of many physical systems ... such as the linear stability of the triangular Lagrange equilibrium points (L4 and L5), the confinement of electrons in nonspreading Trojans ... and the confinement of charged particles in ... RF Paul traps". **[FT]**
- Kurmus et al. 2025: "modeling the gravitational binary system as a rotating saddle near its center. This analogy connects these seemingly unrelated systems through the concept of dynamic stability." The trapped particles are charged; the claim is about a binary, not a three-body periodic orbit. **[FT, abstract]**
- Thompson, Harmon and Ball 2002 question the closeness of the rotating-saddle / Paul-trap analogy in their title. **[REC]**
- Lagrange's circular triangle in the full three-body problem is exactly of rotating-saddle type: its tidal matrix has only the harmonics 0 and +-2, `K(t) = K_0 + K_2 exp(2iWt) + c.c.`, and the system is autonomous in the rotating frame. **[NUM 6]** Routh's criterion is then the exact stability condition of a gravitational rotating saddle. **[DERIVED]**
- Searches that returned nothing relevant for the figure-eight or catalogue orbits: "ponderomotive" / "Kapitza" / "Paul trap" / "dynamic stabilization" with "three-body", "triple", "periodic orbit"; "Magnus expansion" / "Floquet Hamiltonian" / "high-frequency expansion" with "three-body" and "periodic orbit stability".

### C6. What the numbers say for a gravitational orbit

- Scale-invariant size of the generator. For `A = [[0, s I], [-K/s, 0]]` (momenta rescaled by any constant s), `||A||_2 = max(s, ||K||_2 / s) >= sqrt(||K||_2)`, so `int_0^T ||A|| dt >= int_0^T sqrt(||K(t)||_2) dt`, a pure number invariant under the scaling family. **[DERIVED]**
- Circular two-body relative motion: `||K|| = 2 n^2`, so the bound is `2 sqrt(2) pi = 8.89 > pi`. **[DERIVED]** The Magnus guarantee fails for a Kepler orbit already, because the tidal frequency and the natural frequency are tied by Kepler's third law: there is no small parameter 1/W.
- Figure-eight: `int ||A|| dt = 56.0` unscaled, 20.8 at the best constant s, lower bound 18.7, against pi = 3.14. **[NUM 5]**
- Figure-eight, truncated van Vleck series over the full period: `F^(1)` gives exponents `+-7.75/T, +-7.09/T` (real, each double); `F^(1)+F^(2)` the same; `F^(1)+F^(2)+F^(3)` gives `+-3.63/T` (real, double) and `+-6.61 i/T` (double). The exact non-trivial exponents are purely imaginary with angles 0.2981 and 0.0084 (times 2 pi). **[NUM 5]** So the third-order effective generator stabilises two of the four hyperbolic pairs of the averaged field and still predicts instability: wrong in kind, as expected outside the convergence domain.
- The lower bound divided by 12 is 1.56 < pi. On the symmetry-reduced interval T/12 of the figure-eight the Magnus series is guaranteed to converge. The monodromy is then a product of symmetry matrices and `exp(Omega(T/12))`, in the manner of Roberts 2007 ("the monodromy matrix for the figure-eight is factored so that its stability can be determined from the first twelfth of the orbit" **[ABS]**). Not tested here.

## D. The planar Newtonian three-body problem

### D1. Linearised equations from tidal tensors

Masses `m_i`, positions `q_i(t)` in R^dim, `r_ij = q_i - q_j`, `n_ij = r_ij / |r_ij|`. Pair tidal tensor (Hessian of `-1/r`):

```
T_ij(t) = ( I - 3 n_ij n_ij^T ) / |r_ij|^3
```

Variational equation `d2(dq_i)/dt2 = - sum_{j!=i} m_j T_ij (dq_i - dq_j)`; this is (VE) of Chenciner and Fejoz 2009, section 1.1. **[FT, arXiv:0807.0427]** In mass-weighted coordinates `xi_i = sqrt(m_i) dq_i`, `eta_i = sqrt(m_i) d(dq_i)/dt`: **[DERIVED]**

```
xi'' = -K(t) xi ,     K_ii = sum_{j!=i} m_j T_ij ,     K_ij = - sqrt(m_i m_j) T_ij  (i != j)
z = (xi, eta) ,     z' = A(t) z ,     A = [[0, I], [-K(t), 0]] = J S(t) ,     S = diag(K, I) ,     J = [[0, I], [-I, 0]]
```

- K is real symmetric, `K = Mass^-1/2 (Hess U) Mass^-1/2` with `U = - sum m_i m_j / r_ij`; `tr A = 0`.
- Translations are exact null vectors at all times: `K(t) u_a = 0` for `u_a = (sqrt(m_1) e_a, sqrt(m_2) e_a, sqrt(m_3) e_a) / sqrt(m_1+m_2+m_3)`. **[DERIVED]**
- Planar orbits: the equations split "into horizontal and vertical parts", the vertical one being `z_i'' = sum_{j!=i} m_j (z_j - z_i) / |r_ij|^3` (VVE). **[FT, Chenciner and Fejoz]**
- Traces: in the plane `tr K(t) = - sum_{i<j} (m_i + m_j) / r_ij^3 < 0` at every instant; vertical block `tr K_z(t) = + sum_{i<j} (m_i + m_j) / r_ij^3`; total zero (Laplace). **[DERIVED; NUM 5]** (-5.8008276918 both ways at one time).
- Consequence for the charter's C2 wording: in the plane the instantaneous tidal matrix always has a negative eigenvalue. For the figure-eight the time average `K_0` has eigenvalues -1.502 (double), -1.256 (double), 0, 0: repulsive in all four relative directions, not a saddle; the saddle appears only with the vertical direction. **[NUM 5]** With `K_eff` of C4 the eigenvalues become -0.329 (double) and +1.091 (double) (from the exponents in C6).
- Fourier content. Figure-eight: every harmonic of `K(t)` is present; `||K_k||_2` = 1.50, 0.43, 1.91, 1.52, 2.19 for k = 0..4, then 0.36, 3.1e-3, 6.8e-8, 1.3e-12 at k = 12, 24, 48, 96. **[NUM 5]** Circular Lagrange: harmonics 0 and +-2 only. **[NUM 6]**

### D2. Trivial multipliers

Planar, inertial frame, phase space dimension 12, truly periodic orbit. Eight multipliers equal +1 (Hristov et al. 2022: "Eight of the eigenvalues of M are equal to 1 [18]. The other four determine the linear stability." **[FT, arXiv:2203.02793]**). Their origin, with explicit vectors in `(q, p)` coordinates: **[DERIVED; NUM 5 for the vectors marked *]**

| Symmetry / integral | Eigenvector (M v = v) | Generalised partner | Count |
|---|---|---|---|
| Translation along x, y / total momentum | `e_a = (e_a, e_a, e_a; 0)` * | boost `b_a = (0; m_i e_a)`: `M b_a = b_a + T e_a` * | 4 |
| Rotation / angular momentum | `(R90 q_i; R90 p_i)` * | derivative of the family with respect to L (no closed form) | 2 |
| Time shift / energy | `zdot(0)` * | scaling vector `w = (q(0); -p(0)/2)`: `M w = w - (3T/2) zdot(0)` * | 2 |

- Residuals of the starred relations for the figure-eight: 1e-13 to 4e-11. **[NUM 5]**
- The scaling family `q -> lambda q, t -> lambda^(3/2) t` is the energy family; it supplies the Jordan partner of the time shift and no additional multiplier. **[DERIVED]** from `d/d lambda` of `lambda q(lambda^-3/2 t)` at lambda = 1.
- Non-trivial multipliers in the plane: 12 - 8 = **4** (two pairs; angles `nu_1, nu_2` when elliptic).
- In space (dimension 18), angular momentum L != 0: trivial 6 (centre of mass) + 4 (rotations: 3 components of L, 1 rotation about L) + 2 (time, energy) = 12, leaving **6**. For a planar orbit these are the 4 planar ones plus one vertical pair. **[DERIVED]** by counting dimensions of the reduced space; not read in a source.
- Planar orbit with L = 0 (figure-eight, all zero-angular-momentum catalogue orbits): the two tilt solutions `z_i = x_i(t)` and `z_i = y_i(t)` of (VVE) have symplectic product `sum m_i (x_i ydot_i - y_i xdot_i) = L_z = 0`, so each needs its own partner and the whole 6-dimensional vertical block is trivial. **[DERIVED]** Verified: the vertical monodromy of the figure-eight has trace 6.0 and all eigenvalues within 9e-6 of 1. **[NUM 5]** These orbits have **4** non-trivial multipliers in space as well; the vertical directions are neutral at linear order (families of rotating eights bifurcate there: Chenciner, Fejoz and Montgomery 2005 **[REC]**).
- Lagrange relative equilibria: all vertical frequencies equal the orbital frequency when the three distances are equal, so the vertical pair is also at +1. **[DERIVED]** Chenciner and Fejoz: "one of the frequencies is that of the relative equilibrium ... it corresponds indeed to infinitesimal rotations around a horizontal axis." **[FT]**

### D3. Removing or identifying the trivial ones in a Hill computation

1. **Centre of mass: remove exactly.** Project xi onto the orthogonal complement of the `u_a` (any constant orthonormal basis B of that complement: `K -> B^T K B`), or use Jacobi coordinates. Planar: 6 -> 4 coordinates, 12 -> 8 phase dimensions, trivial count 8 -> 4. Exact because `K(t) u_a = 0` for all t. **[DERIVED]**
2. **Rotation and time shift cannot be removed by a constant projection**; their eigenvectors are time dependent. Options:
   - Identify: the trivial exponents are the Hill eigenvalues whose eigenvectors overlap the Fourier coefficients of the known periodic solutions `zdot(t)` and `(R90 q(t), R90 p(t))`. Do not identify by magnitude alone when a non-trivial angle is tiny (figure-eight: 0.0084; table II of Dmitrasinovic et al. has 0.000121).
   - Expect square-root accuracy: each trivial +1 sits in a 2 x 2 Jordan block, so an error e in the matrix moves it by about sqrt(e). Observed: `|rho - 1|` about 4e-6 by direct integration and `|Re mu| T` up to 3e-5 from the Hill matrix, while the non-trivial angles are correct to 1e-10. **[NUM 5]** Bakker, Mancuso and Simmons 2012 report the same trap: "our numerical estimates of the monodromy matrices failed to accurately account for the trivial characteristic multiplier 1 of algebraic multiplicity 4: instead of getting 1 as an eigenvalue ... we were getting two pairs of eigenvalues". **[FT, arXiv:1105.5618]** Never test stability with a tolerance on all exponents; test the non-trivial ones.
   - Determinant route: `rho^-d det(M - rho I) = (x - 2)^t (x - b_1)(x - b_2)`, `x = rho + 1/rho`, with `t = 4` in inertial planar coordinates (d = 6) and `t = 2` after step 1 (d = 4). Evaluate the ratio determinant of A5 at three probe values of nu away from the spectrum, divide by `(x - 2)^t`, solve for `b_1 + b_2` and `b_1 b_2`; `b_j = 2 cos(2 pi nu_j)`. Immune to the Jordan blocks but only O(N^-3): figure-eight `nu_2` = 0.00979, 0.00858, 0.00844 at N = 24, 48, 96 against 0.0084227. **[NUM 5]** Stability means `b_1, b_2` real, in (-2, 2).
3. **Symplectic reduction** to a 4-dimensional Poincare map (Kapela and Simo 2017, section 3.1 **[FT]**) removes everything but needs coordinates adapted to each orbit.

### D4. Orbits periodic only up to a rotation

Let `q_i(t+T) = R(theta) q_i(t)`. Then `K(t+T) = calR K(t) calR^T` with `calR = I_3 (x) R(theta)`; K is not T-periodic. Two equivalent treatments: **[DERIVED]**

- **Twisted monodromy.** Stability is decided by `M_theta = calR(-theta) Phi(T)` (rotation applied to positions and momenta). This is the S-periodic setting `x(0) = S x(T)` of Hu and Wang, whose Theorem 1.1 holds for any orthogonal S. **[FT]**
- **Rotating frame.** With `w = theta / T`, `xi = calR(w t) zeta`, `calJ = I_3 (x) [[0, -1], [1, 0]]`, `Kt(t) = calR(w t)^T K(t) calR(w t)` (T-periodic), and `pi = zeta' + w calJ zeta`:

  ```
  zeta'' + 2 w calJ zeta' + (Kt(t) - w^2) zeta = 0 ,        A_rot(t) = [[-w calJ, I], [-Kt(t), -w calJ]] = J [[Kt, w calJ], [-w calJ, I]]
  ```

  `A_rot` is T-periodic and Hamiltonian; feed its Fourier coefficients to the same Hill matrix. Only the block `A_0` changes in form. Verified on circular Lagrange orbits (w = n, constant `A_rot`): its eigenvalues reproduce Routh's closed form to 3e-15. **[NUM 6]**
- Trivial multipliers change: the centre-of-mass block now gives `exp(+-i theta)`, each double (translations rotate in the moving frame), and the other four stay at +1. Remove the centre of mass first (D3 step 1). **[DERIVED]** For a relative equilibrium in the rotating frame the exponents are 0 (double) and `+-i n` (triple: two centre-of-mass copies and the homographic mode). **[NUM 6]**
- Symmetric orbits (choreographies, time-reversal symmetry) admit the same treatment on a fraction of the period with S a permutation combined with a rotation or reflection; the Hill matrix then block-diagonalises. Not worked out here.

## E. Prior art

**Found.**

- Hill 1886: the motion of the lunar perigee from an infinite determinant, for the variational orbit of his limiting lunar problem. This is a three-body periodic orbit treated by Fourier coefficients, in a one-degree-of-freedom normal equation. **[REC + FT descriptions in Whittaker-Watson, Bolotin-Treschev, Curtis-Deconinck]**
- Figure-eight stability by time integration or collocation, not by Hill's method: Simo 2002 **[REC]**; Galan et al. 2002, "numerical continuation and the evaluation of the characteristic multipliers ... the solution is stable only in a narrow mass interval" **[ABS]**; Roberts 2007, symmetry-reduced monodromy with Runge-Kutta-Fehlberg steps **[ABS]**; Kapela and Simo 2007 **[REC]** and 2017 (Taylor method of order 50, interval arithmetic) **[FT]**.
- Catalogues: Dmitrasinovic, Hudomal, Shibayama and Sugita 2018 tabulate `nu_1, nu_2` for 21 linearly stable zero-angular-momentum orbits **[FT]**; Hristov et al. 2022 compute the 12 x 12 monodromy "with the multiple precision Taylor series method" **[FT]**. Li and Liao 2017, Li, Li and Liao 2021, Hristov et al. 2024: **[REC]**, method not read.
- A Fourier-based choreography paper that still integrates for stability: Calleja, Garcia-Azpeitia, Lessard and Mireles James 2021: "To compute the Monodromy matrix, we numerically integrate ... We use a standard Runge-Kutta scheme built into MatLab (the standard rk45)." **[FT]**
- Hill-type formulas applied analytically to three-body orbits: Hu, Ou and Wang 2014, "the trace formula is used to study the linear stability of elliptic Lagrangian solutions ... we estimate the stable region and hyperbolic region" **[FT, abstract]**; Bolotin and Treschev 2010 name the figure-eight as a motivating example for the reduced formula **[FT]**; Hu and Sun 2009 (index of the figure-eight) **[REC]**.
- Fourier computation of the Floquet normal form for general ODEs (Lorenz and others): Castelli and Lessard 2013 **[ABS via search summary]**. Hill's method inside harmonic-balance continuation in mechanics: Lazarus and Thomas 2010, Guillot et al. 2020, Bayer and Leine 2023 **[FT]**; Moore 2005 **[ABS]**.
- Schmidt and Brocker 2015 give a Fourier-Taylor series for the figure-eight orbit itself (relative error 1.6e-3); no stability computation. **[FT, abstract]**
- Nishimura, Satoh and Yamada 2020 use a Fourier series approximation of distant retrograde orbits in the Hill three-body problem in a stability analysis. **[REC + search-result summary; not read]**

**Not found** in the searches listed in C5 plus: "Hill's method" / "Floquet-Fourier-Hill" / "Hill matrix" / "harmonic balance" with "three-body", "figure-eight", "choreography", "n-body"; "infinite determinant" / "Hill determinant" with "three-body" and numerical exponents; "Krein signature" with "figure-eight" / "choreography".

- No computation of the Floquet multipliers of the figure-eight, of Lagrange solutions, or of any catalogue of general three-body periodic orbits from a truncated Hill matrix built on the Fourier coefficients of the tidal matrix.
- No effective Floquet Hamiltonian (Magnus or van Vleck) for a three-body periodic orbit.
- No published Krein signatures for the figure-eight multipliers.

## Implementation recipe

1. **Orbit.** Refine the periodic orbit to closure 1e-12 or better (Newton on initial data and T with the variational equations). For orbits periodic up to rotation, record theta and work in the rotating frame of D4.
2. **Tidal matrix.** Sample `K(t)` of D1 (mass-weighted) at `Ns` equispaced times over one period, `Ns >= 8 N` and a power of two; FFT gives `K_k` for `|k| <= 2N`. Check `||K_k||` has decayed to the target accuracy by `k ~ 2N`; fit the decay rate (it gives the analytic strip width).
3. **Remove the centre of mass** with a constant basis B: `K_k -> B^T K_k B` (planar: 4 x 4 blocks).
4. **Hill matrix.** `A_k = [[0, delta_k0 I], [-K_k, 0]]`; `H_N` with blocks `A_{k-m} - i k W delta_km I`, `|k|, |m| <= N`. Size `2d(2N+1)`; for d = 4 and N = 40 this is 648.
5. **Eigen-decomposition and selection.** Compute all eigenpairs; apply the centroid rule and the strip rule (A4); require agreement between the two and between N and about 1.5 N.
6. **Classify.** Mark the 4 trivial exponents by overlap with the Fourier coefficients of `zdot` and the rotation generator (projected by B). The remaining 4 give `nu_j = |Im mu_j| T / 2 pi` folded to [0, 1/2] and `Re mu_j`.
7. **Krein signatures** of the non-trivial pairs from `sum_k p_k^dagger (-iJ) p_k` (B2).
8. **Cross-checks.** (a) Symmetry `mu -> -conj(mu)` of the selected set; (b) monodromy by direct integration; (c) optionally the sorting-free projection `C exp(H_N T) W`; (d) for the index, the ratio determinant of A5 at nu = 0 after dividing out the trivial factor.
9. **Derived symbols for the candidates.** C1: `b_1 + b_2`, `b_1 b_2` as functions of the rhythm table `{K_k}`. C3: distances on the unit circle between opposite-signature multipliers and to +-1, divided by the first-order couplings of B3. C4: sign of the reduced Hill determinant. C2: `K_eff` of C4 and the number `int sqrt(||K||) dt`, with the warning of C6.
10. **Do not** use the first-order conditional determinant for numbers (O(1/N)); **do not** use a blanket tolerance on `|Re mu|` (Jordan blocks).

## Validation targets

| # | Target | Value | Source, tag |
|---|---|---|---|
| 1 | Figure-eight, equal masses: stability angles | `nu_1 = 0.298092529004750122423759217553`, `nu_2 = 0.00842272470813137798255957006197` | Hristov et al. 2022, section 4 **[FT]** |
| 2 | Same, rigorous multipliers of the Poincare map | `0.99859998209203843 -+ i 0.05289684079206076` and `-0.29759666751871 +- i 0.95469169027585` (their angles / 2 pi: 0.0084227247, 0.2980925290) | Kapela and Simo 2017, section 5.2 **[FT]** |
| 3 | Same, 6 digits | 0.298093, 0.00842275 | Dmitrasinovic et al. 2018, Table II **[FT]** |
| 4 | Same, this note | Hill matrix (N >= 36) and direct integration both give 0.2980925290, 0.0084227247; T = 6.325914009782 for x1 = (0.97000436, -0.24308753), v3 = (-0.932407368139, -0.864731461835) | **[NUM 5]**; starting data from Simo **[MEM]**, refined here |
| 5 | Other stable orbits | moth I: 0.159013, 0.491881; butterfly III: 0.378728, 0.00173642; bumblebee: 0.137149, 0.0325135 | Dmitrasinovic et al. 2018, Table II **[FT]**; initial data not collected here |
| 6 | Simo's hyperbolic-elliptic figure-8 | `lambda = 1.09587441937857035881716297118`, `nu = 0.297572835261762177616886515603` | Hristov et al. 2022 **[FT]** |
| 7 | Rotating eight, M = 0.0048828125 (periodic up to rotation) | `0.9985121976 -+ i 0.0545288354`, `-0.2987453921 +- i 0.9543328521` | Kapela and Simo 2017, Table 2 **[FT]** |
| 8 | Circular Lagrange triangle | rotating-frame exponents `lambda^2 = (n^2/2)(-1 +- sqrt(1 - 27 g))`, `g = (m1 m2 + m2 m3 + m3 m1)/(m1+m2+m3)^2`; stable iff `27 g < 1`; equal masses: `max Re(lambda) T = 4.4429` | formula **[MEM]**, reproduced to 1e-12 by the Hill matrix **[NUM 6]**; parameter `beta = 27 g in [0, 9]` in Hu, Ou and Wang 2014 **[FT]** |
| 9 | Scalar Hill equation | `sin^2(pi i mu/2) = Delta(0) sin^2(pi sqrt(theta_0)/2)` | Whittaker and Watson 19.42 **[FT]**; **[NUM 2]** |
| 10 | First-order determinant identity | A5, relative error 1.2e-3 at N = 128, halving per doubling | Hu and Wang 2016 **[FT]**; **[NUM 1]** |
| 11 | Tongue of the sum resonance | half-width `eps |K^(k)_ij| / sqrt(w_i w_j)` in `k W` | **[DERIVED]**; **[NUM 3]** |
| 12 | Paul trap | `beta^2 = a + q^2/2` at lowest order | **[MEM]**; **[NUM 4]** |

## Prior art verdict

Has the stability of catalogues of three-body periodic orbits been computed by Hill's method from Fourier coefficients, or expressed through an effective Floquet Hamiltonian? **Not found.** Every stability computation for the figure-eight or for catalogues that I could read in full text builds the monodromy matrix by time integration (Hristov et al. 2022; Calleja et al. 2021; Kapela and Simo 2017) or by collocation / symmetry-reduced integration according to the abstracts (Galan et al. 2002; Roberts 2007). The method itself is old and standard: Hill 1886 for the lunar variational orbit; Deconinck and Kutz 2006 and the harmonic-balance literature for general systems; Hu, Ou and Wang 2014 use Hill-type trace formulas for analytic bounds on elliptic Lagrangian solutions. This is a statement about a few hours of searching, not a novelty claim; the charter requires an independent human literature review.

## Not verified

- Hill 1886 was not opened; its content is reported through Whittaker-Watson, Bolotin-Treschev and Curtis-Deconinck. Hill's own numerical value of the perigee exponent is not quoted because I could not check it.
- Deconinck and Kutz 2006: only the preprint abstract and the first lines of section 4 were readable (page images; the PDF has no text layer). Whether they state the first-order-system matrix in the form of A2 was not checked.
- Zhou, Hagiwara and Araki 2004 (the cited convergence result for first-order systems), Moore 2005, Hsu 1963, Roberts 2007, Simo 2002, Galan et al. 2002, Kapela and Simo 2007, Castelli and Lessard 2013: abstract or record only.
- Krein 1950, Gelfand and Lidskii 1955, Yakubovich and Starzhinskii 1975, Moser 1958, Ekeland 1990, Meyer-Hall-Offin: not opened. The Krein statements are quoted from two secondary full texts.
- Bayer and Leine's reference numbers [23, 26-31] could not be resolved (the copy I read is cut off in the reference list).
- Denk 1995, Theorem 5.1: the constant factor is illegible in the scan; only the structure of the statement is reported.
- The adaptation of the Johnson-Zumbrun proof to first-order systems (A3 item 5) is a sketch. No theorem was read that gives an exponential rate for the non-self-adjoint first-order case; the rate quoted is empirical.
- The second-order ratio determinant (A5) is my derivation plus one numerical test; it was not found in this exact form in a source.
- The stroboscopic `F_2[t0]` formula (C1) and the general-Hamiltonian tongue formula (B3) were derived but not tested numerically in those forms.
- The counts "12 trivial, 6 non-trivial in space for L != 0" are a dimension count, not read in a source. The statement that the vertical block is entirely trivial for L = 0 was verified numerically for the figure-eight only.
- The rotating-frame generator `A_rot` was tested only on relative equilibria; no orbit periodic up to rotation was run (target 7 is there for that).
- The attribution of the Lagrange exponent formula to Routh / Gascheau and of the Mathieu tongue to Landau-Lifshitz section 27 is from memory.
- Nishimura et al. 2020 is known only through a search summary.
- Rule 2 of A4 can return an exponent shifted by `i W`; fold angles to [0, 1/2] before comparing.
- Timing: one run of checks 1-5 took 4.4 minutes and a later run of checks 5-6 took 13.7 minutes, both on a machine with load average about 50; no idle-machine timing was taken.
- The companion script was not formatted with Black or linted with Flake8 (lines exceed 88 characters).

## R. References (DOI or arXiv id; "ok" = resolved to this paper through Crossref or by opening the arXiv PDF)

1. G. W. Hill, "On the part of the motion of the lunar perigee which is a function of the mean motions of the sun and moon", Acta Math. 8 (1886) 1-36. DOI 10.1007/BF02417081 ok. [REC]
2. E. T. Whittaker and G. N. Watson, A Course of Modern Analysis, 3rd ed., Cambridge 1920, sections 2.8, 19.12, 19.41, 19.42. Read as the archive.org text of item `courseofmodernan00whit`. [FT]
3. B. Deconinck and J. N. Kutz, "Computing spectra of linear operators using the Floquet-Fourier-Hill method", J. Comput. Phys. 219 (2006) 296-321. DOI 10.1016/j.jcp.2006.03.020 ok. [FT partial]
4. C. W. Curtis and B. Deconinck, "On the convergence of Hill's method", Math. Comp. 79 (2010) 169-187. DOI 10.1090/S0025-5718-09-02277-7 ok. [FT, author preprint]
5. M. A. Johnson and K. Zumbrun, "Convergence of Hill's method for nonselfadjoint operators", SIAM J. Numer. Anal. 50 (2012) 64-78. DOI 10.1137/100809349 ok; arXiv:1009.3908 ok. [FT]
6. K. Tanaka and S. Murashige, "Convergence rates and explicit error bounds of Hill's method for spectra of self-adjoint differential operators", Japan J. Indust. Appl. Math. 31 (2014) 25-56. DOI 10.1007/s13160-013-0125-1 ok; arXiv:1205.3308 ok. [FT]
7. T. Trogdon, "On the convergence of Fourier spectral methods involving non-compact operators", IMA J. Numer. Anal. 45 (2025) 1743-1785 (Crossref issue date 2024; cited as Trogdon 2024 above). DOI 10.1093/imanum/drae044 ok; arXiv:2305.14319 ok. [FT]
8. J. Zhou, T. Hagiwara and M. Araki, "Spectral characteristics and eigenvalues computation of the harmonic state operators in continuous-time periodic systems", Systems Control Lett. 53 (2004) 141-155. DOI 10.1016/j.sysconle.2004.03.002 ok. [REC]
9. G. Moore, "Floquet theory as a computational tool", SIAM J. Numer. Anal. 42 (2005) 2522-2568. DOI 10.1137/S0036142903434175 ok. [ABS]
10. A. Lazarus and O. Thomas, "A harmonic-based method for computing the stability of periodic solutions of dynamical systems", C. R. Mecanique 338 (2010) 510-517. DOI 10.1016/j.crme.2010.07.020 ok. [FT]
11. L. Guillot, A. Lazarus, O. Thomas, C. Vergez and B. Cochelin, "A purely frequency based Floquet-Hill formulation for the efficient stability computation of periodic solutions of ordinary differential systems", J. Comput. Phys. 416 (2020) 109477. DOI 10.1016/j.jcp.2020.109477 ok. [FT]
12. F. Bayer and R. I. Leine, "Sorting-free Hill-based stability analysis of periodic solutions through Koopman analysis", Nonlinear Dyn. 111 (2023) 8439-8466. DOI 10.1007/s11071-023-08247-7 ok. [FT, text truncated in the reference list]
13. X. Hu and P. Wang, "Hill-type formula and Krein-type trace formula for S-periodic solutions in ODEs", Discrete Contin. Dyn. Syst. 36 (2016) 763-784. DOI 10.3934/dcds.2016.36.763 ok; arXiv:1504.01815 ok. [FT]
14. X. Hu and P. Wang, "Conditional Fredholm determinant for the S-periodic orbits in Hamiltonian systems", J. Funct. Anal. 261 (2011) 3247-3278. DOI 10.1016/j.jfa.2011.07.025 ok. [REC]
15. R. Denk, "Hill's equation systems and infinite determinants", Math. Nachr. 175 (1995) 47-60. DOI 10.1002/mana.19951750105 ok. [FT, scan]
16. S. Bolotin and D. Treschev, "Hill's formula", Russian Math. Surveys 65 (2010) 191-257. DOI 10.1070/RM2010v065n02ABEH004671 ok; arXiv:1006.1532 ok. [FT]
17. Y. Chang, Y. Long and J. Wang, "On bifurcation of eigenvalues along convex symplectic paths", Ann. Inst. H. Poincare C 36 (2019) 75-102. DOI 10.1016/j.anihpc.2018.04.001 ok; arXiv:1710.07940 ok. [FT]
18. M. Chung, Y.-L. Cheon and H. Qin, "Linear beam stability in periodic focusing systems: Krein signature and band structure", Nucl. Instrum. Methods A (2020). DOI 10.1016/j.nima.2020.163708 ok; arXiv:1909.08807 ok. [FT]
19. F. Lalonde and D. McDuff, "Positive paths in the linear symplectic group", arXiv:dg-ga/9606006 ok. [FT]
20. M. G. Krein, Dokl. Akad. Nauk SSSR 73 (1950) 445-448; "Foundations of the theory of lambda-zones of stability ...", AMS Transl. (2) 120 (1983) 1-70, DOI 10.1090/trans2/120/01 ok. [REC]
21. I. M. Gelfand and V. B. Lidskii, "On the structure of the regions of stability of linear canonical systems of differential equations with periodic coefficients", Uspekhi Mat. Nauk 10 (1955) 3-40; AMS Transl. (2) 8 (1958) 143-181, DOI 10.1090/trans2/008/06 ok. [REC]
22. V. A. Yakubovich and V. M. Starzhinskii, Linear Differential Equations with Periodic Coefficients, 2 vols, Wiley 1975. No DOI. [REC]
23. J. Moser, "New aspects in the theory of stability of Hamiltonian systems", Comm. Pure Appl. Math. 11 (1958) 81-114. DOI 10.1002/cpa.3160110105 ok. [REC]
24. C. S. Hsu, "On the parametric excitation of a dynamic system having multiple degrees of freedom", J. Appl. Mech. 30 (1963) 367-372. DOI 10.1115/1.3636563 ok. [ABS]
25. S. Blanes, F. Casas, J. A. Oteo and J. Ros, "The Magnus expansion and some of its applications", Phys. Rep. 470 (2009) 151-238. DOI 10.1016/j.physrep.2008.11.001 ok; arXiv:0810.5488 ok. [FT]
26. M. Bukov, L. D'Alessio and A. Polkovnikov, "Universal high-frequency behavior of periodically driven systems: from dynamical stabilization to Floquet engineering", Adv. Phys. 64 (2015) 139-226. DOI 10.1080/00018732.2015.1055918 ok; arXiv:1407.4803 ok. [FT]
27. A. Eckardt and E. Anisimovas, "High-frequency approximation for periodically driven quantum systems from a Floquet-space perspective", New J. Phys. 17 (2015) 093039. DOI 10.1088/1367-2630/17/9/093039 ok; arXiv:1502.06477 ok. [FT]
28. J. K. Krondorfer, M. Kainz, M. Diez and A. W. Hauser, "Kapitza's pendulum as a classical prelude to Floquet-Magnus theory", Am. J. Phys. 94 (2026) 647-654. DOI 10.1119/5.0295025 ok; arXiv:2507.02736 ok. [FT]
29. W. Paul, "Electromagnetic traps for charged and neutral particles", Rev. Mod. Phys. 62 (1990) 531-540. DOI 10.1103/RevModPhys.62.531 ok. [REC]
30. O. N. Kirillov and M. Levi, "A Coriolis force in an inertial frame", Nonlinearity 30 (2017) 1109-1119. DOI 10.1088/1361-6544/aa59a0 ok; arXiv:1509.06703 ok (preprint title "Rotating saddle trap: A Coriolis force in an inertial frame"). [FT]
31. I. Bialynicki-Birula, M. Kalinski and J. H. Eberly, "Lagrange equilibrium points in celestial mechanics and nonspreading wave packets for strongly driven Rydberg electrons", Phys. Rev. Lett. 73 (1994) 1777-1780. DOI 10.1103/PhysRevLett.73.1777 ok. [REC]
32. A. Carey, L. Barnett, R. Hart, A. Klales, A. Kurmus and L. Deslauriers, "The asymmetric rotating saddle potential as a mechanical analog to the RF Paul trap", Am. J. Phys. 94 (2026) 702-709. DOI 10.1119/5.0274638 ok; arXiv:2504.04095 ok. [FT]
33. A. Kurmus, M. Zajacek, G. Kestin and L. Deslauriers, "Achieving non-orbital particle trapping in binary black holes through dynamic stability", Class. Quantum Grav. 42 (2025) 115017. DOI 10.1088/1361-6382/addc2f ok; arXiv:2503.17841 ok. [FT, abstract]
34. R. I. Thompson, T. J. Harmon and M. G. Ball, "The rotating-saddle trap: a mechanical analogy to RF-electric-quadrupole ion trapping?", Can. J. Phys. 80 (2002) 1433-1448. DOI 10.1139/p02-110 ok. [REC]
35. A. Chenciner and J. Fejoz, "Unchained polygons and the N-body problem", Regul. Chaotic Dyn. 14 (2009) 64-115. DOI 10.1134/S1560354709010079 ok; arXiv:0807.0427 ok. [FT]
36. A. Chenciner, J. Fejoz and R. Montgomery, "Rotating Eights: I. The three Gamma_i families", Nonlinearity 18 (2005) 1407-1424. DOI 10.1088/0951-7715/18/3/024 ok. [REC]
37. I. Hristov, R. Hristova, I. Puzynin, T. Puzynina, Z. Sharipov and Z. Tukhliev, "Hundreds of new satellites of figure-eight orbit computed with high precision", arXiv:2203.02793 ok. [FT]
38. T. Kapela and C. Simo, "Rigorous KAM results around arbitrary periodic orbits for Hamiltonian systems", Nonlinearity 30 (2017) 965-986. DOI 10.1088/1361-6544/aa4ff3 ok; arXiv:1105.3235 ok. [FT]
39. T. Kapela and C. Simo, "Computer assisted proofs for nonsymmetric planar choreographies and for stability of the Eight", Nonlinearity 20 (2007) 1241-1255. DOI 10.1088/0951-7715/20/5/010 ok. [REC]
40. V. Dmitrasinovic, A. Hudomal, M. Shibayama and A. Sugita, "Linear stability of periodic three-body orbits with zero angular momentum and topological dependence of Kepler's third law: a numerical test", J. Phys. A 51 (2018) 315101. DOI 10.1088/1751-8121/aaca41 ok; arXiv:1705.03728 ok. [FT]
41. G. E. Roberts, "Linear stability analysis of the figure-eight orbit in the three-body problem", Ergodic Theory Dynam. Systems 27 (2007) 1947-1963. DOI 10.1017/S0143385707000284 ok. [ABS]
42. J. Galan, F. J. Munoz-Almaraz, E. Freire, E. Doedel and A. Vanderbauwhede, "Stability and bifurcations of the figure-8 solution of the three-body problem", Phys. Rev. Lett. 88 (2002) 241101. DOI 10.1103/PhysRevLett.88.241101 ok. [ABS]
43. C. Simo, "Dynamical properties of the figure eight solution of the three-body problem", Contemp. Math. 292 (2002) 209-228. DOI 10.1090/conm/292/04926 ok. [REC]
44. R. Calleja, C. Garcia-Azpeitia, J.-P. Lessard and J. D. Mireles James, "From the Lagrange polygon to the figure eight I", Celest. Mech. Dyn. Astron. 133 (2021). DOI 10.1007/s10569-021-10009-9 ok. [FT, public-access copy]
45. X. Hu, Y. Ou and P. Wang, "Trace formula for linear Hamiltonian systems with its applications to elliptic Lagrangian solutions", Arch. Ration. Mech. Anal. 216 (2014) 313-357. DOI 10.1007/s00205-014-0810-5 ok; arXiv:1308.4745 ok. [FT, abstract and introduction]
46. X. Hu and S. Sun, "Index and stability of symmetric periodic orbits in Hamiltonian systems with application to figure-eight orbit", Comm. Math. Phys. 290 (2009) 737-777. DOI 10.1007/s00220-009-0860-y ok. [REC]
47. L. F. Bakker, S. C. Mancuso and S. C. Simmons, "Linear stability analysis of symmetric periodic simultaneous binary collision orbits in the planar pairwise symmetric four-body problem", J. Math. Anal. Appl. 392 (2012) 136-147. DOI 10.1016/j.jmaa.2012.03.022 ok; arXiv:1105.5618 ok. [FT]
48. R. Castelli and J.-P. Lessard, "Rigorous numerics in Floquet theory: computing stable and unstable bundles of periodic orbits", SIAM J. Appl. Dyn. Syst. 12 (2013) 204-245. DOI 10.1137/120873960 ok; arXiv:1112.4874 ok (downloaded, not read). [ABS via search summary]
49. H.-J. Schmidt and T. Brocker, "Fourier-Taylor series for the figure eight solution of the three body problem", arXiv:1509.01827 ok. [FT, abstract]
50. A. Nishimura, S. Satoh and K. Yamada, "Analysis of a distant retrograde orbit in the Hill three-body problem", Acta Astronaut. 170 (2020) 365-374. DOI 10.1016/j.actaastro.2019.12.028 ok. [REC]
51. E. J. Routh, "On Laplace's three particles, with a supplement on the stability of steady motion", Proc. London Math. Soc. s1-6 (1874) 86-97. DOI 10.1112/plms/s1-6.1.86 ok. [REC]
52. M. Suvakov and V. Dmitrasinovic, "Three classes of Newtonian three-body planar periodic orbits", Phys. Rev. Lett. 110 (2013) 114301. DOI 10.1103/PhysRevLett.110.114301 ok. [REC]
53. X. Li and S. Liao, "More than six hundred new families of Newtonian periodic planar collisionless three-body orbits", Sci. China Phys. Mech. Astron. 60 (2017) 129511. DOI 10.1007/s11433-017-9078-5 ok. [REC]
54. I. Hristov, R. Hristova, V. Dmitrasinovic and K. Tanikawa, "Three-body periodic collisionless equal-mass free-fall orbits revisited", Celest. Mech. Dyn. Astron. 136 (2024). DOI 10.1007/s10569-023-10177-w ok. [REC]
55. P. L. Kapitza, "Dynamic stability of a pendulum when its point of suspension vibrates", Soviet Phys. JETP 21 (1951) 588-598, as cited in the reference list of item 32. No DOI checked. [REC]
56. L. D. Landau and E. M. Lifshitz, Mechanics, sections 27 (parametric resonance) and 30 (motion in a rapidly oscillating field). [MEM]

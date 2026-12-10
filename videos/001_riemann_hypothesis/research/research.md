# The Riemann Hypothesis: The Hidden Order of Prime Numbers

**Project:** `001_riemann_hypothesis`  
**Research cutoff:** 2026-12-07  
**Purpose:** Research foundation for a mathematically accurate educational video  
**Audience:** Educated general audience with high-school mathematics  
**Status:** Research report; narration and final visual assets not yet approved

## Executive summary

Prime numbers are the multiplicative building blocks of the integers. Their occurrence is deterministic, yet their distribution is irregular enough to challenge mathematicians across centuries. The Riemann Hypothesis (RH), formulated in 1859, relates the precision with which we can estimate the distribution of primes to the zeros of a complex analytic function, the Riemann zeta function.

The central statement is that every nontrivial zero of the zeta function lies on the vertical line $\operatorname{Re}(s)=1/2$. This geometric statement has equivalent formulations involving prime-counting errors, integer divisors, and other arithmetic quantities. It also motivates research connecting number theory with spectral theory, algebraic geometry, and random matrix theory.

**Status at the cutoff:** On November 20, 2026, Levent Alpöge announced an AI-assisted formal proof. On November 21, the Lean FRO and Mathlib Initiative independently certified the formal statement and proof, and published verification records document additional checks. On December 4, the Clay Mathematics Institute (CMI) acknowledged the development while emphasising the importance of human mathematical understanding. Its official problem page still lists RH as active. No Millennium Prize award was verified as of December 7. The formal proof should not be confused with finite numerical evidence, and its logical verification should not be confused with completion of CMI's award process. [A2, A4, D1–D4]

### Evidence classification

- **Established theorem:** A previously proved mathematical result, not dependent on RH unless specified.
- **RH-dependent result:** A theorem whose conclusion follows from RH. This classification describes the logical dependency, regardless of the evolving acceptance status of the 2026 proof.
- **Computational evidence:** Finite verification, numerical observations, or statistical experiments. These are not universal proofs.
- **Partial result / research programme:** A result that addresses only a portion of the problem, or an approach proposed to explain its underlying structure.
- **Unconfirmed claim:** A proposed proof whose complete correctness has not been independently established in the sources consulted.
- **Formally verified proof:** A derivation checked against precise mathematical definitions and permitted logical axioms. This is categorically different from testing examples.

---

## 1. Opening: a mystery inside ordinary numbers

Write the positive integers in order:

$$1,2,3,4,5,6,7,8,9,10,\ldots$$

Now remove everything except the primes:

$$2,3,5,7,11,13,17,19,23,29,31,\ldots$$

The perfectly regular sequence becomes irregular. The gaps vary. Primes become less common as numbers grow, but never disappear. Their locations are not random in a literal sense: divisibility determines whether each integer is prime. Their irregularity, however, makes their distribution a difficult mathematical object.

The central narrative question is not simply whether we can find the next prime. It is whether the fluctuations in the number of primes can be explained by some deeper structure.

Riemann approached the problem by studying an infinite series with complex inputs. His analysis connected arithmetic to a geometric question about the locations of zeros. The hypothesis says that all of the relevant zeros occupy precisely one vertical line.

For video production, begin with a concrete prime-number grid and only introduce the complex plane once the audience understands why counting primes matters.

## 2. Exact statement

Let $\zeta(s)$ be the meromorphic continuation of the Riemann zeta function, with its pole at $s=1$ excluded from its domain of finite values. The Riemann Hypothesis is the assertion that

$$\boxed{\zeta(\rho)=0,\quad 0<\operatorname{Re}(\rho)<1\quad\Longrightarrow\quad\operatorname{Re}(\rho)=\tfrac12.}$$

Equivalently, every nontrivial zero is of the form

$$\rho=\frac12+i\gamma,\qquad \gamma\in\mathbb R,$$

where $i^2=-1$.

| Term | Definition |
|---|---|
| Critical strip | $0<\operatorname{Re}(s)<1$ |
| Critical line | $\operatorname{Re}(s)=1/2$ |
| Trivial zeros | $s=-2,-4,-6,\ldots$ |
| Nontrivial zeros | All remaining zeros, which lie in the critical strip |

It is an established theorem that nontrivial zeros belong to the strip. The hypothesis specifies the much narrower line. A rigorously established zero anywhere else in the strip would be a counterexample. [A2, B3]

First five nontrivial zeros with positive imaginary part, rounded for display:

| Index | Approximate zero |
|---:|---|
| 1 | $0.5+14.134725i$ |
| 2 | $0.5+21.022040i$ |
| 3 | $0.5+25.010858i$ |
| 4 | $0.5+30.424876i$ |
| 5 | $0.5+32.935062i$ |

Generate or verify the numerical values programmatically for animation. A plot of five zeros, or even trillions of zeros, does not by itself prove a universal statement.

## 3. Historical chronology

| Date | Contributor(s) | Development and significance |
|---|---|---|
| c. 300 BCE | Euclid | *Elements*, IX.20, establishes the infinitude of primes. |
| 1735 | Leonhard Euler | Evaluates the sum of reciprocal squares, the Basel problem. |
| 1737 | Euler | Product over primes connects series and unique factorisation. |
| Late 18th century | Carl Friedrich Gauss; Adrien-Marie Legendre | Early empirical approximations to prime density. Gauss's later correspondence describes his early investigations. |
| 1859 | Bernhard Riemann | Uses the zeta function of a complex variable to investigate prime counting and proposes RH. |
| 1896 | Jacques Hadamard; Charles-Jean de la Vallée Poussin | Independent proofs of the prime number theorem, using zero-freeness on the boundary of the critical strip. |
| 1900 | David Hilbert | Includes RH in his eighth problem. |
| 1901 | Helge von Koch | Relates RH to a sharp scale of prime-counting error. |
| 1914 | G. H. Hardy | Proves infinitely many zeros lie on the critical line. |
| 1942 | Atle Selberg | Proves that a positive proportion of the zeros lie on the line. |
| 1940s | André Weil | Establishes an RH analogue for curves over finite fields. |
| 1973 | Hugh Montgomery | Studies pair correlations of zeta zeros, leading to connections with random matrix theory. |
| 1974 | Norman Levinson | Establishes a lower bound of at least one third for the critical-line proportion. |
| 1974 | Pierre Deligne | Proves the remaining major portion of the Weil conjectures, including the higher-dimensional RH analogue. |
| 1976 | Lowell Schoenfeld | Derives explicit RH-dependent prime-counting bounds. |
| 1984 | Guy Robin | Establishes a divisor-sum criterion equivalent to RH. |
| 1985 | Andrew Odlyzko; Herman te Riele | Disprove the related Mertens conjecture, illustrating the limits of numerical extrapolation. |
| 1987 | Odlyzko | Publishes numerical comparisons of zeta-zero spacings and random matrix predictions. |
| 1989 | Brian Conrey | Proves at least two fifths of zeros lie on the critical line. |
| 2000 | Clay Mathematics Institute | Makes RH one of seven Millennium Prize Problems. |
| 2002 | Jeffrey Lagarias | Publishes an elementary inequality equivalent to RH. |
| 2020 | Pratt, Robles, Zaharescu, Zeindler | Improve the critical-line proportion beyond five twelfths. |
| 2020 | Brad Rodgers; Terence Tao | Publish proof that the de Bruijn–Newman constant is nonnegative. |
| 2021 | Dave Platt; Tim Trudgian | Publish rigorous finite verification of RH up to imaginary height $3\times10^{12}$. |
| 2024 / 2026 | Larry Guth; James Maynard | Preprint / published work improving large-value and zero-density estimates. |
| August 2026 | Alpöge; Ralph Furman | Report AI-assisted improved bounds for simple critical-line and distinct zeros. |
| September 2026 | Youness Lamzouri and subsequent researchers | Provide alternative arguments and refinements for the improved proportion bounds. |
| November 20, 2026 | Levent Alpöge | Announces a Lean formal proof of RH and Dirichlet GRH, assisted by Claude. |
| November 21, 2026 | Lean FRO; Mathlib Initiative | Certify the formal statement and proof. |
| November 24–27, 2026 | Polymath participants and other researchers | Begin or release explanatory and shortened proof efforts. |
| December 4, 2026 | CMI | Acknowledges the announcement and discusses the continuing evaluation and understanding of the proof. |

Sources: [A1–A7, B3, B7–B11, C1–C6, D1–D9]. Some early historical dates are conventional dates taken from historical surveys, rather than independently examined original manuscripts.

### 3.1 Euclid: the primes never end

Suppose $p_1,\ldots,p_k$ were every prime. The number

$$N=p_1p_2\cdots p_k+1$$

is greater than 1 but leaves remainder 1 on division by every listed prime. It must possess some prime divisor not on the list. This contradiction proves that there are infinitely many primes. Notice that $N$ itself need not be prime.

### 3.2 Euler and Gauss: discovering two kinds of order

Euler's 1735 Basel result,

$$\sum_{n=1}^{\infty}\frac1{n^2}=\frac{\pi^2}{6},$$

is an early illustration of unexpected connections between arithmetic and analysis. His product identity, discussed below, goes further by encoding all prime factors in one function.

Gauss's investigations suggest a local density of primes around large $x$ of approximately $1/\ln x$. This motivates integrating the density to estimate the cumulative number of primes. These early observations are not themselves a proof of the prime number theorem.

### 3.3 Riemann's 1859 paper

*Über die Anzahl der Primzahlen unter einer gegebenen Größe* (On the Number of Primes Less Than a Given Quantity) is Riemann's only paper specifically about prime distribution. Its original manuscript and English translation are available through CMI. [A1]

Riemann studied the continuation, symmetry and zeros of zeta and connected them to prime counting. He died in 1866, aged 39, without proving the conjecture. The paper's central mathematical idea provides a natural historical turning point in the video: replace the number line with the complex plane.

### 3.4 Partial critical-line results

Hardy's infinitely-many theorem does not show that a positive fraction of the zeros lie on the line. Selberg's theorem establishes positive proportion; Levinson and Conrey later obtained explicit bounds. The 2020 paper [C1] improved the lower bound beyond $5/12$. The 2026 preprints report much stronger bounds for the subset of zeros that are both simple and on the line.

Even an asymptotic proportion of 100% would not alone rule out finitely many exceptions, or infinitely many exceptions of density zero. RH admits no exceptions.

## 4. Mathematical foundations

### 4.1 Prime numbers, factorisation and gaps

A prime is an integer greater than 1 with no positive divisors other than 1 and itself. The fundamental theorem of arithmetic asserts that each integer greater than 1 has a unique factorisation into primes, up to order. For example,

$$60=2^2\cdot3\cdot5,\qquad 210=2\cdot3\cdot5\cdot7.$$

If $p_n$ is the $n$th prime, the gap to the next prime is

$$g_n=p_{n+1}-p_n.$$

Gaps can be arbitrarily large: for $m\ge2$, each of $m!+2,m!+3,\ldots,m!+m$ is composite. Yet Euclid ensures there is always another prime eventually. A video can illustrate this distinction between local gaps and global infinitude.

### 4.2 Prime-counting function and prime number theorem

Define

$$\pi(x)=\#\{p\le x:p\text{ prime}\}.$$

Examples (exact integer counts):

| $x$ | $\pi(x)$ | Fraction as percentage |
|---:|---:|---:|
| 10 | 4 | 40% |
| 100 | 25 | 25% |
| 1,000 | 168 | 16.8% |
| 10,000 | 1,229 | 12.29% |
| 100,000 | 9,592 | 9.592% |
| 1,000,000 | 78,498 | 7.8498% |
| 10,000,000 | 664,579 | 6.64579% |
| 100,000,000 | 5,761,455 | 5.761455% |

**Established theorem (1896):**

$$\boxed{\pi(x)\sim\frac{x}{\ln x}}$$

as $x\to\infty$, meaning that the ratio of the two functions tends to 1. The logarithmic integral provides another approximation:

$$\operatorname{Li}(x)=\int_2^x\frac{dt}{\ln t},\qquad \pi(x)\sim\operatorname{Li}(x).$$

This report distinguishes $\operatorname{Li}(x)$, normalised at 2, from the conventional principal-value logarithmic integral $\operatorname{li}(x)$; their difference is a constant. This matters when using explicit numerical bounds, though not for asymptotic statements. [B4, B6]

The prime number theorem determines the leading trend. Define the residual

$$E(x)=\pi(x)-\operatorname{Li}(x).$$

The theorem implies $E(x)=o(x/\ln x)$, but does not by itself determine the sharp growth scale of the error. The notation $f=o(g)$ means $f/g\to0$. Understanding the residual is the principal arithmetic motivation for RH.

**Animation:** Compute a genuine right-continuous step graph of $\pi(x)$ and overlay $x/\ln x$ and $\operatorname{Li}(x)$. Then isolate the residual. Do not depict a smooth interpolating line as an exact prime-counting function.

### 4.3 The zeta function

For $s\in\mathbb C$ with $\operatorname{Re}(s)>1$,

$$\boxed{\zeta(s)=\sum_{n=1}^{\infty}n^{-s}=1+2^{-s}+3^{-s}+\cdots.}$$

The series converges absolutely in that half-plane. For real inputs, $\zeta(2)=\pi^2/6$, $\zeta(3)\approx1.202057$, and $\zeta(4)=\pi^4/90$. The harmonic series at $s=1$ diverges. [B1]

### 4.4 Euler's product and its derivation

In the same convergence region,

$$\boxed{\zeta(s)=\prod_{p\text{ prime}}(1-p^{-s})^{-1}.}$$

For $|r|<1$, the geometric series gives $(1-r)^{-1}=\sum_{k\ge0}r^k$. Substitute $r=p^{-s}$ into each factor and multiply:

$$\prod_p\left(1+p^{-s}+p^{-2s}+\cdots\right).$$

Every selection of exponents produces a term $n^{-s}$ for an integer $n$. Unique factorisation guarantees that each positive integer occurs exactly once. For example, $2^{-2s}3^{-s}=12^{-s}$ and $2^{-s}3^{-s}5^{-s}=30^{-s}$. Absolute convergence justifies the infinite expansion. [B5]

This is the fundamental bridge: one expression sums over all positive integers, while another multiplies over only primes. The Euler product also establishes that zeta is nonzero for $\operatorname{Re}(s)>1$; the absolutely convergent product has a nonzero value there.

### 4.5 Complex inputs and oscillation

A complex number $s=\sigma+it$ consists of real coordinate $\sigma$ and imaginary coordinate $t$, with $i^2=-1$. A point in the complex plane represents these coordinates. For a positive integer $n$,

$$n^{-s}=e^{-s\ln n}=n^{-\sigma}\left(\cos(t\ln n)-i\sin(t\ln n)\right).$$

Thus $n^{-\sigma}$ determines magnitude and $-t\ln n$ determines angle. One can visualise the terms as rotating vectors whose sum may involve cancellation. The ordinary zeta series must not be evaluated this way inside the critical strip: the illustration of its convergent series belongs to $\sigma>1$.

### 4.6 Analytic continuation

To understand the zeros in the critical strip, one must extend the function beyond the region of its original series. Analytic continuation is a unique extension where the applicable analytic conditions hold, not an arbitrary assignment of divergent sums.

A simpler example is

$$1+z+z^2+\cdots=\frac1{1-z},\qquad |z|<1.$$

The function on the right has an analytic continuation to $\mathbb C\setminus\{1\}$. At $z=2$ its value is $-1$, but the original geometric series does not converge there.

For zeta, the alternating eta series

$$\eta(s)=\sum_{n=1}^{\infty}(-1)^{n-1}n^{-s}$$

converges for $\operatorname{Re}(s)>0$. In the initial half-plane, separating even terms yields

$$\eta(s)=(1-2^{1-s})\zeta(s).$$

Hence $\eta(s)/(1-2^{1-s})$ extends zeta wherever that denominator is nonzero. The full continuation, obtained by additional analysis and treatment of removable singularities, is meromorphic throughout $\mathbb C$ with a simple pole at $s=1$. [B1]

### 4.7 Functional equation and symmetry

The functional equation is

$$\zeta(s)=2^s\pi^{s-1}\sin\left(\frac{\pi s}{2}\right)\Gamma(1-s)\zeta(1-s).$$

The gamma function extends factorials, satisfying $\Gamma(n)=(n-1)!$ for positive integers. The equation is a meromorphic identity with appropriate limiting interpretations at singular points. [B2]

Define the completed function

$$\xi(s)=\frac12s(s-1)\pi^{-s/2}\Gamma(s/2)\zeta(s).$$

It is entire and satisfies

$$\xi(s)=\xi(1-s),\qquad \xi(\bar s)=\overline{\xi(s)}.$$

The nontrivial zeros therefore occur in reflection-symmetric configurations: if $\rho$ is a zero, so are $\bar\rho$, $1-\rho$, and $1-\bar\rho$. Some of these coincide for critical-line zeros.

Symmetry is not enough to prove RH. A pair of points on opposite sides of a mirror can form a symmetric set without lying on the mirror. This is a useful visual warning against invalid proofs.

### 4.8 Trivial versus nontrivial zeros

The sine factor in the functional equation produces the zeros at negative even integers. The Euler product, functional equation and nonvanishing on $\operatorname{Re}(s)=1$ together locate all other zeros in $0<\operatorname{Re}(s)<1$. RH asserts all those nontrivial zeros are on the central line. [B2, B3]

## 5. Why zeros govern prime distribution

### 5.1 Weighted prime powers: the von Mangoldt function

It is mathematically convenient to count prime powers with logarithmic weights. Define

$$\Lambda(n)=\begin{cases}\ln p,&n=p^k,\ p\text{ prime},\ k\ge1,\\0,&\text{otherwise}.\end{cases}$$

For instance, $\Lambda(4)=\ln2$, $\Lambda(9)=\ln3$, and $\Lambda(6)=0$. Define Chebyshev's function

$$\psi(x)=\sum_{n\le x}\Lambda(n)=\sum_{p^k\le x}\ln p.$$

The prime number theorem is equivalent to $\psi(x)\sim x$. The function is constant between prime powers and jumps by $\ln p$ at $p^k$. [B4, B6]

### 5.2 The logarithmic derivative

Taking the logarithmic derivative of the Euler product gives, for $\operatorname{Re}(s)>1$,

$$-\frac{\zeta'(s)}{\zeta(s)}=\sum_p\frac{\ln p}{p^s-1}=\sum_p\sum_{k\ge1}\frac{\ln p}{p^{ks}}=\sum_{n\ge1}\frac{\Lambda(n)}{n^s}.$$

The right side encodes prime powers. The left side has singularities associated with zeta's zeros and pole. This makes complex integration a tool for recovering arithmetic information.

### 5.3 The explicit formula

Let $\psi_0(x)$ equal $\psi(x)$ at continuity points and the midpoint of the jump at discontinuities. For $x>1$,

$$\boxed{\psi_0(x)=x-\sum_{\rho}\frac{x^\rho}{\rho}-\ln(2\pi)-\frac12\ln(1-x^{-2}).}$$

The sum is over all nontrivial zeros, counted with multiplicity, interpreted by symmetric limits in imaginary height. This is an established formula, not a conjecture. [B4, B6]

| Term | Interpretation |
|---|---|
| $x$ | Leading term from the pole at $s=1$ |
| $-\sum_\rho x^\rho/\rho$ | Oscillatory corrections associated with nontrivial zeros |
| $-\ln(2\pi)$ | Constant term |
| $-\tfrac12\ln(1-x^{-2})$ | Correction associated with trivial zeros |

A derivation outline: Perron-type inversion of the Dirichlet series $-\zeta'/\zeta$ uses a contour integral containing $x^s/s$. Shifting the contour exposes residues at the pole, nontrivial zeros, trivial zeros and $s=0$. Justifying the contour shift and limiting sum requires complex-analytic estimates; the outline alone is not a full proof.

### 5.4 Why one-half matters

For a zero $\rho=\beta+i\gamma$,

$$x^\rho=x^\beta e^{i\gamma\ln x}.$$

Combining the conjugate pair gives the real oscillation

$$-2\operatorname{Re}\left(\frac{x^\rho}{\rho}\right)=-\frac{2x^\beta}{\beta^2+\gamma^2}\left(\beta\cos(\gamma\ln x)+\gamma\sin(\gamma\ln x)\right).$$

The magnitude envelope of an individual fixed pair is $2x^\beta/\sqrt{\beta^2+\gamma^2}$. The imaginary coordinate determines frequency in the variable $\ln x$, while the real coordinate determines growth. Under RH, $\beta=1/2$ for every nontrivial zero, producing square-root-scale individual envelopes. A hypothetical zero with $\beta>1/2$ would have a faster-growing envelope; rigorous error bounds for the complete sum require additional analysis, not an assumption of independent cancellation.

### 5.5 Music analogy and numerical animation

A complicated waveform can be understood as a superposition of oscillatory components. Similarly, zeta zeros provide oscillatory corrections to the smooth leading approximation of weighted prime-power counts. Unlike an ordinary Fourier decomposition of the raw prime sequence, the explicit formula involves logarithmic coordinates, varying amplitude and a prescribed limiting sum.

For a numerical animation, use

$$\psi_T(x)=x-2\sum_{0<\gamma\le T}\operatorname{Re}\left(\frac{x^{\rho}}{\rho}\right)-\ln(2\pi)-\frac12\ln(1-x^{-2}).$$

For verified finite ranges, zeros may be generated with $\rho=1/2+i\gamma$ using a numerical zeta-zero routine. This use does not presume all other zeros are on the line. Show truncations with 1, 5, 20 and more zeros. Increasing truncation reveals finer features in suitable examples but need not improve every point monotonically; oscillations near jumps are expected. At prime powers the limiting value is the midpoint. Compute the true staircase independently from prime powers and compare against the numerical reconstruction.

## 6. Significance, implications and limitations

### 6.1 Error bounds

The classical RH-dependent estimates are

$$\pi(x)=\operatorname{Li}(x)+O(\sqrt{x}\ln x),$$

$$\psi(x)=x+O(\sqrt{x}\ln^2x).$$

These asymptotic error estimates are equivalent to RH in their respective standard formulations. Big-O notation means a constant multiple bounds the error for sufficiently large $x$. The constants and thresholds are not specified by a bare asymptotic assertion. [A2, B4, B6]

Schoenfeld's explicit result (1976), stated using the conventional $\operatorname{li}(x)$, is

$$|\pi(x)-\operatorname{li}(x)|<\frac{\sqrt{x}\ln x}{8\pi},\qquad x\ge2657,$$

assuming RH. [B7]

The bound is on the difference between cumulative counts, not a prediction of each individual prime's location. It also does not state that the error always achieves that upper bound.

### 6.2 Short intervals and prime gaps

The difference $\pi(x+h)-\pi(x)$ counts primes in $(x,x+h]$. A natural large-scale estimate is $h/\ln x$ when $h$ is small relative to $x$ but large enough for an asymptotic approximation to be meaningful. RH implies, for example,

$$p_{n+1}-p_n=O(\sqrt{p_n}\ln p_n).$$

This bound is much larger than the typical logarithmic gap scale. Thus RH does not settle fine-scale questions such as twin primes.

### 6.3 Generalized Riemann Hypothesis

Dirichlet characters are periodic multiplicative functions that distinguish congruence classes. Dirichlet L-functions are initially defined by

$$L(s,\chi)=\sum_{n\ge1}\chi(n)n^{-s},\qquad \operatorname{Re}(s)>1.$$

For the nonprincipal character modulo 4, $\chi(n)$ is 0 for even $n$, 1 for $n\equiv1\pmod4$, and -1 for $n\equiv3\pmod4$. Its L-series is $1-3^{-s}+5^{-s}-7^{-s}+\cdots$.

Dirichlet GRH asserts the critical-line condition for these functions' nontrivial zeros. The November 2026 formal proof includes Dirichlet GRH, not the general collection of Dedekind zeta, Hecke and automorphic L-functions. [D3]

### 6.4 Equivalent elementary criteria

The divisor-sum function is $\sigma_1(n)=\sum_{d\mid n}d$. Thus $\sigma_1(12)=28$. With Euler's constant

$$\gamma_E=\lim_{n\to\infty}\left(\sum_{k=1}^n\frac1k-\ln n\right),$$

Robin (1984) proved that RH is equivalent to

$$\sigma_1(n)<e^{\gamma_E}n\ln\ln n\quad(n>5040).$$

Lagarias (2002) proved the equivalent criterion

$$\sigma_1(n)\le H_n+e^{H_n}\ln H_n\quad(n\ge1),\qquad H_n=\sum_{k=1}^n\frac1k.$$

These show that an ostensibly elementary inequality may conceal deep complex analysis. Neither is easier to prove merely because its statement uses familiar arithmetic. [B8]

### 6.5 Random matrix theory and spectral approaches

Montgomery's work on correlations of appropriately normalised zeta-zero spacings led to the conjectured pair-correlation density

$$R_2(u)=1-\left(\frac{\sin(\pi u)}{\pi u}\right)^2,$$

with the value at $u=0$ defined by continuity. The same form appears for the Gaussian Unitary Ensemble of random Hermitian matrices. It shows level repulsion: nearby eigenvalues occur less frequently than in an uncorrelated model. Odlyzko's numerical work strongly supported the analogy. Distinguish Montgomery's proved restricted results, the full conjectured statistical law and numerical evidence. [B9, B12]

The Hilbert–Pólya research idea seeks a suitable self-adjoint operator whose eigenvalues correspond to $(\rho-1/2)/i$. Real eigenvalues would then force $\operatorname{Re}(\rho)=1/2$ if the correspondence covered every nontrivial zero. Constructing such an operator and proving the correspondence is the difficult part. Random matrix agreement is motivation, not an independent proof.

### 6.6 Finite-field analogues

For a smooth projective geometrically connected curve $C$ over $\mathbb F_q$, its zeta function is

$$Z(C,u)=\exp\left(\sum_{n\ge1}\#C(\mathbb F_{q^n})\frac{u^n}{n}\right)=\frac{P(u)}{(1-u)(1-qu)}.$$

The analogue of RH states that the reciprocal roots $\alpha_j$ of $P$ satisfy $|\alpha_j|=\sqrt q$. Weil proved the curve version; Deligne proved the corresponding higher-dimensional result. These are established theorems, not numerical analogies. Their geometric and positivity methods inspire research in the classical setting, but the proofs cannot simply be transplanted from finite fields to the integers. [A2, A5]

### 6.7 What RH does not establish

| Misleading assertion | Accurate distinction |
|---|---|
| RH predicts the exact next prime | It gives distribution bounds, not a practical exact next-prime rule. |
| RH proves Goldbach or twin primes | No implication from classical RH alone has been established. |
| RH breaks RSA | Statistical prime distribution is different from efficient general integer factorisation. |
| RH proves all zeros are simple | Location does not determine multiplicity. |
| RH settles all L-functions | Classical RH addresses zeta alone; Dirichlet GRH is a distinct extension. |
| RH makes primes regular | Irregularity persists within sharper global bounds. |

## 7. Evidence and contemporary developments

### 7.1 Finite verification

Platt and Trudgian (2021) published rigorous computation verifying that nontrivial zeros with $0<\operatorname{Im}(\rho)\le3\times10^{12}$ are on the critical line, and are simple. Interval arithmetic controls numerical error; zero-counting techniques such as Turing's method help establish completeness of a finite range. [C2]

The height is not the number of zeros. The Riemann–von Mangoldt formula, counting positive-height nontrivial zeros with multiplicity, is

$$N(T)=\frac{T}{2\pi}\ln\left(\frac{T}{2\pi}\right)-\frac{T}{2\pi}+O(\ln T).$$

At $T=3\times10^{12}$ the leading expression gives roughly $1.24\times10^{13}$ zeros. CMI's public RH page separately describes verification of the first ten trillion zeros. [A2, B3]

No finite bound covers every zero. The 1985 disproof of the related Mertens conjecture is a useful historical caution: apparently strong numerical support did not establish its universal inequality. The Mertens conjecture concerns $M(x)=\sum_{n\le x}\mu(n)$ and the bound $|M(x)|<\sqrt{x}$ for $x>1$. Its failure does not refute RH. [B10]

### 7.2 Zero-density estimates and the 2024–2026 work

For a real threshold $\sigma$, zero-density estimates bound the number $N(\sigma,T)$ of zeros to its right up to height $T$. Guth and Maynard's work, first circulated in 2024 and published in 2026, establishes an estimate of scale $T^{(30/13)(1-\sigma)+o(1)}$ in the relevant range and improves results on primes in short intervals, including an exponent $17/30$ in the paper's setting. Refer to the original theorem for its exact hypotheses before quoting a specific bound. This is a major partial advance, not a proof of RH. [C3]

### 7.3 August–September 2026 proportion advances

Alpöge and Furman's August preprint reports at least two thirds of the nontrivial zeros are simple and on the critical line, with improved constants exceeding 67.25% for simple critical-line zeros and 83.62% for distinct zeros. The AI-assisted argument employs positivity and correlation information; the authors report formal checking. In September, Lamzouri supplied an alternative argument; subsequent preprints refined these constants. These are asymptotic lower bounds, not measured percentages of all zeros. [C4–C7]

### 7.4 November 20: formal proof announcement

Alpöge announced the AI-assisted proof on November 20, 2026, in collaboration with Anthropic's Claude. The original source comprises 175,187 Lean files and 17,374,215 total lines, according to Sutherland's independent verification records. The scope includes RH and Dirichlet GRH. [D1–D3]

The size of the formal development is striking, but code length is not a measure of mathematical depth or correctness. The announcement and subsequent expository projects discuss sophisticated mathematical constructions; this report does not reconstruct the argument or claim a verified simplified account of its central innovation.

### 7.5 What formal checking establishes

A formal proof specifies a theorem and a derivation in a formal language. Lean checks the derivation against a logical kernel. Auditing the theorem statement, permissible axioms and independent checking implementations is essential. On November 21 the joint Lean FRO/Mathlib statement certified the statement and proof. Sutherland's published records describe matching the theorem against Mathlib, independent builds, axiom checks, and acceptance by multiple proof checkers. These checks address the universal proposition, rather than merely testing a collection of zeros. [D2, D3]

The standard logical assumptions reported in the verification are `propext`, `Classical.choice` and `Quot.sound`. Some checker versions were inapplicable or needed adjusted limits; the records distinguish these cases from mathematical rejection. The end-to-end canonical comparison finished successfully on November 25. [D3]

### 7.6 Shorter proofs and mathematical understanding

A shortened Lean development appeared November 25. Sutherland's verification records identify a compact edition with 76,149 nonblank, noncomment code lines and a readable edition with 299,902 such lines. Their total line counts are 112,827 and 477,124 respectively. Use consistent definitions when comparing these numbers with the original 17,374,215 total lines (15,531,759 code lines). Both shorter editions passed applicable independent verification. [D4]

On November 24 a collaborative GRH Polymath effort was announced through Terence Tao's research blog. Michael Rubinstein's expository guides work towards explaining parts of the development. A November 27 preprint by Baiying Liu proposes a complete written proof following the shortened approach; its complete independent peer-review status is not established in this report. [D5–D7]

### 7.7 Other proof claims

Ravi Vakil's November 20 announcement described an independently human-written proposed argument by Alessandro Maria Masullo. Subsequent coverage discussed unresolved issues in the draft. This report has not established equivalent independent confirmation of that complete argument; it must not be presented as an accepted separate proof. [D8, D9]

Michael Atiyah's 2018 claim did not become an accepted resolution. A claim's prominence or an author's reputation does not determine whether its deductions are valid. [D10]

### 7.8 Status as of December 7, 2026

| Issue | Verified status at cutoff |
|---|---|
| Formal proof announcement | November 20, 2026 |
| Independent formal certification | November 21, 2026; additional checks documented |
| Intended mathematical statements | RH and Dirichlet GRH confirmed in checking records |
| Human-readable mathematical understanding | Expository and reconstruction efforts underway |
| CMI official listing | Active |
| CMI prize award | No award verified |
| Conventional publication and broad acceptance | Full qualifying status not established in this report |

CMI's December 4 statement acknowledges the formally verified proof and the work of understanding it. It is misleading to describe the verified proof as merely computational evidence or an unchecked claim. It is equally misleading to present CMI's prize process as concluded. [A2, A4, D2–D4]

## 8. The million-dollar prize

CMI announced seven Millennium Prize Problems in 2000, with US$1 million allocated to each. The official prize rules were revised September 26, 2018. [A3]

The prize procedure requires a resolution of the official problem, publication in a qualifying outlet, at least two years after such publication, and general acceptance in the worldwide mathematics community before consideration for an award. CMI makes the ultimate determination; it does not accept direct submissions of proposed solutions. The rules describe qualifying publication and allow the institute discretion under specified conditions.

A counterexample may also qualify if CMI determines that it effectively resolves the problem. Mathematically, one rigorously demonstrated nontrivial off-line zero suffices to refute RH; an approximate small value of zeta at a point is not enough to prove the existence of such a zero.

No automatic payment follows from the 2026 proof announcement. The prize rules and CMI's December statement do not establish an award recipient, allocation of credit, or payout date. The new proof's qualification under the official process is a distinct question from its successful formal verification. [A3, A4]

## 9. Open research questions

1. **Conceptual explanation of the formal proof.** Identify its essential mathematical constructions, simplify technical arguments, and establish which methods generalise. Expository research is meaningful even after logical verification.
2. **Larger L-function families.** Dirichlet GRH does not cover every arithmetic or automorphic L-function; extensions require separate proofs.
3. **Multiplicity.** A simple zero satisfies $\zeta(\rho)=0$ and $\zeta'(\rho)\ne0$. RH does not imply simplicity, which remains a separate problem.
4. **Zero spacings and correlations.** Critical-line location does not establish the complete random matrix model, higher-order correlations or extreme spacing laws.
5. **The de Bruijn–Newman constant.** RH is equivalent to $\Lambda_{\mathrm{DN}}\le0$. Rodgers and Tao established $\Lambda_{\mathrm{DN}}\ge0$, so RH is equivalent to equality with zero. This describes a boundary between different zero-location behaviours in a deformed xi-function family. [B11]
6. **Finer prime-counting fluctuations.** Improved error bounds leave questions about extreme deviations, limiting distributions, and arithmetic progressions.
7. **Spectral and geometric explanations.** A canonical self-adjoint operator or geometric mechanism for the classical zeros could provide insights independently of how RH was formally established.

## 10. Educational video development

### 10.1 Narrative identity

Recommended working title: **The Hidden Pattern Behind Prime Numbers**. Alternatives: *The Equation That Controls the Prime Numbers*, *Riemann's 167-Year Mystery*, *The Riemann Hypothesis: From Prime Numbers to AI Proofs*, or *Why Mathematics Is Obsessed With 1/2*.

The first title is more evergreen and does not depend on uncertain institutional prize status. Avoid advertising RH as simply an unsolved problem without acknowledging the November 2026 developments. Recheck current proof and prize status immediately before publication.

### 10.2 Hooks and analogies

- The integers are completely predictable, but removing nonprimes reveals a difficult distribution problem. Clarify that primes are deterministic.
- Euler discovered an equality between a sum over all integers and a product over primes. Show terms assembling by unique factorisation.
- A vertical line in the complex plane encodes constraints on arithmetic fluctuations. The explicit formula explains the connection.
- Zeta zeros behave somewhat like components in a musical signal. Identify logarithmic coordinates, amplitude growth and the limitations of the analogy.
- Trillions of checked examples do not establish infinity. A universal machine-checked proof is a different kind of evidence.
- In November 2026 an enormous formal derivation was independently certified. Distinguish proof checking, human understanding and prize eligibility.

### 10.3 Proposed 15-minute chapter structure

These are editorial estimates only; actual timing must come from generated narration and alignment.

| ID | Time | Chapter | Visual purpose |
|---|---|---|---|
| s01 | 0:00–0:45 | The mystery | Reveal primes from number grid |
| s02 | 0:45–2:00 | Unpredictable primes | Gaps and unique factorisation |
| s03 | 2:00–3:30 | Discovering order | Prime-counting staircase and residual |
| s04 | 3:30–5:00 | Euler's bridge | Series-to-product transformations |
| s05 | 5:00–7:00 | The complex world | Rotating vectors and continuation |
| s06 | 7:00–8:30 | RH statement | Trivial zeros, strip, symmetry and line |
| s07 | 8:30–11:00 | Hidden waves | Explicit formula reconstruction |
| s08 | 11:00–12:15 | Generations of research | Chronology and finite evidence |
| s09 | 12:15–14:15 | November 2026 | Formal proof verification and its scope |
| s10 | 14:15–15:00 | Why it matters | Consequences, remaining questions and prize |

This is a proposed revised chapter plan; the existing repository's nine-scene storyboard has not been changed by this file. Reconcile IDs before production.

### 10.4 Reusable animation and mathematical components

| Component | Application | Validation requirement |
|---|---|---|
| Number grid / sieve | Reveal actual primes | Validate boundary cases and prime counts |
| Number line / gap annotation | Prime gaps | Use actual successive primes |
| Step graph | $\pi(x)$ and $\psi(x)$ | Correct jump locations and right-continuity |
| Function graph | Leading estimates and residuals | Record integral normalisation and domain |
| Equation transformation | Euler product and functional equation | Preserve all mathematical conditions |
| Complex vectors | Complex exponentiation | Correct magnitude, angle, convergence region |
| Complex plane / zero plot | Critical strip and zeros | Numerically verified coordinates and labelled scales |
| Wave superposition | Explicit formula | Include corrections; label truncation and midpoint limit |
| Chronology | Historical milestones | Exact dates, source IDs, evidence classification |
| Proof pipeline | Formal verification | Distinguish universal proof from finite checking |

Use the existing shared theme and reusable components. Implement a pure numerical explicit-formula evaluator separately from its Manim scene, with regression tests for prime powers, discontinuities and conjugate pairing. Cache zero data with precision and provenance metadata. Do not create fictitious plots. Generic schematic waves must be explicitly labelled illustrative.

### 10.5 Production accuracy checklist

- [ ] Verify every script assertion against a source ID or reproducible derivation.
- [ ] Use actual prime-counting and prime-power data.
- [ ] Do not evaluate the original zeta series inside the critical strip.
- [ ] Explain the pole at 1 and the distinction between trivial and nontrivial zeros.
- [ ] Label off-line points hypothetical unless independently established.
- [ ] Distinguish ordinate height, zero count and asymptotic proportions.
- [ ] Test explicit-formula truncations and show their limitations.
- [ ] Recheck current CMI and formal proof status before recording and publication.
- [ ] Render and inspect actual frames; mathematical accuracy and visual QA are separate.
- [ ] Align animation beats to actual audio timestamps, not the provisional chapter durations.

## 11. Conclusion

The Riemann Hypothesis connects the familiar integers to the deeper structure of complex analysis. Euclid established the infinitude of primes; Euler connected them to analytic functions; Gauss's work helped identify their average density; Riemann revealed how the zeros of zeta determine arithmetic fluctuations. Later developments uncovered spectral, geometric and statistical relationships across mathematics.

The formally certified November 2026 proof adds an important chapter to this history, while its conceptual explanation and the CMI evaluation process remain distinct ongoing matters. The enduring significance of RH lies in the connections it illuminates, not merely in its status as a prize problem.

$$\boxed{\operatorname{Re}(\rho)=\frac12\quad\text{for every nontrivial zero }\rho.}$$

---

## 12. Linked bibliography and source register

References are identified by stable IDs for use in the narration, storyboard and future `sources.yaml`. The core November–December verification sources were rechecked during Markdown preparation. The remaining links are carried over from the research report and should be reopened for claim-level script verification; not every historical original was independently inspected.

### A. Official problem, history and prize

- **A1** — Riemann, B. (1859). *Über die Anzahl der Primzahlen unter einer gegebenen Größe*. [CMI manuscript and translation](https://www.claymath.org/collections/riemanns-1859-manuscript/).
- **A2** — Clay Mathematics Institute. [Riemann Hypothesis and official problem description by Enrico Bombieri](https://www.claymath.org/millennium/riemann-hypothesis/).
- **A3** — Clay Mathematics Institute (2018). [Millennium Prize description and rules](https://www.claymath.org/wp-content/uploads/2022/03/millennium_prize_rules_0.pdf).
- **A4** — Clay Mathematics Institute (December 4, 2026). [Millennium Prize Problems Update](https://www.claymath.org/news/millennium-prize-problems-update/).
- **A5** — Clay Mathematics Institute (2004). [Historical and mathematical discussion of RH](https://www.claymath.org/library/annual_report/ar2004/04report_riemann.pdf).
- **A6** — Hilbert, D. (1900). [Mathematical Problems](https://www.gutenberg.org/files/71655/71655-h/71655-h.htm).
- **A7** — University of St Andrews, MacTutor. [Leonhard Euler](https://mathshistory.st-andrews.ac.uk/Biographies/Euler/).

### B. Mathematical foundations and primary literature

- **B1** — NIST DLMF. [§25.2 Definition and Expansions](https://dlmf.nist.gov/25.2).
- **B2** — NIST DLMF. [§25.4 Reflection Formulas](https://dlmf.nist.gov/25.4).
- **B3** — NIST DLMF. [§25.10 Zeros](https://dlmf.nist.gov/25.10).
- **B4** — NIST DLMF. [§25.16 Mathematical Applications](https://dlmf.nist.gov/25.16).
- **B5** — NIST DLMF. [§27.4 Euler Products and Dirichlet Series](https://dlmf.nist.gov/27.4).
- **B6** — Tao, T. (2021). [The Riemann zeta function and the prime number theorem](https://terrytao.wordpress.com/2021/02/12/246b-notes-4-the-riemann-zeta-function-and-the-prime-number-theorem/).
- **B7** — Schoenfeld, L. (1976). *Sharper Bounds for the Chebyshev Functions θ(x) and ψ(x). II*. Mathematics of Computation 30, 337–360. [DOI](https://doi.org/10.1090/S0025-5718-1976-0457374-X).
- **B8** — Lagarias, J. C. (2002). [An elementary problem equivalent to the Riemann hypothesis](https://arxiv.org/abs/math/0008177) (includes Robin's criterion).
- **B9** — Odlyzko, A. M. (1987). [On the distribution of spacings between zeros of the zeta function](https://www.jstor.org/stable/2007890).
- **B10** — Odlyzko, A. M., and te Riele, H. J. J. (1985). [Disproof of the Mertens conjecture](https://doi.org/10.1515/crll.1985.357.138).
- **B11** — Rodgers, B., and Tao, T. (2020). [The de Bruijn–Newman constant is non-negative](https://doi.org/10.1017/fmp.2020.6).
- **B12** — Montgomery, H. L. (1973). *The pair correlation of zeros of the zeta function*. [Author's collected bibliographic record and discussion via MathSciNet search](https://mathscinet.ams.org/). Consult the original proceedings article before quoting exact theorem hypotheses.

### C. Computational verification and partial results

- **C1** — Pratt, K., Robles, N., Zaharescu, A., and Zeindler, D. (2020). [More than five-twelfths of the zeros of ζ are on the critical line](https://doi.org/10.1007/s40687-019-0199-8).
- **C2** — Platt, D., and Trudgian, T. (2021). [The Riemann hypothesis is true up to 3·10¹²](https://doi.org/10.1112/blms.12460).
- **C3** — Guth, L., and Maynard, J. (2026; preprint 2024). [New large value estimates for Dirichlet polynomials](https://annals.math.princeton.edu/2026/203-2/p06).
- **C4** — Alpöge, L., and Furman, R. (August 13, 2026). [More than two thirds of the zeta zeros are simple and on the critical line](https://arxiv.org/abs/2608.13637).
- **C5** — Lamzouri, Y. (September 2, 2026). [A new proof that more than 2/3 of the zeros of the Riemann zeta function are simple and on the critical line](https://arxiv.org/abs/2609.02882).
- **C6** — Anthropic (August 2026). [AI-assisted critical-line proportion result](https://www.anthropic.com/research/riemann-zeta).
- **C7** — (September 2026). [Proportions of the non-trivial zeros of the Riemann zeta function](https://arxiv.org/abs/2609.24167). Further refinement preprint.

### D. November–December 2026 and proof claims

- **D1** — Alpöge, L. (November 20, 2026). [Original announcement](https://alpo.ge/remark.pdf).
- **D2** — Lean FRO and Mathlib Initiative (November 21, 2026). [Joint verification statement](https://leanprover-community.github.io/blog/posts/riemann-hypothesis/).
- **D3** — Sutherland, A. V. (November 2026). [Independent verification records for the original proof](https://math.mit.edu/~drew/grh/).
- **D4** — Sutherland, A. V. (November 2026). [Independent verification records for the shorter proof](https://math.mit.edu/~drew/shortgrh/).
- **D5** — Rubinstein, M. (November 2026). [Expository guides to the Alpöge–Claude proof](https://www.math.uwaterloo.ca/~mrubinst/alpoge_claude_grh/).
- **D6** — Sahay, A., Sawin, W., and Silberman, L. (November 24, 2026). [GRH Polymath project announcement](https://terrytao.wordpress.com/2026/11/24/g-r-h-polymath/).
- **D7** — Liu, B. (November 27, 2026). [On a complete written proof of the Riemann Hypothesis](https://arxiv.org/abs/2611.38136). Preprint; complete independent review not established here.
- **D8** — Castelvecchi, D. (November 20, updated November 23, 2026). [Nature coverage of AI-assisted and human-written proof announcements](https://www.nature.com/articles/d41586-026-03812-7).
- **D9** — Vakil, R. (November 20, 2026). [Announcement concerning Masullo's proposed proof](https://math216.wordpress.com/2026/11/20/).
- **D10** — Heidelberg Laureate Forum (2018). Michael Atiyah's RH proof claim. Historical example; original talk source not independently verified in this preparation. Do not quote without retrieving the original record.

## Research limitations

- Cutoff is December 7, 2026. No later developments are treated as known facts.
- This report is not an independent execution of the full Lean proof or a mathematical reconstruction of its new techniques. It relies on published verification records.
- CMI's institutional prize determination is distinct from mathematical correctness; no award is asserted.
- The original report's interactive graphics are converted into equations, numeric examples, and production instructions. Exact Manim plots still require computation and testing.
- The shortened proof size counts are clarified using the original verification records, distinguishing total lines from nonblank, noncomment code lines.
- Bibliographic entries for historical claims must be checked at script approval where primary papers were not reviewed. Unconfirmed proof claims are labelled accordingly.
- This standalone Markdown file does not itself update GitHub, the storyboard, or `sources.yaml`.


## Chapter 4 mathematical bridge addendum (2026-12-10)

The later mathematical clarification does not change the report's dated proof-claim cutoff. For the full derivation, B1 supplies the simple pole and Laurent expansion; B3 the trivial/nontrivial zero locations; B6 the Dirichlet series, Perron integration and explicit formula; B14 the special values at zero; B15 the residue theorem and Laurent coefficient. The finite symmetric Perron kernel at y=1 is arctan(T/c)/pi, tending to 1/2. For x>1, the trivial zeros contribute sum_{k>=1} x^{-2k}/(2k) = -log(1-x^-2)/2. The contour shift is explained as a mechanism, with the necessary estimates explicitly not proved in the film. The independent numerical checks live in tests/test_documentary_chapter_four.py.

- **B14** [NIST DLMF §25.6](https://dlmf.nist.gov/25.6).
- **B15** [Complex Analysis: The Residue Theorem](https://complexanalysis.org/web/sec_residue-thm.html).

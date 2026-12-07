# The Hidden Pattern Behind Prime Numbers
## Narration draft — The Riemann Hypothesis

Status: draft for editorial approval, not recorded.
Research cutoff: 2026-12-07.
Target: approximately 15 minutes including mathematical pauses. Timings are provisional.
Scene IDs s01–s09 intentionally match the existing storyboard. The storyboard's current 720-second estimate must be revised after script approval; no audio timestamps have been invented.

**Recording convention:** Only the text between `<!-- narration:start -->` and `<!-- narration:end -->` is spoken. Source IDs, headings, displayed equations and production notes are not narration. Equations are expressed in speech in the narration itself. Each scene is independently recordable. Sources refer to `sources.yaml`.

### s01 — Hook

<!-- narration:start -->
Imagine taking every whole number from one to a hundred, and removing everything except the prime numbers. At first there are plenty of them. Then they start to thin out. Sometimes two appear almost side by side. Sometimes there is a long empty stretch.

There is nothing random about the rule that determines whether a number is prime. Yet the resulting pattern is remarkably difficult to predict.

Now imagine that the secret to understanding this pattern is not hidden somewhere among the whole numbers, but on a vertical line in a completely different mathematical world: the complex plane.

In 1859, Bernhard Riemann proposed a statement about that line. It became one of the most celebrated challenges in mathematics, with a million-dollar prize attached to it. And in November 2026, the story took an extraordinary new turn.

But to understand why, we need to start with the primes themselves.
<!-- narration:end -->

**Claim sources:** A1, A2, A3, A4, D2; prime grid is a reproducible calculation.
**Visual handoff:** Reveal actual primes in a grid; end by transforming the number line into the complex plane, without yet explaining zeros.

### s02 — Prime numbers

<!-- narration:start -->
A prime is a whole number greater than one that has no positive divisors other than one and itself. Two, three, five and seven are prime. Six is not, because it is two times three.

Primes matter because every whole number greater than one can be broken down into prime factors, in essentially one way. Sixty, for example, is two times two times three times five. No completely different collection of primes can multiply to sixty.

This gives arithmetic a kind of periodic table. The primes are its elements, except that there are infinitely many of them.

One way to see why is to imagine that we have a complete finite list of primes. Multiply every prime on the list together, and add one. The new number leaves a remainder of one when divided by any prime on our list. But it must have a prime divisor. So there must be a prime we missed.

This argument, associated with Euclid, tells us that primes never run out. It does not tell us how far apart they will be.

In fact, gaps between primes can become arbitrarily large. Take a large factorial. Add two, then three, then four, and so on, up to the number used to form that factorial. Each of these new numbers has an obvious divisor. We have constructed a stretch containing no primes.

So there is both certainty and uncertainty. The rule is exact. The positions are irregular. And we can still ask whether a larger pattern emerges when we look at many numbers at once.
<!-- narration:end -->

**Claim sources:** B6 for number-theoretic context; elementary factorisation, Euclid-style argument and factorial construction are directly checkable derivations. The periodic-table comparison is an analogy only.
**Visual handoff:** Show factor trees, finite-list argument and factorial gaps, then zoom out to cumulative counting.

### s03 — Prime distribution

<!-- narration:start -->
Instead of asking where the next prime is, ask a different question. How many primes are there up to a given number?

Mathematicians call this the prime-counting function, pi of x. Here, pi is the name of a function, not the familiar circle constant.

Up to ten there are four primes. Up to one hundred there are twenty-five. Up to one thousand there are one hundred and sixty-eight. If we plot these counts, we obtain a staircase. Every time we encounter a prime, the staircase rises by one.

As we zoom out, a smooth curve begins to resemble the staircase. Around the end of the eighteenth century, investigations by Gauss helped lead to the idea that primes near a large number x occur with an average density of about one divided by the natural logarithm of x.

In 1896, Hadamard and de la Vallée Poussin independently proved the prime number theorem. It says that the actual prime count divided by x over the natural logarithm of x approaches one as x grows without bound.

A more refined approximation is called the logarithmic integral. Imagine accumulating the estimated density of primes along the number line. That produces a smooth function whose value can be compared with the staircase.

But look closely. The two graphs do not perfectly match. Subtract the smooth estimate from the true count, and a complicated pattern of fluctuations appears.

The prime number theorem tells us the leading trend. It does not, by itself, give the sharp control over these fluctuations that Riemann was seeking.

Where could the missing information be hiding?
<!-- narration:end -->

**Claim sources:** A2, B4, B6; elementary counts verified by sieve before rendering. Historical Gauss attribution is broad; see A5 (original historical account not re-opened).
**Visual handoff:** Use exact staircase and numerical logarithmic integral, with consistent normalization; plot residual separately.

### s04 — Euler's bridge

<!-- narration:start -->
The first clue comes from a discovery by Leonhard Euler. Consider a function formed by adding one divided by each positive integer raised to a power called s.

When s equals two, we add one, a quarter, a ninth, a sixteenth, and so on. The sum converges to pi squared divided by six. This is one value of what we now call the Riemann zeta function.

Euler discovered another way to write this function. Instead of adding terms involving every integer, multiply a collection of factors, one for each prime.

For the prime two, the factor is one divided by one minus two to the power negative s. There is a similar factor for three, for five, for seven, and for every other prime.

Why should these expressions agree? Expand the factor for two as a geometric series. It contains one, two to the negative s, four to the negative s, eight to the negative s, and so on. The factor for three contains the corresponding powers of three.

When we multiply the series, choosing a term from the factor for two and a term from the factor for three can produce the term for six. Choosing the term for four and the term for three produces the term for twelve.

Every integer has a unique prime factorisation. So the full product produces every term in the original sum, exactly once.

This identity is valid where the real part of s is greater than one, because the sums and product converge appropriately there.

We have transformed all the primes into a single function. Studying that function might reveal information about the primes that is difficult to see directly.
<!-- narration:end -->

**Claim sources:** B1, B6; product derivation by absolute convergence and unique factorisation.
**Visual handoff:** Display series and Euler product, animate the factors for 6 and 12; keep the convergence domain on screen.

### s05 — Complex plane

<!-- narration:start -->
Riemann's next move was to let s be a complex number.

Ordinary real numbers lie along a horizontal line. A complex number adds a second coordinate, called its imaginary part. We write it as sigma plus i times t, where i squared is negative one.

Complex numbers can be viewed as points, or as arrows from the origin. And raising a positive number to a complex power produces both a change in size and a rotation.

For example, one divided by n to the power sigma plus i t has a magnitude of n to the power negative sigma. Its angle is negative t times the natural logarithm of n.

The real part controls how large the terms are. The imaginary part controls how they rotate.

So in the region where the zeta series converges, its terms can be imagined as a collection of arrows added head to tail. Some reinforce each other; some partially cancel.

But there is a problem. The original infinite sum converges only to the right of the vertical line where the real part equals one. The region Riemann wanted to investigate lies beyond that boundary.

Here is a simpler example. The geometric series one plus z plus z squared and so on equals one divided by one minus z when the magnitude of z is less than one.

The fraction, however, makes sense outside that circle too, except at one. We can use it to extend the function beyond the region where the series itself converges.

This is the idea behind analytic continuation. We are not pretending that a divergent sum has suddenly converged. We are extending the function according to rigorous mathematical rules.

The zeta function can be extended to the entire complex plane except for a pole at one. That gives us access to a new landscape of values, including places where the function becomes exactly zero.
<!-- narration:end -->

**Claim sources:** B1, B2, B6; complex exponent and geometric-series example are elementary derivations.
**Visual handoff:** Animate vectors only where the series converges; use a separate analytic-continuation transition. Never depict the original series as convergent in the critical strip.

### s06 — Zeta zeros

<!-- narration:start -->
A zero of a function is simply an input that makes its output zero. In the complex plane, a zero requires both the real and imaginary parts of the output to vanish.

The zeta function has zeros at negative two, negative four, negative six, and every negative even integer. These are called the trivial zeros.

All the other zeros are confined to a narrow vertical region between real parts zero and one. This region is called the critical strip.

There is also a beautiful symmetry. The functional equation of the zeta function connects values on opposite sides of the strip. Together with complex conjugation, this means that a zero away from the central line would have reflected partners.

But symmetry is not the same as confinement. Two points can be symmetric about a line without either of them lying on that line.

Now plot the first nontrivial zeros with positive imaginary parts. The first is approximately one half plus fourteen point one three i. The next is one half plus twenty-one point zero two i.

They lie on a remarkable vertical line, exactly halfway across the strip. In Riemann's paper of 1859, that observation became a conjecture about every nontrivial zero, not just the first few.
<!-- narration:end -->

**Claim sources:** A1, A2, B2, B3; ordinate approximations from numerical evaluation (verify with mpmath before visual production).
**Visual handoff:** Show negative even zeros, pole and strip; use clearly labelled hypothetical reflected off-line points, then actual first zeros.

### s07 — Hypothesis

<!-- narration:start -->
The Riemann Hypothesis is the statement that every nontrivial zero of the zeta function has real part exactly one half.

It sounds like a small geometrical restriction. But there are infinitely many zeros, and the statement allows no exceptions.

In 1914, Hardy proved that infinitely many zeros do lie on this line. Later work showed that a positive proportion of all the zeros lie there. By August 2026, a new result by Alpöge and Furman reported that at least two thirds of the zeros are both simple, meaning they are not repeated, and on the line. In September, Youness Lamzouri presented another argument for the improved proportion.

There was also remarkable computational evidence. In research published in 2021, Dave Platt and Tim Trudgian rigorously verified the hypothesis for zeros with positive imaginary part up to three trillion. That is a height in the complex plane, not a count of the zeros.

Yet verifying a finite region does not establish a theorem about an infinite set. Even proving that almost all zeros lie on the line would still leave room for exceptions.

So why would the location of these zeros matter so much to anyone studying ordinary prime numbers?
<!-- narration:end -->

**Claim sources:** A2, B3, C2, C4, C5, H1. The 2026 proportion papers are preprints; distinguish asymptotic lower bounds from finite counts.
**Visual handoff:** Use a finite verification range and a clear continuation beyond it. Do not equate 100% asymptotic density with absence of exceptions.

### s08 — Hidden waves

<!-- narration:start -->
This is where Riemann's discovery becomes extraordinary.

Instead of counting primes with a weight of one, build a slightly different staircase. At each prime and each power of a prime, add the natural logarithm of that prime. For example, two, four and eight each contribute the logarithm of two. Six contributes nothing.

This weighted counting function is called Chebyshev's psi function. On average, it grows like x.

The zeta function gives us an exact formula for this staircase. The leading term is simply x. Then we subtract a sum of contributions, one for each nontrivial zero, together with two smaller correction terms.

Let a zero be rho. Its contribution involves x raised to rho, divided by rho. Remember that rho has a real part, beta, and an imaginary part, gamma.

When we expand this complex power, we obtain an oscillation whose magnitude contains x to the power beta, and whose angle is gamma times the natural logarithm of x.

Zeros above and below the real axis occur in conjugate pairs. Pairing their contributions gives real-valued waves.

Think of a complicated musical sound, made by combining many different frequencies. A somewhat similar idea appears here, except that these oscillations occur in logarithmic coordinates, and their amplitudes depend on x.

Begin with the smooth leading term and the correction terms. Add the first pair of zeros. Then add more pairs. The resulting graph begins to reveal finer structure in the weighted prime-counting function.

A finite sum is only an approximation. Near the jumps, it may overshoot, and the complete infinite formula uses a prescribed symmetric limit. At a jump, it gives the midpoint between the two sides.

Now focus on the exponent beta. If beta is one half, the growth factor is the square root of x. A hypothetical zero with real part point eight would instead have a factor of x to the power point eight, which grows much faster.

The full sum requires careful analysis, but that is the crucial connection. The real parts of the zeros govern the scale of the fluctuations. Under the Riemann Hypothesis, the difference between the true prime count and the logarithmic integral is bounded, for sufficiently large x, by a constant times the square root of x times the natural logarithm of x.

And the connection goes both ways: sufficiently strong bounds on prime-counting errors can establish the Riemann Hypothesis itself.

A statement about points on a vertical line turns out to be a statement about how far prime numbers can stray from their average distribution.
<!-- narration:end -->

**Claim sources:** B4, B6, B7, D4. The explicit formula is an established identity independent of RH; the error bound is a logical consequence of RH.
**Displayed mathematics (not spoken verbatim):**

```latex
\psi_0(x)=x-\lim_{T\to\infty}\sum_{|\operatorname{Im}\rho|\le T}\frac{x^\rho}{\rho}
-\log(2\pi)-\frac12\log(1-x^{-2}),\qquad x>1.
\rho=\beta+i\gamma,\qquad x^\rho=x^\beta e^{i\gamma\log x}.
\pi(x)=\operatorname{Li}(x)+O(\sqrt{x}\log x).
```

**Visual handoff:** Implement real Chebyshev counts and a separate numerical explicit-formula evaluator. Include both correction terms and conjugate pairs. Label zero count, finite truncation, and midpoint convention. No invented curves.

### s09 — Conclusion and the November 2026 development

<!-- narration:start -->
For generations, this connection inspired new mathematics. It also suggested links to seemingly unrelated areas, including the statistics of eigenvalues of random matrices.

In the year 2000, the Clay Mathematics Institute named the Riemann Hypothesis as one of its seven Millennium Prize Problems. A million dollars was allocated to the resolution of each.

Then, on November twentieth, 2026, Levent Alpöge announced that he and Anthropic's AI system Claude had found a proof. Instead of a conventional journal article, the proof was released in the language of Lean, a computer-based theorem prover.

The distinction matters. Checking the first trillion zeros is checking a finite set of examples. Checking a formal proof means verifying a logical argument for the universal mathematical statement.

On November twenty-first, the Lean and Mathlib teams certified the statement and proof. Independent verification records document successful builds, checks of the logical assumptions, and comparisons against the intended theorem. The work also covers the Generalized Riemann Hypothesis for Dirichlet L-functions. That does not automatically settle every broader analogue.

The original formal development contained roughly seventeen million lines of source. Later in November, shorter formal versions were released and successfully checked. Researchers began collaborating to extract a human-understandable account of the mathematics.

On December fourth, the Clay Mathematics Institute acknowledged the importance of the announcement while emphasising the need for mathematical understanding and its established evaluation process. As of December seventh, the problem was still listed as active. The published prize rules require qualifying publication, at least two years after publication, and acceptance by the wider mathematical community. No award had been announced.

This is not just another numerical experiment. It is an independently certified formal proof, with further work on understanding and institutional evaluation still to be done.

And there is still much more to discover. The Riemann Hypothesis does not say where every prime will appear. It does not automatically give an efficient way to factor large integers, or tell us whether every zeta zero is simple.

What it reveals is a connection that would have been almost impossible to imagine by looking at the integers alone.

A sum over whole numbers becomes a product over primes. A function of complex numbers reveals an infinite family of zeros. And those zeros describe the subtle fluctuations in the distribution of primes.

Sometimes, to understand something familiar, mathematics takes us into a world that seems completely unrelated. And when we return, the familiar world looks entirely different.
<!-- narration:end -->

**Claim sources:** A2, A3, A4, D1, D2, D3, D4, D5, D6, H2; random matrix link B9 (historical context only; no quantitative claim).
**Visual handoff:** A dated timeline and proof-versus-numerical-verification diagram. Do not imply that Lean generated the proof itself, that Clay rejected it, or that a prize has been paid. End on the critical line and prime-counting residual.

## Recording and publication notes (not spoken)

- Pronunciation: zeta = ZAY-tuh or ZEE-tuh; rho = ROH; psi = SIGH; logarithm = LOG-uh-rith-um. Confirm personal-name pronunciations before recording.
- Use natural pauses after equations, especially Euler's product, the RH statement and the explicit formula.
- Source citations and on-screen notes are excluded from ElevenLabs input. Keep separate scene audio files after editorial approval.
- The script does not purport to explain the internal 2026 proof technique. Independently recheck proof/prize status before release and record the actual recording date.
- This is a draft. The storyboard and video manifest remain unchanged until the next production stage. Actual alignment must be derived from narration.

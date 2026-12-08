# The Hidden Pattern Behind Prime Numbers

**Revised narration (editorial pass 3), for pacing review** | Research cutoff: 2026-12-07

Six official chapters, 5,854 spoken words. The previous Ava-aligned 44-minute timeline is a legacy reference, not the new runtime. Andrew pacing and final timing must be measured after synthesis. English, educated general audience, no assumed complex-analysis background. Replaces the earlier unapproved 15-minute draft; that version remains in Git history.

Only content between `<!-- narration:start -->` and `<!-- narration:end -->` is spoken. Chapter headings, claim sources and mathematical/animation notes are not Edge TTS input. Six chapter IDs and all 206 paragraph identities are stable. See pacing_plan.json for separate thought groups and planned visual holds. Existing storyboard timestamps belong to previous Ava narration and must not be used for the revised script.

## I. The mystery of prime numbers

Chapter ID: `ch01` | Target 00:00–07:00 (provisional) | 928 spoken words

<!-- narration:start -->
Look at these waves. Individually, they don't look particularly remarkable. But watch what happens when we combine them.

A staircase begins to emerge. This is only an approximation. The jumps in the exact staircase mark prime numbers and their powers. Each wave comes from a pair of conjugate zeros of a function defined on the complex plane.

What could a wave possibly have to do with the number thirteen? And why does the number one half matter so much?

For more than a century and a half, those questions have drawn mathematicians into the story of the Riemann Hypothesis, a problem with a million-dollar prize attached to it. In November 2026, an independently checked formal proof brought the story to a remarkable new chapter. But the mathematical mystery is worth understanding on its own.

Let's rewind the animation, all the way back to the whole numbers.

One, two, three, four, five. Keep only the numbers greater than one whose only positive divisors are one and themselves. Two lights up. Three lights up. Four disappears. Five lights up.

The numbers that remain are the primes.

Arrange the integers in a square spiral, and highlight only the primes. This is the Ulam spiral. Diagonal streaks emerge as the picture grows, with crowded regions and empty ones.

Nothing was selected at random. The rule is exact. The pattern is intricate.

Can we explain it?

Consider sixty. Break it into four times fifteen, then break four into two times two, and fifteen into three times five. What if we start differently, with six times ten? Follow both branches until every factor is prime. We arrive at exactly the same collection of prime factors.

Two, two, three and five.

This is the fundamental theorem of arithmetic. Every whole number greater than one is a product of primes, uniquely determined apart from their order.

Primes are not merely a special collection of numbers. They are the ingredients from which multiplication constructs every other integer greater than one.

Could there be a final ingredient? A largest prime?

Euclid's argument, in a modern form, is wonderfully economical. Imagine that the list of primes in front of you is complete. Multiply all of them together, and add one. What happens when we divide this new number by a prime on our list? Every division leaves remainder one.

But the number is greater than one, so it has a prime divisor. That divisor cannot be on your supposedly complete list.

The contradiction tells us that however far we travel, there will always be another prime.

How far will we have to travel?

Eleven and thirteen are separated by two. Twenty-three and twenty-nine are separated by six. Can gaps between consecutive primes be arbitrarily large?

Take six factorial, the product of the integers from one to six. It equals seven hundred and twenty. Now add two, three, four, five and six.

Seven hundred and twenty-two is divisible by two. Seven hundred and twenty-three is divisible by three. Seven hundred and twenty-four is divisible by four. The same argument applies to the remaining numbers.

Replace six factorial with a much larger factorial and the construction gives a much longer stretch of composites. So no fixed upper limit on prime gaps can exist.

An infinite supply of primes, and arbitrarily long intervals without any. Both are true.

Perhaps we should ask a different question. Instead of asking where the next prime is, ask how many primes we have encountered so far.

Draw a graph that starts at zero and rises by one whenever we encounter a prime. At ten, the height is four. At one hundred, twenty-five. At one thousand, one hundred and sixty-eight.

We call this staircase pi of x, the prime-counting function. Its input is a number on our horizontal axis, and its output is how many primes do not exceed that number.

Zoom out. At a thousand, we can still see individual jumps. At a million, there are seventy-eight thousand, four hundred and ninety-eight primes. From sufficiently far away, the staircase begins to look surprisingly smooth.

A young Carl Friedrich Gauss examined tables of primes around the end of the eighteenth century. Looking beyond individual gaps, he found evidence of a slowly changing average density: roughly one divided by the natural logarithm of x. Imagine comparing windows of integers at progressively larger scales. The fraction coloured gold falls, but the fall has a recognisable shape.

A first approximation is x divided by the natural logarithm of x. In 1896, Hadamard and de la Vallée Poussin independently proved that the ratio of the actual prime count to this approximation tends to one as x tends to infinity. This is the prime number theorem.

Notice the distinction. The theorem does not say the difference between the two curves tends to zero. A difference can grow and still become small relative to something growing much faster.

Instead of using a single density for every number below x, accumulate the changing density along the number line. On the graph, tiny slices of area accumulate into an estimate of the number of primes. This gives the logarithmic integral. Zoom out. The two curves almost merge.

Now subtract the smooth curve from the actual staircase.

All the details that seemed to disappear are back. There are rises and falls. The residual is not a constant and not a simple periodic pattern.

We have found a law governing the average distribution of primes. But explaining the deviation from that average is an entirely different challenge.

Where is the information that the smooth curve has lost?
<!-- narration:end -->

**Claim sources (not spoken):** A1, A2, A5, B4, B6, A4, D2, H3. Elementary derivations and numerical illustrations should be verified before rendering.

**Mathematical and production notes (not spoken):** Cold open: show a real explicit-formula reconstruction, not invented waves; reuse the Chapter IV evaluator and the same prime-power range. Hold briefly before revealing the opening question. Calculate all prime data independently. Use actual Ulam spiral coordinates (H3). \(\pi(x)\) counts primes at or below \(x\), \(\operatorname{Li}_2(x)=\int_2^x dt/\ln t\); label all curves and residuals. The density interpretation is heuristic.

---

## II. Discovering the hidden mathematical bridge

Chapter ID: `ch02` | Target 07:00–14:00 (provisional) | 855 spoken words

<!-- narration:start -->
The answer begins with something that seems to have nothing to do with prime numbers: an infinite sum.

Imagine walking towards a wall. On the first step, cover half the distance. On the next, half the distance that remains. Then half again. And again.

The steps become smaller, and their accumulated length approaches the original distance to the wall. There are infinitely many terms, but the sum has a finite limit.

Not every infinite sum behaves this way. Consider one plus a half plus a third plus a quarter, and so on. The terms approach zero, but the accumulated sum grows without bound.

We can see why by grouping the terms. One third and one quarter add to more than a half. The next four terms, from one fifth through one eighth, add to at least a half. The next eight terms do the same. We can form infinitely many such groups, each contributing at least a half.

Making individual terms smaller is not enough. They have to become small sufficiently quickly.

Now change the rule. Instead of dividing one by each whole number, divide one by its square. One plus a quarter plus a ninth plus a sixteenth, and so on.

Finding this exact sum was the famous Basel problem. Euler established that it equals pi squared divided by six. Why should the constant associated with circles appear in a sum of reciprocal squares? Euler's discovery is a first taste of the unexpected connections hidden in infinite series.

What happens if we vary the exponent? Replace the square by a cube. Or the fourth power. Or an arbitrary real number greater than one.

We get a function, called the zeta function, which assigns to each exponent the sum of all the reciprocal powers.

At two, the output is about one point six four five. At three, it is about one point two zero two. At four, a little above one point zero eight. As the exponent becomes very large, every term except the first becomes tiny, and the sum approaches one.

Move in the opposite direction, towards the exponent one, and the function grows without bound. At one, we recognise the divergent harmonic series.

So far, all we have done is add terms involving every positive integer. Where could the primes be hiding?

Euler's insight was to look at the same infinite sum in an entirely different way.

Start with one prime, two. Write down all the powers of two: one, two, four, eight, sixteen. Then raise each to the negative power s and add the resulting terms.

This is a geometric series. Each term is the previous term multiplied by two to the negative s.

Multiply the geometric series by its ratio. Now subtract that new series from the original one. Notice what happens to almost every term. They cancel. When the ratio has magnitude less than one, the infinite sum is one divided by one minus the ratio.

So the sum over powers of two becomes a single fraction. One over one minus two to the negative s.

Do the same for three. Then five. Then seven. Each prime gets its own factor.

Here is the surprising step. Multiply the factors together.

It is easier to understand what is happening if we expand each factor back into its geometric series. In the factor for two, choose a power of two. In the factor for three, choose a power of three. In the factor for five, a power of five.

We may choose one, the zeroth power, whenever we do not need a particular prime.

Try a small puzzle. Which terms would you select to create twelve to the negative s? You have to choose four from the powers of two and three from the powers of three. All the remaining factors contribute one. Now try thirty. Two, three and five. There is no second selection of powers that makes the same integer. And this is exactly the unique factorisation we saw earlier.

The product is assembling the terms of our original infinite sum. Because every positive integer has a unique prime factorisation, it assembles each one exactly once.

This is Euler's product formula.

On the left is a sum over all positive integers. On the right is a product over prime numbers only.

They look like different expressions, but they describe the same function.

There is an important condition attached to this equality. If s is real, it must be greater than one. In a moment we will allow s to be complex, and then its real part must be greater than one. In that region the convergence is strong enough to justify multiplying and rearranging the infinitely many terms.

Outside that region, we cannot simply assume the same expressions behave as before.

Each prime contributes its own factor. Every integer is represented through its factorisation. Keep this identity in mind. Later, differentiating it will reveal a way to turn information about the function back into a count of primes.

Euler built the bridge.

A century later, Bernhard Riemann decided to cross it in a direction that would change the entire subject.
<!-- narration:end -->

**Claim sources (not spoken):** A5, B1, B6. Elementary derivations and numerical illustrations should be verified before rendering.

**Mathematical and production notes (not spoken):** Show actual convergent partial sums. \(\zeta(s)=\sum_{n\ge1}n^{-s}=\prod_p(1-p^{-s})^{-1}\) only for \(\Re(s)>1\). Pause before revealing factor choices for 12 and 30, and the exponent-zero choice 1. Animate selected factors and the resulting term. Keep the question and answer visually distinct. The Basel result is exact; an illustration is not a proof.

---

## III. Entering the complex world

Chapter ID: `ch03` | Target 14:00–22:00 (provisional) | 1151 spoken words

<!-- narration:start -->
In November 1859, Bernhard Riemann published a paper on the number of primes below a given quantity. Its surviving manuscript is just six pages long. The title is modest; the mathematical bridge it builds is anything but. Rather than examining Euler's function only on a real number line, Riemann investigated its complex inputs. To follow him, we need a little geometry.

Start with an ordinary number line. Positive numbers point to the right, negative numbers to the left. Multiplying by two stretches a number away from zero. Multiplying by negative one turns its direction around.

Now ask whether there could be a number whose square is negative one. On the real number line, there is no such number. The square of every real number is nonnegative.

Rather than declaring the equation meaningless, mathematicians introduced a number called i, with the defining property that i squared equals negative one.

Represent i by an arrow pointing upwards. The result is a two-dimensional number system. One is one unit to the right, i is one unit up, negative one is one unit left, and negative i is one unit down.

Multiplying by i rotates a complex number by ninety degrees. Doing it twice rotates by one hundred and eighty degrees, which is the same as multiplying by negative one. The algebra and geometry agree.

A general complex number is written as a plus i times b. The real part, a, is its horizontal coordinate. The imaginary part, b, is its vertical coordinate.

But we could describe the same point in another way: the distance from the origin, and the angle from the positive horizontal axis. These are polar coordinates.

In polar form, multiplication becomes especially beautiful. To multiply two nonzero complex numbers, multiply their lengths and add their angles. The number system has turned multiplication into stretching and rotating.

That is precisely the geometry hidden inside one of Euler's most famous formulas.

E to the power i times theta equals cosine theta plus i sine theta.

Imagine an arrow of length one. As theta increases, the arrow rotates around the unit circle. Watch the two projections. Its horizontal projection traces a cosine wave. Its vertical projection traces a sine wave.

An exponential and two trigonometric functions describe the same motion.

Now return to the zeta function. Instead of giving its exponent an ordinary real value, let s equal sigma plus i times t.

Consider the term one over n to the power s. For a positive integer n, we can rewrite it as an exponential involving the natural logarithm of n.

Separating the real and imaginary parts produces two factors. The first is n to the power negative sigma. This controls the length of our arrow. The second is e to the power negative i times t times the logarithm of n. This controls its angle.

Hold sigma at two and focus on the term for n equals two. Its length is a quarter. If t equals zero, it points right. Increase t to pi divided by twice the natural logarithm of two, and its angle becomes minus ninety degrees. The same arrow now points down, with the same length. What about the other terms? They turn by different amounts, because their logarithms are different. At t equals zero, the entire sum returns to the familiar Basel value.

Add them head to tail. The tip traces a sequence of partial sums, gradually approaching the output of the zeta function.

We are now mapping one complex plane into another. A point in the input plane specifies s. The resulting complex sum is a point in the output plane. Changing the input changes the output.

When we talk about zeros of the zeta function, we will be looking for input points that are mapped to the origin of the output plane.

However, at this stage there is a barrier. The original infinite sum is valid only when sigma, the real part, is greater than one.

Everything to the right of that boundary belongs to the domain where our sum converges absolutely. The Euler product also holds there, and shows that zeta cannot vanish there.

Riemann wanted to investigate what happens on the other side.

But how can we extend a function beyond the domain of the expression that defines it?

Consider a smaller example. The series one plus z plus z squared plus z cubed and so on converges to one divided by one minus z when the magnitude of z is less than one.

Inside a circle of radius one, we can calculate the value either by summing the series or by using the fraction.

The fraction, however, makes mathematical sense outside the circle as well. Except at z equals one.

At z equals two, for example, the fraction equals negative one. But look at the original sum. One plus two plus four plus eight and so on. It diverges. We are not claiming this divergent sum has a usual sum of negative one. We are continuing the function beyond the original convergence region.

Which of these expressions gives a value at two? Only the fraction. The extra values are not arbitrary: the identity theorem says two analytic functions agreeing on an open region must agree throughout their common connected domain. This is what makes analytic continuation a rigorous extension rather than a guess.

For zeta, an alternating series provides a first glimpse of this continuation. Take the original terms, and alternate plus and minus signs. Pairing successive terms improves convergence. This series converges when the real part of s is greater than zero.

In the original region of absolute convergence, rearranging the terms shows that this alternating function equals zeta multiplied by one minus two raised to the power one minus s.

Dividing by that factor, wherever it is nonzero, allows us to evaluate zeta in regions previously out of reach.

Further continuation extends the zeta function across the entire complex plane, with a single simple pole at s equals one. A pole is not a zero. Near a simple pole, the magnitude of the function grows without bound in a characteristic way.

Now another structure becomes visible: symmetry.

The functional equation connects zeta at s with zeta at one minus s through additional factors. By combining zeta with suitable factors, Riemann obtained a completed function, commonly called xi. It has the especially elegant symmetry that xi of s equals xi of one minus s.

Together with conjugation symmetry, this means nontrivial zeros must have reflected partners across the horizontal real axis and across the vertical line at real part one half.

It is a remarkable constraint. Imagine a point away from the mirror and reflect it. A mirror can reflect points on both sides without placing them on the mirror.

And now, for the first time, we have the tools to ask Riemann's question.

What does the landscape of zeros actually look like?
<!-- narration:end -->

**Claim sources (not spoken):** A1, A2, B1, B2, B3, B6. Elementary derivations and numerical illustrations should be verified before rendering.

**Mathematical and production notes (not spoken):** Use authentic manuscript images only with appropriate permission. Show the worked example n=2, sigma=2, t=pi/(2 ln 2): the term is -i/4. Hold the vector before and after the rotation. Use distinct input/output planes and animate the defining series only for \(\sigma>1\). Show \(n^{-s}=n^{-\sigma}e^{-it\ln n}\). Geometric example \(\sum z^k=1/(1-z)\) for \(|z|<1\). Eta relation \(\eta(s)=(1-2^{1-s})\zeta(s)\); avoid denominator zeros. Pole at 1. Completed function \(\xi(s)=\frac12s(s-1)\pi^{-s/2}\Gamma(s/2)\zeta(s)\) obeys \(\xi(s)=\xi(1-s)\).

---

## IV. The secret encoded in the zeros

Chapter ID: `ch04` | Target 22:00–34:00 (provisional) | 1562 spoken words

<!-- narration:start -->
A zero is a point where a function has value zero.

For a real function, you can often find zeros where its graph crosses the horizontal axis. A complex function is different. Both coordinates of its output must vanish at the same input.

When we examine the continued zeta function, one family of zeros is particularly easy to describe. Negative two, negative four, negative six, negative eight, and so on. These are called the trivial zeros, because their existence follows from the functional equation.

The other zeros live in a very different region.

Shade the part of the input plane between real part zero and real part one. Every nontrivial zero lies strictly inside this critical strip. There are infinitely many of them.

Reveal the first few above the real axis.

The first is approximately one half plus fourteen point one three four seven i. The next is one half plus twenty-one point zero two two zero i. The third is one half plus twenty-five point zero one zero nine i.

Their heights are different. Their horizontal positions are the same.

Draw a line through them. Its real coordinate is one half.

This is the critical line. And the Riemann Hypothesis, in its entirety, says that every nontrivial zero of the zeta function lies on it.

Not almost every zero. Not every zero that we have calculated. Every nontrivial zero.

If we found one away from the line, the statement would be false. Reflection symmetry would also force partners on the other side.

Why should we care whether their real parts are one half? Why not some other number?

Return to the prime-counting staircase from the beginning of the video.

We are going to modify that staircase in a specific way. Instead of counting every prime with a weight of one, count every prime power. At two, add the natural logarithm of two. At four, add the same amount, because four is two squared. At eight, do it again.

At three and nine, add the logarithm of three. At five and twenty-five, add the logarithm of five.

At six, add nothing. Six has two different prime factors, so it is not a power of a single prime.

The function assigning these weights is called the von Mangoldt function. Add all the weights up to a number x and you obtain Chebyshev's psi function.

Its staircase is slightly different from the one we drew earlier. The jumps have different heights, and they occur at prime powers. But the prime number theorem tells us that this staircase has an exceptionally simple large-scale trend. It grows like x.

Why introduce this apparently less natural way of counting?

Because it is the staircase that emerges directly when we take the logarithmic derivative of Euler's product.

Recall that zeta is a product of factors, one for each prime. Taking the logarithmic derivative means dividing its derivative by the function itself. It turns the product into a sum of contributions.

Put a minus sign in front, and the contribution from a prime p becomes the logarithm of p divided by p to the power s minus one.

Expand that fraction as a geometric series. Its terms correspond to p, p squared, p cubed and so on. Each is weighted by the logarithm of p.

Sum over every prime. We obtain a Dirichlet series whose coefficients are exactly the von Mangoldt weights.

One side encodes the weighted arithmetic information. The other side is the negative of the derivative of zeta divided by zeta.

Near a zero of zeta, its logarithmic derivative develops a singularity. That makes the zeros visible in an expression that also encodes the prime powers.

How can we turn that infinite series into a cumulative count? Imagine passing a filter over the series: it includes weights with integer index less than x, and excludes those greater than x. Complex integration implements such a filter, with half weight at the boundary. The resulting integral involves the negative logarithmic derivative multiplied by x to the power s, divided by s. Initially the integration path is to the right of one. Shift it leftwards. Whenever a singularity is crossed, a residue contributes to the result. A rigorous proof requires estimates to justify these operations and limits, but the geometry reveals where the terms originate.

The pole of zeta gives the leading term, x. The nontrivial zeros give an infinite family of corrections. The trivial zeros and another contribution supply two smaller terms.

This is the explicit formula, a modern version of the relationship Riemann discovered.

Start with x. Subtract the sum, over every nontrivial zero rho, of x raised to rho divided by rho. Subtract the logarithm of two pi. And subtract one half of the logarithm of one minus one over x squared. Look at what the two sides of this equation are telling us.

The zero sum must be taken in a prescribed symmetric limit. At a jump, the complete formula gives the midpoint between the values immediately before and after the jump.

The astonishing feature is that the prime-power staircase is encoded in the locations of the zeros.

Let's see what one of those corrections looks like.

A zero rho has a real part beta and an imaginary part gamma. Raising x to rho gives x raised to beta, multiplied by e to the power i gamma times the logarithm of x.

We know what that exponential does. It rotates.

Combine a zero above the real axis with its conjugate below. Watch what happens to their vertical components. The imaginary contributions cancel, leaving a real oscillation. The imaginary coordinate gamma determines its frequency when we use the logarithm of x as our horizontal coordinate. The real coordinate beta determines how its amplitude grows.

Picture the first few oscillations separately. One is a growing wave. Another oscillates more rapidly. A third has a different frequency and phase.

Combine them.

If you have seen a musical waveform broken into its component frequencies, this may feel familiar. A complex sound can emerge from a superposition of many simple waves.

Here the analogy is not exact. Our waves oscillate in logarithmic coordinates, their amplitudes vary, and the sum has a carefully defined limiting procedure.

Now for the experiment promised at the beginning. On one side is our independently computed prime-power staircase. On the other side, start with the smooth leading term and the small correction terms. Add the first conjugate pair of zeros. The curve oscillates, but many details are missing. Try five pairs. Now twenty. Watch for the places where the rises and plateaus become recognisable. With more pairs, the reconstruction can reveal finer features. Near a jump, it may overshoot. There is no guarantee of monotonic improvement at every point.

The exact staircase was computed independently from the prime powers. The oscillating curve comes from the zeros. We are comparing two completely different mathematical descriptions of the same object.

In the infinite limit, with the midpoint convention, the explicit formula connects them exactly.

We can finally answer why one half matters.

Focus on one fixed pair of zeros. If its real part is one half, the growth factor in its oscillation is the square root of x. Imagine, purely hypothetically, another zero with real part point eight. Its contribution would grow with x to the power point eight, faster than the square-root scale. Let's compare those growth factors on the same axes.

At a million, the square root is a thousand. A million raised to the power point eight is about sixty-three thousand. These are growth factors before accounting for coefficients and oscillations.

Bounding the full infinite sum is more subtle than comparing individual waves. Nevertheless, the precise relationship is extraordinary.

The Riemann Hypothesis is equivalent to saying that, for sufficiently large x, the absolute difference between the prime count and the logarithmic integral is bounded by a constant times the square root of x times the natural logarithm of x.

In mathematical notation, that error is big O of square root x times log x. Big O does not tell us the exact error, or say that the error reaches the bound. It describes an upper limit on its growth, up to a constant.

Put a number on this. At one million the true prime count is seventy-eight thousand, four hundred and ninety-eight. The conventional logarithmic integral is about seventy-eight thousand, six hundred and twenty-eight, so the actual discrepancy is about one hundred and thirty. Schoenfeld's explicit RH-dependent inequality gives an upper bound of about five hundred and fifty here. The number we observe is comfortably inside the bound. One example does not prove a universal inequality. What is remarkable is the guarantee, assuming RH, that the bound holds at every sufficiently large x.

There is a corresponding bound for the weighted prime-power staircase, with the square root of x multiplied by the square of its logarithm.

We began with ordinary whole numbers. Euler encoded them into a function. Riemann extended that function to complex inputs. Its zeros gave us the oscillations. And their horizontal positions govern what level of control is possible over the fluctuations.

This is the real meaning of the critical line.

For generations, mathematicians could see the line, calculate points on it, and understand the consequences if all the zeros lay there. What they could not do was rule out every possible exception.
<!-- narration:end -->

**Claim sources (not spoken):** A1, A2, B2, B3, B4, B6, B7, B13. Elementary derivations and numerical illustrations should be verified before rendering.

**Mathematical and production notes (not spoken):** Mathematical climax. Define \(\Lambda(n)=\ln p\) if \(n=p^k\), zero otherwise, \(\psi(x)=\sum_{n\le x}\Lambda(n)\). For \(\Re(s)>1\), \(-\zeta'(s)/\zeta(s)=\sum\Lambda(n)n^{-s}\).
Display \(\psi_0(x)=x-\lim_{T\to\infty}\sum_{|\Im\rho|\le T}x^\rho/\rho-\ln(2\pi)-\tfrac12\ln(1-x^{-2})\), \(x>1\), with zeros counted with multiplicity and symmetric heights avoiding ordinates. Each conjugate pair contributes \(-2\Re(x^\rho/\rho)\), envelope \(2x^\beta/\sqrt{\beta^2+\gamma^2}\). Independently compute the exact staircase. Preview the first 1, 5, 20, 100 and more conjugate pairs if testing supports it; label finite truncations and midpoint values. Include the same leading term and both correction terms at each stage. The cold open uses this same computed sequence. Provide substantial silent holds so viewers can compare curves. For the contour diagram, label it a proof sketch, with half weight at a jump and a justified limit required. Use the same axis scale for hypothetical off-line comparison. The comparison is not a proof of the bound. Numerical example at x=10^6: sieve count 78,498, conventional principal-value li(x)=Ei(ln x)≈78,627.549159; absolute error ≈129.549159; Schoenfeld bound ≈549.701699 (use unrounded computed values in the graph, not the approximation). The integral-from-2 convention used in Chapter I differs by li(2); explicitly label the conventional li when presenting Schoenfeld's exact constant. This is illustrative, not verification of the universal inequality. [B7, B13] Show \(\pi(x)-\operatorname{Li}_2(x)=O(\sqrt{x}\ln x)\) as equivalent to RH; \(\psi(x)-x=O(\sqrt{x}\ln^2 x)\).

---

## V. The pursuit of a proof

Chapter ID: `ch05` | Target 34:00–40:00 (provisional) | 840 spoken words

<!-- narration:start -->
Riemann did not live to see the conjecture he proposed become one of the central problems of mathematics.

The prime number theorem was eventually proved in 1896. A decisive step was showing that zeta has no zeros on the boundary where the real part is one. But the line Riemann had identified was much farther inside the strip.

In 1900, David Hilbert included the hypothesis in his eighth mathematical problem. Generations of researchers would take up the challenge.

In 1914, G. H. Hardy proved that infinitely many zeros lie on the critical line. Still, infinitely many points can lie on a line while infinitely many other points lie elsewhere.

Later, Atle Selberg showed that a positive proportion of the zeros lie on the line. Further work strengthened that result. By 1989, Brian Conrey had established a lower bound of forty percent.

Computers offered another way to explore the question. Researchers could rigorously investigate larger and larger finite regions.

In 2021, Dave Platt and Tim Trudgian published a result verifying RH for every nontrivial zero with positive imaginary coordinate up to three trillion. Their calculation employed rigorous numerical methods, controlling rounding errors and establishing coverage of the finite range.

Three trillion is the height, not the number of zeros. The number in that range is on the order of ten trillion.

But no matter how enormous a finite range becomes, infinitely many zeros remain beyond it.

Even an asymptotic proportion of one would not settle the question on its own. Imagine a set of exceptional zeros so sparse that their fraction among all zeros approaches zero. Their existence would still contradict RH.

This is the difference between evidence and a universal mathematical proof.

In 2000, the Clay Mathematics Institute announced seven Millennium Prize Problems. It allocated one million US dollars to the resolution of each.

The prize was never a reward for submitting an impressive-looking calculation or a confidently announced proof. Its rules require a complete resolution, a qualifying publication, at least two years after publication, and acceptance by the wider mathematical community before the institute considers an award.

Then came 2026.

In August, Levent Alpöge and Ralph Furman released a preprint reporting that more than two thirds of the zeros are simple and lie on the critical line, with the help of artificial intelligence. A simple zero is one that is not repeated. In September, Youness Lamzouri presented another proof of the improved proportion. These advances did not by themselves exclude every exceptional zero.

On November twentieth, Alpöge announced something far more ambitious: a proof found with Anthropic's Claude, expressed in the formal language of the Lean theorem prover.

Independent records maintained by Andrew Sutherland at MIT describe more than one hundred and seventy-five thousand source files and approximately seventeen million total lines.

Why express a mathematical proof in a computer language?

A formal proof specifies exactly what the definitions mean and which logical deductions are being made. The checker verifies that those deductions establish the formal statement, using the accepted rules and assumptions of the system.

This is different from calculating zeros one after another. A formal proof is meant to establish the universal statement itself. Its verification checks deductions, not merely examples.

Of course, that creates some essential questions. Was the theorem written down correctly? Did the development actually prove it? Were extra assumptions slipped in? Could the result be checked independently?

On November twenty-first, the Lean FRO and Mathlib Initiative released a joint statement certifying the statement and proof of RH. Sutherland's independent records describe successful builds, checks of the logical assumptions and agreement between independent verification implementations. The development also establishes the corresponding hypothesis for Dirichlet L-functions.

On November twenty-fifth, a shorter formal version was published. It was independently checked as well. Researchers organised collaborative efforts to explain the mathematical ideas in human-readable language.

Here is a new question, quite different from finding more zeros. What is the difference between establishing that a statement is true and understanding why it is true? A formally checked universal proof is not a collection of numerical examples. Its logical deductions matter. But identifying the underlying ideas, explaining them concisely and applying them to new problems are mathematical achievements in their own right. We have spent this video learning the meaning of RH; understanding the new proof is a different journey.

On December fourth, the Clay Mathematics Institute acknowledged the significance of the formally verified proof and reiterated the importance of mathematical understanding and its established evaluation process.

As of December seventh, 2026, Clay's problem page still listed RH as active, and no Millennium Prize award had been announced in the records we consulted. That institutional status is distinct from the independent certification of the formal argument.

It would be premature to say who will receive the prize or when. And it would be equally misleading to present the announcement as merely another computation supporting the conjecture.

The story has changed. But the mathematical discoveries that made this problem so important extend far beyond the status of a single prize.
<!-- narration:end -->

**Claim sources (not spoken):** A1, A2, A3, A4, A6, H1, H2, C2, C4, C5, D1, D2, D3, D4, D5, D6. Elementary derivations and numerical illustrations should be verified before rendering.

**Mathematical and production notes (not spoken):** Keep every date tied to sources. Build the final section around proof versus explanation, not a prize countdown. C4/C5 are preprints. Height 3 trillion is not zero count. Distinguish finite evidence, formal certification and prize adjudication. Recheck official sources before recording and publication. Do not invent a conceptual account of the 2026 proof.

---

## VI. What it means for mathematics

Chapter ID: `ch06` | Target 40:00–44:00 (provisional) | 518 spoken words

<!-- narration:start -->
The Riemann Hypothesis is not a formula for the exact location of the next prime. Its consequence for the prime count is a restriction on fluctuations around a smooth approximation. The irregularities remain.

It does not automatically settle the twin prime conjecture or Goldbach's conjecture. Nor does it produce an efficient general method of factoring large integers, so it does not by itself break encryption systems such as RSA.

What makes the result remarkable is the range of mathematical worlds it brings together.

Every odd prime leaves remainder one or three when divided by four. Dirichlet L-functions allow us to encode distinctions of that kind using special arithmetic weights in an infinite series. Their own critical-line hypothesis is included in the November formal verification. Other, broader families of L-functions remain a distinct subject.

There is one more surprise. Take twelve. Its positive divisors are one, two, three, four, six and twelve. Add them: twenty-eight. Now add the reciprocals of the integers from one to twelve. This is the twelfth harmonic number, about three point one zero three. Jeffrey Lagarias found a criterion comparing the divisor sum with the harmonic number plus its exponential multiplied by its natural logarithm. For twelve the right-hand side is about twenty-eight point three. Twenty-eight is smaller. If the inequality holds for every positive integer, it is equivalent to RH. An inequality involving familiar arithmetic has the same logical content as the location of infinitely many complex zeros.

In the twentieth century, researchers discovered that the statistical spacings between zeta zeros resemble the eigenvalue spacings of particular random matrices, objects that also arise in mathematical physics. Finite-field analogues of RH were established through deep results in algebraic geometry.

These connections do not mean every associated question is resolved. RH fixes the horizontal coordinate of the nontrivial zeros, not their exact heights or their multiplicities. Are all the zeros simple? What are the precise statistical laws governing their spacings? What deeper geometric or spectral structures explain their behaviour?

Even a proof of a major theorem can open new directions.

Now return to where we began.

One, two, three, four, five. Remove the composite numbers, and the familiar sequence reveals the irregular distribution of primes.

Turn those primes into factors of an infinite product. That product is the same function as a sum over all positive integers. Extend the function into the complex plane, and an infinite collection of zeros comes into view.

Combine the oscillations encoded by the zeros and the staircase of weighted prime powers begins to emerge.

We have returned to the numbers we started with. But we are no longer looking at them in quite the same way.

What seemed at first like a collection of irregular dots is connected to complex geometry, infinite sums, and patterns of oscillation.

That connection is the achievement at the heart of the Riemann Hypothesis.

The primes never stopped being the numbers we met at the beginning. What changed was the way we saw them. From integers to waves, from a staircase to an infinite line of zeros, the same mathematics has been there all along.
<!-- narration:end -->

**Claim sources (not spoken):** A2, A5, B4, B6, B8, B9, D3, D4. Elementary derivations and numerical illustrations should be verified before rendering.

**Mathematical and production notes (not spoken):** Do not generalise Dirichlet GRH to every \(L\)-function. Lagarias criterion: \(H_n=\sum_{k\le n}1/k,\;\sigma_1(n)\le H_n+e^{H_n}\ln H_n\) for all \(n\ge1\). Worked example n=12: divisor sum = 28, H12 ≈ 3.103211, H12+exp(H12)ln(H12) ≈ 28.321837. One numerical example is not a proof. Random-matrix analogy is not a proof. Do not claim RH breaks RSA or proves twin primes or simplicity. End on the original grid, staircase, zero line and reconstruction.

---

## Recording and QA (not spoken)

- Visual identity: use the existing dark theme, gold prime highlights and critical line, blue function/complex geometry, and contrasting accents for wave layers. Reuse motifs across chapters, not other creators' exact branding. Source photos and manuscript assets require rights checks.
- Confirm personal-name pronunciations before recording. Keep Andrew's approved voice speed. Follow pacing_plan.json for thought groups and purposeful mathematical demonstration budgets. Review audiovisual playback before locking durations.
- Generate narration per chapter or approved internal beat, never the source notes. Timings must come from actual audio.
- Verify exact prime counts and zero ordinates computationally before rendering. Validate the explicit formula against the weighted prime-power staircase.
- Recheck dated proof/prize claims before recording and publication. A4 direct page returned an access error during recheck; indexed official dated statement was retrieved. D2, D3 and the CMI problem page were directly reopened in the latest revision; the shorter-proof records were checked in the preceding audit. No independent Lean replay is claimed.
- The 41-scene storyboard and 40 handoffs currently describe the legacy Ava alignment. Preserve those assets until the new Andrew audio is generated and validated; retime rather than reuse stale cues. Production animations remain gated. The fixed shared outro is separate.

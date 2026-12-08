# Chapter 4 — The Hidden Rhythm (V3)

Editorial V3: approximately 20-minute target, pending measured narration and synchronized animation implementation. Supersedes V2; V2 retained for history.

## d16 — A different way to count primes

<!-- narration:start -->
How can the zeros we just saw tell us about primes? Return to our familiar counter. Walking along the integers, we add one at two, another at three, nothing at four, and another at five.

Now give each prime a different score: its natural logarithm. Two gets about zero point six nine, three gets one point one zero, and five gets one point six one. Draw bars with these lengths.

Here is the unusual rule. Four is two squared, and eight is two cubed. Give both another copy of the bar at two. Nine is three squared, so it gets a copy of the bar at three. The exponent does not change the weight.

Six, however, contains two different primes. It is not a power of one prime, so its weight is zero. One also gets zero. Call this weight capital lambda: the logarithm of the prime base at a prime power, and zero otherwise.

Now turn those bars into jumps. Start at zero, add log two at two, log three at three, and another log two at four. Keep accumulating the weights. At six, the staircase stays flat. At eight, its height is the sum of all the bars through eight.

This accumulated height is Chebyshev's psi function. Lambda is one jump; psi is the total height. Zoom out and the staircase approaches the line y equals x in relative terms. Why choose these strange weights? The answer is hiding in Euler's product.
<!-- narration:end -->

## d17 — How the weights emerge

<!-- narration:start -->
Remember Euler's product: multiplying one factor for each prime generated every integer. Now we want to separate those factors. The logarithm of two times three equals log two plus log three. Taking the logarithm turns our product into a sum.

Focus on the factor for two. It is one over one minus two to the minus s. Taking the logarithm of a reciprocal introduces a minus sign. Set the other prime factors aside.

Look at the graph of two to the minus s. At s equal to two, the height is a quarter. The derivative measures the slope of the tangent. Rewrite the power as an exponential of minus s times log two. Differentiating an exponential multiplies it by the derivative of its exponent. Here that multiplier is minus log two.

We also need the derivative of a logarithm. If a positive quantity is u, the derivative of log u is u prime divided by u. This measures change relative to the current size: an increase of one matters much more when starting at two than at a thousand.

Inside our logarithm is one minus two to the minus s. Its derivative is positive log two times two to the minus s. Divide by the original expression and retain the minus sign from the reciprocal. Now multiply top and bottom by two to the s. The numerator simplifies to minus log two, and the denominator to two to the s minus one.

Every prime contributes a fraction of this form. Reverse the overall sign to make the coefficients positive. Since the derivative of log zeta is zeta prime over zeta, we obtain this new function F: minus zeta prime over zeta, equal to the sum of these prime fractions.

Look again at the fraction for two. Divide top and bottom by two to the s. The geometric series we met earlier expands this into log two times one over two to the s, plus one over four to the s, plus one over eight to the s, all inside the same brackets.

Repeat for three and five, then arrange the terms by their denominators. Two, four and eight have coefficient log two. Six has no term, so its coefficient is zero. The logarithms came from differentiation; the prime powers came from geometric series. These are exactly our staircase weights.

But F has another side. What happens when zeta approaches zero? Try a simpler function first: s minus three. Its derivative is one. Minus its derivative divided by itself is minus one over s minus three. As s approaches three, this fraction becomes unbounded.

Now square that function. Its derivative is two times s minus three. Divide by the original square and cancel one copy. We get minus two over s minus three. With m copies, the same cancellation gives minus m over s minus three. The number of repeated factors is called the multiplicity.

Near a zeta zero at rho, we can factor zeta into s minus rho to the power m, times an analytic factor g that does not vanish there. The product rule separates the logarithmic derivative into two fractions. The g fraction stays regular. The other is minus m over s minus rho. So the same function that stores prime weights also detects zeta's zeros.
<!-- narration:end -->

## d18 — A formula that turns zeros into corrections

<!-- narration:start -->
Our series stores all the weights, but we want only those up to thirteen. Imagine a switch: keep weights below thirteen, discard those above, and take half the weight at thirteen itself.

Multiply the series by x to the s, with x equal to thirteen. The term for eight now contains thirteen over eight raised to s. The term for sixteen contains thirteen over sixteen raised to s. One base exceeds one, the other is smaller. We need a switch that distinguishes these ratios.

Complex integration provides that switch. Call the ratio q. Integrate q to the s divided by s along a vertical line to the right of zero, with the normalising factor one over two pi i. To see why this works, first look at a tiny circle around a singularity.

As we travel around a point a, the displacement is tangent to the circle. Divide that displacement by the radial vector s minus a. The radius cancels and the result points in the imaginary direction, with size equal to the tiny angle travelled. One full turn accumulates two pi i.

Divide by two pi i and the result is one. With a numerator A, the result is A. Analytic parts contribute zero around a closed contour. So for a simple pole, the normalised integral extracts the coefficient of one over s minus a. This is the residue theorem's key idea.

Return to q. If q exceeds one, q to the s decays far to the left. Close the path on that side and it encloses zero, where the numerator equals one. If q is smaller than one, close to the right instead. No pole is enclosed. In the appropriate limit the switch gives one or zero.

When q equals one, neither side is preferred. On the vertical line s equals c plus i t, the imaginary contributions cancel in pairs. The remaining real integral has area pi before division by two pi. The switch therefore gives one half. Watch the symmetric area on screen.

Apply this switch to every weight. Below thirteen we keep everything; at thirteen we keep half; above it we keep nothing. The result is the midpoint of the jump, called psi nought. Away from jumps it equals ordinary psi. This is the counting function represented by our integral.

But F also equals minus zeta prime over zeta. Move the integration line left, collecting the residues of the singularities between the lines. We are evaluating the same integral in a second way. The full limiting argument requires convergence estimates; the picture shows where the contributions come from.

At one, zeta has a simple pole. Locally it behaves like one over s minus one times a nonvanishing factor. Our negative logarithmic derivative therefore has singular part positive one over s minus one. The remaining factor, x to the s over s, evaluated at one gives x. There is our straight-line trend.

At a nontrivial zero rho, we already derived the singular part minus m over s minus rho. Evaluate the remaining factor at rho and multiply: minus m times x to the rho over rho. Sum these contributions, listing repeated zeros according to multiplicity.

Two smaller corrections come from the factor one over s at zero and the trivial zeros at negative even integers. The first is minus log two pi. The others form a familiar logarithmic series: one over two x squared, plus one over four x to the fourth, and so on.

Now assemble the explicit formula. The weighted staircase equals the straight-line trend, corrected by the nontrivial zeros and those two smaller terms. The infinite zero sum is taken in symmetric height order. Let us isolate one pair of zeros and see why its correction looks like a wave.
<!-- narration:end -->

## d19 — What a zero sounds like in a picture

<!-- narration:start -->
Take the first zero above the real axis. Its horizontal coordinate beta is one half; its vertical coordinate gamma is about fourteen point one three. Its reflected partner has the opposite imaginary coordinate.

Start with x raised to rho. Write it as an exponential of rho times log x. The real part of rho produces a length x to the beta. The imaginary part produces a rotation through gamma times log x. Watch the arrow grow and turn.

The actual correction is minus x to the rho over rho. Multiplying by minus one over rho rescales the arrow by one over the magnitude of rho and rotates it through a fixed angle. Its turning rate is unchanged.

The reflected zero produces the conjugate arrow. Their horizontal components agree and their vertical components cancel. Slide the second arrow to the tip of the first. Their sum lies entirely on the real axis, twice the real component of the original correction.

Let the signed real length leave a trace as x grows. It produces a wave. Against log x, the angle increases at a constant rate, determined by gamma. The envelope is two times x to the beta divided by the magnitude of rho. Gamma controls the rhythm; beta controls the envelope's growth.

On an ordinary x axis the spacing is uneven because log x grows more slowly. Each pair produces a real correction, calculated from its zero rather than fitted to primes. Now let us add them.
<!-- narration:end -->

## d20 — The opening picture returns

<!-- narration:start -->
Here is the exact staircase from prime powers, and here is the smooth baseline from the explicit formula, including the two smaller corrections. No nontrivial zeros have been used yet.

Add the first pair. Where its wave is positive, lift the curve; where negative, lower it. Watch individual points move by exactly those amounts, then the whole curve. Some of the staircase's shape begins to appear.

Add four more pairs, then continue until we have twenty. Each new wave adds to the previous result. Many transitions sharpen, although the approximation need not improve at every point.

Zoom in on thirteen. The staircase jumps by log thirteen. Our integration switch selects the midpoint of that jump. A finite sum of smooth waves cannot jump vertically, but it can turn sharply near thirteen and may overshoot.

Now use fifty pairs. The frequencies and amplitudes come entirely from the zeros. As the symmetric height cutoff increases without bound, the formula converges to the midpoint at jumps and the staircase elsewhere. Our finite picture is still an approximation.

This is the opening mystery resolved: elementary arithmetic built the jumps, complex zeros built the waves, and the explicit formula connects them. What changes if every zero lies on the middle line?
<!-- narration:end -->

## d21 — Why one half matters

<!-- narration:start -->
Beta controls the envelope of each correction. If beta is one half, its growth is proportional to the square root of x. The envelope bounds the wave; the wave itself oscillates within it.

Imagine a hypothetical zero at three quarters instead. Its reflected partners would also have to exist. Ignoring fixed constants for this growth comparison, its pair's envelope grows like x to the three quarters instead of the square root of x.

At one, both powers equal one. At a hundred, they become ten and about thirty-two. At ten thousand, they become a hundred and a thousand. The difference grows with scale.

But the actual deviation is the whole staircase minus x. Infinitely many corrections can reinforce or cancel each other. A bound on one wave is not a bound on their sum. We need a theorem.

The Riemann hypothesis is equivalent to saying that for every positive epsilon, the absolute deviation eventually stays below a constant times x to the power one half plus epsilon. Epsilon may be arbitrarily small, though the constant and starting point can depend on it. Big O is shorthand for that eventual bound.

A sharper classical bound under the hypothesis uses square root of x times log squared x. The remarkable thing is that the location of complex zeros controls how far the prime-power staircase can wander from its average. It does not predict the next prime. It constrains their distribution as a whole.
<!-- narration:end -->

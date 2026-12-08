# Chapter 4: The Hidden Rhythm — editorial revision V3

Editorial revision V3 — review candidate. Shortened at owner request to 2,500–2,800 spoken words; retains all 48 visual cues and essential derivations. Not active for rendering.

## d16 — A different way to count primes

<!-- narration:start -->
Return to our prime counter. At two the count becomes one, at three it becomes two, at four nothing happens, and at five it becomes three.

Imagine a second counter. Instead of one, give each prime a score equal to its natural logarithm. For two that is about zero point six nine, for three about one point one zero, and for five about one point six one. Draw bars of those lengths.

But there is one more rule. At four, we can recognise two multiplied by two. At eight, we recognise two multiplied by two multiplied by two. Give each of these numbers another copy of the score we assigned to two. At nine, which is three multiplied by three, give another copy of the score of three. Notice that the bar at eight is not three times as tall as the bar at two. It is the same height.

What about six? It is made from two different primes. Our rule asks for a power of one prime, so six receives nothing. One receives nothing either. A number's score is called its weight. We can collect this whole rule into a little function, called capital lambda. If the number is a positive power of a prime, its weight is the logarithm of that prime. Otherwise its weight is zero.

Now accumulate the weights. At two, go up by log two. At three, add log three. At four, add another log two. At six, carry the previous height forward. Each bar becomes a jump in our staircase.

We call the accumulated height Chebyshev's psi function. Lambda measures one jump; psi measures the total height. Zoom out and the staircase approaches the line y equals x in relative terms. Why choose these peculiar weights? They are hiding in Euler's product.
<!-- narration:end -->

## d17 — How the weights emerge

<!-- narration:start -->
Here is Euler's product again. Multiplying its prime factors generated all the integers. To separate those factors, take a logarithm. Logarithm turns multiplication into addition, just as log of two times three equals log two plus log three.

Focus on the factor for two. It is the reciprocal of one minus two to the power minus s. Taking the logarithm of a reciprocal introduces a minus sign. Put the other primes aside for a moment.

What we need next is a way of measuring change. Look at the graph of one over two to the power s. At s equal to two, its height is a quarter. If we increase s slightly, the height goes down. A derivative measures that instantaneous change per unit change in the input. One over two to the s is the same as the exponential of minus s times log two. The derivative of an exponential is the exponential itself, multiplied by the rate of change of its exponent. So the derivative here is minus log two times the original function.

One more rule is needed. The derivative of the logarithm of a positive function u is its derivative divided by u. Think of it as measuring change relative to the current height. A rise of one means something different at two than at a thousand.

Inside the logarithm of our prime factor is one minus two to the minus s. Its derivative is positive log two times two to the minus s, because subtracting a decreasing function changes the sign. Divide this by the original expression, and keep the minus sign from taking the logarithm of the reciprocal. This is the derivative of the logarithm of the factor for two. Now multiply both the top and the bottom of the fraction by two to the s. The powers in the numerator cancel, and the denominator becomes two to the s minus one.

Every prime contributes a fraction of this form. Add them together and reverse the overall sign to make the coefficients positive. The derivative of log zeta is zeta prime divided by zeta. Call the negative of that ratio F of s. We have two expressions for the same function.

Look at the fraction for two. Divide top and bottom by two to the s. The geometric series we met earlier expands this into log two times a row: one over two to the s, one over four to the s, one over eight to the s, and so on.

Add the rows for all primes. The coefficients at two, four and eight are all log two. There is no term for six. These are exactly our staircase weights. The logarithms came from differentiation, and the prime powers came from geometric expansion. F is a series containing every weight divided by its index raised to s.

But F also divides by zeta, which can vanish. Try a simpler function first: s minus three. It vanishes at three, its derivative is one, and minus its derivative divided by itself is minus one over s minus three.

Now square the function. At three it still vanishes, but this time there are two identical factors of s minus three. Its derivative is two times s minus three. Put that over the original square and cancel one copy. What remains is minus two divided by s minus three. If we use m copies instead of two, the same cancellation leaves minus m divided by s minus three. The number m counts how many times the zero is repeated. Mathematicians call that its multiplicity.

A zero of zeta behaves locally like this, except its location is usually complex. Call that location rho. Near it, zeta can be written as s minus rho to the power m, multiplied by a smooth analytic factor that is not zero there. Taking the logarithmic derivative separates the two factors. The extra factor contributes a regular term; the repeated zero contributes minus m over s minus rho. The entire fraction therefore has a singular part whose coefficient remembers the multiplicity of the zero. On one side of our new function are the prime-power weights. On the other are these singularities at the zeros. We have found the bridge. Now we need a way to cross it.
<!-- narration:end -->

## d18 — A formula that turns zeros into corrections

<!-- narration:start -->
We have stored the weights, but how do we count only those below thirteen? We need a switch that keeps weights below our chosen number, discards those above it, and keeps half the weight exactly at the boundary.

Multiply the series by x to the s. Each term now contains x over n raised to s. At x equal to thirteen, the ratio for eight is greater than one, and the ratio for sixteen is smaller than one. Our switch only needs to distinguish those two cases.

Consider a positive ratio q. Complex integration provides a switch by integrating q to the s divided by s along a vertical line to the right of zero, with a normalising factor of one over two pi i. To see why, first look at a circle around a singularity.

Suppose we walk counterclockwise around a small circle centred at a point a. At each position, draw the vector from a to s. Its length is the radius. If we move a tiny distance around the circle, the displacement is at a right angle to that vector. Now divide the displacement by s minus a. The radius cancels, and the changing angle turns into the same imaginary direction every time. After one complete turn, the integral of one over s minus a is two pi i.

Divide by two pi i and the result is one. If the numerator were a constant A, the result would be A. Analytic parts contribute zero around a closed path. For a smooth analytic numerator, only its value at the singular point survives. This is the idea behind the residue theorem.

Return to the ratio q. If q is greater than one, q to the s becomes small when the real part of s goes far to the left. So we close our integration path on the left. This encloses zero. The smooth numerator q to the s has value one at zero. The normalised integral therefore approaches one. If q is less than one, the decay is in the opposite direction. We close the path on the right, where there is no enclosed singularity, and the integral approaches zero. The extra sides disappear in the appropriate limit. The pictures are a guide to that limiting argument, rather than a proof of all the estimates involved.

There is one boundary case. If the ratio is one, the exponential disappears and we are integrating just one over s. On a vertical line, write s as c plus i times t. The imaginary parts from positive and negative t cancel. The remaining real contribution, after normalising, is the integral of c over c squared plus t squared, divided by two pi. The area over the whole real line is pi, so the switch gives one half. This is exactly the half-weight rule we need at a jump.

Apply this switch to every weight. Below thirteen we keep everything, at thirteen we keep half of log thirteen, and above thirteen we keep nothing. The result is the midpoint of the staircase at thirteen, called psi nought. Away from jumps it equals ordinary psi.

But F has another description, using zeta. Evaluate the same integral by moving the vertical line left. Each enclosed singularity contributes its residue, just as in our circle example. The positions of the zeros now matter.

First consider the pole of zeta at one, which we encountered at the boundary of the original series. Near one, zeta looks like one over s minus one times a factor which stays nonzero. Its logarithmic derivative has a singular term minus one over s minus one, so our extra minus sign makes it positive. Multiply by x to the s divided by s and evaluate the smooth factor at one. The contribution is simply x. There is our straight-line trend.

Next consider a nontrivial zero at rho. We derived its singular part a moment ago: minus m over s minus rho. The smooth factor now takes the value x to the rho divided by rho. Multiplying gives minus m times x to the rho divided by rho. Each zero contributes a correction, and repeated zeros contribute according to their multiplicity. We can write the sum by listing every zero with its multiplicity, so we no longer need to write m separately.

Two smaller corrections remain. The factor one over s creates a singularity at zero, even though zeta is not zero there. Its contribution is the value of minus zeta prime over zeta at zero, which is minus log two pi. The trivial zeros at minus two, minus four and so on give positive terms: one over two x squared, one over four x to the fourth, and the rest. Their sum is minus one half times the logarithm of one minus x to the minus two.

Put everything together: the weighted staircase equals the straight-line trend, corrected by the nontrivial zeros and two smaller terms. This is the explicit formula. The rigorous theorem justifies the integration limits and orders the zeros symmetrically by imaginary height. We have explained the mechanism, not every convergence estimate. Now look at one correction.
<!-- narration:end -->

## d19 — What a zero sounds like in a picture

<!-- narration:start -->
Take the first zero above the real axis. Its horizontal coordinate beta is one half, and its vertical coordinate gamma is about fourteen point one three. Its conjugate below the axis has the opposite imaginary coordinate.

Before adding the fraction from the explicit formula, look at x raised to rho. Write x to the rho as an exponential of rho times the natural logarithm of x. Split the real and imaginary parts. The real part becomes x to the beta. The imaginary part becomes a rotation through an angle gamma times log x. Imagine an arrow whose length grows and whose angle turns as we move along x.

The contribution we actually need is minus x to the rho divided by rho. Multiplying by the fixed complex number minus one over rho does two things: it rescales the length by one over the magnitude of rho, and rotates the arrow by a fixed angle. That is all. It does not change the rate at which the arrow turns when x changes. The arrow now represents precisely the term in the explicit formula.

Draw the conjugate contribution. Its horizontal component is identical, and its vertical component is opposite. Slide it to the tip of the first arrow. Their sum lies on the real axis, twice the real component of the original correction.

Let that real arrow leave a trace as x grows. Sometimes it points to the right, sometimes to the left. A plot of its signed length produces a wave. If we use log x as our horizontal coordinate, the turning angle increases at a constant rate. A higher zero turns faster. The wave's maximum size at a given x is controlled by its envelope, two times x to the beta divided by the magnitude of rho. Its height in the zero diagram sets the frequency, while its horizontal position sets the rate of growth of that envelope.

On an ordinary x axis, the waves are not evenly spaced because the logarithm changes more slowly. Each pair nevertheless gives a real correction calculated from its zero. Let us add them together.
<!-- narration:end -->

## d20 — The opening picture returns

<!-- narration:start -->
Here is the staircase calculated independently from prime powers. Here is the almost straight baseline from the explicit formula, including its two smaller corrections. No nontrivial zeros have been used yet.

Add the first pair. Where its wave is positive, move the baseline upwards. Where negative, move it downwards. Watch individual points move by those exact amounts, then the whole curve. It begins to bend towards the staircase.

Add four more pairs, then continue until there are twenty. The new waves add to the previous result. Many transitions become sharper, although adding waves need not improve the approximation at every point.

Look near thirteen. The staircase jumps by log thirteen. Our integration switch selects the midpoint between the two heights. A finite sum of smooth waves cannot jump vertically, but it can turn rapidly near the midpoint and may overshoot.

Now use fifty pairs. The details become clearer. In the symmetric-height limit, counting multiplicities, the explicit formula equals the midpoint at jumps and the staircase elsewhere. We have not fitted any frequencies to the primes.

This is the opening picture again. Arithmetic produced the jumps, complex zeros produced the waves, and the explicit formula connects them. What changes if every zero lies on the middle line?
<!-- narration:end -->

## d21 — Why one half matters

<!-- narration:start -->
Gamma determines the rhythm of a correction. Beta determines its envelope's growth. When beta equals one half, the envelope grows like the square root of x, multiplied by a fixed constant. This is a limit on one correction, not the whole staircase error.

Imagine a hypothetical zero at real part three quarters, with its required reflected partners. Compare only the growth powers, ignoring their fixed constants: square root of x versus x to the three quarters.

At one both powers equal one. At a hundred they are ten and about thirty-two. At ten thousand they are a hundred and a thousand. The ratio keeps increasing. Moving the zero changes the growth rate.

Return to the staircase and subtract the straight-line trend. We want to control this deviation. Infinitely many waves can reinforce or cancel each other, so a bound on one wave does not automatically bound their sum.

Here is the remarkable theorem. The Riemann hypothesis is equivalent to saying that, for every positive epsilon, the absolute deviation eventually stays below some fixed constant times x to the power one half plus epsilon. Epsilon can be as small as we like, although the constant and the point beyond which the bound holds may depend on it. If we choose epsilon to be zero point zero one, for example, the allowed growth is like x to the power zero point five one, up to that constant. The notation big O is just shorthand for this kind of eventual bound.

A sharper classical bound under the hypothesis uses square root of x times log squared x. The essential point is that the location of complex zeros controls how far the prime-power staircase can wander from its average. It does not predict the next prime. It constrains the distribution as a whole.
<!-- narration:end -->

# Chapter 4: The Hidden Rhythm — editorial revision V2

Editorial revision V2 — review candidate. Not yet active for narration generation or Manim rendering. Existing chapter 4 playback was rejected by the owner for insufficient explanation; Chapters 1–3 remain unchanged.

## d16 — A different way to count primes

<!-- narration:start -->
At the end of our last chapter, we had a picture of the zeros of zeta and a rather mysterious wave. We still have not explained why the two belong in the same picture. To do that, let us go back to something we already know how to do: counting primes. Imagine walking along the numbers again with our little counter. At two the counter becomes one. At three it becomes two. At four nothing happens. At five it becomes three.

Now imagine a second counter. Instead of giving every prime a score of one, let us give it a score equal to its natural logarithm. The natural logarithm of two is about zero point six nine. For three it is about one point one zero, and for five it is about one point six one. These are just lengths for the moment. Draw a little bar of each length above the corresponding prime.

But there is one more rule. At four, we can recognise two multiplied by two. At eight, we recognise two multiplied by two multiplied by two. Give each of these numbers another copy of the score we assigned to two. At nine, which is three multiplied by three, give another copy of the score of three. Notice that the bar at eight is not three times as tall as the bar at two. It is the same height.

What about six? It is made from two different primes. Our rule asks for a power of one prime, so six receives nothing. One receives nothing either. A number's score is called its weight. We can collect this whole rule into a little function, called capital lambda. If the number is a positive power of a prime, its weight is the logarithm of that prime. Otherwise its weight is zero.

Now let us actually use the weights. Start from zero. At two, go up by log two. At three, add log three to that height. At four, add another log two. At six, carry the previous height forward without changing it. The individual bars are being turned into the individual jumps of a staircase. When we arrive at eight, the height is the sum of all the scores we have collected up to that point.

We call the resulting height Chebyshev's psi function. The little lambda tells us the size of one jump; psi tells us the total height. When we zoom out, this weighted staircase has an especially simple average trend: its height approaches x in relative terms. The weights have not destroyed the prime information. The locations and sizes of the jumps still tell us where the prime powers occur. But why would anyone choose these particular weights? We are going to find them hiding in the product formula from Chapter Two.
<!-- narration:end -->

## d17 — How the weights emerge

<!-- narration:start -->
Here is Euler's product again. Remember the factor for two, then the factor for three, then the factor for five. Multiplying them generated all the integers. This time we want to pull their contributions apart rather than multiply them together. There is a familiar operation that turns multiplication into addition. The logarithm of two times three is the logarithm of two plus the logarithm of three. We can apply the same idea to the product.

Focus on the factor for two. It is the reciprocal of one minus two to the power minus s. Taking a logarithm of a reciprocal introduces a minus sign. So the logarithm of this factor becomes minus the logarithm of one minus two to the power minus s. The other primes have exactly the same structure. For a moment, put them to one side.

What we need next is a way of measuring change. Look at the graph of one over two to the power s. At s equal to two, its height is a quarter. If we increase s slightly, the height goes down. A derivative measures that instantaneous change per unit change in the input. One over two to the s is the same as the exponential of minus s times log two. The derivative of an exponential is the exponential itself, multiplied by the rate of change of its exponent. So the derivative here is minus log two times the original function.

There is another useful derivative rule. If the height of a positive curve is u, the derivative of its logarithm is the derivative of u divided by u. This measures the change relative to the current height. A rise of one is quite different when the starting height is two than when it is a thousand. That is why this particular ratio is useful. We can now combine these two rules, one piece at a time.

Inside the logarithm of our prime factor is one minus two to the minus s. Its derivative is positive log two times two to the minus s, because subtracting a decreasing function changes the sign. Divide this by the original expression, and keep the minus sign from taking the logarithm of the reciprocal. This is the derivative of the logarithm of the factor for two. Now multiply both the top and the bottom of the fraction by two to the s. The powers in the numerator cancel, and the denominator becomes two to the s minus one.

Every prime contributes the same kind of fraction. When we differentiate the logarithm of the whole product, the result is the sum of those fractions with minus signs. Let us reverse the overall sign so our coefficients will be positive. The derivative of log zeta is zeta prime divided by zeta. So our new object, which we can call F of s for now, is minus zeta prime divided by zeta. On the other side of the equation are the fractions from all the primes.

We have not yet explained why the weights were logarithms of primes. Look again at the fraction for two. Divide its numerator and denominator by two to the s. We get log two times a geometric expression. We already know how to expand that expression. The result is log two times a row containing one over two to the s, one over four to the s, one over eight to the s, and so on. Each entry has exactly the same log two in front of it.

If we add those rows, the coefficient above the denominator two to the s is log two. The one above four to the s is also log two. There is no term for six at all, so its coefficient is zero. This is the rule we used in our second counter. The logarithms appeared because we differentiated exponentials; the prime powers appeared because we expanded geometric series. It is not a coincidence. The entire sum is a list of our weights, with each weight divided by its index raised to s.

We have found a way to store every jump of our staircase in a single function. But something else is hiding in the fraction minus zeta prime divided by zeta. If zeta becomes zero, we are dividing by a number that is getting smaller and smaller. To see exactly what happens, forget zeta for a moment and try a simpler function. Let it be s minus three. It vanishes at three, its derivative is one, and minus its derivative divided by itself is minus one over s minus three.

Now square the function. At three it still vanishes, but this time there are two identical factors of s minus three. Its derivative is two times s minus three. Put that over the original square and cancel one copy. What remains is minus two divided by s minus three. If we use m copies instead of two, the same cancellation leaves minus m divided by s minus three. The number m counts how many times the zero is repeated. Mathematicians call that its multiplicity.

A zero of zeta behaves locally like this, except its location is usually complex. Call that location rho. Near it, zeta can be written as s minus rho to the power m, multiplied by a smooth analytic factor that is not zero there. Taking the logarithmic derivative separates the two factors. The extra factor contributes a regular term; the repeated zero contributes minus m over s minus rho. The entire fraction therefore has a singular part whose coefficient remembers the multiplicity of the zero. On one side of our new function are the prime-power weights. On the other are these singularities at the zeros. We have found the bridge. Now we need a way to cross it.
<!-- narration:end -->

## d18 — A formula that turns zeros into corrections

<!-- narration:start -->
We have a function containing all the weights. But it is not yet a counter. Look at its series. The weight at two is divided by two to the s. The weight at three is divided by three to the s. The later weights are still there, even if we only want to count up to thirteen. We need a mathematical switch that takes a term's weight if its index is less than thirteen and throws it away if its index is greater.

One surprisingly useful first step is to multiply the whole series by thirteen to the s. A term with index eight now contains thirteen over eight raised to the power s. A term with index sixteen contains thirteen over sixteen to the s. The first base is greater than one; the second is smaller than one. In general we have changed each denominator into a ratio, x divided by n. If we could build a switch that distinguishes a ratio above one from a ratio below one, we could count the weights.

Here is how complex numbers make that possible. Take a single positive ratio, call it q, and think of q to the s divided by s. In the complex plane it has a singularity at zero. Everywhere else it is well behaved. If we integrate along a vertical line to the right of zero, we are adding contributions for complex inputs whose imaginary parts run from negative to positive. There is a normalising factor, one over two pi i. Let us first understand what happens when an integration path encloses that singularity.

Suppose we walk counterclockwise around a small circle centred at a point a. At each position, draw the vector from a to s. Its length is the radius. If we move a tiny distance around the circle, the displacement is at a right angle to that vector. Now divide the displacement by s minus a. The radius cancels, and the changing angle turns into the same imaginary direction every time. After one complete turn, the integral of one over s minus a is two pi i.

That is the reason for the strange normalising factor. Divide by two pi i and one enclosed simple singularity contributes one. If the numerator had a constant A, it would contribute A. Smooth analytic parts contribute zero around a closed path. More generally, if the singular expression has a smooth numerator, only its value at the singular point matters. The rest becomes a regular term. This is the essential idea behind the residue theorem: a closed path can detect the coefficients of these singular pieces.

Return to the ratio q. If q is greater than one, q to the s becomes small when the real part of s goes far to the left. So we close our integration path on the left. This encloses zero. The smooth numerator q to the s has value one at zero. The normalised integral therefore approaches one. If q is less than one, the decay is in the opposite direction. We close the path on the right, where there is no enclosed singularity, and the integral approaches zero. The extra sides disappear in the appropriate limit. The pictures are a guide to that limiting argument, rather than a proof of all the estimates involved.

There is one boundary case. If the ratio is one, the exponential disappears and we are integrating just one over s. On a vertical line, write s as c plus i times t. The imaginary parts from positive and negative t cancel. The remaining real contribution, after normalising, is the integral of c over c squared plus t squared, divided by two pi. The area over the whole real line is pi, so the switch gives one half. This is exactly the half-weight rule we need at a jump.

Now apply the switch to every term in our weighted series. The weights at two, three, four and all other indices below thirteen survive. The weight at thirteen survives halfway. The weights after thirteen disappear. The result is the midpoint of the staircase at thirteen. We call this version psi nought. For a point where the staircase does not jump, it is just the ordinary psi value. This is why the integral of F of s times x to the s divided by s gives the counter we wanted.

But remember that F has another description, using zeta. The same integral can be evaluated from the singularities of that expression. Imagine moving the integration line to the left. In the region between the old and new lines there are points where the integrand is singular. Their contributions must be included, just like the little circle we studied. This is a different way of evaluating the very same integral. The positions of the zeros now matter.

First consider the pole of zeta at one, which we encountered at the boundary of the original series. Near one, zeta looks like one over s minus one times a factor which stays nonzero. Its logarithmic derivative has a singular term minus one over s minus one, so our extra minus sign makes it positive. Multiply by x to the s divided by s and evaluate the smooth factor at one. The contribution is simply x. There is our straight-line trend.

Next consider a nontrivial zero at rho. We derived its singular part a moment ago: minus m over s minus rho. The smooth factor now takes the value x to the rho divided by rho. Multiplying gives minus m times x to the rho divided by rho. Each zero contributes a correction, and repeated zeros contribute according to their multiplicity. We can write the sum by listing every zero with its multiplicity, so we no longer need to write m separately.

Two smaller corrections remain. The factor one over s creates a singularity at zero, even though zeta is not zero there. Its contribution is the value of minus zeta prime over zeta at zero, which is minus log two pi. The trivial zeros at minus two, minus four and so on give positive terms: one over two x squared, one over four x to the fourth, and the rest. Their sum is minus one half times the logarithm of one minus x to the minus two.

Put these pieces together. We have a staircase on the left, its straight-line average on the right, then corrections from all the nontrivial zeros and the two small terms. This is the explicit formula. The rigorous theorem tells us how to take the infinite sum in symmetric order of imaginary height and justifies the contour limits. Our pictures explain where the pieces come from, not all the technical convergence estimates. What we want to do now is look at just one of these corrections and find out why it looks like a wave.
<!-- narration:end -->

## d19 — What a zero sounds like in a picture

<!-- narration:start -->
Take the first zero above the real axis. Its horizontal coordinate is one half and its vertical coordinate is about fourteen point one three. Call the horizontal coordinate beta, and the vertical one gamma. There is a reflected zero below the real axis. Its horizontal coordinate is unchanged and its imaginary coordinate has the opposite sign. We want to see what the correction from these two points actually does as x increases.

Before adding the fraction from the explicit formula, look at x raised to rho. Write x to the rho as an exponential of rho times the natural logarithm of x. Split the real and imaginary parts. The real part becomes x to the beta. The imaginary part becomes a rotation through an angle gamma times log x. Imagine an arrow whose length grows and whose angle turns as we move along x.

The contribution we actually need is minus x to the rho divided by rho. Multiplying by the fixed complex number minus one over rho does two things: it rescales the length by one over the magnitude of rho, and rotates the arrow by a fixed angle. That is all. It does not change the rate at which the arrow turns when x changes. The arrow now represents precisely the term in the explicit formula.

Now draw the contribution from the reflected zero. Because x is a positive real number, this second arrow is the mirror image of the first across the real axis. At any given moment their horizontal components are equal, and their vertical components are opposite. Slide the second arrow to the tip of the first without rotating it. The combined arrow lands on the real axis. We have obtained twice the real component of the original correction.

Let that real arrow leave a trace as x grows. Sometimes it points to the right, sometimes to the left. A plot of its signed length produces a wave. If we use log x as our horizontal coordinate, the turning angle increases at a constant rate. A higher zero turns faster. The wave's maximum size at a given x is controlled by its envelope, two times x to the beta divided by the magnitude of rho. Its height in the zero diagram sets the frequency, while its horizontal position sets the rate of growth of that envelope.

On an ordinary x axis, the waves are not evenly spaced, because the logarithm changes more slowly as x increases. But each pair gives a real correction. And each correction has been calculated from its zero, not chosen to fit a picture of primes. We can finally do the experiment we began with: add them together.
<!-- narration:end -->

## d20 — The opening picture returns

<!-- narration:start -->
Here is our original staircase, constructed independently from primes and prime powers. Here is the almost straight curve from the explicit formula, including the two smaller corrections. At this stage we have used no nontrivial zeros. The difference between the two pictures is the information we want to recover.

Bring in the first pair of zeros. The wave we just built tells us how much to add at each position. Where the wave is positive, the curve moves upwards. Where it is negative, it moves downwards. Watch a few individual points move by exactly those amounts. Then let all the points move together. The curve has begun to bend towards the shape we want, though it still misses many details.

Now add the next four pairs. These new waves contribute their own changes, not replacements for the first wave. We are adding to the previous result. Repeat the process until there are twenty pairs. At many of the steps, the curve starts to turn more sharply. Some parts can get worse temporarily, because adding oscillations does not guarantee that the error decreases at every point.

Look closely at thirteen. It is a prime, so the staircase jumps by log thirteen. Just before thirteen, we have one height. Just after thirteen, we have another. At thirteen itself, our integration rule chooses the halfway point. A finite sum of smooth waves cannot jump vertically like this staircase, but it can make a rapidly changing curve that passes near the midpoint. It may also overshoot on either side.

Let us use fifty pairs now. We still have only a finite approximation, but notice the small details appearing close to the places where the weighted staircase jumps. In the mathematical formula, the zeros are included up to increasing imaginary heights, counting multiplicity and including the reflected partners. In that limit the result equals the midpoint at a jump and the staircase value elsewhere. We have not fitted a single frequency to the primes.

We can now understand what we were seeing at the start of the documentary. The jumps were built using elementary arithmetic. The waves came from complex zeros. And the explicit formula says that these are two ways of describing the same information. There is still one final question. What does it change if those zeros all lie on the middle line?
<!-- narration:end -->

## d21 — Why one half matters

<!-- narration:start -->
Remember the two parts of a zero. Gamma determines the rhythm of its oscillation. Beta determines how quickly its envelope can grow. When beta equals one half, the power of x in the envelope is the square root of x. That does not mean the wave always has that height. It is a moving upper and lower limit for this particular correction.

Imagine a different possibility, just as a thought experiment. Move the horizontal coordinate from one half to three quarters, keeping the imaginary height fixed. A hypothetical zero there would require reflected partners, so we mark the whole hypothetical quartet. For the moment we compare only the power of x that would occur in a single pair's envelope, ignoring its fixed constant. Compare square root of x with x to the three quarters.

At x equal to one, both of these power functions have value one. At x equal to a hundred, the square root becomes ten, whereas the other power becomes about thirty-two. At x equal to ten thousand, the first is a hundred and the second is a thousand. The ratio keeps increasing as we move to larger values. The difference is not a small shift in the position of a dot. It changes the rate at which a contribution can grow.

Now return to the whole staircase. The deviation is the height of the staircase minus the straight-line trend. We want to know how large that deviation can become. The waves are added together, so we cannot simply point at one envelope and declare the answer. There are infinitely many corrections, and they may reinforce or cancel one another. Controlling the entire sum requires a theorem, not just this picture.

Here is the remarkable theorem. The Riemann hypothesis is equivalent to saying that, for every positive epsilon, the absolute deviation eventually stays below some fixed constant times x to the power one half plus epsilon. Epsilon can be as small as we like, although the constant and the point beyond which the bound holds may depend on it. If we choose epsilon to be zero point zero one, for example, the allowed growth is like x to the power zero point five one, up to that constant. The notation big O is just shorthand for this kind of eventual bound.

There is also a classical, more precise bound under the same hypothesis, involving the square root of x times the square of log x. The details are for another journey. What matters here is that a geometric statement about where zeros lie becomes a statement about how far the prime-power staircase can wander from its average. It does not tell us the next prime. It tells us something about the distribution as a whole. And that is why mathematicians cared so deeply about the line we drew in the complex plane.
<!-- narration:end -->

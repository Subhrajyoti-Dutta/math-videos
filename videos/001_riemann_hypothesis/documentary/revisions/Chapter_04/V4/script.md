# Chapter 4: The Hidden Rhythm — V4

Editorial V4 — pop-science narrative, owner review candidate; not active for rendering.

## d16 — A different way to count primes

<!-- narration:start -->
What if the primes had a secret rhythm, and we had been listening to them the wrong way? Our original counter is perfectly sensible. Two, three, five: each prime adds one. Four adds nothing. But try changing the rules.

Instead of counting each prime as one, give it a little bar whose length is its natural logarithm. Two gets about zero point six nine. Three gets one point one zero. Five gets one point six one. So far, this looks like a rather arbitrary game.

Here is the strange part. Four gets a copy of the bar at two. So does eight. Nine gets a copy of the bar at three. Why? Four is two squared, eight is two cubed, and nine is three squared. We are giving each prime a kind of echo at every power of itself. The echo at eight is exactly as tall as the original bar at two.

Six, on the other hand, is two times three. It is not a power of a single prime, so it gets silence. So does one. Mathematicians call these scores the von Mangoldt function, capital lambda. At a prime power, it is the logarithm of the underlying prime. Everywhere else it is zero.

Now watch what happens when we stack these bars instead of leaving them separate. At two we climb by log two. At three we climb by log three. At four we climb by log two again. At six we walk horizontally. The bars have become a staircase.

This staircase has a name, Chebyshev's psi function. Zoom out and something rather beautiful happens. Its height, relative to x, approaches one. All that irregular arithmetic follows a remarkably simple trend. But why those logarithms? Why those echoes? It turns out we did not have to invent the rules at all. They were already inside Euler's product.
<!-- narration:end -->

## d17 — How the weights emerge

<!-- narration:start -->
Remember this machine from Chapter Two? Euler's product multiplied prime factors together and somehow produced every integer. Now we want to run a different experiment on it. A logarithm turns multiplication into addition. Log of two times three becomes log two plus log three. Suddenly we can examine each prime's contribution separately.

Let us put the entire universe of primes aside and keep just two. Its factor is one over one minus two to the minus s. Taking the logarithm of a reciprocal flips the sign. We now have minus log of one minus two to the minus s.

The next move is the one that makes the logarithms of primes appear. Look at the curve two to the minus s. At s equal to two, its height is a quarter. Tilt a line until it follows the curve at that point. Its slope is the derivative. To calculate it, rewrite the power as an exponential of minus s times log two. An exponential's derivative is itself times the derivative of its exponent. And there it is: minus log two, multiplying the original curve.

We need one more small trick. The derivative of log u is u prime divided by u. Think about a rise of one unit. If you started at two, that is enormous compared with starting at a thousand. Dividing by the original height measures relative change.

Watch the signs carefully. Inside our logarithm is one minus two to the minus s. The derivative of the constant one is zero. Subtract the negative derivative we just found, and we get positive log two times two to the minus s. Divide by the original inner expression and keep the minus sign outside. Now multiply top and bottom by two to the s. The powers cancel upstairs, leaving minus log two over two to the s minus one.

The other primes do exactly the same thing. Add their fractions and flip the overall sign so the coefficients are positive. Call the resulting function F. It is minus zeta prime divided by zeta. On the other side is a sum of fractions, one for each prime.

Now comes the payoff. Take the fraction for two and divide top and bottom by two to the s. Recognise our old geometric series? Expand it. Out come one over two to the s, one over four to the s, one over eight to the s, all carrying the same log two.

Do the same for three and five, then arrange the terms by their denominators. Look at the coefficients. Two, four, eight: log two. Six: nothing. It is exactly our peculiar game from a moment ago. Differentiation produced the logarithms; geometric expansion produced the echoes. F contains every single weight of our staircase.

But there is a second secret inside F. Its denominator is zeta, and we spent the last chapter finding places where zeta vanishes. What happens when we divide by something approaching zero? Try s minus three. Its derivative is one, so the negative logarithmic derivative is minus one over s minus three.

Square the original function. Its zero is still at three, but now there are two copies of the same factor. Differentiate: two times s minus three. Divide by the square and cancel one copy. What survives is minus two over s minus three. With m copies, the numerator becomes minus m. That number tells us how many times the zero is repeated, its multiplicity.

A zeta zero at rho behaves locally in exactly this way. Write zeta as s minus rho to the power m, times an analytic factor g that does not vanish there. The product rule gives two terms. Divide by zeta and cancel the common factors. One term stays regular; the other is minus m over s minus rho. Think about what we have found. The very same function that encodes our prime weights develops singularities precisely at zeta's zeros. Can we use those singularities to recover the staircase?
<!-- narration:end -->

## d18 — A formula that turns zeros into corrections

<!-- narration:start -->
Imagine asking our function a question: how much weight have we collected by thirteen? It contains infinitely many weights, so we need a way to let the early ones through and stop the rest. A mathematical gate.

Multiply the series by x to the s. Now each term contains the ratio x over n raised to s. At thirteen, the ratio for eight is greater than one; the ratio for sixteen is smaller. We have turned the counting problem into a test of whether a number is bigger or smaller than one.

Here is where the complex plane earns its keep. Call the ratio q. We will integrate q to the s divided by s up a vertical line to the right of zero, then divide by two pi i. That sounds mysterious. But the key is a tiny circle.

Walk once counterclockwise around a point a. Draw the radius vector from a to your position s. Your tiny displacement is perpendicular to it. Divide the displacement by that radius as a complex number. The length cancels, and the direction becomes the same imaginary direction at every point. All those tiny changes of angle add up to one full turn. The integral of one over s minus a is two pi i.

So dividing by two pi i gives one. Put a constant A in the numerator and you get A instead. Analytic terms contribute zero around a closed path. Even with an analytic numerator, only its value at the singular point matters. This is the residue theorem's remarkable trick: a whole journey around a point can extract a single coefficient.

Back to our gate. If q exceeds one, q to the s shrinks as we travel left. Close the path on that side. Zero is trapped inside, and the numerator at zero is one. The normalised integral approaches one. If q is smaller than one, the decay is to the right instead. Close there and the singularity is outside. The integral approaches zero. The distant sides vanish in the appropriate limit. We have a switch.

What if q is exactly one? The exponential disappears. Write s as c plus i times t. Pair the positive and negative values of t: the imaginary parts cancel. The real part left to integrate is c over c squared plus t squared, divided by two pi. That bell-shaped curve has total area pi before normalisation. So the gate opens halfway.

Now send our entire series through it. The weights below thirteen pass through. Those above thirteen disappear. The weight at thirteen is halved. Our answer is exactly the midpoint of the staircase at thirteen. Call this psi nought. Between jumps, it is just ordinary psi.

And now the twist. We can calculate that very same integral without reading the list of prime weights. Replace F by minus zeta prime over zeta. Move the vertical line left. Each singularity we cross leaves behind its residue, like the coefficient we extracted with our little circle.

Start with the pole of zeta at one. Locally it has a factor one over s minus one. Its negative logarithmic derivative has singular part positive one over s minus one. The rest of our integrand is x to the s divided by s. At one, that is simply x. The straight line we saw when we zoomed out has emerged from a single pole.

Next, a nontrivial zero at rho. Remember the singular part minus m over s minus rho? Multiply its coefficient by the remaining factor evaluated at rho. Out comes minus m times x to the rho divided by rho. Count each zero with its multiplicity and we can drop the separate m. Every zero leaves its own correction.

There are two final pieces. At zero, the factor one over s contributes minus log two pi, from a known special value of the logarithmic derivative. The trivial zeros at minus two, minus four and so on contribute one over two x squared, one over four x to the fourth, and the rest. The logarithmic series gathers these into minus one half log of one minus x to the minus two.

Look at the equation we have built. On the left, a staircase made from whole numbers. On the right, a straight line and corrections from complex zeros, plus two small terms. This is the explicit formula. The rigorous theorem justifies the limiting contours and the symmetric ordering of zeros by height. Our picture explains where the pieces come from. But what does one of those corrections actually look like?
<!-- narration:end -->

## d19 — What a zero sounds like in a picture

<!-- narration:start -->
Pick the first zero above the real axis. Its horizontal coordinate beta is one half. Its vertical coordinate gamma is about fourteen point one three. Its mirror below the axis has the opposite imaginary coordinate.

Take x to the rho. Rewrite it as the exponential of rho times log x, then split the real and imaginary parts. The result is a rotating arrow. Its length is x to the beta. Its angle is gamma times log x. As x grows, the arrow turns.

The actual correction includes minus one over rho. Multiplying by this fixed complex number shrinks the arrow by one over the magnitude of rho and rotates it by a fixed angle. The speed of rotation is unchanged. We are now looking at the actual correction, not just a convenient illustration.

Bring in the reflected zero. Its arrow is a mirror image. Slide it to the tip of the first arrow. The vertical components cancel; the horizontal ones add. What remains is a real number, twice the real component of the original correction.

Watch that real arrow leave a trail. It swings right, then left, then right again. A wave appears. On a log x axis, its rhythm is constant. Gamma sets the frequency. Beta sets the growth of the envelope, whose size is two times x to the beta divided by the magnitude of rho. Two coordinates of a dot have become two properties of a wave.

On the ordinary x axis the waves spread out, because log x grows more slowly. And there is a whole collection of them, one for each conjugate pair. What happens if we let them play together?
<!-- narration:end -->

## d20 — The opening picture returns

<!-- narration:start -->
Here is our original staircase, built from prime powers alone. Beside it is the almost straight baseline, including the two smaller corrections. No nontrivial zeros yet.

Let the first pair in. Its wave pushes the curve upwards here, downwards there. Watch individual points move by the exact correction, then the whole curve. A hint of the staircase begins to appear.

Add four more pairs. Then twenty in total. The waves are not replacing each other; they are accumulating. Some transitions sharpen, although the approximation need not improve everywhere at once.

Zoom in at thirteen. The jump is log thirteen. Our gate selected its midpoint. Smooth waves cannot make an instantaneous jump with only finitely many terms, but they can turn sharply near it, sometimes overshooting.

Now fifty pairs. Remember, we never fitted these frequencies to the staircase. They came from zeros of a completely different-looking function. In the symmetric-height limit, counting multiplicity, the formula gives the staircase, or its midpoint at a jump.

That is the picture we started with. The primes made the steps. The zeros made the waves. And somehow, the two describe the same thing. But one mystery remains: why should the horizontal position of a zero matter so much?
<!-- narration:end -->

## d21 — Why one half matters

<!-- narration:start -->
Imagine each wave as having two controls. Gamma changes its rhythm. Beta changes how its envelope grows. With beta equal to one half, the envelope grows like the square root of x, times a fixed constant. That is a limit on one correction, not on all of them.

What if one zero were further right, at three quarters? Its symmetry partners would have to exist too. Compare the growth powers alone, leaving aside their fixed constants: square root of x and x to the three quarters.

At one, both equal one. At a hundred, they are ten and about thirty-two. At ten thousand, a hundred and a thousand. The gap keeps widening. A tiny horizontal change on our zero diagram has changed the growth rate of a wave.

Now look at the difference between the staircase and the straight line. That is the deviation we want to control. Infinitely many waves can reinforce or cancel each other. We cannot simply bound one and declare victory over the entire sum.

But here is the extraordinary theorem. The Riemann hypothesis is equivalent to saying that, for every positive epsilon, the absolute deviation eventually stays below a constant times x to the power one half plus epsilon. Make epsilon as small as you like. The constant and starting point may depend on it. Choose zero point zero one, for example, and the power is zero point five one. Big O is shorthand for that eventual bound.

A sharper classical bound under the hypothesis uses square root of x times log squared x. Think about the distance we have travelled. We began with the apparently erratic arrival of primes. We ended with a geometric question about a line in the complex plane. It cannot tell us the next prime. But it can constrain how far the entire distribution wanders from its average.
<!-- narration:end -->

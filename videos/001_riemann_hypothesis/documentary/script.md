# The Hidden Pattern Behind Prime Numbers — documentary edition
**Editorial candidate. Original narration, rewritten from scratch. No TTS approval yet.**
The attached reference informs editorial method only; this script does not copy its dialogue. Dated beat d23 must be rechecked immediately before recording and publication.
Only the prose inside narration markers is spoken. Beat IDs and headings are not spoken.

## A pattern nobody put there (ch01)

### d01 — A staircase from nowhere

<!-- narration:start -->
If you wanted to find prime numbers, the last place you might think to look is inside a collection of waves. Yet these waves know something about the number thirteen. On the other side of the screen is a staircase, with steps that occur at strangely irregular intervals. Suppose we add the waves together, one at a time, and put the result on top of an almost straight curve.

Watch the little details that begin to appear.

The more waves we include, the more the curve starts to follow the steps. This is not a trick in which someone has drawn a staircase and then designed waves to fit it. Every wave here comes from a number calculated in an entirely different part of mathematics. And every jump in the staircase has something to do with prime numbers.

How could information about whole numbers be hidden inside something that looks so much like music? And what would happen if just one of these waves behaved a little differently from the others?

That question takes us into the story of the Riemann hypothesis, a question posed in eighteen fifty-nine that later became one of the million-dollar Millennium Prize Problems. By the end, I want you to understand not just what the hypothesis says, but why a mathematician would care so deeply about it. We have quite a journey to make, but we can begin with something almost everybody knows.
<!-- narration:end -->

### d02 — The arithmetic ingredients

<!-- narration:start -->
Think of the numbers on this line as the ingredients in a rather unusual kitchen. If you have the number two, you can multiply it by itself to make four. If you have two and three, you can make six. But there is no way to make five by multiplying two smaller whole numbers greater than one. Five has to be supplied as an ingredient in its own right.

We call such numbers prime. The number one is not included in this definition. Multiplying by one changes nothing. If we called it prime, we could add any number of copies of one to a factorisation without changing the result.

There is a remarkable property hiding in this simple idea. Take the number sixty. Maybe you notice that it is four times fifteen. Someone else might notice that it is six times ten. If both of you keep breaking the factors apart until you cannot go any further, compare what is left.

Two copies of the number two, one three, and one five. The starting choices were different, but the final ingredients agree.

The fundamental theorem of arithmetic tells us this happens for every whole number greater than one. The order of the ingredients can change, but their multiplicities cannot. Keep that little picture of sixty in mind. We are going to need it when we discover how a function involving all the whole numbers can somehow contain exactly the information about primes.
<!-- narration:end -->

### d03 — No last prime, no fixed spacing

<!-- narration:start -->
You might wonder whether the universe of prime numbers eventually comes to an end. After all, primes become less common as numbers get larger. But imagine that you have found every prime there is. Multiply the entire list together. Now add one.

Every prime on your list divides the product perfectly, so dividing the new number by any one of them leaves a remainder of one. Yet the new number is greater than one, and it must have a prime factor. That factor cannot be any of the primes on your list. Your list was not complete after all. This is the idea behind Euclid's ancient proof that there are infinitely many primes.

Infinity does not mean regular spacing. Look at eleven and thirteen, and then twenty-three and twenty-nine. The first gap is two, the second is six. In fact, you can make arbitrarily long stretches without any primes. For a small example, multiply all the integers from one to six. You get seven hundred and twenty. Add two to it, then three, then four, five and six. Each resulting number is divisible by the number you added. All five are composite. A larger factorial creates a longer stretch.

So we have an infinite supply of these essential ingredients, but no fixed maximum distance between successive ones. There is a tension here. How do you study a pattern that refuses to settle into a repeating rhythm?
<!-- narration:end -->

### d04 — Order seen from far away

<!-- narration:start -->
There is a different way to look at this, which is much more useful than trying to guess the next prime. Imagine walking along the number line with a little counter. Start at zero. Every time you pass a prime, increase the counter by one. If you draw the value of the counter as you go, it creates a staircase.

At ten, you have met four primes. At a hundred, twenty-five. And at a thousand, one hundred and sixty-eight. The mathematical name for this counter is pi of x, not to be confused with the constant from circles.

Now keep exactly the same rule, and look as far as a million. We have seventy-eight thousand four hundred and ninety-eight primes. From this distance, all those little steps begin to look like a smooth curve.

This is where a remarkable discovery enters the story. Around the turn of the nineteenth century, Gauss studied the distribution of primes and recognized a slowly declining density. Near a large number x, the fraction of numbers that are prime behaves on average roughly like one divided by the natural logarithm of x.

So rather than predicting individual primes, we can estimate the count. One approximation is x divided by log x. A better approximation accumulates the changing density as we move along. Think of adding the area beneath a curve, from two up to x. Mathematicians call that the logarithmic integral. In eighteen ninety-six, the prime number theorem was proved: the first approximation becomes increasingly accurate relative to the actual count as x grows.
<!-- narration:end -->

### d05 — The missing information

<!-- narration:start -->
From far away, this picture seems to solve our problem. But the word relative is doing quite a bit of work. If I have a distance of a million metres and I make a mistake of a hundred metres, my relative mistake is tiny. That does not make the hundred metres disappear.

Let's see what we have actually lost. Take the smooth estimate and subtract it from the real prime count. At each position, measure how far the gold staircase sits above or below the other curve. Then give these little distances a graph of their own.

All the roughness comes back. Notice that the fluctuations are not just a single repeating wave. There are rises and falls at many different scales. Our average law is useful, but it does not explain this leftover information.

Now remember the first picture in the video. We started with waves and ended up with something related to a prime staircase. If we could find the right mathematical object, maybe we could go in the opposite direction: take the irregularity apart and understand what is contributing to it.

And this is the strange part of the story. To get there, we will stop counting primes for a while. We will look at a sum involving every positive integer, and the mystery is going to reappear from somewhere we would not have expected.
<!-- narration:end -->

Non-spoken source references: A1, A2, A5, B4, B6, B13 (see ../../sources.yaml and source_review.md).

## The sum that contains every prime (ch02)

### d06 — Can infinity have a finite total?

<!-- narration:start -->
Before we meet the function at the centre of this story, consider a very ordinary distance. Suppose you are standing one metre from a wall. Move halfway towards it. Then move halfway across the distance you still have left. And keep doing that.

The first movement takes you half a metre. The next takes a quarter, then an eighth. The individual distances get smaller. Notice that the total distance travelled never exceeds one metre, no matter how many moves we make. In the limit, the total is exactly one.

The interesting thing is that smaller and smaller terms are not enough to guarantee this. Take the sum of one, a half, a third, a quarter, and so on. If we group the terms from one third to one quarter, they add to more than a half. The next four terms also add to at least a half, because each is at least one eighth. Keep doubling the size of the groups. We can make infinitely many groups, each contributing at least a half.

So the sum grows without bound, even though its individual terms tend to zero. This is the harmonic series. The difference between these two pictures is going to matter a great deal: in one, the shrinking terms win; in the other, there are enough terms left to overwhelm the shrinking.
<!-- narration:end -->

### d07 — An unexpected number from a simple sum

<!-- narration:start -->
There is a small change we could make to the harmonic series. Instead of dividing one by each number, divide one by that number squared. The first term stays one, but the second becomes a quarter, the third becomes a ninth, and the fourth becomes a sixteenth.

These lengths shrink quickly enough that their sum approaches a finite value. And the answer is not just any number. Euler found that the sum of all the reciprocal squares is pi squared divided by six. The constant associated with circles has appeared in a list of fractions that seems to have nothing to do with circles.

This was the famous Basel problem. We will not prove Euler's result here, but it gives us an idea of the surprising relationships that infinite sums can hide.

Now rather than choosing an exponent once and for all, put a little variable in its place. Call it s. For each value of s, take one divided by one to that power, plus one divided by two to that power, and continue for every positive integer. Call the resulting function zeta of s.

If we put s equal to two, we recover the Basel problem we have just seen. If we change it to three, the denominators are cubes instead. The total is a little over one point two. At four, it is closer still to one. The function is really just a way of packaging all these different infinite sums into one object.
<!-- narration:end -->

### d08 — Where the definition breaks

<!-- narration:start -->
You can get quite a good feeling for this function by moving the exponent back and forth. As it becomes larger, almost everything after the first term gets extremely small, and the sum creeps towards one. If we go the other way, the terms shrink more slowly and the sum gets larger.

At s equal to one, we have exactly the harmonic series from a moment ago. We already know that it diverges. So the simple definition on the screen only gives us a finite sum when our real input is greater than one.

For now, imagine a line drawn on the number axis at one. On this side of the line, the sum is perfectly well behaved. At the line and on the other side, this way of defining the function stops working.

That seems like an ordinary limitation. But we will eventually discover that the function has a unique extension far beyond this boundary, and that this extension is the part of the story that Riemann was interested in. Don't worry about what that means just yet.

We still owe ourselves an explanation for why zeta has anything to do with prime numbers. All the terms on our screen seem to treat two, three, four, five and six in exactly the same way. Where could the primes be hidden?
<!-- narration:end -->

### d09 — A multiplication puzzle

<!-- narration:start -->
Go back to our picture of sixty. Two, three and five were enough to build that number, but we needed two copies of the two. Another number might need no copies of two at all, or three copies, or ten.

Imagine giving each prime a row of choices. The two row contains one, two, four, eight, and so on. The three row contains one, three, nine, twenty-seven, and so on. The one in each row is important: it means we can choose not to use that prime. Make similar rows for five, seven and all the other primes.

Now choose one entry from every row, and multiply them. Let's try making twelve. Which entries would you pick?

Four from the two row, three from the three row, and one from every other row. What if we wanted thirty? This time we pick two, three and five. The interesting thing is that there is exactly one such selection for any given positive integer. If we could make twelve with two different selections, that would contradict the unique prime factorisation we saw earlier.

We can make every positive integer in this way, including one, which comes from choosing one everywhere. The entire number system is being generated by a collection of rows, one row for each prime. That is the mechanism behind Euler's discovery.
<!-- narration:end -->

### d10 — Euler's bridge

<!-- narration:start -->
There is a beautiful little trick here. Keep the two row and the three row, but change every entry into one over that entry to the power s. For example, four becomes one over four to the s. Three becomes one over three to the s.

Now imagine adding the entries in each row, and multiplying those two sums. Remember how you expand two brackets in ordinary algebra? Every term in one bracket has to be multiplied by every term in the other. We can see that happen with just a few entries.

For instance, multiplying one over four to the s by one over three to the s gives one over twelve to the s. That is precisely the selection we made for twelve in the last picture. If we include the five row as well, we can make the term for thirty.

Now let each row continue indefinitely, and include a row for every prime. Expanding this giant product generates one term for every positive integer, with no duplicates. On one side we have a sum over all integers. On the other we have a product of sums built from primes.

There is one more simplification. Each row is a geometric series, the same sort of series as our walk towards the wall. The two row has ratio two to the negative s. Its sum is one divided by one minus that ratio. The three row has the corresponding fraction for three, and so on. Each enormous row contracts to a single factor.

That is Euler's product formula. And this is our bridge: a function defined by adding over the integers is equally a function built by multiplying contributions from the primes. The equality is valid where the original series converges absolutely, for real s greater than one, or later, complex inputs whose real part is greater than one.
<!-- narration:end -->

Non-spoken source references: A5, B1, B6 (see ../../sources.yaml and source_review.md).

## A function that leaves the number line (ch03)

### d11 — A new direction

<!-- narration:start -->
Euler's formula was already remarkable. But in eighteen fifty-nine, Bernhard Riemann took the same function and asked what would happen if its input were allowed to be a complex number.

If complex numbers are unfamiliar, there is a simple picture that will get us through most of what follows. Think about the usual number line. Moving right by two represents the number two; moving left represents a negative number. Now add a second direction, perpendicular to the first. Call one unit in that direction i. Its defining property is that multiplying i by itself gives negative one.

That sounds odd until you think about multiplication geometrically. Multiplying an arrow by two doubles its length. Multiplying by negative one turns it through half a revolution. Multiplying by i turns it through a quarter revolution. Do that twice, and you are pointing in the opposite direction.

A complex number, then, is simply a point in this plane. We can describe it using its horizontal and vertical coordinates, or using the length and direction of an arrow from the origin. Both pictures describe exactly the same number.

When we multiply complex numbers, their lengths multiply and their angles add. That's the only new piece of machinery we need for the moment.
<!-- narration:end -->

### d12 — A sum of turning arrows

<!-- narration:start -->
We have been giving zeta real inputs like two. What if we give it two plus i? Consider just its second term, the reciprocal of two raised to that power.

The real part of the exponent gives us the familiar length of one quarter. The imaginary part contributes a rotation. More generally, if we write our input as sigma plus i times t, each term of the zeta sum has a length equal to one over n to the sigma, and a direction determined by negative t times the logarithm of n.

The point to notice is that changing t turns the arrows without changing their lengths. And different terms turn at different rates, because their logarithms are different.

Now arrange all the terms end to end. When t is zero and sigma is two, they point to the right, and their accumulated length approaches the Basel value from earlier. Keep sigma fixed at two and slowly increase t.

The same collection of arrows begins to curl around in the complex plane. The endpoint moves, even though the total of their lengths has not changed. The endpoint we approach is the value of zeta for that complex input.

The reason the sum still works is that the lengths are summable whenever sigma is greater than one. So we have turned our real function into a complex one without changing the original rule.
<!-- narration:end -->

### d13 — A picture of a function

<!-- narration:start -->
The trouble with a complex function is that it has two numbers coming in and two numbers going out. A normal graph is not enough to show all of that in the way we are used to.

Instead, imagine drawing a grid on a piece of transparent material. Every point on the grid represents a possible input. Now let each point move to the position of its output. For a familiar example, consider the function that squares a complex number. The point two goes to four, while i goes to negative one. A point at a forty-five degree angle moves to a ninety degree angle. The lengths are squared and the directions are doubled.

Look at what happens to the entire grid.

We can make the same kind of picture for zeta. Start with the portion of the input plane to the right of one, where the infinite sum makes sense. For each point, compute its actual zeta value and move it there.

Far to the right, zeta approaches one. All the terms after the first become increasingly small. So a surprisingly large region of the input plane gets compressed into a tiny neighbourhood around one in the output plane.

Closer to the boundary, the transformation becomes much more dramatic. What is remarkable about the result is that this curved, intricate picture is generated by a single formula, not by drawing shapes by hand. And some of the curves seem to stop just because our original sum has a boundary, not because there is an obvious geometric reason for them to end there.
<!-- narration:end -->

### d14 — Beyond the boundary

<!-- narration:start -->
Suppose we want to know what zeta does on the other side of that boundary. We cannot simply put a smaller real part into the same series and hope for the best. We already saw that at one, the harmonic series diverges.

But a formula and the function it describes are not always the same thing. Consider this little example. Add one, a number r, its square, its cube, and so on. When the magnitude of r is less than one, the result is one divided by one minus r. The fraction can also be evaluated at r equal to two, even though the original series cannot be added there.

That does not mean the sum of one, two, four, eight and so on is negative one in the ordinary sense. It means the expression that agrees with the sum on its original domain has an extension.

Complex functions have an extraordinarily restrictive kind of smoothness. Away from points where the derivative vanishes, a complex differentiable map preserves tiny angles, even if it bends entire curves. You cannot just attach arbitrary curves to our grid and maintain that structure everywhere. On a connected domain, two analytic extensions that agree with the same original function cannot differ.

For zeta, mathematicians know that this continuation exists throughout the complex plane, apart from a pole at one. In particular, we can talk about its value at negative numbers without pretending that the original series converges there.

This idea is called analytic continuation. And here is one of its most remarkable properties.

This expression is known as the functional equation of the Riemann zeta function. We will not derive it here. Instead, notice that zeta evaluated at s is related to zeta evaluated at one minus s, multiplied by several other factors.

One of these factors is the gamma function, which extends the idea of factorials beyond whole numbers. Another is an ordinary sine function.

Now suppose we want to evaluate zeta at negative two. One minus negative two is three. And three is a perfectly ordinary input for which our original infinite sum converges. More generally, inputs with negative real parts are reflected into the region to the right of one.

So this equation gives us a bridge from a region where the original series fails to a region where it works. It is an identity of the continued function, not a way of making a divergent sum converge.

Now watch what happens when we extend our grid. These new curves are calculated from the continued function, not guessed.

We have now reached an object that extends much further than Euler's original sum, but still carries the information about primes that we found inside it.
<!-- narration:end -->

### d15 — A line of zeros

<!-- narration:start -->
Now we can finally ask the question that Riemann asked. For which inputs does the zeta function give zero?

Here is the output origin, the number zero. We are searching for every point in the input plane that gets mapped onto it. Some of those points are the negative even integers.

Remember the functional equation from a moment ago? Look specifically at the sine factor. If we substitute negative two, the angle inside the sine becomes negative pi. And the sine of negative pi is zero.

If we substitute negative four, we get the sine of negative two pi. Again, zero. The same happens at negative six, negative eight, and every negative even integer that follows.

At each of these inputs the other factors are finite and nonzero. So the entire expression becomes zero. We have discovered an infinite family of inputs that are sent to the origin.

Mathematicians call these the trivial zeros, which tells you more about what mathematicians have learned to explain than about how obvious the answer looks.

The other zeros are the interesting ones. They all lie in the vertical strip between real part zero and real part one. In the upper half of the plane, the first is at a height of about fourteen point one three. The second is a little above twenty-one, and the third is about twenty-five. What is striking is that their horizontal coordinates agree.

All three have real part one half. There are infinitely many nontrivial zeros, and there is a symmetry about that middle line. But symmetry alone does not force the points to be on the line. A mirror can have matching points on either side.

Riemann's hypothesis was that every single nontrivial zero lies on this line. We do not merely want many examples, or even billions of examples. The statement concerns the entire infinite set.

If you have followed the story this far, you can now read the statement of the hypothesis. But the really surprising part is still ahead. Why would placing these points on a vertical line tell us anything about the number of primes?
<!-- narration:end -->

Non-spoken source references: A1, A2, B1, B2, B3, B6 (see ../../sources.yaml and source_review.md).

## The hidden rhythm (ch04)

### d16 — A different way to count primes

<!-- narration:start -->
What if the primes had a secret rhythm, and we had been listening to them the wrong way? Our original counter is perfectly sensible. Two, three, five: each prime adds one. Four adds nothing. But try changing the rules.

Instead of counting each prime as one, give it a little bar whose length is its natural logarithm. Two gets about zero point six nine. Three gets one point one zero. Five gets one point six one. So far, this looks like a rather arbitrary game.

Here is the strange part. Four gets a copy of the bar at two. So does eight. Nine gets a copy of the bar at three. Why? Four is two squared, eight is two cubed, and nine is three squared. We are giving each prime a kind of echo at every power of itself. The echo at eight is exactly as tall as the original bar at two.

Six, on the other hand, is two times three. It is not a power of a single prime, so it gets silence. So does one. Mathematicians call these scores the von Mangoldt function, capital lambda. At a prime power, it is the logarithm of the underlying prime. Everywhere else it is zero.

Now watch what happens when we stack these bars instead of leaving them separate. At two we climb by log two. At three we climb by log three. At four we climb by log two again. At six we walk horizontally. The bars have become a staircase.

This staircase has a name, Chebyshev's psi function. Zoom out and something rather beautiful happens. Its height, relative to x, approaches one. All that irregular arithmetic follows a remarkably simple trend. But why those logarithms? Why those echoes? It turns out we did not have to invent the rules at all. They were already inside Euler's product.
<!-- narration:end -->

**Sources:** B1, B3, B4, B6.

### d17 — How the weights emerge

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

**Sources:** B1, B3, B4, B6.

### d18 — A formula that turns zeros into corrections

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

**Sources:** B1, B3, B4, B6.

### d19 — What a zero sounds like in a picture

<!-- narration:start -->
Pick the first zero above the real axis. Its horizontal coordinate beta is one half. Its vertical coordinate gamma is about fourteen point one three. Its mirror below the axis has the opposite imaginary coordinate.

Take x to the rho. Rewrite it as the exponential of rho times log x, then split the real and imaginary parts. The result is a rotating arrow. Its length is x to the beta. Its angle is gamma times log x. As x grows, the arrow turns.

The actual correction includes minus one over rho. Multiplying by this fixed complex number shrinks the arrow by one over the magnitude of rho and rotates it by a fixed angle. The speed of rotation is unchanged. We are now looking at the actual correction, not just a convenient illustration.

Bring in the reflected zero. Its arrow is a mirror image. Slide it to the tip of the first arrow. The vertical components cancel; the horizontal ones add. What remains is a real number, twice the real component of the original correction.

Watch that real arrow leave a trail. It swings right, then left, then right again. A wave appears. On a log x axis, its rhythm is constant. Gamma sets the frequency. Beta sets the growth of the envelope, whose size is two times x to the beta divided by the magnitude of rho. Two coordinates of a dot have become two properties of a wave.

On the ordinary x axis the waves spread out, because log x grows more slowly. And there is a whole collection of them, one for each conjugate pair. What happens if we let them play together?
<!-- narration:end -->

**Sources:** B1, B3, B4, B6.

### d20 — The opening picture returns

<!-- narration:start -->
Here is our original staircase, built from prime powers alone. Beside it is the almost straight baseline, including the two smaller corrections. No nontrivial zeros yet.

Let the first pair in. Its wave pushes the curve upwards here, downwards there. Watch individual points move by the exact correction, then the whole curve. A hint of the staircase begins to appear.

Add four more pairs. Then twenty in total. The waves are not replacing each other; they are accumulating. Some transitions sharpen, although the approximation need not improve everywhere at once.

Zoom in at thirteen. The jump is log thirteen. Our gate selected its midpoint. Smooth waves cannot make an instantaneous jump with only finitely many terms, but they can turn sharply near it, sometimes overshooting.

Now fifty pairs. Remember, we never fitted these frequencies to the staircase. They came from zeros of a completely different-looking function. In the symmetric-height limit, counting multiplicity, the formula gives the staircase, or its midpoint at a jump.

That is the picture we started with. The primes made the steps. The zeros made the waves. And somehow, the two describe the same thing. But one mystery remains: why should the horizontal position of a zero matter so much?
<!-- narration:end -->

**Sources:** B1, B3, B4, B6.

### d21 — Why one half matters

<!-- narration:start -->
Imagine each wave as having two controls. Gamma changes its rhythm. Beta changes how its envelope grows. With beta equal to one half, the envelope grows like the square root of x, times a fixed constant. That is a limit on one correction, not on all of them.

What if one zero were further right, at three quarters? Its symmetry partners would have to exist too. Compare the growth powers alone, leaving aside their fixed constants: square root of x and x to the three quarters.

At one, both equal one. At a hundred, they are ten and about thirty-two. At ten thousand, a hundred and a thousand. The gap keeps widening. A tiny horizontal change on our zero diagram has changed the growth rate of a wave.

Now look at the difference between the staircase and the straight line. That is the deviation we want to control. Infinitely many waves can reinforce or cancel each other. We cannot simply bound one and declare victory over the entire sum.

But here is the extraordinary theorem. The Riemann hypothesis is equivalent to saying that, for every positive epsilon, the absolute deviation eventually stays below a constant times x to the power one half plus epsilon. Make epsilon as small as you like. The constant and starting point may depend on it. Choose zero point zero one, for example, and the power is zero point five one. Big O is shorthand for that eventual bound.

A sharper classical bound under the hypothesis uses square root of x times log squared x. Think about the distance we have travelled. We began with the apparently erratic arrival of primes. We ended with a geometric question about a line in the complex plane. It cannot tell us the next prime. But it can constrain how far the entire distribution wanders from its average.
<!-- narration:end -->

**Sources:** B1, B3, B4, B6.


## A century and a half of obsession (ch05)

### d22 — Evidence is not a proof

<!-- narration:start -->
Imagine being in Riemann's position. You have discovered that an apparently obscure function of complex numbers can tell you something precise about the distribution of primes. And you suspect that every nontrivial zero of this function has the same real part.

Checking the first few zeros is one thing. Proving something about all of them is another.

In nineteen fourteen, G. H. Hardy established that infinitely many zeros lie on the critical line. That was a major advance, but there can be infinitely many points on the line and still be other points off it. Subsequent mathematicians proved that increasingly large proportions of the zeros lie on the line. Computers made it possible to test enormous finite ranges.

A picture like this can be persuasive. Each new dot agrees with the pattern. But no matter how far a numerical test goes, there remains an infinite region that it has not examined.

That is part of the attraction of this problem. It is so easy to state once you know what zeta is, and the evidence fits together so beautifully, yet proving the universal statement has required ideas far beyond the original picture.

In two thousand, the Clay Mathematics Institute announced its seven Millennium Prize Problems. A million dollars was allocated to each of them. The prize made the challenge famous outside mathematical circles, but for mathematicians the real reward was always what the solution might teach them.
<!-- narration:end -->

### d23 — When the nature of the challenge changed

<!-- narration:start -->
There is a particularly unusual chapter in this story as of December twenty twenty-six. On the twentieth of November, Levent Alpöge announced a proof of the Riemann hypothesis released in the Lean proof assistant. It was presented as a vast collection of formal mathematical statements and proofs rather than an ordinary paper.

The following day, the Lean FRO and Mathlib Initiative issued a joint statement expressing confidence in the correctness of the proof. They reported that the formal statement matched the established statement of the hypothesis, and that multiple independent proof checkers had accepted the proof.

Think for a moment about the distinction. A numerical experiment checks a collection of particular cases. A formal proof checker examines whether the argument follows according to the rules of the mathematical system. That is a fundamentally different kind of evidence.

On the fourth of December, the Clay Mathematics Institute acknowledged the importance of the announcement and emphasized the task of developing rigorous human understanding of the argument. Its process for evaluating a Millennium Prize includes qualifying publication, a two-year interval after publication and general acceptance in mathematics.

So there is more to this story than a headline declaring that a problem has been solved. A formally checked result, a mathematical explanation people can understand, and an awarded prize are distinct things. The work of understanding why the result is true matters in its own right.
<!-- narration:end -->

Non-spoken source references: A2, A3, A4, D2, D3, D5, H1, H2 (see ../../sources.yaml and source_review.md).

## What the pattern means (ch06)

### d24 — A different kind of prediction

<!-- narration:start -->
Let's return to the kind of question we started with. Suppose you are trying to understand the primes. You might hope for a formula that simply tells you the next one. But what we have found is something different.

The prime number theorem tells us the broad shape of their distribution. The Riemann hypothesis tells us something much finer about the deviations from that shape. It constrains the magnitude of the irregularities without turning the primes into a repeating sequence.

That kind of information can be extraordinarily useful. Many questions in number theory concern not the exact position of one prime, but what we can guarantee about averages, errors and patterns over large ranges.

And the connection goes beyond this one function. Mathematicians study families of related functions, including Dirichlet L-functions, that encode arithmetic information in more specialized ways. Their zeros lead to questions about primes in particular arithmetic progressions. The generalized Riemann hypothesis concerns the corresponding critical-line statements for those functions.

The larger idea is that we can investigate one mathematical world by translating its structure into another. Arithmetic becomes a question about functions. Functions become a question about geometry. Geometry becomes a question about oscillations. Each translation reveals something that was difficult to see in the previous picture.
<!-- narration:end -->

### d25 — Return to the first image

<!-- narration:start -->
At the beginning, we saw a collection of waves that appeared to know where a staircase should jump. We can now read that picture.

The staircase is built out of primes and prime powers. Euler's product connects them to zeta. By examining that function in the complex plane, we find the zeros. Their positions determine the corrections which, when added in the right way, recover the staircase.

There was nothing visible in the definition of a prime that suggested a line halfway across a complex plane. And there was nothing in an ordinary picture of a wave that suggested the number thirteen. Yet the two pictures are part of the same mathematical structure.

That, to me, is what makes this story so extraordinary. We tend to think of numbers as the simplest things in mathematics. We learn to count long before we learn what a function is. But the longer we look at the whole numbers, the more we find they contain entire worlds that we could not have imagined from the rules of multiplication alone.

The next time you see a prime number, think about the other picture that we have found hiding behind it.
<!-- narration:end -->

Non-spoken source references: A2, B4, B6, D3 (see ../../sources.yaml and source_review.md).


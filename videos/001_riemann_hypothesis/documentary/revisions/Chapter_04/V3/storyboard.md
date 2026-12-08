# Chapter 4: The Hidden Rhythm — visual storyboard V3

Editorial revision V3 — review candidate. Shortened at owner request to 2,500–2,800 spoken words; retains all 48 visual cues and essential derivations. Not active for rendering.

## d16 — A different way to count primes

**Viewer question:** Why change the staircase we started with?
**Entry:** `critical_line_and_pair` | **Exit:** `weighted_count_and_product`

**1. Cue: “Return to our prime counter.”**

Return from the existing critical-line-and-pair entry anchor to the familiar integer ruler. Animate an ordinary counter increment at 2, 3, 5; hold at 4. Construct the exact gold π staircase progressively, with current input and count visible. No new notation yet.

**2. Cue: “Imagine a second counter.”**

Keep the ruler and ordinary counter; introduce a separate weighted counter. Grow precisely scaled bars at 2, 3, 5, 7 with ln p and rounded numeric values; retain a reference scale, no arbitrary bar heights. Introduce ln as the natural logarithm, not a prime-counting operation.

**Observation:** 2s after “Draw bars of those lengths.”.

**3. Cue: “But there is one more rule.”**

Animate factor tiles 2→2²=4→2³=8 and 3→3²=9. Copy the original ln 2 bar onto 4 and 8, and ln 3 onto 9. Preserve identical lengths and labels; explicitly contrast ln 8=3 ln 2 with the chosen ln 2 weight.

**4. Cue: “What about six?”**

Factor 6 visibly into 2×3, compare with 4=2×2; place a zero marker at 6 and 1. Show table n=1…9, factorizations and exact weights. Reveal Λ(p^k)=ln p for integer k≥1 and Λ(n)=0 otherwise only after the examples.

**Observation:** 2s after “Otherwise its weight is zero.”.

**5. Cue: “Now accumulate the weights.”**

Move each actual bar from the ruler into a jump at its original x coordinate, accumulating a visible running sum through 8. At 6 extend the horizontal segment. Show ψ(8)=ln 2+ln 3+ln 2+ln 5+ln 7+ln 2=ln 840≈6.7334, without omitting 5 or 7.

**6. Cue: “We call the accumulated height Chebyshev's psi function.”**

Reveal ψ(x)=Σ_{n≤x}Λ(n) using the existing running sum. Zoom the same exact staircase to wider scales using computed data; add y=x and label ψ(x)/x→1, not equality. Return to earlier Euler product while retaining a small weighted staircase. Settle the weighted_count_and_product exit anchor.

**Observation:** 2s after “They are hiding in Euler's product.”.

## d17 — How the weights emerge

**Viewer question:** How do we extract primes from the zeta function?
**Entry:** `weighted_count_and_product` | **Exit:** `log_derivative_and_zeros`

**1. Cue: “Here is Euler's product again.”**

Reuse actual Euler factors and show ln(2×3)=ln 2+ln 3 before introducing ln ζ(s). Visibly apply log to each factor. For real s>1 start with positive factors; generalization to Re(s)>1 uses the analytic logarithm of the product. Keep domain visible.

**2. Cue: “Focus on the factor for two.”**

Isolate the 2 factor, animate reciprocal rule ln(1/a)=−ln a, then ln ζ(s)=−Σ_p ln(1−p^{−s}). Dim, do not delete, remaining prime factors. Keep input operand positions and preserve signs.

**3. Cue: “What we need next is a way of measuring change.”**

Plot actual y=2^{−s} on a real s axis. Mark s=2, show a shrinking secant and tangent; derivative at 2 equals −ln 2/4. Move 2^{−s} to e^{−s ln 2}; animate derivative of exponent −ln 2 and multiplication. Generalize to d(p^{−s})/ds=−ln p·p^{−s}. Keep graph through symbolic step.

**Observation:** 2s after “So the derivative here is minus log two times the original function.”.

**4. Cue: “One more rule is needed.”**

Show two positive bars at 2 and 1000 with equal rise 1, compare fractional changes. Reveal d ln u/ds=u'/u. Start with u=1−2^{−s}, not entire product; show derivative of 1 is 0 and subtracting a negative creates plus ln 2·2^{−s}.

**5. Cue: “Inside the logarithm of our prime factor is one minus two to the minus s.”**

Keep u and u' in explicit slots. Build −(ln 2·2^{−s})/(1−2^{−s}) from the derivative rules, multiply numerator and denominator by 2^s, show 2^s·2^{−s}=1 in both places, reach −ln 2/(2^s−1). No jump via wholesale equation replacement.

**Observation:** 2s after “The powers in the numerator cancel, and the denominator becomes two to the s minus one.”.

**6. Cue: “Every prime contributes a fraction of this form.”**

Duplicate the derived 2 fraction for 3 and 5, then sum over primes. Apply minus sign once to both sides. Reveal F(s)=−ζ'(s)/ζ(s)=Σ_p ln p/(p^s−1), Re(s)>1; keep both sides and label F as shorthand, not a new independent function.

**7. Cue: “Look at the fraction for two.”**

Carry ln 2/(2^s−1) into ln 2·2^{−s}/(1−2^{−s}), then use q/(1−q)=q+q²+… with q=2^{−s}. Show ln 2·(1/2^s+1/4^s+1/8^s+…); distribute coefficient visibly into each term. Repeat for 3 and 5, not a preassembled dense grid.

**8. Cue: “Add the rows for all primes.”**

Move terms from prime rows into ordered slots 1…9, including 0/1^s and 0/6^s; separate coefficients from denominators and connect each coefficient to the corresponding existing bar. Assemble F(s)=Σ_{n≥1}Λ(n)/n^s. Keep weight table and sum side by side for the reveal.

**Observation:** 2s after “F is a series containing every weight divided by its index raised to s.”.

**9. Cue: “But F also divides by zeta, which can vanish.”**

Show f(s)=s−3, real graph crosses zero at 3; highlight derivative f'=1 and substitute into −f'/f. Plot −1/(s−3) separately with vertical asymptote, exclude s=3; show values at s=3.1 and 2.9 to make growth concrete.

**10. Cue: “Now square the function.”**

Build f(s)=(s−3)^2 as two factors; derive f'=2(s−3), visibly cancel a common factor away from 3. Generalize to m positive integer copies with derivative m(s−3)^{m−1}; display −m/(s−3). No claim that all zeta zeros are simple.

**Observation:** 2s after “Mathematicians call that its multiplicity.”.

**11. Cue: “A zero of zeta behaves locally like this, except its location is usually complex.”**

Show ζ(s)=(s−ρ)^m g(s), g analytic and nonzero near ρ. Differentiate using product rule, divide by the original product, cancel factors to obtain F(s)=−m/(s−ρ)−g'(s)/g(s). Highlight regular second term and singular first term, explicitly local and s≠ρ. Replace 3 by actual complex zero only after toy algebra. Connect F's Dirichlet series to the zero diagram; settle log_derivative_and_zeros anchor.

**Observation:** 2s after “Now we need a way to cross it.”.

## d18 — A formula that turns zeros into corrections

**Viewer question:** How can zeros control a counting function?
**Entry:** `log_derivative_and_zeros` | **Exit:** `explicit_formula_pair`

**1. Cue: “We have stored the weights, but how do we count only those below thirteen?”**

Use same ordered terms from d17. Put x=13 marker on ruler with actual weights; visually separate n<x, n=x, n>x. Show desired full, half and zero switch outputs; retain the weighted staircase.

**2. Cue: “Multiply the series by x to the s.”**

Animate x^s into every term of F(s), explicitly Λ(8)(13/8)^s and Λ(16)(13/16)^s, with numerical ratios. Show n=x gives ratio 1. Factor out Λ(n) and name q=x/n; retain actual nonzero weights at both examples.

**3. Cue: “Consider a positive ratio q.”**

Introduce K_T(q)=(1/(2πi))∫_{c−iT}^{c+iT}q^s/s ds, c>0. Draw finite vertical line and a pole at 0, with orientation. Show integration as accumulation of f(s)·Δs on short segments (complex arrows), not area under a real curve. Keep q fixed; label finite T and limiting target.

**4. Cue: “Suppose we walk counterclockwise around a small circle centred at a point a.”**

Use equal-unit Argand plane; animate s=a+r e^{iθ}, tangent ds=i r e^{iθ}dθ. Divide tangent by radial complex vector: ds/(s−a)=i dθ, accumulating aligned arrows from θ=0→2π to 2πi. Show ∮ds/(s−a)=2πi only after completing a loop. Label differential as limit of small steps.

**Observation:** 2s after “After one complete turn, the integral of one over s minus a is two pi i.”.

**5. Cue: “Divide by two pi i and the result is one.”**

Animate A/(s−a) with A=3 and normalized result 3; contrast a constant smooth field with closed displacement sum zero as an example, state Cauchy's theorem for general analytic parts. Show h(s)=h(a)+(s−a)k(s), h(s)/(s−a)=h(a)/(s−a)+k(s); highlight coefficient and label residue. No claim all singularities are simple.

**Observation:** 2s after “This is the idea behind the residue theorem.”.

**6. Cue: “Return to the ratio q.”**

Show q=13/8>1 and q=13/16<1, with real-axis decay curves |q^s|=q^{Re s}. Draw correct orientations and schematic left/right closing contours; pole at 0 enclosed only on left. Fade distant sides as limiting operation, not finite zero; display K(q)=1 or 0. Use c>1 for eventual shared line, avoiding poles. Keep q^0=1 visible.

**7. Cue: “There is one boundary case.”**

For q=1, substitute s=c+it and ds=i dt; show 1/(c+it)=(c−it)/(c²+t²), pair t and −t; plot real c/(c²+t²) on a symmetric real t axis. Display antiderivative arctan(t/c) from −∞ to +∞ = π; normalized 1/2. Distinguish finite cutoff from limit.

**Observation:** 2s after “This is exactly the half-weight rule we need at a jump.”.

**8. Cue: “Apply this switch to every weight.”**

Restore weighted rows; attach K(x/n) factors, carry each selected coefficient onto existing staircase. At 13 show half ln 13, lower and upper levels and midpoint. Assemble ψ₀(x)=lim_{T→∞}(1/(2πi))∫_{c−iT}^{c+iT}F(s)x^s/s ds, c>1, x>1. Explain justified sum/integral interchange and limiting prescription are theorem conditions, not established by animation.

**9. Cue: “But F has another description, using zeta.”**

Return to F=−ζ'/ζ, preserve integral and line c>1. Use schematic finite rectangle with correctly directed boundary, new left line and isolated singularity markers, little counterclockwise residue loops; display original line = new line + residues + horizontal corrections (or oriented closed contour identity). Explain limiting sequences and estimates are needed; never imply arbitrary finite shift proves full formula.

**10. Cue: “First consider the pole of zeta at one, which we encountered at the boundary of the original series.”**

Show ζ(s)=(s−1)^{−1}g(s), g analytic/nonzero, and F(s)=1/(s−1)−g'/g. Bring smooth factor x^s/s into residue slot at s=1 and derive +x. Highlight pole 1 in gold and grow trend y=x on same scale as staircase.

**11. Cue: “Next consider a nontrivial zero at rho.”**

Reuse exact factor derivation from d17, substitute h(ρ)=ρ^{−1}x^ρ into residue slot, animate −m x^ρ/ρ. Connect to actual conjugate markers, assemble −Σ_ρ x^ρ/ρ with symmetric-height ordering and multiplicity. Keep +x at left, not a complete formula yet.

**Observation:** 2s after “We can write the sum by listing every zero with its multiplicity, so we no longer need to write m separately.”.

**12. Cue: “Two smaller corrections remain.”**

Separate s=0 in muted color; show known special-value identity ζ'(0)/ζ(0)=ln(2π), not an invented derivation. For trivial zeros −2k substitute into −x^{−2k}/(−2k)=x^{−2k}/(2k). Recall −ln(1−u)=u+u²/2+… for |u|<1; set u=x^{−2} and collect half factor. Keep nontrivial zero sum separate.

**13. Cue: “Put everything together: the weighted staircase equals the straight-line trend, corrected by the nontrivial zeros and two smaller terms.”**

Build ψ₀(x)=x−Σ_ρ x^ρ/ρ−ln(2π)−½ln(1−x^{−2}) one term at a time using persistent color-coded provenance; x>1, midpoint at jumps, symmetric-height limit counting multiplicity. Then isolate actual first conjugate pair and corresponding terms; settle explicit_formula_pair anchor.

**Observation:** 2s after “Now look at one correction.”.

## d19 — What a zero sounds like in a picture

**Viewer question:** Why are the corrections waves?
**Entry:** `explicit_formula_pair` | **Exit:** `actual_zero_waves`

**1. Cue: “Take the first zero above the real axis.”**

Reuse actual first pair and labeled projections β and γ. Highlight ρ=β+iγ and conjugate. Recall Chapter 3 rotations rather than reintroducing complex arithmetic.

**2. Cue: “Before adding the fraction from the explicit formula, look at x raised to rho.”**

Build x^ρ=e^{(β+iγ)ln x}=x^β e^{iγ ln x}, transferring β and γ from coordinates. Animate true values from x=2 onward; label length and angle independently; equal-unit projection. Show same arrow through motion.

**3. Cue: “The contribution we actually need is minus x to the rho divided by rho.”**

Use actual complex multiplier −1/ρ; animate scaling and fixed phase rotation, with magnitude x^β/|ρ|. Keep x constant during multiplication, then resume true −x^ρ/ρ motion. Do not silently substitute one quantity for another.

**Observation:** 2s after “The arrow now represents precisely the term in the explicit formula.”.

**4. Cue: “Draw the conjugate contribution.”**

Use actual conjugate arrows and head-to-tail addition on the same equal-unit plane, maintain lengths/directions. Display canceling vertical projections and resulting real vector. Build −x^ρ/ρ−x^{conj ρ}/conj ρ=−2 Re(x^ρ/ρ).

**Observation:** 2s after “Their sum lies on the real axis, twice the real component of the original correction.”.

**5. Cue: “Let that real arrow leave a trace as x grows.”**

Use synchronized moving x marker, actual vector endpoint projection and exact pair_correction samples. Plot against u=ln x and show γ controls angular frequency; overlay ±2x^β/|ρ| envelopes. Add second actual pair with same coordinate scale; not normalized independently. Transform to ordinary x with explicit axis labels and varying spacing.

**6. Cue: “On an ordinary x axis, the waves are not evenly spaced because the logarithm changes more slowly.”**

Hold actual two or three pair corrections on the same x axis, link each to true zero pair and distinct consistent trace styling. Return to the canonical actual_zero_waves handoff; avoid implying these are literal sound recordings.

**Observation:** 2s after “Let us add them together.”.

## d20 — The opening picture returns

**Viewer question:** Can we recover a staircase from those waves?
**Entry:** `actual_zero_waves` | **Exit:** `reconstructed_staircase`

**1. Cue: “Here is the staircase calculated independently from prime powers.”**

Return to same opening x range, exact gold staircase and true baseline x−ln(2π)−½ln(1−x^{−2}) with x>1. Label zero pairs: 0. Plot actual difference with aligned x positions.

**2. Cue: “Add the first pair.”**

Show signed correction arrows at selected exact sample x positions (e.g. 8, 13, 16); animate baseline plus first actual correction continuously at every sample. Maintain exact staircase and count 1. No hand-fit curves.

**Observation:** 2s after “It begins to bend towards the staircase.”.

**3. Cue: “Add four more pairs, then continue until there are twenty.”**

Compute cumulative 1→5→20 pair curves with matching coordinates. Show small incoming wave bundle as a signed delta before morphing cumulative numerical curve; labels update only when terms have been added. Keep independent gold staircase and settled comparison.

**4. Cue: “Look near thirteen.”**

Zoom continuously into exact local staircase at 13 with true upper and lower levels, mark Δ=ln 13 and midpoint. Show 20-pair curve; no finite exact midpoint claim. Preserve axes through zoom.

**Observation:** 2s after “A finite sum of smooth waves cannot jump vertically, but it can turn rapidly near the midpoint and may overshoot.”.

**5. Cue: “Now use fifty pairs.”**

Add 20→50 genuine pair corrections, compare 20 and 50 at the same local viewport. Mark convergence target, not a guarantee of monotonic improvement or exact finite equality. Zoom back to opening composition with count 50 and accurate legends.

**6. Cue: “This is the opening picture again.”**

Return to opening image with now meaningful labels and correct data. Settle reconstructed_staircase anchor and prepare the error question.

**Observation:** 2s after “What changes if every zero lies on the middle line?”.

## d21 — Why one half matters

**Viewer question:** What would an off-line zero change?
**Entry:** `reconstructed_staircase` | **Exit:** `bounded_fluctuation`

**1. Cue: “Gamma determines the rhythm of a correction.”**

Reuse actual first pair and its signed wave with exact ±2√x/|ρ| envelope. Link β to horizontal coordinate, γ to rotation. Label envelope, not total prime-counting error.

**2. Cue: “Imagine a hypothetical zero at real part three quarters, with its required reflected partners.”**

Use warning red hypothetical quartet at β=.25,.75 and ±γ, explicitly not observed zeros; keep actual line and actual zero pair distinct. Plot normalized envelope growth x^{1/2} and x^{3/4} with same scale; explain constants removed only for growth-rate comparison.

**3. Cue: “At one both powers equal one.”**

Animate exact values at x=1,100,10000; x^{3/4} at 100 is 31.6228. Use consistent log-scale axes with labeled units or progressively expand viewport, show ratio x^{1/4}. This is a growth illustration, not an actual reconstructed error.

**Observation:** 2s after “Moving the zero changes the growth rate.”.

**4. Cue: “Return to the staircase and subtract the straight-line trend.”**

Plot exact ψ(x)−x derived from same numerical data; show two actual pair contributions reinforcing or cancelling at selected x values. Distinguish single-pair envelopes from global error. Do not depict a single hypothetical contribution as proof.

**5. Cue: “Here is the remarkable theorem.”**

Introduce |ψ(x)−x|≤C_ε x^{1/2+ε} for x≥X_ε, ε>0 before big-O shorthand. Illustrate conceptual upper/lower bands ±C_ε x^{1/2+ε}, with explicit illustrative constants not claimed as computed theorem constants. Reveal ψ(x)=x+O(x^{1/2+ε}) for every ε>0; equivalence is a theorem, not established here.

**6. Cue: “A sharper classical bound under the hypothesis uses square root of x times log squared x.”**

Show ψ(x)−x=O(√x log²x) under RH, define terms with earlier visual meaning. Return from exact error plot to staircase/trend and actual critical-line image; settle bounded_fluctuation anchor for Chapter 5. No claims about current proof status here.

**Observation:** 2s after “It constrains the distribution as a whole.”.

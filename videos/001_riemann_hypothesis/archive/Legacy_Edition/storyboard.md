# Detailed visual storyboard | The Hidden Pattern Behind Prime Numbers
**Video 001 · Riemann Hypothesis · Visual revision 3 · Draft for approval · 7 December 2026**

## 1. Production summary

Source: uploaded full narration timing manifest (`timestamps(1).json`) and successful validation report (`validation_report(1).json`). The six chapter titles and editorial target come from the repository's existing `outline.md`. This is a visual plan, not implemented animation code. The exact narration text is preserved; no narration regeneration is proposed.

- Runtime: **44:00.000**. Source audio: **38:30.064** (includes existing paragraph/chapter gaps). Additional visual-only time: **05:29.936**.
- 41 independently renderable planned scenes (`s01`–`s41`); preserve `s00` as the infrastructure smoke test. 206 paragraph-level beats and 87 additional exact word-anchored cues. Scene IDs replace the provisional nine-scene plan only when approved.
- Timecodes below are planned final-video times; source times identify cuts in `audio/narration_full.wav`. Additional pauses occur after the source interval, never by stretching or interrupting the narration. Chapter-boundary silence is allocated to the preceding scene.
- **No rendered visuals or pronunciation review yet.** The uploaded report proves technical checks passed, not visual or factual completeness. All timecodes are derived from Edge TTS boundaries, which still require listening.

## 2. Chapter timing

| Chapter | Final interval | Source audio (incl. gaps) | Added visual time | Scenes |
|---|---|---:|---:|---:|
| ch01 · The mystery of prime numbers | 00:00.000–07:02.804 | 06:01.542 | 01:01.262 | 8 |
| ch02 · Discovering the hidden mathematical bridge | 07:02.804–13:19.661 | 05:20.846 | 00:56.011 | 5 |
| ch03 · Entering the complex world | 13:19.661–21:39.322 | 07:23.652 | 00:56.009 | 8 |
| ch04 · The secret encoded in the zeros | 21:39.322–33:37.806 | 10:09.964 | 01:48.520 | 10 |
| ch05 · The pursuit of a proof | 33:37.806–39:59.842 | 06:02.782 | 00:19.254 | 6 |
| ch06 · What it means for mathematics | 39:59.842–44:00.000 | 03:31.278 | 00:28.880 | 4 |
| **Total** | **00:00.000–44:00.000** | **38:30.064** | **05:29.936** | **41** |

Chapter timings are deliberately near the repository's editorial targets (7/7/8/12/6/4 minutes), not forced to them. The original user-approved six titles are preserved. Chapter IV is the climax; Chapter V has a dated evidence-to-proof narrative.

## 3. Visual direction and implementation contract

**Look:** original, restrained mathematical documentary on a deep slate background, not a copy of 3Blue1Brown. Use thin precise axes, warm gold arithmetic, cyan trends/real component, lavender complex zeros/imaginary component, and coral only for warnings or explicitly hypothetical exceptions. Text uses DejaVu Sans as configured and validated; MathTex renders equations. Dark cinematic look is a proposed video-specific decision, not a change to the user's presentation template preference.

| Role | Color |
|---|---|
| Background | `#101722` |
| Text | `#F3F4F6` |
| Muted | `#9CA9B8` |
| Axes | `#536579` |
| Prime arithmetic | `#F4C66A` |
| Analytic trend real | `#6DD3E7` |
| Zeros imaginary | `#B9A3F4` |
| Hypothetical warning | `#F28C82` |

**Frame:** Fixed 16:9 logical canvas; final default UHD 3840×2160 at 60 fps, with resolution and fps controlled exclusively by `config/rendering.yaml`. Use Cairo and independent low-resolution scene previews. Keep at least 5% safe margins. Target equation labels ≥32 px at 1080p and main titles ≥56 px; reserve bottom area if subtitles are enabled. All axis ticks and labels must be readable at normal playback size. Maintain consistent math notation and semantic colors, with textual labels so color is not the only signal.

**Motion:** animate the math itself (factor selection, graph drawing, camera zooms tied to scale, term morphs, synchronized projections). One focal object at a time; no unnecessary 3D, particle backgrounds, continuous camera drift, or long decorative interludes. Use a single shared canvas coordinate system for comparable graphs. Scene transitions should preserve the last meaningful object or match cut to the next; avoid crossfades that remove labels mid-equation.

**Timing:** each beat begins at the recorded paragraph start, with exact first-word time in YAML and selected word cues. For longer beats, build intermediate motions in the stated sequence. Use scene-local offsets = final-video cue minus scene start. Cues are trigger points, not necessarily animation end times; do not let an animation run past its next incompatible cue. Existing source gaps remain in the audio. Extra holds are silence with purposeful demonstrations, not frozen filler. Use cumulative frame/sample quantization at assembly to avoid drift (round frame boundaries globally, not every duration independently).

**Source and mathematical policy:** actual computed curves, primes, and zeros must originate in deterministic math routines separate from Manim scene classes. Every hypothetical point, schematic diagram, finite approximation, and historical statement must be labelled. Verify rights before using archival images or actual source screenshots. Default to typeset cards with direct source attribution; never fabricate a manuscript or terminal log. No proof derivation is implied by generic diagrams.

**Status note:** the script discusses the formal proof announced on 20 November 2026 and the Lean FRO/Mathlib certification on 21 November. Clay's dated 4 December update and its prize rules are a separate matter. As of the report's cutoff, do not imply a prize was awarded or simply call RH unsolved. Verify the status again immediately before publication.

## 4. Scene-by-scene storyboard

**Transition choreography:** [All 40 boundary transformations](transitions.md) are integrated into this storyboard via the machine-readable [transitions.json](transitions.json). Each outgoing scene owns its motion window and both scenes must share the exact anchor composition. No extra runtime. The transition plan takes precedence over conflicting pause/entry/exit directions.

**Revision 3 [seamless transition plan](transitions.md) supersedes earlier boundary instructions; revision 2 choreography governs narrated beats.** The detailed word cues and original narration remain unchanged. Choreography windows use existing paragraph timecodes, not newly inferred word times. Match outgoing/incoming anchor compositions across independently rendered scenes. See [visual_direction.md](visual_direction.md) for staging and review criteria.

Each beat includes its actual narration segment, final video interval, and specific screen action. Exact audio-source ranges and all word triggers are stored in `storyboard.yaml`. A scene's final pause is included in its stated interval.

### Chapter 1 · The mystery of prime numbers
**00:00.000–07:02.804** · 8 scenes

#### s01 · Cold open: the hidden staircase
**Final time:** 00:00.000–01:01.432 · **Duration:** 61.432s · **Audio source:** 00:00.000–00:50.930
**Components:** `explicit_formula`, `critical_strip`, `title_card`. **Source anchors:** [B6](https://terrytao.wordpress.com/2021/02/12/246b-notes-4-the-riemann-zeta-function-and-the-prime-number-theorem/), [B3](https://dlmf.nist.gov/25.10), [A4](https://www.claymath.org/news/millennium-prize-problems-update/), [D2](https://leanprover-community.github.io/blog/posts/riemann-hypothesis/).

**Discovery question:** Can the same oscillations explain an integer pattern?

**Continuity:** `opening_dark_canvas` → `prime_row_1_30`.

**Choreography (final-video times):**

- 00:00.000–00:18.058 · ch01_p001–ch01_p002: Open already on three actual correction curves on a common x domain. On combine, merge them with baseline and add precomputed pairs up to N=20 (show N). Reveal independent gold ψ reference only at staircase cue; highlight jumps at prime powers including 4 and 8.
- 00:18.308–00:46.302 · ch01_p003–ch01_p004: Pin x=13, match half symbol to the critical line; keep the puzzle in view while title and dated proof note enter as small overlays.
- 00:46.552–00:50.680 · ch01_p005: Rewind along the plot axis; transform integer ticks into tiles and preserve gold 13.

**Visual QA:** Actual pair corrections and independently computed ψ₀; finite approximation distinguished from exact staircase.

**ch01_p001 · 00:00.000–00:07.344**
> Look at these waves. Individually, they don't look particularly remarkable. But watch what happens when we combine them.

Visual: Begin with three separate oscillations from actual conjugate zeta-zero pairs over x=2..60; combine into the truncated reconstruction on one shared scale, not a pure sum without baseline.

Word cues: `00:06.200` “combine them” → merge correction curves.

**ch01_p002 · 00:07.594–00:18.058**
> A staircase begins to emerge. Its jumps mark prime numbers and their powers. Each wave comes from a zero of a function defined on the complex plane.

Visual: On staircase reveal, overlay the independently calculated gold midpoint-aware ψ staircase, and mark 2,3,4,5,7,8,9,13 as prime powers where appropriate; label finite approximation and zero contribution.

Word cues: `00:07.882` “staircase” → overlay exact staircase; `00:11.132` “prime numbers” → highlight actual prime-power jumps.

**ch01_p003 · 00:18.308–00:24.572**
> What could a wave possibly have to do with the number thirteen? And why does the number one half matter so much?

Visual: Freeze at x=13 with a vertical guide, then match the half symbol to the vertical critical line; reserve the explanation for chapter IV.

**ch01_p004 · 00:24.822–00:46.302**
> For more than a century and a half, those questions have drawn mathematicians into the story of the Riemann Hypothesis, a problem with a million-dollar prize attached to it. In November 2026, an independently checked formal proof brought the story to a remarkable new chapter. But the mathematical mystery is worth understanding on its own.

Visual: Show title The Hidden Pattern Behind Prime Numbers, $1,000,000 as historical prize, then dated Nov 2026 formal verification card without trophy or award claim.

Word cues: `00:32.834` “million-dollar” → prize card; `00:35.447` “November 2026” → dated formal-proof card.

**ch01_p005 · 00:46.552–00:50.680**
> Let's rewind the animation, all the way back to the whole numbers.

Visual: Reverse the camera framing from staircase to integer row 1–30; keep gold prime identity for next scene.

**Visual-only pause:** 00:50.930–01:01.432 (10.502s). undefined

**Acceptance check:** Compute baseline and pair corrections, verify ψ₀ midpoint at prime powers; no arbitrary waves or exact finite-reconstruction claim.

#### s02 · The pattern of primes
**Final time:** 01:01.432–01:48.418 · **Duration:** 46.986s · **Audio source:** 00:50.930–01:29.164
**Components:** `integer_grid`, `ulam_spiral`, `number_line`. **Source anchors:** [H3](https://mathshistory.st-andrews.ac.uk/Extras/Ulam_spiral/), [A5](https://www.claymath.org/library/annual_report/ar2004/04report_riemann.pdf).

**Discovery question:** What happens when the same integers are rearranged?

**Continuity:** `prime_row_1_30` → `prime_tiles_factor_60`.

**Choreography (final-video times):**

- 01:01.432–01:18.026 · ch01_p006–ch01_p007: Classify 1–5 using divisibility; make 4 a 2×2 square, keep 1 neutral, then extend the same row through 30.
- 01:18.276–01:37.294 · ch01_p008–ch01_p009: Move labeled tiles along a square spiral; after 49 dissolve to a computed dot field and zoom out to 101×101. Trace one diagonal and expose an empty region.
- 01:37.544–01:39.416 · ch01_p010: Return to the first prime tiles; keep the visual object in view under the question.

**Visual QA:** Check coordinates and primes against sieve; no random dots.

**ch01_p006 · 01:01.432–01:15.112**
> One, two, three, four, five. Keep only the numbers greater than one whose only positive divisors are one and themselves. Two lights up. Three lights up. Four disappears. Five lights up.

Visual: Reveal 1–5 on the row; reject 1 explicitly, highlight 2 and 3, dim 4 with its 2×2 factor, highlight 5; leave other labels stationary.

Word cues: `01:09.844` “Two lights up” → highlight 2; `01:11.082` “Three lights up” → highlight 3; `01:12.332` “Four disappears” → dim 4; `01:13.744` “Five lights up” → highlight 5.

**ch01_p007 · 01:15.362–01:18.026**
> The numbers that remain are the primes.

Visual: Extend through 30, gold for primes, grey for composites, 1 neutral; display prime definition once.

**ch01_p008 · 01:18.276–01:31.572**
> Arrange the integers in a square spiral, and highlight only the primes. This is the Ulam spiral. Diagonal streaks emerge as the picture grows, with crowded regions and empty ones.

Visual: Spiral 1–49 cell by cell, then dissolve numerals into computed dots and zoom out to 101×101 grid; highlight a diagonal as a pattern, not a theorem about infinitely many primes.

**ch01_p009 · 01:31.822–01:37.294**
> Nothing was selected at random. The rule is exact. The pattern is intricate.

Visual: Hold exact rule in a small caption while switching between labelled local view and large field; no random generation.

**ch01_p010 · 01:37.544–01:39.416**
> Can we explain it?

Visual: Dim everything except a question card: Can we explain it? Preserve a small prime row as transition.

**Visual-only pause:** 01:39.666–01:48.418 (8.752s). undefined

**Acceptance check:** Verify spiral coordinate orientation and sieve against known primes; 1 neither prime nor composite.

#### s03 · The atoms of multiplication
**Final time:** 01:48.418–02:31.173 · **Duration:** 42.755s · **Audio source:** 01:29.164–02:06.668
**Components:** `factor_tree`, `equation_morph`. **Source anchors:** [A5](https://www.claymath.org/library/annual_report/ar2004/04report_riemann.pdf), [B6](https://terrytao.wordpress.com/2021/02/12/246b-notes-4-the-riemann-zeta-function-and-the-prime-number-theorem/).

**Discovery question:** Do different factorisation paths end in the same leaves?

**Continuity:** `prime_tiles_factor_60` → `factor_leaf_row`.

**Choreography (final-video times):**

- 01:48.418–02:04.234 · ch01_p011: Start 60 between two paths; expand 4×15 left and 6×10 right. Keep left leaves visible while right branches grow.
- 02:04.484–02:16.614 · ch01_p012–ch01_p013: Move corresponding leaves into matching columns; collapse paired 2s into the exponent before naming the theorem.
- 02:16.864–02:25.672 · ch01_p014: Compress the factor tree into gold prime tiles with product signs, then into a prime list.

**Visual QA:** Same multiset (2,2,3,5), not merely a set; example illustrates, not proves, uniqueness.

**ch01_p011 · 01:48.418–02:04.234**
> Consider sixty. Break it into four times fifteen, then break four into two times two, and fifteen into three times five. Start differently, with six times ten, and eventually we arrive at exactly the same collection of prime factors.

Visual: Place two 60 trees side by side; left 4×15→2×2 and 3×5, right 6×10→2×3 and 2×5. Build each branch when spoken.

Word cues: `01:50.630` “four times fifteen” → left branch; `01:58.306` “six times ten” → right branch.

**ch01_p012 · 02:04.484–02:07.028**
> Two, two, three and five.

Visual: Collect both leaf sets into aligned gold tiles 2,2,3,5; animate matching pairs, not different multiplicities.

**ch01_p013 · 02:07.278–02:16.614**
> This is the fundamental theorem of arithmetic. Every whole number greater than one is a product of primes, uniquely determined apart from their order.

Visual: Transform leaves into 60=2²×3×5, then reveal theorem: unique up to order, n>1.

**ch01_p014 · 02:16.864–02:25.672**
> Primes are not merely a special collection of numbers. They are the ingredients from which multiplication constructs every other integer greater than one.

Visual: Show several composite tiles rebuilt from prime factors; return to 60 and fade to an open-ended prime list.

**Visual-only pause:** 02:25.922–02:31.173 (5.251s). undefined

**Acceptance check:** Assert both trees have same leaf multiset and product 60.

#### s04 · Euclid and the infinite supply
**Final time:** 02:31.173–03:12.197 · **Duration:** 41.024s · **Audio source:** 02:06.668–02:41.566
**Components:** `number_line`, `equation_morph`, `proof_card`. **Source anchors:** [A5](https://www.claymath.org/library/annual_report/ar2004/04report_riemann.pdf).

**Discovery question:** Can a finite list contain all primes?

**Continuity:** `factor_leaf_row` → `prime_line_open_end`.

**Choreography (final-video times):**

- 02:31.173–02:34.509 · ch01_p015: Reuse gold prime tiles in a symbolic p1…pk list with a closed bracket.
- 02:34.759–02:57.809 · ch01_p016–ch01_p017: Multiply into P, add a separate unit; for each listed p show divisible blocks plus remainder 1. Highlight an unlisted prime divisor q, not necessarily P+1 itself.
- 02:58.059–03:05.821 · ch01_p018–ch01_p019: Open the bracket and extend the number line; do not identify q as the next prime.

**Visual QA:** Euclid proof requires a prime divisor, not primality of P+1.

**ch01_p015 · 02:31.173–02:34.509**
> Could there be a final ingredient? A largest prime?

Visual: Draw a finite boxed list p₁,…,pₖ and question the last item.

**ch01_p016 · 02:34.759–02:50.191**
> Euclid's argument, in a modern form, is wonderfully economical. Imagine that the list of primes in front of you is complete. Multiply all of them together, and add one. Dividing this new number by any prime on your list leaves remainder one.

Visual: Build N=p₁⋯pₖ+1; highlight the +1 and show a remainder strip N mod pⱼ=1 for every listed pⱼ.

Word cues: `02:42.984` “Multiply” → build product; `02:45.021` “add one” → highlight +1; `02:49.071` “remainder one” → remainder strips.

**ch01_p017 · 02:50.441–02:57.809**
> But the number is greater than one, so it has a prime divisor. That divisor cannot be on your supposedly complete list.

Visual: Show N>1 and an unnamed prime divisor q outside the box; do not imply N itself is always prime.

**ch01_p018 · 02:58.059–03:03.627**
> The contradiction tells us that however far we travel, there will always be another prime.

Visual: Cross out the completeness assumption, open the box to the right, and display Infinitely many primes.

**ch01_p019 · 03:03.877–03:05.821**
> How far will we have to travel?

Visual: Extend the number line, leave an empty interval ahead as a visual question.

**Visual-only pause:** 03:06.071–03:12.197 (6.126s). undefined

**Acceptance check:** Check N mod each listed prime equals 1; q is a divisor, not necessarily N.

#### s05 · How large can a prime gap be?
**Final time:** 03:12.197–04:13.247 · **Duration:** 61.050s · **Audio source:** 02:41.566–03:33.864
**Components:** `number_line`, `equation_morph`, `proof_card`. **Source anchors:** [A5](https://www.claymath.org/library/annual_report/ar2004/04report_riemann.pdf), [B6](https://terrytao.wordpress.com/2021/02/12/246b-notes-4-the-riemann-zeta-function-and-the-prime-number-theorem/).

**Discovery question:** Can an interval of consecutive integers have no prime at all?

**Continuity:** `prime_line_open_end` → `gap_cursor_line`.

**Choreography (final-video times):**

- 03:12.197–03:22.373 · ch01_p020: Bracket gaps 11–13 and 23–29 on the same number line.
- 03:22.623–03:46.537 · ch01_p021–ch01_p022: Form 6! as product tiles; under aligned 722–726 show divisor 2…6 by highlighting a matching factor of 720 and the added divisor.
- 03:46.787–04:04.245 · ch01_p023–ch01_p024: Generalize to n!, stretch the composite run, then return to the prime row and cursor.

**Visual QA:** n!+2 through n!+n composite; do not assert 721 or 727 prime from construction.

**ch01_p020 · 03:12.197–03:22.373**
> Eleven and thirteen are separated by two. Twenty-three and twenty-nine are separated by six. Can gaps between consecutive primes be arbitrarily large?

Visual: Place 11 and 13 on a measured line with gap 2; pan to 23 and 29 with gap 6; show composites in between.

**ch01_p021 · 03:22.623–03:33.447**
> Take six factorial, the product of the integers from one to six. It equals seven hundred and twenty. Now add two, three, four, five and six.

Visual: Build 6!=720 and five consecutive labels 722–726, aligned above factors 2–6.

Word cues: `03:28.035` “seven hundred and twenty” → show 720; `03:29.885` “Now add” → show five consecutive labels.

**ch01_p022 · 03:33.697–03:46.537**
> Seven hundred and twenty-two is divisible by two. Seven hundred and twenty-three is divisible by three. Seven hundred and twenty-four is divisible by four. The same argument applies to the remaining numbers.

Visual: Reveal 722=2×361, 723=3×241, 724=4×181, 725=5×145, 726=6×121; muted composite marks.

**ch01_p023 · 03:46.787–03:57.803**
> Replace six factorial with a much larger factorial and the construction gives a much longer stretch of composites. So no fixed upper limit on prime gaps can exist.

Visual: Generalize N!+k=k(N!/k+1), 2≤k≤N; extend the symbolic run of N−1 composites, not an actual uncomputed large interval.

**ch01_p024 · 03:58.053–04:04.245**
> An infinite supply of primes, and arbitrarily long intervals without any. Both are true.

Visual: Split screen: infinite prime supply vs arbitrarily long composite runs; hold both true statements before transitioning to count.

**Visual-only pause:** 04:04.495–04:13.247 (8.752s). undefined

**Acceptance check:** Assert factorial and every displayed factorization; prove symbolic composite run.

#### s06 · The prime-counting staircase
**Final time:** 04:13.247–05:10.591 · **Duration:** 57.344s · **Audio source:** 03:33.864–04:22.456
**Components:** `prime_count`, `axes`, `number_line`. **Source anchors:** [B4](https://dlmf.nist.gov/25.16), [B6](https://terrytao.wordpress.com/2021/02/12/246b-notes-4-the-riemann-zeta-function-and-the-prime-number-theorem/).

**Discovery question:** What becomes regular when we count rather than predict the next prime?

**Continuity:** `gap_cursor_line` → `pi_curve_1e6`.

**Choreography (final-video times):**

- 04:13.247–04:35.313 · ch01_p025–ch01_p026: Slide the gap cursor right, raising a staircase step above the same number line at each prime; show π(10)=4 before scaling.
- 04:35.563–04:46.243 · ch01_p027: Read x and π(x) from cursor projections; introduce notation after the picture.
- 04:46.493–05:01.589 · ch01_p028: Zoom from 100 to 1000 to 10^6 using explicit axis rescaling and counts; retain a small individual-step inset.

**Visual QA:** Exact step height one at primes, right-continuous π; disclose large-scale sampling.

**ch01_p025 · 04:13.247–04:21.623**
> Perhaps we should ask a different question. Instead of asking where the next prime is, ask how many primes we have encountered so far.

Visual: Move a scanning cursor along integers; replace next-prime question with cumulative counter.

**ch01_p026 · 04:21.873–04:35.313**
> Draw a graph that starts at zero and rises by one whenever we encounter a prime. At ten, the height is four. At one hundred, twenty-five. At one thousand, one hundred and sixty-eight.

Visual: Build exact right-continuous π(x) jumps at primes, first x≤10 then 100 then 1000; show values 4,25,168 on guides.

Word cues: `04:27.135` “At ten” → guide at 10; `04:29.523` “At one hundred” → guide at 100; `04:31.986` “At one thousand” → guide at 1000.

**ch01_p027 · 04:35.563–04:46.243**
> We call this staircase pi of x, the prime-counting function. Its input is a number on our horizontal axis, and its output is how many primes do not exceed that number.

Visual: Write π(x)=#{p≤x:p prime}, label axes x and count, highlight a horizontal interval with no jump.

**ch01_p028 · 04:46.493–05:01.589**
> Zoom out. At a thousand, we can still see individual jumps. At a million, there are seventy-eight thousand, four hundred and ninety-eight primes. From sufficiently far away, the staircase begins to look surprisingly smooth.

Visual: Rescale to x=10⁶, display 78,498 and an inset retaining exact small steps; large-scale plot may be sampled but explicitly marked as such.

**Visual-only pause:** 05:01.839–05:10.591 (8.752s). undefined

**Acceptance check:** Check π(10), π(100), π(1000), π(10⁶); preserve right continuity.

#### s07 · Gauss, the trend and logarithmic integral
**Final time:** 05:10.591–06:31.155 · **Duration:** 80.564s · **Audio source:** 04:22.456–05:35.144
**Components:** `density_windows`, `prime_count`, `integral_area`, `timeline`. **Source anchors:** [A5](https://www.claymath.org/library/annual_report/ar2004/04report_riemann.pdf), [B4](https://dlmf.nist.gov/25.16), [B6](https://terrytao.wordpress.com/2021/02/12/246b-notes-4-the-riemann-zeta-function-and-the-prime-number-theorem/).

**Discovery question:** Why does the staircase look smooth from far away?

**Continuity:** `pi_curve_1e6` → `pi_li_overlay`.

**Choreography (final-video times):**

- 05:10.591–05:34.183 · ch01_p029: Compare computed prime densities in windows at increasing x; relate to a 1/log x curve without claiming an exact local law.
- 05:34.433–06:04.011 · ch01_p030–ch01_p031: Overlay x/log x on π; separate the ratio tending to 1 from an absolute gap.
- 06:04.261–06:23.029 · ch01_p032: Replace constant density rectangle by variable-height slices, accumulate into li; label lower limit 2 and li(2) offset if using conventional li.

**Visual QA:** Distinguish density estimate, asymptotic ratio, and conventional logarithmic integral.

**ch01_p029 · 05:10.591–05:34.183**
> A young Carl Friedrich Gauss examined tables of primes around the end of the eighteenth century. Looking beyond individual gaps, he found evidence of a slowly changing average density: roughly one divided by the natural logarithm of x. Imagine comparing windows of integers at progressively larger scales. The fraction coloured gold falls, but the fall has a recognisable shape.

Visual: Show Gauss historical date band and computed equal-width windows at increasing scales; compare empirical fractions to 1/log x without claiming monotonic local density.

**ch01_p030 · 05:34.433–05:52.577**
> A first approximation is x divided by the natural logarithm of x. In 1896, Hadamard and de la Vallée Poussin independently proved that the ratio of the actual prime count to this approximation tends to one as x tends to infinity. This is the prime number theorem.

Visual: Overlay cyan x/log x on gold π(x); at 1896 reveal Hadamard and de la Vallée Poussin and limit π(x)/(x/log x)→1.

Word cues: `05:39.258` “In 1896” → historical date; `05:44.533` “ratio” → highlight limit.

**ch01_p031 · 05:52.827–06:04.011**
> Notice the distinction. The theorem does not say the difference between the two curves tends to zero. A difference can grow and still become small relative to something growing much faster.

Visual: Separate absolute and relative discrepancy using toy curves x and x+√x, clearly labelled analogy, then restore real prime graph.

**ch01_p032 · 06:04.261–06:23.029**
> Instead of using a single density for every number below x, accumulate the changing density along the number line. This gives the logarithmic integral. On the graph, tiny slices of area accumulate into an estimate of the number of primes. Zoom out. The two curves almost merge.

Visual: Accumulate slices of 1/log t for t≥2; write li(x)=li(2)+∫₂ˣdt/log t, include constant for consistent conventional li; overlay curve and zoom out.

**Visual-only pause:** 06:23.279–06:31.155 (7.876s). undefined

**Acceptance check:** Use conventional li, not ∫₂ˣ alone, and distinguish toy relative-error illustration.

#### s08 · The information left behind
**Final time:** 06:31.155–07:02.804 · **Duration:** 31.649s · **Audio source:** 05:35.144–06:01.542
**Components:** `residual_plot`, `prime_count`, `chapter_card`. **Source anchors:** [B4](https://dlmf.nist.gov/25.16), [B6](https://terrytao.wordpress.com/2021/02/12/246b-notes-4-the-riemann-zeta-function-and-the-prime-number-theorem/).

**Discovery question:** What information disappeared when we smoothed the primes?

**Continuity:** `pi_li_overlay` → `residual_trace`.

**Choreography (final-video times):**

- 06:31.155–06:44.389 · ch01_p033–ch01_p034: Measure signed vertical distance between π and li with moving cursor; transfer each arrow to residual panel; upper curves remain faint.
- 06:44.639–06:56.553 · ch01_p035–ch01_p036: Trace residual with zero baseline, isolate irregularity as the unresolved object.

**Visual QA:** Residual is π−li, not ψ−x; do not invent a zero crossing.

**ch01_p033 · 06:31.155–06:34.875**
> Now subtract the smooth curve from the actual staircase.

Visual: Subtract the cyan li curve from gold π and move actual differences into an aligned lower residual plot.

**ch01_p034 · 06:35.125–06:44.389**
> All the details that seemed to disappear are back. There are rises and falls. The residual is not a constant and not a simple periodic pattern.

Visual: Zoom vertically on E(x)=π(x)−li(x); use zero baseline and signed excursions, not invented waveform.

**ch01_p035 · 06:44.639–06:53.087**
> We have found a law governing the average distribution of primes. But explaining the deviation from that average is an entirely different challenge.

Visual: Split trend and residual; display average distribution versus deviation as separate questions.

**ch01_p036 · 06:53.337–06:56.553**
> Where is the information that the smooth curve has lost?

Visual: Hold residual with a question, then morph its baseline into the opening series for chapter II.

**Visual-only pause:** 06:57.553–07:02.804 (5.251s). undefined

**Acceptance check:** Residual calculated from same x samples and same li convention.

### Chapter 2 · Discovering the hidden mathematical bridge
**07:02.804–13:19.661** · 5 scenes

#### s09 · When infinitely many terms converge
**Final time:** 07:02.804–08:14.832 · **Duration:** 72.028s · **Audio source:** 06:01.542–07:04.818
**Components:** `series_tiles`, `number_line`, `proof_card`. **Source anchors:** [B1](https://dlmf.nist.gov/25.2), [B6](https://terrytao.wordpress.com/2021/02/12/246b-notes-4-the-riemann-zeta-function-and-the-prime-number-theorem/).

**Discovery question:** What makes infinitely many small quantities add to something finite?

**Continuity:** `residual_trace` → `convergent_series_tiles`.

**Choreography (final-video times):**

- 07:02.804–07:29.704 · ch02_p001–ch02_p003: Transition from residual to unit strip and wall; animate 1/2,1/4,1/8… leaving visible remainder.
- 07:29.954–07:59.796 · ch02_p004–ch02_p005: Swap to harmonic terms on same scale, regroup 3–4,5–8,… into blocks with lower bound 1/2.
- 08:00.046–08:05.830 · ch02_p006: Compare two accumulated lengths and reveal why harmonic blocks keep growing.

**Visual QA:** Exact groups and inequalities; finite geometric partial sum does not reach wall.

**ch02_p001 · 07:02.804–07:08.444**
> The answer begins with something that seems to have nothing to do with prime numbers: an infinite sum.

Visual: Clear residual and open chapter II on a sum with ellipsis.

**ch02_p002 · 07:08.694–07:19.518**
> Imagine walking towards a wall. On the first step, cover half the distance. On the next, half the distance that remains. Then half again. And again.

Visual: Move a marker from 0 to 1/2, 3/4, 7/8, 15/16 toward wall at 1; keep target visible.

Word cues: `07:11.294` “first step” → first move; `07:14.969` “half the distance that remains” → second move.

**ch02_p003 · 07:19.768–07:29.704**
> The steps become smaller, and their accumulated length approaches the original distance to the wall. There are infinitely many terms, but the sum has a finite limit.

Visual: Show partial sum 1−2⁻ᴺ and shrinking remainder 2⁻ᴺ, with a dashed limit marker, not a final finite step reaching wall.

**ch02_p004 · 07:29.954–07:41.474**
> Not every infinite sum behaves this way. Consider one plus a half plus a third plus a quarter, and so on. The terms approach zero, but the accumulated sum grows without bound.

Visual: Switch to harmonic partial-sum bars that increase; terms shrink separately, cumulative total grows.

**ch02_p005 · 07:41.724–07:59.796**
> We can see why by grouping the terms. One third and one quarter add to more than a half. The next four terms, from one fifth through one eighth, add to at least a half. The next eight terms do the same. We can form infinitely many such groups, each contributing at least a half.

Visual: Group 1/3+1/4, 1/5+…+1/8, etc., each ≥1/2; animate rectangles under group braces and a lower-bound staircase.

**ch02_p006 · 08:00.046–08:05.830**
> Making individual terms smaller is not enough. They have to become small sufficiently quickly.

Visual: Compare convergent versus divergent partial sums; hold the distinction before changing exponent.

**Visual-only pause:** 08:06.080–08:14.832 (8.752s). undefined

**Acceptance check:** Test finite geometric sum and harmonic grouping inequality.

#### s10 · Euler's Basel problem and zeta
**Final time:** 08:14.832–09:45.025 · **Duration:** 90.193s · **Audio source:** 07:04.818–08:25.384
**Components:** `series_tiles`, `equation_morph`, `real_function`. **Source anchors:** [B1](https://dlmf.nist.gov/25.2).

**Discovery question:** What changes when denominators are squared, cubed or raised further?

**Continuity:** `convergent_series_tiles` → `zeta_sum_row`.

**Choreography (final-video times):**

- 08:14.832–08:42.802 · ch02_p007–ch02_p008: Replace 1/n tiles by 1/n² on same baseline; display target Basel value only when spoken, without pretending to prove it.
- 08:43.052–09:17.728 · ch02_p009–ch02_p011: Use exponent tracker with live partial sum and independently evaluated ζ(s); morph square to cube to fourth power.
- 09:17.978–09:35.148 · ch02_p012–ch02_p013: Move s toward 1 from right with separate overflow scale; spotlight denominators rather than an unexplained pole graphic.

**Visual QA:** Series only s>1 here; no finite-N equality to ζ or decorative proof of Basel identity.

**ch02_p007 · 08:14.832–08:24.768**
> Now change the rule. Instead of dividing one by each whole number, divide one by its square. One plus a quarter plus a ninth plus a sixteenth, and so on.

Visual: Transform 1/n to 1/n² term by term, show exact first four fractions.

**ch02_p008 · 08:25.018–08:42.802**
> Finding this exact sum was the famous Basel problem. Euler established that it equals pi squared divided by six. Why should the constant associated with circles appear in a sum of reciprocal squares? Euler's discovery is a first taste of the unexpected connections hidden in infinite series.

Visual: Reveal ζ(2)=π²/6≈1.644934 with a small circle motif as a question only; no fabricated geometric proof.

**ch02_p009 · 08:43.052–08:52.196**
> What happens if we vary the exponent? Replace the square by a cube. Or the fourth power. Or an arbitrary real number greater than one.

Visual: Animate exponent control s=2→3→4 with reciprocal bars shrinking.

**ch02_p010 · 08:52.446–08:59.286**
> We get a function, called the zeta function, which assigns to each exponent the sum of all the reciprocal powers.

Visual: Define ζ(s)=∑ₙ≥₁n⁻ˢ for real s>1; collapse term row into sigma notation.

**ch02_p011 · 08:59.536–09:17.728**
> At two, the output is about one point six four five. At three, it is about one point two zero two. At four, a little above one point zero eight. As the exponent becomes very large, every term except the first becomes tiny, and the sum approaches one.

Visual: Plot actual ζ(s) for s>1, mark values at 2,3,4 and limit 1; values computed before render.

**ch02_p012 · 09:17.978–09:28.298**
> Move in the opposite direction, towards the exponent one, and the function grows without bound. At one, we recognise the divergent harmonic series.

Visual: Move cursor toward 1 from right with adaptive y-axis; show vertical dashed line at 1 and harmonic series diverging.

**ch02_p013 · 09:28.548–09:35.148**
> So far, all we have done is add terms involving every positive integer. Where could the primes be hiding?

Visual: Freeze formula sum over all integers; question where primes enter.

**Visual-only pause:** 09:35.398–09:45.025 (9.627s). undefined

**Acceptance check:** Test ζ(2), ζ(3), ζ(4), valid real range and limiting labels.

#### s11 · One geometric series per prime
**Final time:** 09:45.025–10:47.357 · **Duration:** 62.332s · **Audio source:** 08:25.384–09:18.964
**Components:** `series_tiles`, `equation_morph`. **Source anchors:** [B1](https://dlmf.nist.gov/25.2), [B6](https://terrytao.wordpress.com/2021/02/12/246b-notes-4-the-riemann-zeta-function-and-the-prime-number-theorem/).

**Discovery question:** Can we isolate the contribution of a single prime?

**Continuity:** `zeta_sum_row` → `prime_geometric_rows`.

**Choreography (final-video times):**

- 09:45.025–10:01.739 · ch02_p014–ch02_p015: Extract powers 1,2,4,8… from integer row; reciprocal terms directly underneath.
- 10:01.989–10:24.871 · ch02_p016–ch02_p017: Shift a copy by one term below original, align and cancel common terms; derive S(1−r)=1 under |r|<1.
- 10:25.121–10:38.355 · ch02_p018–ch02_p019: Collapse to p=2 fraction; duplicate geometry for 3,5,7 and keep exponent choices visible.

**Visual QA:** Ratio p^(-s); geometric condition |r|<1; full Euler product only Re(s)>1.

**ch02_p014 · 09:45.025–09:49.705**
> Euler's insight was to look at the same infinite sum in an entirely different way.

Visual: Reveal Euler's identity in two empty panels, sum on left and placeholder on right.

**ch02_p015 · 09:49.955–10:01.739**
> Start with one prime, two. Write down all the powers of two: one, two, four, eight, sixteen. Then raise each to the negative power s and add the resulting terms.

Visual: Build powers 1,2,4,8,16 and transform into 1,2⁻ˢ,4⁻ˢ,8⁻ˢ,16⁻ˢ; each tile retains base identity.

**ch02_p016 · 10:01.989–10:08.901**
> This is a geometric series. Each term is the previous term multiplied by two to the negative s.

Visual: Bracket common ratio r=2⁻ˢ, connect terms with equal-ratio arrows.

**ch02_p017 · 10:09.151–10:24.871**
> For a geometric series whose ratio has magnitude less than one, the infinite sum is one divided by one minus the ratio. You can derive this by multiplying the series by its ratio, subtracting, and noticing that almost every term cancels.

Visual: Derive S_N−rS_N=1−r^(N+1), then take N→∞ if abs(r)<1; align terms to cancel in a clean two-row equation.

**ch02_p018 · 10:25.121–10:31.865**
> So the sum over powers of two becomes a single fraction. One over one minus two to the negative s.

Visual: Substitute r=2⁻ˢ and box factor 1/(1−2⁻ˢ).

**ch02_p019 · 10:32.115–10:38.355**
> Do the same for three. Then five. Then seven. Each prime gets its own factor.

Visual: Duplicate factor cards for 3,5,7, dots for later primes; distinct labels and fixed factor order.

**Visual-only pause:** 10:38.605–10:47.357 (8.752s). undefined

**Acceptance check:** Geometric ratio must have modulus <1; all exponents correct.

#### s12 · Build every integer exactly once
**Final time:** 10:47.357–12:04.862 · **Duration:** 77.505s · **Audio source:** 09:18.964–10:18.966
**Components:** `factor_selector`, `factor_tree`, `equation_morph`. **Source anchors:** [B1](https://dlmf.nist.gov/25.2), [B6](https://terrytao.wordpress.com/2021/02/12/246b-notes-4-the-riemann-zeta-function-and-the-prime-number-theorem/).

**Discovery question:** Which choices of prime powers construct an integer exactly once?

**Continuity:** `prime_geometric_rows` → `unique_tuple_product`.

**Choreography (final-video times):**

- 10:47.357–11:12.673 · ch02_p020–ch02_p022: Use fixed exponent columns and highlight one choice per prime row including k=0; selected tiles connect to product term.
- 11:12.923–11:36.515 · ch02_p023: Show target 12 before spoken answer; select 4,3,1 at existing cue, then do 30 with 2,3,5. Reuse matching factor leaves from chapter I.
- 11:36.765–11:47.109 · ch02_p024: Map tuples to ordered integer terms; show finite prime list omits 7-containing integers.

**Visual QA:** 45 uses exponents (0,2,1); one selection per prime, no duplicate denominator.

**ch02_p020 · 10:47.357–10:51.413**
> Here is the surprising step. Multiply the factors together.

Visual: Join the prime factors with multiplication signs; leave space for expanded rows.

**ch02_p021 · 10:51.663–11:07.263**
> It is easier to understand what is happening if we expand each factor back into its geometric series. In the factor for two, choose a power of two. In the factor for three, choose a power of three. In the factor for five, a power of five.

Visual: Expand rows for primes 2,3,5 with exponents 0,1,2,3…; show selection paths down columns.

**ch02_p022 · 11:07.513–11:12.673**
> We may choose one, the zeroth power, whenever we do not need a particular prime.

Visual: Highlight the first tile 1=p⁰ in each row; no prime factor needed means exponent zero.

**ch02_p023 · 11:12.923–11:36.515**
> Try a small puzzle. Which terms would you select to create twelve to the negative s? You have to choose four from the powers of two and three from the powers of three. All the remaining factors contribute one. Now try thirty. Two, three and five. There is no second selection of powers that makes the same integer. And this is exactly the unique factorisation we saw earlier.

Visual: Puzzle: pause visibly after asking about 12, then reveal selection 4,3,1 and resulting 12⁻ˢ; repeat for 30 with 2,3,5; use an additional silent replay at scene end.

Word cues: `11:16.410` “twelve” → puzzle focus 12; `11:18.635` “choose four” → select 2²; `11:25.423` “Now try thirty” → select 30.

**ch02_p024 · 11:36.765–11:47.109**
> The product is assembling the terms of our original infinite sum. Because every positive integer has a unique prime factorisation, it assembles each one exactly once.

Visual: Map chosen exponent tuples to sorted integer terms, preserving unique prime factorization; explain finite products omit numbers containing omitted primes.

**Visual-only pause:** 11:47.359–12:04.862 (17.503s). undefined

**Acceptance check:** Check selected exponent tuples produce 12 and 30 exactly once.

#### s13 · Euler's bridge
**Final time:** 12:04.862–13:19.661 · **Duration:** 74.799s · **Audio source:** 10:18.966–11:22.388
**Components:** `equation_morph`, `convergence_region`, `chapter_card`. **Source anchors:** [B1](https://dlmf.nist.gov/25.2), [B6](https://terrytao.wordpress.com/2021/02/12/246b-notes-4-the-riemann-zeta-function-and-the-prime-number-theorem/).

**Discovery question:** How can two different expressions be the same function?

**Continuity:** `unique_tuple_product` → `zeta_domain_boundary`.

**Choreography (final-video times):**

- 12:04.862–12:18.346 · ch02_p025–ch02_p027: Keep factor selector beside sorted integer terms, trace matched terms before compressing into Euler identity.
- 12:18.596–12:43.494 · ch02_p028–ch02_p029: Show real s tracker then extend to Re(s)>1 domain mask; outside region do not evaluate via original expressions.
- 12:43.744–13:07.284 · ch02_p030–ch02_p032: Retain product-to-sum arrow while moving toward unexplored region; bring horizontal number line to center.

**Visual QA:** Finite truncations not full ζ; original product does not extend everywhere.

**ch02_p025 · 12:04.862–12:07.334**
> This is Euler's product formula.

Visual: Reveal ζ(s)=∏ₚ(1−p⁻ˢ)⁻¹ in full.

**ch02_p026 · 12:07.584–12:13.800**
> On the left is a sum over all positive integers. On the right is a product over prime numbers only.

Visual: Left side all integers in cyan; right side primes in gold. Trace equality by moving the 12 term between sides.

**ch02_p027 · 12:14.050–12:18.346**
> They look like different expressions, but they describe the same function.

Visual: Keep formula centered, collapse excess scaffolding, hold equality.

**ch02_p028 · 12:18.596–12:37.652**
> There is an important condition attached to this equality. If s is real, it must be greater than one. In a moment we will allow s to be complex, and then its real part must be greater than one. In that region the convergence is strong enough to justify multiplying and rearranging the infinitely many terms.

Visual: Add domain Re(s)>1; draw a real-axis range first then preview right half-plane; annotate absolute convergence.

Word cues: `12:28.183` “real part” → shade Re(s)>1.

**ch02_p029 · 12:37.902–12:43.494**
> Outside that region, we cannot simply assume the same expressions behave as before.

Visual: Fade the series and product outside the valid region; do not evaluate either there.

**ch02_p030 · 12:43.744–12:58.168**
> Each prime contributes its own factor. Every integer is represented through its factorisation. Keep this identity in mind. Later, differentiating it will reveal a way to turn information about the function back into a count of primes.

Visual: Link unique factors back to chapter I; highlight a derivative symbol as foreshadowing.

**ch02_p031 · 12:58.418–13:00.290**
> Euler built the bridge.

Visual: Show the bridge as a simple line from integers to ζ, with Euler label.

**ch02_p032 · 13:00.540–13:07.284**
> A century later, Bernhard Riemann decided to cross it in a direction that would change the entire subject.

Visual: Rotate the line into the complex plane and introduce Riemann/chapter III.

**Visual-only pause:** 13:08.284–13:19.661 (11.377s). undefined

**Acceptance check:** Display convergence condition on final identity; no product outside it.

### Chapter 3 · Entering the complex world
**13:19.661–21:39.322** · 8 scenes

#### s14 · Riemann and the impossible square
**Final time:** 13:19.661–14:26.115 · **Duration:** 66.454s · **Audio source:** 11:22.388–12:22.716
**Components:** `historical_card`, `number_line`, `equation_morph`. **Source anchors:** [A1](https://www.claymath.org/collections/riemanns-1859-manuscript/), [B1](https://dlmf.nist.gov/25.2), [B6](https://terrytao.wordpress.com/2021/02/12/246b-notes-4-the-riemann-zeta-function-and-the-prime-number-theorem/).

**Discovery question:** What number could square to minus one?

**Continuity:** `zeta_domain_boundary` → `imaginary_unit_plane`.

**Choreography (final-video times):**

- 13:19.661–13:45.941 · ch03_p001: Keep number line under a small dated Riemann source card instead of full-screen montage.
- 13:46.191–14:09.625 · ch03_p002–ch03_p003: Move real multiplier from positive to negative, plot square on second real line always nonnegative; −1 unreachable.
- 14:09.875–14:19.739 · ch03_p004: Rotate unit arrow out of real line, add imaginary axis only at i introduction; mark i²=−1.

**Visual QA:** Real-square argument and i² relation correct.

**ch03_p001 · 13:19.661–13:45.941**
> In November 1859, Bernhard Riemann published a paper on the number of primes below a given quantity. Its surviving manuscript is just six pages long. The title is modest; the mathematical bridge it builds is anything but. Rather than examining Euler's function only on a real number line, Riemann investigated its complex inputs. To follow him, we need a little geometry.

Visual: Show the 1859 paper title in a typeset historical card; use licensed manuscript scan only if provenance/rights are confirmed; then dissolve into real axis.

**ch03_p002 · 13:46.191–13:59.511**
> Start with an ordinary number line. Positive numbers point to the right, negative numbers to the left. Multiplying by two stretches a number away from zero. Multiplying by negative one turns its direction around.

Visual: Animate positive/negative direction, ×2 stretch, ×(−1) flip; use points ±1 and 2.

**ch03_p003 · 13:59.761–14:09.625**
> Now ask whether there could be a number whose square is negative one. On the real number line, there is no such number. The square of every real number is nonnegative.

Visual: Draw y=x² on a small side plot, show nonnegative range and no real solution of x²=−1.

**ch03_p004 · 14:09.875–14:19.739**
> Rather than declaring the equation meaningless, mathematicians introduced a number called i, with the defining property that i squared equals negative one.

Visual: Reveal i²=−1 and introduce a vertical axis; no claim that i is a real number.

**Visual-only pause:** 14:19.989–14:26.115 (6.126s). undefined

**Acceptance check:** No unlicensed manuscript or invented historical quote; i²=−1.

#### s15 · Multiplication becomes geometry
**Final time:** 14:26.115–15:38.385 · **Duration:** 72.270s · **Audio source:** 12:22.716–13:27.110
**Components:** `complex_plane`, `complex_vector`, `equation_morph`. **Source anchors:** [B1](https://dlmf.nist.gov/25.2), [B2](https://dlmf.nist.gov/25.4).

**Discovery question:** What does multiplication look like on a plane?

**Continuity:** `imaginary_unit_plane` → `polar_vector`.

**Choreography (final-video times):**

- 14:26.115–14:53.485 · ch03_p005–ch03_p006: Reuse unit arrow; trace successive 90-degree turns starting from 1 then a non-real point.
- 14:53.735–15:14.937 · ch03_p007–ch03_p008: Attach coordinate projections to a+ib; morph to r and θ without moving endpoint.
- 15:15.187–15:30.259 · ch03_p009: Multiply two example vectors by scaling then rotating; keep equal units and angle arcs.

**Visual QA:** Nonzero polar form; angles modulo 2π; consistent units.

**ch03_p005 · 14:26.115–14:39.771**
> Represent i by an arrow pointing upwards. The result is a two-dimensional number system. One is one unit to the right, i is one unit up, negative one is one unit left, and negative i is one unit down.

Visual: Plot 1,i,−1,−i at exact cardinal coordinates, equal unit axes.

**ch03_p006 · 14:40.021–14:53.485**
> Multiplying by i rotates a complex number by ninety degrees. Doing it twice rotates by one hundred and eighty degrees, which is the same as multiplying by negative one. The algebra and geometry agree.

Visual: Rotate a unit arrow counterclockwise in 90° increments for ×i, with equation updates.

Word cues: `14:42.971` “ninety degrees” → quarter turn; `14:44.771` “twice” → second quarter turn.

**ch03_p007 · 14:53.735–15:04.607**
> A general complex number is written as a plus i times b. The real part, a, is its horizontal coordinate. The imaginary part, b, is its vertical coordinate.

Visual: Plot example 2+i with projections a,b; label horizontal Re and vertical Im.

**ch03_p008 · 15:04.857–15:14.937**
> But we could describe the same point in another way: the distance from the origin, and the angle from the positive horizontal axis. These are polar coordinates.

Visual: Transform same arrow into radius r and angle θ, retaining Cartesian point.

**ch03_p009 · 15:15.187–15:30.259**
> In polar form, multiplication becomes especially beautiful. To multiply two nonzero complex numbers, multiply their lengths and add their angles. The number system has turned multiplication into stretching and rotating.

Visual: Demonstrate multiplication of two nonzero complex numbers with r₁r₂ and θ₁+θ₂; keep example magnitudes/angles computable.

**Visual-only pause:** 15:30.509–15:38.385 (7.876s). undefined

**Acceptance check:** Equal axes scale; verify rotation and polar coordinates numerically.

#### s16 · Euler's rotating arrow
**Final time:** 15:38.385–16:14.274 · **Duration:** 35.889s · **Audio source:** 13:27.110–13:55.998
**Components:** `unit_circle`, `projection_wave`, `equation_morph`. **Source anchors:** [B1](https://dlmf.nist.gov/25.2), [B2](https://dlmf.nist.gov/25.4).

**Discovery question:** Why is a complex exponential a rotating arrow?

**Continuity:** `polar_vector` → `unit_phasor_projection`.

**Choreography (final-video times):**

- 15:38.385–15:48.715 · ch03_p010–ch03_p011: Keep unit vector; grow horizontal and vertical projections into cos θ and sin θ; reveal Euler formula on cue.
- 15:48.965–16:07.023 · ch03_p012–ch03_p013: One θ tracker drives circle and traces through full rotation; distinguish real and imaginary projections.

**Visual QA:** Geometric illustration of identity, not proof from definition; radians and signs correct.

**ch03_p010 · 15:38.385–15:43.929**
> That is precisely the geometry hidden inside one of Euler's most famous formulas.

Visual: Focus on unit circle, label θ and fixed horizontal reference.

**ch03_p011 · 15:44.179–15:48.715**
> E to the power i times theta equals cosine theta plus i sine theta.

Visual: Reveal e^(iθ)=cos θ+i sin θ, matching real/imaginary colors to projections.

**ch03_p012 · 15:48.965–16:02.045**
> Imagine an arrow of length one. As theta increases, the arrow rotates around the unit circle. Its horizontal projection traces a cosine wave. Its vertical projection traces a sine wave.

Visual: Run one rotation; draw cosine and sine on separate synchronized axes parameterized by θ; align corresponding points.

Word cues: `15:56.065` “horizontal projection” → cosine trace; `15:59.440` “vertical projection” → sine trace.

**ch03_p013 · 16:02.295–16:07.023**
> An exponential and two trigonometric functions describe the same motion.

Visual: Hold circle and wave mapping; fade formula terms into the next exponential.

**Visual-only pause:** 16:07.273–16:14.274 (7.001s). undefined

**Acceptance check:** Projection traces match sin/cos with correct sign and phase.

#### s17 · Complex powers: length and angle
**Final time:** 16:14.274–17:28.682 · **Duration:** 74.408s · **Audio source:** 13:55.998–15:01.654
**Components:** `complex_vector`, `equation_morph`, `parameter_readout`. **Source anchors:** [B1](https://dlmf.nist.gov/25.2).

**Discovery question:** Which part of complex exponent controls length, and which rotation?

**Continuity:** `unit_phasor_projection` → `complex_term_arrows`.

**Choreography (final-video times):**

- 16:14.274–16:50.438 · ch03_p014–ch03_p016: Return to n^-s row; highlight one term, split exponent into σ,t; preserve colors when linking n^-σ to length and −t log n to angle on phasor.
- 16:50.688–17:19.680 · ch03_p017: Lock σ=2, choose n=2; predict downward arrow at π/(2 log 2), then animate n=3,4 with distinct phases; end with separate term arrows.

**Visual QA:** n=2 term at specified t equals −i/4; n positive, real log.

**ch03_p014 · 16:14.274–16:22.938**
> Now return to the zeta function. Instead of giving its exponent an ordinary real value, let s equal sigma plus i times t.

Visual: Introduce s=σ+it in input plane; σ cyan horizontal, t violet vertical.

**ch03_p015 · 16:23.188–16:33.004**
> Consider the term one over n to the power s. For a positive integer n, we can rewrite it as an exponential involving the natural logarithm of n.

Visual: Transform n⁻ˢ=e^(−s log n), noting n positive and real log.

**ch03_p016 · 16:33.254–16:50.438**
> Separating the real and imaginary parts produces two factors. The first is n to the power negative sigma. This controls the length of our arrow. The second is e to the power negative i times t times the logarithm of n. This controls its angle.

Visual: Split n⁻σ and e^(−it log n); show modulus and angle independently.

Word cues: `16:41.729` “length” → modulus highlight; `16:49.579` “angle” → phase highlight.

**ch03_p017 · 16:50.688–17:19.680**
> Hold sigma at two and focus on the term for n equals two. Its length is a quarter. If t equals zero, it points right. Increase t to pi divided by twice the natural logarithm of two, and its angle becomes minus ninety degrees. The same arrow now points down, with the same length. The other terms turn by different amounts, because their logarithms are different. At t equals zero, the entire sum returns to the familiar Basel value.

Visual: Hold σ=2; n=2 arrow length 1/4 rotates clockwise as t moves 0→π/(2 log 2), exactly down at endpoint; show other n arrows with distinct phases; restore t=0 and Basel sum.

Word cues: `16:56.000` “quarter” → label length; `16:57.701` “zero” → arrow points right; `17:04.938` “minus ninety degrees” → arrow points down; `17:18.426` “Basel value” → return t=0.

**Visual-only pause:** 17:19.930–17:28.682 (8.752s). undefined

**Acceptance check:** For n=2 and t=π/(2 log 2), term equals −i/4.

#### s18 · From a complex sum to a map
**Final time:** 17:28.682–18:25.017 · **Duration:** 56.335s · **Audio source:** 15:01.654–15:52.738
**Components:** `phasor_chain`, `dual_plane`, `convergence_region`. **Source anchors:** [B1](https://dlmf.nist.gov/25.2), [B3](https://dlmf.nist.gov/25.10).

**Discovery question:** How does an input point become an output point?

**Continuity:** `complex_term_arrows` → `dual_plane_domain`.

**Choreography (final-video times):**

- 17:28.682–17:48.276 · ch03_p018–ch03_p019: Join arrows head-to-tail without changing lengths; distinguish finite endpoint from ζ output. Split into fixed input/output planes.
- 17:48.526–18:05.480 · ch03_p020–ch03_p021: Move input along σ=2, trace sampled output path, mark output origin; shade Re(s)>1 and stop series at boundary.
- 18:05.730–18:19.516 · ch03_p022–ch03_p023: Use sparse mesh of sample paths entirely in convergence region; draw corresponding output curves with matching parameter markers, not arbitrary morphs.

**Visual QA:** Cache evaluated ζ, label scales, avoid poles, no global one-to-one claim.

**ch03_p018 · 17:28.682–17:36.314**
> Add them head to tail. The tip traces a sequence of partial sums, gradually approaching the output of the zeta function.

Visual: Add n=1…N arrows head-to-tail for σ=2, show sampled endpoint converging; compare to mpmath ζ(s), label finite partial sum.

**ch03_p019 · 17:36.564–17:48.276**
> We are now mapping one complex plane into another. A point in the input plane specifies s. The resulting complex sum is a point in the output plane. Changing the input changes the output.

Visual: Separate input and output planes with explicit titles, point s on left and ζ(s) on right; move input and compute output consistently.

**ch03_p020 · 17:48.526–17:56.062**
> When we talk about zeros of the zeta function, we will be looking for input points that are mapped to the origin of the output plane.

Visual: Highlight target origin in output plane; show definition ζ(s)=0 in a neutral explanatory card, not a zero discovered by the convergent sum.

**ch03_p021 · 17:56.312–18:05.480**
> However, at this stage there is a barrier. The original infinite sum is valid only when sigma, the real part, is greater than one.

Visual: Mark Re(s)=1 boundary on input plane; fade partial-sum engine beyond boundary.

**ch03_p022 · 18:05.730–18:15.930**
> Everything to the right of that boundary belongs to the domain where our sum converges absolutely. The Euler product also holds there, and shows that zeta cannot vanish there.

Visual: Shade right half-plane, add Euler product and no zeros in Re(s)>1; maintain distinction from boundary Re(s)=1.

**ch03_p023 · 18:16.180–18:19.516**
> Riemann wanted to investigate what happens on the other side.

Visual: Pan toward left with the question of extending the function.

**Visual-only pause:** 18:19.766–18:25.017 (5.251s). undefined

**Acceptance check:** Partial sums only Re(s)>1; output evaluated independently, label finite N.

#### s19 · Analytic continuation without cheating
**Final time:** 18:25.017–19:41.545 · **Duration:** 76.528s · **Audio source:** 15:52.738–17:01.390
**Components:** `convergence_region`, `series_tiles`, `equation_morph`, `dual_plane`. **Source anchors:** [B1](https://dlmf.nist.gov/25.2), [B6](https://terrytao.wordpress.com/2021/02/12/246b-notes-4-the-riemann-zeta-function-and-the-prime-number-theorem/).

**Discovery question:** How can a function have values where one expression fails?

**Continuity:** `dual_plane_domain` → `continued_function_demo`.

**Choreography (final-video times):**

- 18:25.017–18:48.413 · ch03_p024–ch03_p026: Temporarily use geometric series and fraction side-by-side; matching evaluation dots inside unit disk with finite truncation error visible.
- 18:48.663–19:14.065 · ch03_p027–ch03_p028: Move z outside disk avoiding 1; at z=2 fraction remains defined while partial-sum tiles grow.
- 19:14.315–19:33.419 · ch03_p029: Highlight overlap and connected analytic extension with actual evaluation dots and pole marker.

**Visual QA:** Identity theorem hypotheses; divergent series not ordinary sum −1.

**ch03_p024 · 18:25.017–18:29.745**
> But how can we extend a function beyond the domain of the expression that defines it?

Visual: Ask how the function can outlive its series; use a split of definition versus expression.

**ch03_p025 · 18:29.995–18:41.059**
> Consider a smaller example. The series one plus z plus z squared plus z cubed and so on converges to one divided by one minus z when the magnitude of z is less than one.

Visual: Show geometric series 1+z+z²+… and 1/(1−z), convergence disk abs(z)<1.

**ch03_p026 · 18:41.309–18:48.413**
> Inside a circle of radius one, we can calculate the value either by summing the series or by using the fraction.

Visual: Move a point within disk; both representations agree, numeric samples identical within truncation error.

**ch03_p027 · 18:48.663–18:55.479**
> The fraction, however, makes mathematical sense outside the circle as well. Except at z equals one.

Visual: Move outside disk; fraction still valid except z=1, pole marker open.

**ch03_p028 · 18:55.729–19:14.065**
> At z equals two, for example, the fraction equals negative one. The original sum would be one plus two plus four plus eight and so on, which diverges. We are not claiming this divergent sum has a usual sum of negative one. We are continuing the function beyond the original convergence region.

Visual: At z=2 show partial sums 1,3,7,15… versus continued value −1, different panels with distinct labels; never show divergent series equals −1.

Word cues: `18:59.554` “negative one” → show continued value; `19:05.154` “diverges” → mark partial sums.

**ch03_p029 · 19:14.315–19:33.419**
> Which of these expressions gives a value at two? Only the fraction. The extra values are not arbitrary: the identity theorem says two analytic functions agreeing on an open region must agree throughout their common connected domain. This is what makes analytic continuation a rigorous extension rather than a guess.

Visual: Highlight shared open region and identity theorem on connected domain; use a continuous overlapping-region schematic, not a claim that arbitrary smooth curves must agree.

**Visual-only pause:** 19:33.669–19:41.545 (7.876s). undefined

**Acceptance check:** At z=2 partial sums diverge while rational extension is −1.

#### s20 · The alternating route beyond one
**Final time:** 19:41.545–20:42.167 · **Duration:** 60.622s · **Audio source:** 17:01.390–17:55.886
**Components:** `series_tiles`, `equation_morph`, `convergence_region`. **Source anchors:** [B1](https://dlmf.nist.gov/25.2).

**Discovery question:** Can cancellation give us a new expression for zeta?

**Continuity:** `continued_function_demo` → `continued_zeta_planes`.

**Choreography (final-video times):**

- 19:41.545–20:11.075 · ch03_p030–ch03_p031: Align reciprocal terms in two rows, alternate signs, highlight even terms and derive η=(1−2^(1−s))ζ by matching in Re(s)>1.
- 20:11.325–20:35.791 · ch03_p032–ch03_p033: Divide where factor nonzero; expand input mask to Re(s)>0, mark denominator exceptions; trace sampled continued ζ outside original series domain and mark simple pole at 1.

**Visual QA:** Meromorphic continuation; original series invalid in strip; quotient exceptions not extra poles.

**ch03_p030 · 19:41.545–19:58.609**
> For zeta, an alternating series provides a first glimpse of this continuation. Take the original terms, and alternate plus and minus signs. Pairing successive terms improves convergence. This series converges when the real part of s is greater than zero.

Visual: Flip signs to η(s)=∑(−1)^(n−1)n⁻ˢ; group successive terms, shade Re(s)>0 for convergence.

**ch03_p031 · 19:58.859–20:11.075**
> In the original region of absolute convergence, rearranging the terms shows that this alternating function equals zeta multiplied by one minus two raised to the power one minus s.

Visual: In Re(s)>1 separate even terms; derive η(s)=(1−2^(1−s))ζ(s).

**ch03_p032 · 20:11.325–20:19.053**
> Dividing by that factor, wherever it is nonzero, allows us to evaluate zeta in regions previously out of reach.

Visual: Divide where denominator nonzero; flag its zeros as requiring separate treatment, not new zeta poles.

**ch03_p033 · 20:19.303–20:35.791**
> Further continuation extends the zeta function across the entire complex plane, with a single simple pole at s equals one. A pole is not a zero. Near a simple pole, the magnitude of the function grows without bound in a characteristic way.

Visual: Show full continuation of ζ across C except simple pole at s=1; mark pole with distinct ring and sample magnitude near it.

Word cues: `20:25.315` “simple pole” → pole marker; `20:28.591` “not a zero” → contrast symbols.

**Visual-only pause:** 20:36.041–20:42.167 (6.126s). undefined

**Acceptance check:** Check eta identity where valid; do not mark removable denominator zeros as poles.

#### s21 · A mirror that does not force alignment
**Final time:** 20:42.167–21:39.322 · **Duration:** 57.155s · **Audio source:** 17:55.886–18:46.040
**Components:** `critical_strip`, `zero_symmetry`, `equation_morph`, `chapter_card`. **Source anchors:** [B2](https://dlmf.nist.gov/25.4), [B3](https://dlmf.nist.gov/25.10).

**Discovery question:** Does reflection symmetry force every zero onto a mirror?

**Continuity:** `continued_zeta_planes` → `critical_strip_empty`.

**Choreography (final-video times):**

- 20:42.167–21:04.425 · ch03_p034–ch03_p035: Keep input plane; introduce completed ξ symmetry and mirror at Re=1/2, not symmetry of raw ζ values.
- 21:04.675–21:23.093 · ch03_p036–ch03_p037: Build hypothetical off-line quartet with conjugation/reflection, then remove as counterexample to symmetry implying alignment.
- 21:23.343–21:31.321 · ch03_p038–ch03_p039: Keep strip and faint center line; leave empty space for actual zeros.

**Visual QA:** ξ symmetry distinct from ζ functional-equation factors; hypothetical styling explicit.

**ch03_p034 · 20:42.167–20:45.623**
> Now another structure becomes visible: symmetry.

Visual: Dim the plane and introduce symmetry motif.

**ch03_p035 · 20:45.873–21:04.425**
> The functional equation connects zeta at s with zeta at one minus s through additional factors. By combining zeta with suitable factors, Riemann obtained a completed function, commonly called xi. It has the especially elegant symmetry that xi of s equals xi of one minus s.

Visual: Show ξ(s)=½s(s−1)π^(−s/2)Γ(s/2)ζ(s), then ξ(s)=ξ(1−s); leave complex factors visible but secondary.

**ch03_p036 · 21:04.675–21:16.051**
> Together with conjugation symmetry, this means nontrivial zeros must have reflected partners across the horizontal real axis and across the vertical line at real part one half.

Visual: Reflect a hypothetical off-line point to conjugate and 1−s partners, using dashed outlines, explicitly not actual zeros.

**ch03_p037 · 21:16.301–21:23.093**
> It is a remarkable constraint. But a mirror can reflect points on both sides without placing them on the mirror.

Visual: Hold four reflected points with line at Re(s)=1/2; symmetry alone does not force points onto it.

**ch03_p038 · 21:23.343–21:28.047**
> And now, for the first time, we have the tools to ask Riemann's question.

Visual: Fade hypothetical points completely, retain line and axes.

**ch03_p039 · 21:28.297–21:31.321**
> What does the landscape of zeros actually look like?

Visual: End with the empty strip and question of actual zeros; continue directly to chapter IV.

**Visual-only pause:** 21:32.321–21:39.322 (7.001s). undefined

**Acceptance check:** Verify quartet coordinates; hypothetical styling cannot be confused with real zeros.

### Chapter 4 · The secret encoded in the zeros
**21:39.322–33:37.806** · 10 scenes

#### s22 · What is a complex zero?
**Final time:** 21:39.322–22:20.842 · **Duration:** 41.520s · **Audio source:** 18:46.040–19:23.184
**Components:** `real_function`, `dual_plane`, `critical_strip`. **Source anchors:** [B3](https://dlmf.nist.gov/25.10).

**Discovery question:** What does a zero mean when both input and output are complex?

**Continuity:** `critical_strip_empty` → `zero_search_strip`.

**Choreography (final-video times):**

- 21:39.322–21:54.788 · ch04_p001–ch04_p002: Match real graph crossing zero to output origin of paired planes; show input dot separately.
- 21:55.038–22:16.216 · ch04_p003–ch04_p004: Trace negative even inputs to output origin using continued ζ; return to strip without invented zeros.

**Visual QA:** Trivial zeros at negative even integers, pole at 1 not zero.

**ch04_p001 · 21:39.322–21:42.826**
> A zero is a point where a function has value zero.

Visual: Show f(x)=x−2 crossing axis at 2, then label f(2)=0.

**ch04_p002 · 21:43.076–21:54.788**
> For a real function, you can often find zeros where its graph crosses the horizontal axis. A complex function is different. Both coordinates of its output must vanish at the same input.

Visual: Replace with input and output complex planes; both output coordinates must vanish; origin highlighted.

**ch04_p003 · 21:55.038–22:12.822**
> When we examine the continued zeta function, one family of zeros is particularly easy to describe. Negative two, negative four, negative six, negative eight, and so on. These are called the trivial zeros, because their existence follows from the functional equation.

Visual: Plot actual trivial zeros at −2,−4,−6,−8; show dots only at negative even integers; label continuation and functional equation.

**ch04_p004 · 22:13.072–22:16.216**
> The other zeros live in a very different region.

Visual: Pan away from negative axis to strip region, leaving pole at 1 distinct from zeros.

**Visual-only pause:** 22:16.466–22:20.842 (4.376s). undefined

**Acceptance check:** Trivial zero coordinates exactly negative even integers; pole symbol distinct.

#### s23 · The critical line
**Final time:** 22:20.842–23:39.018 · **Duration:** 78.176s · **Audio source:** 19:23.184–20:30.858
**Components:** `critical_strip`, `zero_symmetry`, `equation_morph`. **Source anchors:** [B3](https://dlmf.nist.gov/25.10), [A2](https://www.claymath.org/millennium/riemann-hypothesis/).

**Discovery question:** Why do all visible nontrivial zeros line up?

**Continuity:** `zero_search_strip` → `critical_line_question`.

**Choreography (final-video times):**

- 22:20.842–22:54.352 · ch04_p005–ch04_p008: Shade strip, reveal computed zero coordinates individually, with exact real scale and numerical imaginary labels; draw projection guides to common x.
- 22:54.602–23:15.430 · ch04_p009–ch04_p011: Trace Re=1/2 through existing points; name critical line and universal RH statement, show sample count.
- 23:15.680–23:28.266 · ch04_p012–ch04_p013: Reuse hypothetical quartet in distinct styling then remove; ask why coordinate matters for primes.

**Visual QA:** Actual zeros and finite sample clearly labeled; no finite plot proves universal theorem.

**ch04_p005 · 22:20.842–22:31.762**
> Shade the part of the input plane between real part zero and real part one. Every nontrivial zero lies strictly inside this critical strip. There are infinitely many of them.

Visual: Shade strictly 0<Re(s)<1, keep boundary lines dashed and labelled, show vertical range with continuation arrows.

**ch04_p006 · 22:32.012–22:34.964**
> Reveal the first few above the real axis.

Visual: Move camera to positive imaginary range up to 30, with true axis tick labels.

**ch04_p007 · 22:35.214–22:49.926**
> The first is approximately one half plus fourteen point one three four seven i. The next is one half plus twenty-one point zero two two zero i. The third is one half plus twenty-five point zero one zero nine i.

Visual: Plot ½+14.1347i, ½+21.0220i, ½+25.0109i sequentially, computed high precision and display rounded.

Word cues: `22:37.902` “fourteen point” → first zero; `22:42.389` “twenty-one point” → second zero; `22:47.164` “twenty-five point” → third zero.

**ch04_p008 · 22:50.176–22:54.352**
> Their heights are different. Their horizontal positions are the same.

Visual: Use guides from each dot to Re=0.5; keep their true heights.

**ch04_p009 · 22:54.602–22:58.922**
> Draw a line through them. Its real coordinate is one half.

Visual: Draw vertical line x=1/2 through them.

**ch04_p010 · 22:59.172–23:08.316**
> This is the critical line. And the Riemann Hypothesis, in its entirety, says that every nontrivial zero of the zeta function lies on it.

Visual: Reveal formal RH: ζ(ρ)=0 and 0<Re ρ<1 implies Re ρ=½. Status label: historical statement, proof chapter later.

Word cues: `23:00.010` “critical line” → line label; `23:04.934` “every nontrivial zero” → universal quantifier.

**ch04_p011 · 23:08.566–23:15.430**
> Not almost every zero. Not every zero that we have calculated. Every nontrivial zero.

Visual: Zoom out with ellipses not a fake complete list; emphasize EVERY nontrivial zero.

**ch04_p012 · 23:15.680–23:23.528**
> If we found one away from the line, the statement would be false. Reflection symmetry would also force partners on the other side.

Visual: Show hypothetical hollow off-line quartet, clearly labelled counterexample scenario; erase afterward.

**ch04_p013 · 23:23.778–23:28.266**
> Why should we care whether their real parts are one half? Why not some other number?

Visual: Hold the critical line and question why one half matters.

**Visual-only pause:** 23:28.516–23:39.018 (10.502s). undefined

**Acceptance check:** Verify first three zeros using mpmath at sufficient precision; line and strip correct.

#### s24 · The weighted prime-power staircase
**Final time:** 23:39.018–24:55.182 · **Duration:** 76.164s · **Audio source:** 20:30.858–21:36.520
**Components:** `prime_count`, `prime_power_staircase`, `number_line`. **Source anchors:** [B6](https://terrytao.wordpress.com/2021/02/12/246b-notes-4-the-riemann-zeta-function-and-the-prime-number-theorem/), [B4](https://dlmf.nist.gov/25.16).

**Discovery question:** Why count prime powers with logarithmic weights?

**Continuity:** `critical_line_question` → `weighted_staircase`.

**Choreography (final-video times):**

- 23:39.018–24:09.302 · ch04_p014–ch04_p016: Match old π plot and cursor, transform jumps at primes to log p; add p²,p³… jumps preserving base-prime identity.
- 24:09.552–24:25.162 · ch04_p017–ch04_p018: Use 6 as nonexample; two different factors mean no prime-power weight. Show Λ bars below staircase and accumulate.
- 24:25.412–24:44.430 · ch04_p019–ch04_p020: Overlay π faintly with separately labeled scales, preserve weighted bars for derivation.

**Visual QA:** Weight log p not log(p^k); distinguish ψ and ψ₀.

**ch04_p014 · 23:39.018–23:43.146**
> Return to the prime-counting staircase from the beginning of the video.

Visual: Bring back π(x) gold staircase from chapter I on identical small domain.

**ch04_p015 · 23:43.396–24:01.324**
> We are going to modify that staircase in a specific way. Instead of counting every prime with a weight of one, count every prime power. At two, add the natural logarithm of two. At four, add the same amount, because four is two squared. At eight, do it again.

Visual: Introduce ψ with jumps at 2,4,8 each log 2; show 2-family bracket with matching color.

Word cues: `23:51.934` “At two” → jump log 2; `23:55.071` “At four” → jump log 2; `23:59.358` “At eight” → jump log 2.

**ch04_p016 · 24:01.574–24:09.302**
> At three and nine, add the logarithm of three. At five and twenty-five, add the logarithm of five.

Visual: Add 3,9 weights log 3 and 5,25 weights log 5; render complete ordered jumps, including other primes independently.

**ch04_p017 · 24:09.552–24:16.632**
> At six, add nothing. Six has two different prime factors, so it is not a power of a single prime.

Visual: At 6 show 2×3 and zero weight; do not remove integer from axis.

**ch04_p018 · 24:16.882–24:25.162**
> The function assigning these weights is called the von Mangoldt function. Add all the weights up to a number x and you obtain Chebyshev's psi function.

Visual: Write Λ(n)=log p if n=p^k (k≥1), otherwise 0; ψ(x)=∑ₙ≤ₓΛ(n).

**ch04_p019 · 24:25.412–24:40.748**
> Its staircase is slightly different from the one we drew earlier. The jumps have different heights, and they occur at prime powers. But the prime number theorem tells us that this staircase has an exceptionally simple large-scale trend. It grows like x.

Visual: Compare π and ψ in separate axes (different units); add cyan y=x to ψ and zoom to larger range.

**ch04_p020 · 24:40.998–24:44.430**
> Why introduce this apparently less natural way of counting?

Visual: End with question why weights log p; transition ψ label into derivative.

**Visual-only pause:** 24:44.680–24:55.182 (10.502s). undefined

**Acceptance check:** Check prime powers and logarithmic weights, distinguish π/ψ units.

#### s25 · The logarithmic derivative
**Final time:** 24:55.182–26:09.882 · **Duration:** 74.700s · **Audio source:** 21:36.520–22:40.718
**Components:** `equation_morph`, `factor_selector`, `local_pole`. **Source anchors:** [B1](https://dlmf.nist.gov/25.2), [B6](https://terrytao.wordpress.com/2021/02/12/246b-notes-4-the-riemann-zeta-function-and-the-prime-number-theorem/).

**Discovery question:** Where do logarithmic weights come from algebraically?

**Continuity:** `weighted_staircase` → `log_derivative_bridge`.

**Choreography (final-video times):**

- 24:55.182–25:22.586 · ch04_p021–ch04_p023: Re-expand one Euler factor in familiar row; use aligned log and derivative steps; highlight −ζ′/ζ and single-prime term log p/(p^s−1).
- 25:22.836–25:49.112 · ch04_p024–ch04_p026: Expand single-prime term into power row; move coefficients into Λ bars, assemble across primes; arithmetic and analytic sides stay visible.
- 25:49.362–25:59.130 · ch04_p027: Zoom to local model ζ(s)≈C(s−ρ)^m, transform log derivative to −m/(s−ρ), link singularity to zero.

**Visual QA:** Correct signs, multiplicity, Re(s)>1 for Dirichlet series, local log branch.

**ch04_p021 · 24:55.182–25:01.278**
> Because it is the staircase that emerges directly when we take the logarithmic derivative of Euler's product.

Visual: Bring back Euler product, underline product symbol and each prime factor.

**ch04_p022 · 25:01.528–25:13.696**
> Recall that zeta is a product of factors, one for each prime. Taking the logarithmic derivative means dividing its derivative by the function itself. It turns the product into a sum of contributions.

Visual: Show −ζ′/ζ=−(log ζ)′ locally for Re(s)>1, and demonstrate sum of factor derivatives.

**ch04_p023 · 25:13.946–25:22.586**
> Put a minus sign in front, and the contribution from a prime p becomes the logarithm of p divided by p to the power s minus one.

Visual: Derive single-prime term log p/(p^s−1) with denominator fully bracketed.

**ch04_p024 · 25:22.836–25:33.732**
> Expand that fraction as a geometric series. Its terms correspond to p, p squared, p cubed and so on. Each is weighted by the logarithm of p.

Visual: Expand log p·(p⁻ˢ+p⁻²ˢ+…); link terms to prime-power tiles.

**ch04_p025 · 25:33.982–25:41.062**
> Sum over every prime. We obtain a Dirichlet series whose coefficients are exactly the von Mangoldt weights.

Visual: Reorder into ∑Λ(n)n⁻ˢ, Re(s)>1, highlighting zero coefficients at composites not prime powers.

**ch04_p026 · 25:41.312–25:49.112**
> One side encodes the weighted arithmetic information. The other side is the negative of the derivative of zeta divided by zeta.

Visual: Display −ζ′/ζ=∑Λ(n)n⁻ˢ with two matched labels: analytic / arithmetic.

**ch04_p027 · 25:49.362–25:59.130**
> Near a zero of zeta, its logarithmic derivative develops a singularity. That makes the zeros visible in an expression that also encodes the prime powers.

Visual: At a zero of multiplicity m use local model ζ(s)≈C(s−ρ)^m, so −ζ′/ζ≈−m/(s−ρ); show schematic singularity, not a literal complex height plot.

**Visual-only pause:** 25:59.380–26:09.882 (10.502s). undefined

**Acceptance check:** Check signs, parentheses, multiplicities and convergence domain.

#### s26 · The filter and moving contour
**Final time:** 26:09.882–27:23.519 · **Duration:** 73.637s · **Audio source:** 22:40.718–23:41.228
**Components:** `contour_integral`, `prime_power_staircase`, `equation_morph`. **Source anchors:** [B6](https://terrytao.wordpress.com/2021/02/12/246b-notes-4-the-riemann-zeta-function-and-the-prime-number-theorem/).

**Discovery question:** How does a complex integral pick out weights below x?

**Continuity:** `log_derivative_bridge` → `residue_term_tokens`.

**Choreography (final-video times):**

- 26:09.882–26:52.554 · ch04_p028: Use cursor x over Λ bars; x/n>1 passes, =1 half, <1 blocked. Only then reveal integrand and vertical c>1 path at existing cues; move finite rectangular contour, pause at crossed singularities and transfer each residue to token row.
- 26:52.804–27:10.142 · ch04_p029–ch04_p030: Group tokens by pole at 1, nontrivial zeros, s=0 and trivial zeros; assemble explicit formula without implying finite contour proves infinite identity.

**Visual QA:** Perron midpoint, signs and multiplicity correct; schematic only, rigorous limits not proved here.

**ch04_p028 · 26:09.882–26:52.554**
> How can we turn that infinite series into a cumulative count? Imagine passing a filter over the series: it includes the weights whose integer index does not exceed x, and excludes the others. Complex integration implements such a filter, with half weight at the boundary. The resulting integral involves the negative logarithmic derivative multiplied by x to the power s, divided by s. Initially the integration path is to the right of one. Shift it leftwards. Whenever a singularity is crossed, a residue contributes to the result. A rigorous proof requires estimates to justify these operations and limits, but the geometry reveals where the terms originate.

Visual: Build Perron filter: x/n>1 passes, x/n<1 excluded, equality half. Display vertical c>1 contour and −ζ′(s)/ζ(s)·x^s/s integrand. Move a finite rectangular contour left around poles, mark orientation, residue events and label schematic; insert cue transitions at filter, integration path, shift and residue phrases. No claim that moving an infinite contour is automatically valid.

Word cues: `26:14.794` “filter” → filter schematic; `26:35.194` “integration path” → vertical line c>1; `26:37.757` “Shift it leftwards” → move contour; `26:41.857` “residue” → residue tokens.

**ch04_p029 · 26:52.804–27:04.516**
> The pole of zeta gives the leading term, x. The nontrivial zeros give an infinite family of corrections. The trivial zeros and another contribution supply two smaller terms.

Visual: Use residue tokens: s=1 gives x, each nontrivial zero gives −x^ρ/ρ (multiplicity counted), s=0 and trivial zeros yield other terms; group as formula components.

**ch04_p030 · 27:04.766–27:10.142**
> This is the explicit formula, a modern version of the relationship Riemann discovered.

Visual: Reveal explicit formula as destination, with midpoint convention and symmetric zero limit upcoming. Leave generous reading time.

**Visual-only pause:** 27:10.392–27:23.519 (13.127s). undefined

**Acceptance check:** Schematic contour explicitly finite, residues and signs correct; no unjustified infinite contour claim.

#### s27 · The explicit formula, term by term
**Final time:** 27:23.519–28:09.509 · **Duration:** 45.990s · **Audio source:** 23:41.228–24:16.716
**Components:** `equation_morph`, `prime_power_staircase`, `formula_legend`. **Source anchors:** [B6](https://terrytao.wordpress.com/2021/02/12/246b-notes-4-the-riemann-zeta-function-and-the-prime-number-theorem/).

**Discovery question:** What does each term contribute to staircase?

**Continuity:** `residue_term_tokens` → `single_zero_token`.

**Choreography (final-video times):**

- 27:23.519–27:49.401 · ch04_p031–ch04_p032: Bring residue tokens into formula slots; highlight baseline, nontrivial-zero sum, constant and small correction separately. Keep ψ₀ reference and symmetric-limit label.
- 27:49.651–27:58.757 · ch04_p033–ch04_p034: At x=8 show left/right levels and midpoint; isolate one conjugate pair for next scene.

**Visual QA:** Log signs, symmetric summation, multiplicity and discontinuity convention correct.

**ch04_p031 · 27:23.519–27:38.471**
> Start with x. Subtract the sum, over every nontrivial zero rho, of x raised to rho divided by rho. Subtract the logarithm of two pi. And subtract one half of the logarithm of one minus one over x squared.

Visual: As narration progresses, build ψ₀(x)=x−∑ρ x^ρ/ρ−log(2π)−½log(1−x⁻²), x>1. Color term families consistently; show sum over nontrivial zeros.

Word cues: `27:23.619` “Start with” → baseline; `27:24.757` “Subtract the sum” → zero term; `27:31.519` “logarithm of two pi” → constant; `27:34.269` “one half” → trivial-zero correction.

**ch04_p032 · 27:38.721–27:49.401**
> The zero sum must be taken in a prescribed symmetric limit. At a jump, the complete formula gives the midpoint between the values immediately before and after the jump.

Visual: Display lim T→∞ over abs(Im ρ)≤T and midpoint ψ₀(x)=[ψ(x−)+ψ(x+)]/2; zoom into one discontinuity and draw open/closed markers as appropriate.

**ch04_p033 · 27:49.651–27:55.915**
> The astonishing feature is that the prime-power staircase is encoded in the locations of the zeros.

Visual: Connect gold staircase to violet zero cloud by thin lines from each formula term; indicate exact relation in the specified limit.

**ch04_p034 · 27:56.165–27:58.757**
> Let's see what one of those corrections looks like.

Visual: Isolate one correction −x^ρ/ρ and clear the other terms for the next scene.

**Visual-only pause:** 27:59.007–28:09.509 (10.502s). undefined

**Acceptance check:** Verify formula terms, x>1, symmetric truncation and midpoint.

#### s28 · A zero becomes a wave
**Final time:** 28:09.509–29:28.699 · **Duration:** 79.190s · **Audio source:** 24:16.716–25:27.154
**Components:** `complex_vector`, `zero_wave`, `projection_wave`. **Source anchors:** [B6](https://terrytao.wordpress.com/2021/02/12/246b-notes-4-the-riemann-zeta-function-and-the-prime-number-theorem/), [B2](https://dlmf.nist.gov/25.4).

**Discovery question:** How can a complex zero turn into real oscillation?

**Continuity:** `single_zero_token` → `zero_wave_bank`.

**Choreography (final-video times):**

- 28:09.509–28:25.023 · ch04_p035–ch04_p036: Reuse complex power geometry with x^ρ; set u=log x, rotating arrow with γu and amplitude x^β, then divide by ρ and apply minus sign.
- 28:25.273–28:55.427 · ch04_p037–ch04_p038: Mirror conjugate arrows and project onto real axis; imaginary terms cancel, cosine amplitude and phase appear; plot first three pair contributions.
- 28:55.677–29:19.697 · ch04_p039–ch04_p041: Stack curves with synchronized x/u cursor, add values vertically, leave baseline separate and keep imperfect spectrum analogy small.

**Visual QA:** Actual −2Re(x^ρ/ρ); frequency γ in log x, amplitude 2x^β/|ρ| and phase arg ρ.

**ch04_p035 · 28:09.509–28:21.173**
> A zero rho has a real part beta and an imaginary part gamma. Raising x to rho gives x raised to beta, multiplied by e to the power i gamma times the logarithm of x.

Visual: Set ρ=β+iγ and transform x^ρ=x^β e^(iγ log x); denominator remains in correction card.

**ch04_p036 · 28:21.423–28:25.023**
> We know what that exponential does. It rotates.

Visual: Rotate a unit arrow parameterized by u=log x.

**ch04_p037 · 28:25.273–28:45.049**
> Combine a zero above the real axis with its conjugate below. Their imaginary contributions cancel, leaving a real oscillation. The imaginary coordinate gamma determines its frequency when we use the logarithm of x as our horizontal coordinate. The real coordinate beta determines how its amplitude grows.

Visual: Combine conjugates into −2Re(x^ρ/ρ)=−2x^β/abs(ρ) cos(γ log x−arg ρ); show real-valued curve and matching symmetric dots.

Word cues: `28:29.585` “imaginary contributions cancel” → combine pair; `28:36.685` “frequency” → gamma label; `28:43.573` “amplitude grows” → beta envelope.

**ch04_p038 · 28:45.299–28:55.427**
> Picture the first few oscillations separately. One is a growing wave. Another oscillates more rapidly. A third has a different frequency and phase.

Visual: Plot actual first three contributions separately on same u range; show envelope 2x^β/abs(ρ) and frequency labels.

**ch04_p039 · 28:55.677–28:57.549**
> Combine them.

Visual: Sum three computed curves, keep baseline separate; no implicit reconstruction of ψ yet.

**ch04_p040 · 28:57.799–29:09.031**
> If you have seen a musical waveform broken into its component frequencies, this may feel familiar. A complex sound can emerge from a superposition of many simple waves.

Visual: Show a small clearly labelled audio-spectrum analogy diagram without playing invented music; connect wave summation conceptually.

**ch04_p041 · 29:09.281–29:19.697**
> Here the analogy is not exact. Our waves oscillate in logarithmic coordinates, their amplitudes vary, and the sum has a carefully defined limiting procedure.

Visual: Remove analogy, explicitly label log coordinate, changing amplitudes and symmetric limit.

**Visual-only pause:** 29:19.947–29:28.699 (8.752s). undefined

**Acceptance check:** Compute −2Re(x^ρ/ρ) independently and compare to real cosine form.

#### s29 · The mathematical climax: reconstructing primes
**Final time:** 29:28.699–30:44.730 · **Duration:** 76.031s · **Audio source:** 25:27.154–26:25.682
**Components:** `explicit_formula`, `prime_power_staircase`, `residual_plot`. **Source anchors:** [B6](https://terrytao.wordpress.com/2021/02/12/246b-notes-4-the-riemann-zeta-function-and-the-prime-number-theorem/).

**Discovery question:** Can zeros alone supply the missing oscillatory detail?

**Continuity:** `zero_wave_bank` → `reconstruction_and_line`.

**Choreography (final-video times):**

- 29:28.699–30:05.083 · ch04_p042: Begin with ψ₀ reference and baseline on same axes x=2…60; on narrated cues add 1,5,20 precomputed pairs, keep N and reference fixed. Reveal error inset at overshoot cue, no flattering axis rescale.
- 30:05.333–30:23.775 · ch04_p043–ch04_p044: Use same cursor to inspect jump and non-jump; mark midpoint at x=8 and limit statement only after finite experiment.
- 30:24.025–30:26.977 · ch04_p045: Match selected zero dot back to line and show β projection; retain reconstruction inset.

**Visual QA:** Independent sieve reference, deterministic zeros, no false smoothing or monotonic convergence.

**ch04_p042 · 29:28.699–30:05.083**
> Now for the experiment promised at the beginning. On one side is our independently computed prime-power staircase. On the other side, start with the smooth leading term and the small correction terms. Add the first conjugate pair of zeros. The curve oscillates, but many details are missing. Try five pairs, then twenty. Watch for the places where the rises and plateaus become recognisable. With more pairs, the reconstruction can reveal finer features. Near a jump, it may overshoot. There is no guarantee of monotonic improvement at every point.

Visual: Split exact ψ₀ reference and truncated formula on identical x range 2..60. Baseline x−log(2π)−½log(1−x⁻²), then add 1,5,20 conjugate pairs with N label; preserve axes, show overshoot near jumps; optional precomputed 50-pair extra hold after scene. Use specific word cues for one, five, twenty and overshoot.

Word cues: `29:42.161` “first conjugate pair” → N=1; `29:48.124` “five pairs” → N=5; `29:49.199` “twenty” → N=20; `29:59.999` “overshoot” → zoom jump.

**ch04_p043 · 30:05.333–30:17.357**
> The exact staircase was computed independently from the prime powers. The oscillating curve comes from the zeros. We are comparing two completely different mathematical descriptions of the same object.

Visual: Overlay independently computed exact staircase and reconstruction; show errors in inset, no monotonic guarantee.

**ch04_p044 · 30:17.607–30:23.775**
> In the infinite limit, with the midpoint convention, the explicit formula connects them exactly.

Visual: Write limit relation with midpoint at jumps; mark a midpoint at x=8 separately from right-continuous value.

**ch04_p045 · 30:24.025–30:26.977**
> We can finally answer why one half matters.

Visual: Hold side-by-side zeros and staircase, then zoom into β coordinate for why 1/2 matters.

**Visual-only pause:** 30:27.227–30:44.730 (17.503s). undefined

**Acceptance check:** Use independent ψ₀ reference; inspect overshoot; never assert monotone convergence.

#### s30 · Why the real part controls growth
**Final time:** 30:44.730–32:06.418 · **Duration:** 81.688s · **Audio source:** 26:25.682–27:36.868
**Components:** `zero_wave`, `growth_envelope`, `error_band`, `equation_morph`. **Source anchors:** [B4](https://dlmf.nist.gov/25.16), [B6](https://terrytao.wordpress.com/2021/02/12/246b-notes-4-the-riemann-zeta-function-and-the-prime-number-theorem/).

**Discovery question:** What would change if a zero had larger real part?

**Continuity:** `reconstruction_and_line` → `error_bound_frame`.

**Choreography (final-video times):**

- 30:44.730–31:17.044 · ch04_p046–ch04_p047: Keep fixed γ, compare growth-only x^1/2 and hypothetical x^0.8 on equal axes; coral hypothetical. At x=10^6 show 1000 vs 63095.7, not actual errors.
- 31:17.294–31:26.006 · ch04_p048: Zoom from one wave to many; show sum estimation is a separate task.
- 31:26.256–31:55.666 · ch04_p049–ch04_p050: Recall π−li residual; overlay symbolic ±C√x log x band with x0 label, distinguish theorem from illustration.

**Visual QA:** β=0.8 hypothetical; growth factor not actual error; Big O quantifiers.

**ch04_p046 · 30:44.730–31:04.578**
> Focus on one fixed pair of zeros. If its real part is one half, the growth factor in its oscillation is the square root of x. Imagine, purely hypothetically, another zero with real part point eight. Its contribution would grow with x to the power point eight, faster than the square-root scale.

Visual: Compare x^0.5 and x^0.8 envelopes for a fixed γ with separate hypothetical label; show β=0.8 is not an observed zero, use coefficients only when comparing actual corrections.

Word cues: `30:48.805` “one half” → square-root envelope; `30:57.805` “point eight” → hypothetical envelope.

**ch04_p047 · 31:04.828–31:17.044**
> At a million, the square root is a thousand. A million raised to the power point eight is about sixty-three thousand. These are growth factors before accounting for coefficients and oscillations.

Visual: At x=10⁶ show √x=1000 and x^0.8≈63095.7, caption growth factors not actual errors.

**ch04_p048 · 31:17.294–31:26.006**
> Bounding the full infinite sum is more subtle than comparing individual waves. Nevertheless, the precise relationship is extraordinary.

Visual: Zoom out to multiple contributions; remind that bounding sum needs estimates, not individual comparison alone.

**ch04_p049 · 31:26.256–31:41.160**
> The Riemann Hypothesis is equivalent to saying that, for sufficiently large x, the absolute difference between the prime count and the logarithmic integral is bounded by a constant times the square root of x times the natural logarithm of x.

Visual: Display RH iff π(x)−li(x)=O(√x log x), x→∞, with a labelled illustrative bound envelope only if C is specified as schematic.

**ch04_p050 · 31:41.410–31:55.666**
> In mathematical notation, that error is big O of square root x times log x. Big O does not tell us the exact error, or say that the error reaches the bound. It describes an upper limit on its growth, up to a constant.

Visual: Explain Big O using symbolic C and x₀, inequality abs(E(x))≤C√x log x for x≥x₀; don't imply actual error always attains bound.

**Visual-only pause:** 31:55.916–32:06.418 (10.502s). undefined

**Acceptance check:** Verify growth factors and distinguish individual wave estimates from whole sum.

#### s31 · A numerical bound and the complete bridge
**Final time:** 32:06.418–33:37.806 · **Duration:** 91.388s · **Audio source:** 27:36.868–28:56.004
**Components:** `error_band`, `prime_count`, `equation_morph`, `recap_path`. **Source anchors:** [B7](https://doi.org/10.1090/S0025-5718-1976-0457374-X), [B13](https://dlmf.nist.gov/27.12), [B4](https://dlmf.nist.gov/25.16), [B6](https://terrytao.wordpress.com/2021/02/12/246b-notes-4-the-riemann-zeta-function-and-the-prime-number-theorem/).

**Discovery question:** How large is error at concrete scale?

**Continuity:** `error_bound_frame` → `bridge_and_history`.

**Choreography (final-video times):**

- 32:06.418–32:51.428 · ch04_p051–ch04_p052: Fix x=10^6, mark π=78498, li≈78627.55 and signed gap; compare absolute error with Schoenfeld bound in same units, threshold x≥2657.
- 32:51.678–33:24.554 · ch04_p053–ch04_p055: Keep ψ bound distinct; arrange prime row→Euler factors→zero line→wave reconstruction in connected chain; retain line for history.

**Visual QA:** Compute conventional li, discrepancy and constant; no next-prime guarantee or bound attainment.

**ch04_p051 · 32:06.418–32:42.778**
> Put a number on this. At one million the true prime count is seventy-eight thousand, four hundred and ninety-eight. The conventional logarithmic integral is about seventy-eight thousand, six hundred and twenty-eight, so the actual discrepancy is about one hundred and thirty. Schoenfeld's explicit RH-dependent inequality gives an upper bound of about five hundred and fifty here. The number we observe is comfortably inside the bound. One example does not prove a universal inequality. What is remarkable is the guarantee, assuming RH, that the bound holds at every sufficiently large x.

Visual: At 10⁶ display π=78,498, conventional li≈78,627.55, abs(E)≈129.55 and Schoenfeld √x log x/(8π)≈549.70 (x≥2657 under RH); use axis showing discrepancy inside bound, distinguish example from theorem.

Word cues: `32:08.968` “true prime count” → actual π; `32:14.243` “logarithmic integral” → li; `32:19.656` “discrepancy” → actual error; `32:25.880` “upper bound” → conditional bound.

**ch04_p052 · 32:43.028–32:51.428**
> There is a corresponding bound for the weighted prime-power staircase, with the square root of x multiplied by the square of its logarithm.

Visual: Show ψ(x)=x+O(√x log²x) conditional/equivalent asymptotic relationship; avoid conflating weighted and unweighted error.

**ch04_p053 · 32:51.678–33:08.526**
> We began with ordinary whole numbers. Euler encoded them into a function. Riemann extended that function to complex inputs. Its zeros gave us the oscillations. And their horizontal positions govern what level of control is possible over the fluctuations.

Visual: Recap chain integers→Euler product→complex ζ→zeros→oscillations→fluctuations; reuse prior objects not new icons.

**ch04_p054 · 33:08.776–33:11.608**
> This is the real meaning of the critical line.

Visual: Freeze critical line paired with bound, let viewer read exact equivalence.

**ch04_p055 · 33:11.858–33:24.554**
> For generations, mathematicians could see the line, calculate points on it, and understand the consequences if all the zeros lay there. What they could not do was rule out every possible exception.

Visual: Historical wording: generations could not rule out exceptions; end on dated timeline rather than saying RH remains unproved today.

**Visual-only pause:** 33:25.554–33:37.806 (12.252s). undefined

**Acceptance check:** Verify conventional li and Schoenfeld threshold/constant; compare rounded values consistently.

### Chapter 5 · The pursuit of a proof
**33:37.806–39:59.842** · 6 scenes

#### s32 · From 1859 to partial progress
**Final time:** 33:37.806–34:38.825 · **Duration:** 61.019s · **Audio source:** 28:56.004–29:54.398
**Components:** `timeline`, `critical_strip`, `proportion_card`. **Source anchors:** [A1](https://www.claymath.org/collections/riemanns-1859-manuscript/), [A6](https://www.gutenberg.org/files/71655/71655-h/71655-h.htm), [H1](https://mathworld.wolfram.com/RiemannHypothesis.html), [B3](https://dlmf.nist.gov/25.10), [B6](https://terrytao.wordpress.com/2021/02/12/246b-notes-4-the-riemann-zeta-function-and-the-prime-number-theorem/).

**Discovery question:** How did partial progress differ from universal statement?

**Continuity:** `bridge_and_history` → `historical_evidence_line`.

**Choreography (final-video times):**

- 33:37.806–34:08.330 · ch05_p001–ch05_p003: Keep strip as anchor; add dated 1859,1896,1900 timeline, mark Re(s)=1 separately for PNT.
- 34:08.580–34:35.950 · ch05_p004–ch05_p005: At Hardy use schematic unbounded markers labeled infinitely many, not all; Selberg lower-bound fraction diagram beside line.

**Visual QA:** 1896 concerns zero-free boundary, not RH; abstract count diagram not actual samples.

**ch05_p001 · 33:37.806–33:44.022**
> Riemann did not live to see the conjecture he proposed become one of the central problems of mathematics.

Visual: Timeline begins 1859 then 1866, no invented portrait or quotations.

**ch05_p002 · 33:44.272–33:58.312**
> The prime number theorem was eventually proved in 1896. A decisive step was showing that zeta has no zeros on the boundary where the real part is one. But the line Riemann had identified was much farther inside the strip.

Visual: Mark 1896 PNT with zero-free Re=1 boundary; leave critical line separately labelled.

**ch05_p003 · 33:58.562–34:08.330**
> In 1900, David Hilbert included the hypothesis in his eighth mathematical problem. Generations of researchers would take up the challenge.

Visual: Add 1900 Hilbert problem 8; typeset date and title, no invented document scan.

**ch05_p004 · 34:08.580–34:22.188**
> In 1914, G. H. Hardy proved that infinitely many zeros lie on the critical line. Still, infinitely many points can lie on a line while infinitely many other points lie elsewhere.

Visual: Add 1914 Hardy: infinitely many on line; schematic dots distinguish infinite subset from all zeros.

**ch05_p005 · 34:22.438–34:35.950**
> Later, Atle Selberg showed that a positive proportion of the zeros lie on the line. Further work strengthened that result. By 1989, Brian Conrey had established a lower bound of forty percent.

Visual: Add Selberg positive proportion, 1989 Conrey ≥40% lower bound; label historical lower bounds, never total exact proportion.

**Visual-only pause:** 34:36.200–34:38.825 (2.625s). undefined

**Acceptance check:** Dates and lower bounds tied to registered source IDs; historical subset schematic only.

#### s33 · Evidence is not universal proof
**Final time:** 34:38.825–35:43.730 · **Duration:** 64.905s · **Audio source:** 29:54.398–30:55.802
**Components:** `critical_strip`, `finite_region`, `proportion_card`. **Source anchors:** [C2](https://doi.org/10.1112/blms.12460), [B3](https://dlmf.nist.gov/25.10).

**Discovery question:** Why can enormous finite verification fail to settle infinite claim?

**Continuity:** `historical_evidence_line` → `finite_vs_universal`.

**Choreography (final-video times):**

- 34:38.825–35:14.149 · ch05_p006–ch05_p008: Reuse strip and scale break, shade certified |t|≤3×10^12, distinguish height from number; show only a few computed points.
- 35:14.399–35:39.979 · ch05_p009–ch05_p011: Extend unknown region beyond break; illustrate sparse exception family using squares among integers, not zero positions; end universal quantifier.

**Visual QA:** Height and scale break labeled; no fabricated counterexamples or unverified zeros.

**ch05_p006 · 34:38.825–34:47.153**
> Computers offered another way to explore the question. Researchers could rigorously investigate larger and larger finite regions.

Visual: Show numerical search window expanding vertically with sampled actual zero dots in inset.

**ch05_p007 · 34:47.403–35:07.107**
> In 2021, Dave Platt and Tim Trudgian published a result verifying RH for every nontrivial zero with positive imaginary coordinate up to three trillion. Their calculation employed rigorous numerical methods, controlling rounding errors and establishing coverage of the finite range.

Visual: Add 2021 Platt–Trudgian and verified height T=3×10¹²; use separate scale break instead of plotting trillions of points.

Word cues: `34:57.565` “three trillion” → height marker.

**ch05_p008 · 35:07.357–35:14.149**
> Three trillion is the height, not the number of zeros. The number in that range is on the order of ten trillion.

Visual: Separate height from number of zeros (~10¹³); do not label them equal.

**ch05_p009 · 35:14.399–35:20.831**
> But no matter how enormous a finite range becomes, infinitely many zeros remain beyond it.

Visual: Extend axes past finite boundary with ellipsis, not unverified points.

**ch05_p010 · 35:21.081–35:34.833**
> Even an asymptotic proportion of one would not settle the question on its own. Imagine a set of exceptional zeros so sparse that their fraction among all zeros approaches zero. Their existence would still contradict RH.

Visual: Show hypothetical sparse exceptions using schematic integer sequence and density→0; distinguish from actual zeros.

**ch05_p011 · 35:35.083–35:39.979**
> This is the difference between evidence and a universal mathematical proof.

Visual: Contrast finite numerical certificate and a universal statement; no claim computation can prove all zeros by brute force.

**Visual-only pause:** 35:40.229–35:43.730 (3.501s). undefined

**Acceptance check:** Finite height is not a count; schematic points beyond region are not actual zeros.

#### s34 · A million dollars and the 2026 buildup
**Final time:** 35:43.730–36:44.895 · **Duration:** 61.165s · **Audio source:** 30:55.802–31:53.466
**Components:** `timeline`, `source_card`, `proportion_card`. **Source anchors:** [H2](https://www.claymath.org/millennium-problems/), [A3](https://www.claymath.org/millennium-problems/rules/), [C4](https://arxiv.org/abs/2608.13637), [C5](https://arxiv.org/abs/2609.02882).

**Discovery question:** What would count as winning the prize?

**Continuity:** `finite_vs_universal` → `proof_announcement_date`.

**Choreography (final-video times):**

- 35:43.730–36:15.982 · ch05_p012–ch05_p014: Turn universal proof goal into dated prize-rule card; distinguish eligibility, waiting and acceptance from cash amount.
- 36:16.232–36:41.144 · ch05_p015: Return to lower-bound proportion graphic, update 2026 preprint with date and preprint label; separate bound from exact fraction.

**Visual QA:** Lower bound not exact percentage; current prize rules/status recheck before release.

**ch05_p012 · 35:43.730–35:53.906**
> In 2000, the Clay Mathematics Institute announced seven Millennium Prize Problems. It allocated one million US dollars to the resolution of each.

Visual: Show 2000, seven problems, $1M each; no check or payout animation.

**ch05_p013 · 35:54.156–36:13.716**
> The prize was never a reward for submitting an impressive-looking calculation or a confidently announced proof. Its rules require a complete resolution, a qualifying publication, at least two years after publication, and acceptance by the wider mathematical community before the institute considers an award.

Visual: Show three separate gates: qualifying publication, ≥2 years, general acceptance, followed by CMI consideration; not automatic payout.

Word cues: `36:03.418` “qualifying publication” → first prize gate; `36:05.818` “two years” → second gate; `36:08.068` “acceptance” → third gate.

**ch05_p014 · 36:13.966–36:15.982**
> Then came 2026.

Visual: Timeline advances to 2026, date text only.

**ch05_p015 · 36:16.232–36:41.144**
> In August, Levent Alpöge and Ralph Furman released a preprint reporting that more than two thirds of the zeros are simple and lie on the critical line, with the help of artificial intelligence. A simple zero is one that is not repeated. In September, Youness Lamzouri presented another proof of the improved proportion. These advances did not by themselves exclude every exceptional zero.

Visual: Display Aug Alpöge–Furman preprint >2/3 simple and on line, Sep Lamzouri alternative proof; mark preprint and lower bound rather than full proof.

**Visual-only pause:** 36:41.394–36:44.895 (3.501s). undefined

**Acceptance check:** Prize eligibility and dated preprints separate; source cards read correctly.

#### s35 · The formal proof announcement
**Final time:** 36:44.895–37:41.066 · **Duration:** 56.171s · **Audio source:** 31:53.466–32:47.012
**Components:** `timeline`, `source_card`, `proof_graph`. **Source anchors:** [D1](https://alpo.ge/remark.pdf), [D3](https://math.mit.edu/~drew/grh/), [D2](https://leanprover-community.github.io/blog/posts/riemann-hypothesis/).

**Discovery question:** What distinguishes a formal proof from checking examples?

**Continuity:** `proof_announcement_date` → `proof_check_pipeline`.

**Choreography (final-video times):**

- 36:44.895–37:07.849 · ch05_p016–ch05_p017: Keep line and date cursor; show actual announcement attribution and independently sourced record counts only as spoken.
- 37:08.099–37:38.191 · ch05_p018–ch05_p020: Contrast finite verification loop with generic statement→definitions→lemmas→kernel-check diagram, labeled not actual proof graph.

**Visual QA:** No fake log or claim about unexamined proof mechanism.

**ch05_p016 · 36:44.895–36:56.151**
> On November twentieth, Alpöge announced something far more ambitious: a proof found with Anthropic's Claude, expressed in the formal language of the Lean theorem prover.

Visual: Nov 20 announcement: Alpöge with Claude, Lean formal proof; use typeset citation card, not fake terminal capture.

Word cues: `36:45.233` “November twentieth” → date card; `36:54.483` “Lean theorem prover” → formal proof label.

**ch05_p017 · 36:56.401–37:07.849**
> Independent records maintained by Andrew Sutherland at MIT describe more than one hundred and seventy-five thousand source files and approximately seventeen million total lines.

Visual: Show >175,000 source files and ~17 million lines as two counts; label original archive and MIT records.

**ch05_p018 · 37:08.099–37:11.675**
> Why express a mathematical proof in a computer language?

Visual: Ask why formal language; zoom into symbolic theorem card.

**ch05_p019 · 37:11.925–37:26.181**
> A formal proof specifies exactly what the definitions mean and which logical deductions are being made. The checker verifies that those deductions establish the formal statement, using the accepted rules and assumptions of the system.

Visual: Animate illustrative definitions→lemmas→kernel→statement, labelled schematic not actual proof dependencies.

**ch05_p020 · 37:26.431–37:38.191**
> This is different from calculating zeros one after another. A formal proof is meant to establish the universal statement itself. Its verification checks deductions, not merely examples.

Visual: Compare finite zero calculation with universal logical deductions; keep both panels visible.

**Visual-only pause:** 37:38.441–37:41.066 (2.625s). undefined

**Acceptance check:** Check announcement date and source counts against original and MIT; schematic proof graph not source code.

#### s36 · What independent checking means
**Final time:** 37:41.066–39:05.175 · **Duration:** 84.109s · **Audio source:** 32:47.012–34:07.620
**Components:** `proof_graph`, `source_card`, `timeline`. **Source anchors:** [D2](https://leanprover-community.github.io/blog/posts/riemann-hypothesis/), [D3](https://math.mit.edu/~drew/grh/), [D4](https://math.mit.edu/~drew/shortgrh/), [D5](https://www.math.uwaterloo.ca/~mrubinst/alpoge_claude_grh/), [D6](https://terrytao.wordpress.com/2026/11/24/g-r-h-polymath/).

**Discovery question:** What does independent checking establish, and what remains to understand?

**Continuity:** `proof_check_pipeline` → `certification_and_exposition`.

**Choreography (final-video times):**

- 37:41.066–38:16.716 · ch05_p021–ch05_p022: Use generic pipeline and four checkpoints, attach joint verification source and MIT check at dates; keep RH and Dirichlet GRH scope distinct.
- 38:16.966–39:01.424 · ch05_p023–ch05_p024: Put shorter version alongside original, then compare checker acceptance with human explanation using wave reconstruction as example of explanation, not proof.

**Visual QA:** Verified scope only; no fabricated dependencies or award.

**ch05_p021 · 37:41.066–37:52.898**
> Of course, that creates some essential questions. Was the theorem written down correctly? Did the development actually prove it? Were extra assumptions slipped in? Could the result be checked independently?

Visual: Show four verification questions: correct statement, proof builds, assumptions, independent checks; not a fake verification log.

**ch05_p022 · 37:53.148–38:16.716**
> On November twenty-first, the Lean FRO and Mathlib Initiative released a joint statement certifying the statement and proof of RH. Sutherland's independent records describe successful builds, checks of the logical assumptions and agreement between independent verification implementations. The development also establishes the corresponding hypothesis for Dirichlet L-functions.

Visual: Nov 21 Lean FRO/Mathlib certification card; MIT checks via separate source card; distinguish RH and GRH for Dirichlet L-functions, no broad GRH claim.

Word cues: `37:53.510` “November twenty-first” → date card; `37:58.960` “certifying” → certification label; `38:14.936` “Dirichlet” → scope card.

**ch05_p023 · 38:16.966–38:30.334**
> On November twenty-fifth, a shorter formal version was published. It was independently checked as well. Researchers organised collaborative efforts to explain the mathematical ideas in human-readable language.

Visual: Nov 25 shorter version and collaborative exposition; show archive-size comparison only if independently sourced and exact units align, otherwise simple shorter-version card.

**ch05_p024 · 38:30.584–39:01.424**
> Here is a new question, quite different from finding more zeros. What is the difference between establishing that a statement is true and understanding why it is true? A formally checked universal proof is not a collection of numerical examples. Its logical deductions matter. But identifying the underlying ideas, explaining them concisely and applying them to new problems are mathematical achievements in their own right. We have spent this video learning the meaning of RH; understanding the new proof is a different journey.

Visual: Split formal proof accepted by checker versus human-readable explanation; illustrate concepts, not invented technical proof steps. Hold open question of understanding.

**Visual-only pause:** 39:01.674–39:05.175 (3.501s). undefined

**Acceptance check:** Use official certification and independently checked records; scope Dirichlet only.

#### s37 · Clay's status and the road ahead
**Final time:** 39:05.175–39:59.842 · **Duration:** 54.667s · **Audio source:** 34:07.620–34:58.786
**Components:** `timeline`, `source_card`, `chapter_card`. **Source anchors:** [A4](https://www.claymath.org/news/millennium-prize-problems-update/), [A2](https://www.claymath.org/millennium/riemann-hypothesis/), [A3](https://www.claymath.org/millennium-problems/rules/), [D2](https://leanprover-community.github.io/blog/posts/riemann-hypothesis/).

**Discovery question:** Can mathematical verification and administrative prize status differ?

**Continuity:** `certification_and_exposition` → `two_statuses_and_bridge`.

**Choreography (final-video times):**

- 39:05.175–39:35.545 · ch05_p025–ch05_p026: Carry two panels from s36; add Clay dated statement and Active status as separate item.
- 39:35.795–39:55.341 · ch05_p027–ch05_p028: Remove administrative panels and keep mathematical bridge; use prime row as entry to consequences.

**Visual QA:** Recheck date-sensitive statements before publication; no prize prediction.

**ch05_p025 · 39:05.175–39:18.495**
> On December fourth, the Clay Mathematics Institute acknowledged the significance of the formally verified proof and reiterated the importance of mathematical understanding and its established evaluation process.

Visual: Show Dec 4 CMI statement as attributed paraphrase and date, with link in description; no claim official award.

**ch05_p026 · 39:18.745–39:35.545**
> As of December seventh, 2026, Clay's problem page still listed RH as active, and no Millennium Prize award had been announced in the records we consulted. That institutional status is distinct from the independent certification of the formal argument.

Visual: As-of Dec 7 separate Formal proof: independently certified / CMI: Active, no announced prize in consulted records; do not imply those statuses contradict.

Word cues: `39:19.183` “December seventh” → as-of date; `39:23.920` “active” → CMI status; `39:25.095` “no Millennium Prize” → no award announced.

**ch05_p027 · 39:35.795–39:46.043**
> It would be premature to say who will receive the prize or when. And it would be equally misleading to present the announcement as merely another computation supporting the conjecture.

Visual: Fade out a hypothetical award symbol crossed through with neutral Not announced; avoid predicting recipient or timing.

**ch05_p028 · 39:46.293–39:55.341**
> The story has changed. But the mathematical discoveries that made this problem so important extend far beyond the status of a single prize.

Visual: Timeline transforms into the mathematical connection chain for chapter VI.

**Visual-only pause:** 39:56.341–39:59.842 (3.501s). undefined

**Acceptance check:** Recheck official CMI status before publication; don't imply an award.

### Chapter 6 · What it means for mathematics
**39:59.842–44:00.000** · 4 scenes

#### s38 · What RH does and does not give us
**Final time:** 39:59.842–40:58.941 · **Duration:** 59.099s · **Audio source:** 34:58.786–35:52.634
**Components:** `recap_path`, `error_band`, `number_line`. **Source anchors:** [B4](https://dlmf.nist.gov/25.16), [A2](https://www.claymath.org/millennium/riemann-hypothesis/), [D3](https://math.mit.edu/~drew/grh/), [D4](https://math.mit.edu/~drew/shortgrh/).

**Discovery question:** What can RH tell us about primes, and what can it not tell us?

**Continuity:** `two_statuses_and_bridge` → `arithmetic_divisors_12`.

**Choreography (final-video times):**

- 39:59.842–40:31.926 · ch06_p001–ch06_p003: Reuse residual band and number line, compare count bound to next-prime location; twin primes, Goldbach and crypto as qualified text.
- 40:32.176–40:53.440 · ch06_p004: Separate odd prime tiles by residue 1 or 3 mod 4, exclude 2; introduce related Dirichlet L-functions, return to 12 tile.

**Visual QA:** RH not GRH, no exact prime locations; correct residue classification.

**ch06_p001 · 39:59.842–40:13.354**
> The Riemann Hypothesis is not a formula for the exact location of the next prime. Its consequence for the prime count is a restriction on fluctuations around a smooth approximation. The irregularities remain.

Visual: Return to π and li plus conditional/equivalent bound; next prime remains individually irregular.

**ch06_p002 · 40:13.604–40:26.516**
> It does not automatically settle the twin prime conjecture or Goldbach's conjecture. Nor does it produce an efficient general method of factoring large integers, so it does not by itself break encryption systems such as RSA.

Visual: Three compact cards: twin primes, Goldbach, RSA/factoring, not automatically settled; no claim encryption is broken.

**ch06_p003 · 40:26.766–40:31.926**
> What makes the result remarkable is the range of mathematical worlds it brings together.

Visual: Transition to the shared mathematical language of functions, primes and geometry.

**ch06_p004 · 40:32.176–40:53.440**
> Every odd prime leaves remainder one or three when divided by four. Dirichlet L-functions allow us to encode distinctions of that kind using special arithmetic weights in an infinite series. Their own critical-line hypothesis is included in the November formal verification. Other, broader families of L-functions remain a distinct subject.

Visual: Group odd primes by residues 1 and 3 mod 4, omit 2 explicitly as exception; show χ₄(n) with 0 for even, ±1 for odd, L(s,χ)=∑χ(n)n⁻ˢ; note Dirichlet GRH proof scope.

**Visual-only pause:** 40:53.690–40:58.941 (5.251s). undefined

**Acceptance check:** No unsupported claim about twin primes, Goldbach or RSA; mod-4 character values correct.

#### s39 · An elementary inequality equivalent to RH
**Final time:** 40:58.941–41:54.621 · **Duration:** 55.680s · **Audio source:** 35:52.634–36:37.812
**Components:** `factor_tree`, `series_tiles`, `equation_morph`. **Source anchors:** [B8](https://arxiv.org/abs/math/0008177).

**Discovery question:** Could familiar arithmetic encode the same universal statement?

**Continuity:** `arithmetic_divisors_12` → `inequality_and_zero_line`.

**Choreography (final-video times):**

- 40:58.941–41:43.869 · ch06_p005: Build factor pairs (1,12),(2,6),(3,4); collect six divisor tiles and sum 28. Build harmonic row independently, reveal H12 and computed RHS on cue. Compare 28≤28.32; expand n=12 to ∀n≥1 and pair with critical line.

**Visual QA:** Accurate RHS, universal equivalence and n=1 equality.

**ch06_p005 · 40:58.941–41:43.869**
> There is one more surprise. Take twelve. Its positive divisors are one, two, three, four, six and twelve. Add them: twenty-eight. Now add the reciprocals of the integers from one to twelve. This is the twelfth harmonic number, about three point one zero three. Jeffrey Lagarias found a criterion comparing the divisor sum with the harmonic number plus its exponential multiplied by its natural logarithm. For twelve the right-hand side is about 28 point 3. Twenty-eight is smaller. If the inequality holds for every positive integer, it is equivalent to RH. An inequality involving familiar arithmetic has the same logical content as the location of infinitely many complex zeros.

Visual: Build divisors 1,2,3,4,6,12 and σ(12)=28. Then H₁₂=∑ₖ₌₁¹²1/k≈3.10321; evaluate H₁₂+e^(H₁₂)log H₁₂≈28.32 (computed; round consistently); compare 28≤RHS. Reveal ∀n≥1 σ(n)≤Hₙ+e^(Hₙ)log Hₙ ⇔ RH; n=1 equality; single n=12 is illustration only. Insert reading hold and use word triggers for divisors, harmonic number, right side and every positive integer.

Word cues: `41:02.266` “positive divisors” → divisor grid; `41:07.679` “twenty-eight” → divisor sum; `41:13.303` “harmonic number” → H12; `41:26.153` “right-hand side” → inequality comparison; `41:32.479` “every positive integer” → universal equivalence.

**Visual-only pause:** 41:44.119–41:54.621 (10.502s). undefined

**Acceptance check:** Check H12 and RHS with actual computation; universal quantifier and equality at n=1.

#### s40 · Beyond the critical line
**Final time:** 41:54.621–42:45.801 · **Duration:** 51.180s · **Audio source:** 36:37.812–37:22.866
**Components:** `spacing_plot`, `source_card`, `critical_strip`. **Source anchors:** [B9](https://www.jstor.org/stable/2007890), [A2](https://www.claymath.org/millennium/riemann-hypothesis/), [B3](https://dlmf.nist.gov/25.10).

**Discovery question:** Does horizontal coordinate explain entire zero pattern?

**Continuity:** `inequality_and_zero_line` → `unresolved_zero_gaps`.

**Choreography (final-video times):**

- 41:54.621–42:14.589 · ch06_p006: Measure gaps between actual adjacent ordinates, unfold into spacing marks with explicit normalization, compare separately labeled seeded GUE sample; finite-field analogues distinct.
- 42:14.839–42:39.425 · ch06_p007–ch06_p008: Return to dots and bracket heights, gaps and multiplicities as unresolved questions; shift focus to first wave pair.

**Visual QA:** Normalized spacings; GUE illustrative, no all-simple assertion.

**ch06_p006 · 41:54.621–42:14.589**
> In the twentieth century, researchers discovered that the statistical spacings between zeta zeros resemble the eigenvalue spacings of particular random matrices, objects that also arise in mathematical physics. Finite-field analogues of RH were established through deep results in algebraic geometry.

Visual: Show normalized adjacent gaps of computed zeta zeros alongside a clearly labelled illustrative or seeded GUE eigenvalue spacing sample; no exact equality from resemblance. Add finite-field analogues as distinct setting, not proof transfer.

**ch06_p007 · 42:14.839–42:35.455**
> These connections do not mean every associated question is resolved. RH fixes the horizontal coordinate of the nontrivial zeros, not their exact heights or their multiplicities. Are all the zeros simple? What are the precise statistical laws governing their spacings? What deeper geometric or spectral structures explain their behaviour?

Visual: Use critical line with sample dots; show separate questions on heights, multiplicities and spacing laws, no claim all zeros simple.

**ch06_p008 · 42:35.705–42:39.425**
> Even a proof of a major theorem can open new directions.

Visual: Keep future questions visible, then shrink to background as story returns to beginning.

**Visual-only pause:** 42:39.675–42:45.801 (6.126s). undefined

**Acceptance check:** Normalize spacings and label illustrative sample; no false exact distribution equivalence.

#### s41 · Full-circle finale
**Final time:** 42:45.801–44:00.000 · **Duration:** 74.199s · **Audio source:** 37:22.866–38:30.064
**Components:** `recap_path`, `integer_grid`, `explicit_formula`, `critical_strip`, `title_card`. **Source anchors:** [B1](https://dlmf.nist.gov/25.2), [B3](https://dlmf.nist.gov/25.10), [B6](https://terrytao.wordpress.com/2021/02/12/246b-notes-4-the-riemann-zeta-function-and-the-prime-number-theorem/), [D2](https://leanprover-community.github.io/blog/posts/riemann-hypothesis/).

**Discovery question:** Can we now read the opening picture differently?

**Continuity:** `unresolved_zero_gaps` → `end_credits`.

**Choreography (final-video times):**

- 42:45.801–42:57.571 · ch06_p009–ch06_p010: Start from line and wave inset, restore opening framing and prime row; classify same first five integers.
- 42:57.821–43:19.167 · ch06_p011–ch06_p012: Compress established factor selector, ζ planes, computed zeros and reconstruction with same visual vocabulary.
- 43:19.417–43:52.999 · ch06_p013–ch06_p016: Move from integer row to matched weighted staircase; bring back line and waves, resolve into one composition, end with title and credits.

**Visual QA:** Same independent data and finite-N label as opening/climax; original identity.

**ch06_p009 · 42:45.801–42:48.081**
> Now return to where we began.

Visual: Revisit opening wave frame as a match cut.

**ch06_p010 · 42:48.331–42:57.571**
> One, two, three, four, five. Remove the composite numbers, and the familiar sequence reveals the irregular distribution of primes.

Visual: Show integers 1–5; keep 1 neutral, fade composites, gold primes.

**ch06_p011 · 42:57.821–43:11.885**
> Turn those primes into factors of an infinite product. That product is the same function as a sum over all positive integers. Extend the function into the complex plane, and an infinite collection of zeros comes into view.

Visual: Reuse Euler product morph and dual plane with actual zero markers.

**ch06_p012 · 43:12.135–43:19.167**
> Combine the oscillations encoded by the zeros and the staircase of weighted prime powers begins to emerge.

Visual: Replay same baseline plus truncated corrections and exact ψ₀ staircase, finite count labelled.

**ch06_p013 · 43:19.417–43:25.105**
> We have returned to the numbers we started with. But we are no longer looking at them in quite the same way.

Visual: Hold number row beside reconstructed staircase, not a literal exact finite fit.

**ch06_p014 · 43:25.355–43:33.683**
> What seemed at first like a collection of irregular dots is connected to complex geometry, infinite sums, and patterns of oscillation.

Visual: Bring back complex plane and oscillations in three aligned panels.

**ch06_p015 · 43:33.933–43:38.613**
> That connection is the achievement at the heart of the Riemann Hypothesis.

Visual: Reveal central connection, not a new factual claim; use title typography and quiet framing.

**ch06_p016 · 43:38.863–43:52.999**
> The primes never stopped being the numbers we met at the beginning. What changed was the way we saw them. From integers to waves, from a staircase to an infinite line of zeros, the same mathematics has been there all along.

Visual: Close with same gold prime row, violet zero line and cyan baseline; let end hold resolve, then source/credits card with links in video description.

**Visual-only pause:** 43:52.999–44:00.000 (7.001s). undefined

**Acceptance check:** Reuse numerical reconstruction with same conventions; credits and status date readable.

## 5. Reusable animation library

These are proposed component IDs, not claims that classes already exist. Implement the highest-reuse pieces first and extend existing shared APIs rather than duplicating them. Keep video-specific content in `videos/001_riemann_hypothesis/` and generic math/animation components in `shared/`. A component should accept numerical data and style tokens, not hardcode a chapter's narration.

| Component ID | Reusable responsibility | Used by scenes |
|---|---|---|
| `axes` | Shared plot layout, axis labels, units, fixed comparison scales, safe margins. | s06 |
| `integer_grid` | Integer tiles with deterministic highlighting; 1 neutral, primes gold, composites muted. | s02, s41 |
| `number_line` | Labelled line and cursor, measured gaps, reversible zoom and interval masks. | s02, s04, s05, s06, s09, s14, s24, s38 |
| `ulam_spiral` | Sieve-backed integer spiral coordinates; cached raster/point field for large N. | s02 |
| `factor_tree` | Factor branches with prime leaf matching and symbolic exponent collapse. | s03, s12, s39 |
| `equation_morph` | Token-aware MathTex transformations with consistent semantic color and stable equation alignment. | s03, s04, s05, s10, s11, s12, s13, s14, s15, s16, s17, s19, s20, s21, s23, s25, s26, s27, s30, s31, s39 |
| `proof_card` | Small theorem/proof proposition panel with precise quantifiers and condition labels. | s04, s05, s09 |
| `prime_count` | Exact π step coordinates from independent sieve; optional disclosed sampling for wide plots. | s06, s07, s08, s24, s31 |
| `density_windows` | Computed prime-window fractions plus labelled density approximation. | s07 |
| `integral_area` | Riemann slices and accumulated-area graph with explicit integration limits. | s07 |
| `residual_plot` | Aligned signed difference trace with zero baseline and separately labelled units. | s08, s29 |
| `series_tiles` | Terms, groups, partial sums, convergence/divergence indicators and cancellation rows. | s09, s10, s11, s19, s20, s39 |
| `real_function` | Real axes and sampled curve with domain exclusions, asymptotes and cursor. | s10, s22 |
| `factor_selector` | Prime-power rows with exponent tuples, selection highlights and resulting integer. | s12, s25 |
| `convergence_region` | Disk/half-plane masks with excluded boundaries, analytic-expression status labels. | s13, s18, s19, s20 |
| `complex_plane` | Equal-unit axes, real/imag labels and coordinate projections. | s15 |
| `complex_vector` | Arrow with length, phase, multiplication/rotation and coordinate labels. | s15, s17, s28 |
| `unit_circle` | Rotating phasor and angle arc driven by one shared parameter. | s16 |
| `projection_wave` | Synchronized cosine/sine projection traces; common θ or log x parameter. | s16, s28 |
| `parameter_readout` | Live parameter and numeric value displays using cached samples. | s17 |
| `phasor_chain` | Head-to-tail complex partial sums, labelled N and comparison endpoint. | s18 |
| `dual_plane` | Synchronized input/output planes with distinct labels and cached evaluation. | s18, s19, s22 |
| `critical_strip` | Domain mask 0<Re<1, line Re=1/2, actual zero points and pole markers. | s01, s21, s22, s23, s32, s33, s40, s41 |
| `zero_symmetry` | Reflection partners with dashed hypothetical styling distinct from computed zeros. | s21, s23 |
| `prime_power_staircase` | Compute Λ and ψ/ψ₀ independently; distinguish midpoint and right-continuous conventions. | s24, s26, s27, s29 |
| `local_pole` | Schematic local complex singularity, multiplicity and correct sign. | s25 |
| `contour_integral` | Finite contour, orientation, named singularities, residue tokens and rigorous-limit caveat. | s26 |
| `formula_legend` | Color-keyed equation term cards, concise conditions and linked visual objects. | s27 |
| `zero_wave` | Cached conjugate-pair contribution with log coordinate, phase and growth envelope. | s28, s30 |
| `explicit_formula` | Independently computed ψ₀ and truncated explicit formula with N pairs, same x samples, error inset. | s01, s29, s41 |
| `growth_envelope` | Real-part power growth comparisons, labelled hypothetical cases. | s30 |
| `error_band` | Observed residual and correctly qualified theorem or schematic bound; label units and thresholds. | s30, s31, s38 |
| `recap_path` | Reusable sequence of previously established mathematical objects and morphs. | s31, s38, s41 |
| `timeline` | Date cards with spacing breaks, source IDs and status labels. | s07, s32, s34, s35, s36, s37 |
| `historical_card` | Typeset historical attribution; only licensed/verified photographs or scans. | s14 |
| `source_card` | Date, author/institution, source identifier and attribution; no fabricated screenshot. | s34, s35, s36, s37, s40 |
| `proportion_card` | Lower bound, finite evidence, schematic exceptions, and distinction from universal proof. | s32, s33, s34 |
| `finite_region` | Finite-height verification mask and scale breaks; never generate unverified zeros. | s33 |
| `proof_graph` | Generic definitions→lemmas→kernel→statement diagram, explicitly not actual proof dependency graph. | s35, s36 |
| `spacing_plot` | Normalized zero gaps and separately labelled seeded random-matrix comparison. | s40 |
| `title_card` | Original typography, title and short question cards. | s01, s41 |
| `chapter_card` | Six chapter intertitles, no new audience-facing chapters; reuse final state transition. | s08, s13, s21, s37 |

### Implementation sequence after approval

1. Establish shared theme, axes, equation morphs, cue scheduler and deterministic math-data cache. Preserve existing components where possible.
2. Prototype `s29` (the wave reconstruction) first as the highest-risk mathematical visual, then reuse it in `s01` and `s41`. Prototype `s17` (complex rotation) and `s23` (critical line) to validate typography, coordinate systems and animation timing.
3. Implement chapter I–VI scene classes in batches. Register only real renderable classes in `video.yaml`; do not register planned classes prematurely. Preview each at low resolution, inspect start/middle/end and every major transition or math change, and record the results.
4. Assemble only after cue and scene duration validation. Keep original narration intervals unmodified and insert planned silence at the specified points; trim/pad video by cumulative target frame boundaries and ensure final audio/video are within one frame of 44 minutes.
5. Verify mathematical labels and data against sources and independent calculations. Re-listen to voice pronunciation (especially ζ, ψ, ξ, names and numeric expressions) and check word alignments. Keep a local QA record and rerender only failing scenes.

### Mathematical data contract

- Prime data: deterministic sieve through at least 10⁶, exact prime list, π(x), Λ(n) at prime powers, and ψ/ψ₀. Explicitly distinguish the right-continuous staircase from the midpoint value used by the explicit formula.
- Zeta data: compute positive-imaginary zeros at sufficient precision (start with 50 pairs; cache values and precision), independently evaluate sample ζ(s) and complex partial sums only in the proper domain. Treat all off-line points as hypothetical unless sourced otherwise.
- Reconstruction: cache x grid, N-pair sums for N=1,5,20,50 and independent midpoint reference. At jumps show half-sum convention; near jumps sample densely, label overshoot; avoid claiming pointwise monotonic convergence. If using a sampled large-scale plot, mark it clearly.
- Error bounds: conventional li(x), prime count, Schoenfeld constant and threshold; compare |π−li|, not the signed error, for the explicit inequality. The n=12 Lagarias RHS is approximately 28.321837 (not 28.33).
- Formal-proof visuals: use dated original source IDs D1–D6 and A2–A4. No simulated machine-output screenshot presented as authentic. No claim to explain the new proof's actual mechanism unless separately researched.

## 6. Repository integration

The narration-aligned storyboard, choreography and visual direction are tracked in Git. The companion `pipeline/validate_storyboard.py` module checks timing and choreography; `pipeline.validate_all` includes this stage for aligned storyboards. Do not change `script.md`, generated audio, or `video.yaml` yet. The YAML `estimated_seconds` fields are rounded scene-boundary differences for compatibility with the current `validate_content.py`; the precise values are `duration_seconds` and video/audio intervals.

Run from repository root after placement:
```bash
python -m pipeline.validate_storyboard 001
python -m pipeline.validate_all 001
```

## 7. Sources

Primary project materials: `audio/timestamps.json` (uploaded timing manifest, script hash `7df1f5f846a4f731b651ac4f6fc9215a7b2ba25bf400447da2134573f1f1ab01`), `qa/generated/validation_report.json` (all six stages pass, provisional storyboard warning), repository [outline](https://github.com/Subhrajyoti-Dutta/math-videos/blob/main/videos/001_riemann_hypothesis/outline.md) and [source register](https://github.com/Subhrajyoti-Dutta/math-videos/blob/main/videos/001_riemann_hypothesis/sources.yaml). Source IDs below follow the existing register; these are scene-level anchors, not a fresh full audit of every original paper.

- [A1](https://www.claymath.org/collections/riemanns-1859-manuscript/)
- [A2](https://www.claymath.org/millennium/riemann-hypothesis/)
- [A3](https://www.claymath.org/millennium-problems/rules/)
- [A4](https://www.claymath.org/news/millennium-prize-problems-update/)
- [A5](https://www.claymath.org/library/annual_report/ar2004/04report_riemann.pdf)
- [A6](https://www.gutenberg.org/files/71655/71655-h/71655-h.htm)
- [B1](https://dlmf.nist.gov/25.2)
- [B2](https://dlmf.nist.gov/25.4)
- [B3](https://dlmf.nist.gov/25.10)
- [B4](https://dlmf.nist.gov/25.16)
- [B6](https://terrytao.wordpress.com/2021/02/12/246b-notes-4-the-riemann-zeta-function-and-the-prime-number-theorem/)
- [B7](https://doi.org/10.1090/S0025-5718-1976-0457374-X)
- [B8](https://arxiv.org/abs/math/0008177)
- [B9](https://www.jstor.org/stable/2007890)
- [B13](https://dlmf.nist.gov/27.12)
- [C2](https://doi.org/10.1112/blms.12460)
- [C4](https://arxiv.org/abs/2608.13637)
- [C5](https://arxiv.org/abs/2609.02882)
- [D1](https://alpo.ge/remark.pdf)
- [D2](https://leanprover-community.github.io/blog/posts/riemann-hypothesis/)
- [D3](https://math.mit.edu/~drew/grh/)
- [D4](https://math.mit.edu/~drew/shortgrh/)
- [D5](https://www.math.uwaterloo.ca/~mrubinst/alpoge_claude_grh/)
- [D6](https://terrytao.wordpress.com/2026/11/24/g-r-h-polymath/)
- [H1](https://mathworld.wolfram.com/RiemannHypothesis.html)
- [H2](https://www.claymath.org/millennium-problems/)
- [H3](https://mathshistory.st-andrews.ac.uk/Extras/Ulam_spiral/)

**Limitations:** no rendering, audio playback or formal proof audit was performed for this storyboard. The current CMI update was verified via the indexed official extract; the direct page open was unavailable. The planned pauses and dark visual identity are editorial choices for approval. This revision changes planning files and validators only; no scene implementation or render has been performed.

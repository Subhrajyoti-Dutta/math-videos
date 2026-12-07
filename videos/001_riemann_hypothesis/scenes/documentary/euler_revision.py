"""Chapter 2 owner revision: causal, token-preserving algebra animations.

The earlier isolated audition is unchanged. All math is exact; finite
teaching windows are explicitly distinguished from infinite expressions.
"""
import math
from manim import (VGroup,Line,SurroundingRectangle,FadeIn,FadeOut,Create,
                   Transform,TransformFromCopy,LaggedStart,DOWN,UP,LEFT,RIGHT)
from shared.core.documentary_scene import DocumentaryPrototype
from shared.core.anchors import install_anchor,record_anchor
from shared.core.layout import normalized_point,place_in_box
from shared.components.visuals import tile
from prototypes import Powers,integer_matrix,text_at,eq_at


PRIMES=(2,3,5,7)
INITIAL_CHOICES=((0,0,0,0),(1,0,0,0),(0,1,0,0),(2,0,0,0),(0,0,1,0),(1,1,0,0))


def chosen_product(choices):
    if len(choices)!=len(PRIMES) or any(k<0 or int(k)!=k for k in choices):
        raise ValueError("Choose one nonnegative integer exponent per prime")
    return math.prod(p**k for p,k in zip(PRIMES,choices))


def compact_expression(tokens,*,y,width=.86,height=.11,buff=.16):
    """Use actual neighboring glyph bounds for consistent operator spacing."""
    group=VGroup(*tokens).arrange(RIGHT,buff=buff)
    return place_in_box(group,(.5,y),(width,height))


class DocumentaryEulerRevised(DocumentaryPrototype):
    def selection(self,c,grid,choices,*,until,window):
        """One source glyph per slot; multiplication and answer appear in order."""
        gold=self.theme["prime_arithmetic"]
        marks=grid.marks(choices,gold)
        values=[p**k for p,k in zip(grid.primes,choices)]
        slots=[eq_at(str(n),.5,.79,.12,.10) for n in values]
        operators=VGroup(*[eq_at(r"\times",.5,.79,.05,.08) for _ in range(3)])
        answer=eq_at(rf"={chosen_product(choices)}",.5,.79,.20,.10)
        sequence=VGroup(*[m for i,slot in enumerate(slots) for m in ((slot,operators[i]) if i<3 else (slot,))],answer)
        # Actual glyph widths determine spacing, not evenly spaced centers.
        compact_expression(list(sequence),y=.79,buff=.18)
        start=c.cursor;end=min(c.schedule.event(until).frame,start+round(3.2*c.schedule.fps))
        if end-start<12:
            raise ValueError(f"Insufficient time for four separate choices: {window}")
        c.play_until(start+round((end-start)*.16),FadeIn(marks),FadeIn(operators))
        for i,(p,k) in enumerate(zip(grid.primes,choices)):
            stop=start+round((end-start)*(.16+.68*(i+1)/4))
            c.play_until(stop,TransformFromCopy(grid.cells[p,k],slots[i],path_arc=(-.18 if i%2 else .18)))
        c.play_until(end,FadeIn(answer))
        expression=VGroup(*slots,operators,answer)
        self.remove(*slots,operators,answer);self.add(expression)
        self.review_motion(c,window,start)
        return marks,expression

    def phase_end(self,c,until,seconds):
        return min(c.schedule.event(until).frame,c.cursor+round(seconds*c.schedule.fps))

    def pair_product(self,c,left,right,target,*,end):
        """Show each factor separately, then the computed product at its destination."""
        start=c.cursor
        if end-start<4:
            raise ValueError("Insufficient factor-copy interval")
        a=left.copy().move_to(normalized_point(.36,.78))
        b=right.copy().move_to(normalized_point(.50,.78))
        times=eq_at(r"\times",.43,.78,.045,.06)
        equals=eq_at("=", .57,.78,.045,.06)
        value=target.copy().move_to(normalized_point(.66,.78))
        mid=start+round((end-start)*.55)
        stop=start+round((end-start)*.78)
        c.play_until(mid,TransformFromCopy(left,a),TransformFromCopy(right,b),FadeIn(times))
        c.play_until(stop,FadeIn(equals),FadeIn(value))
        c.play_until(end,TransformFromCopy(value,target),*[FadeOut(m) for m in (a,b,times,equals,value)])

    def animate_timed(self,c):
        th=self.theme;gold=th["prime_arithmetic"]
        bid="d09"
        # Chapter 2 shares the preceding prime-highlighted sum as an entry
        # anchor. The separate isolated pilot class remains unchanged.
        import json,os
        from pathlib import Path
        connected=json.loads(Path(os.environ["MATH_VIDEO_DOCUMENTARY_PLAN"]).read_text()).get("chapter")=="ch02"
        entry=[]
        if connected:
            from chapter_two_layout import zeta_terms_and_primes
            anchor=install_anchor(self,zeta_terms_and_primes())
            record_anchor(self,anchor,"entry")
            entry=list(anchor.objects.values())
        self.shot(c,bid,1)
        if connected:
            c.wait_until(max(c.cursor,3))
        title=text_at("Build sixty",.5,.105,.86,.085,size="title")
        fact=eq_at(r"60=2\times2\times3\times5",.5,.33,.79,.15)
        factors=VGroup(*[tile(n,role="prime_arithmetic",width=1.05,height=1.05).move_to(normalized_point(.29+i*.14,.55))
                          for i,n in enumerate((2,2,3,5))])
        self.move(c,1.8,*[FadeOut(m) for m in entry],FadeIn(title),FadeIn(fact),LaggedStart(*[FadeIn(m) for m in factors],lag_ratio=.2),
                  until="d09:extra:choices",window="recall_sixty")
        self.check_layout(c,"sixty",title=title,equation=fact,factors=factors)
        self.extra(c,bid,"choices")
        grid=Powers()
        grid_title=text_at("One row for each prime",.5,.105,.86,.085,size="title")
        note=text_at("Choose one entry per prime row; omitted rows contribute 1.",.5,.885,.86,.065,size="caption",role="muted")
        self.move(c,.8,FadeOut(title),FadeOut(fact),FadeOut(factors),FadeIn(grid_title),FadeIn(grid.headers),
                  until="d09:shot:2")
        self.shot(c,bid,2)
        self.move(c,1.25,LaggedStart(*[FadeIn(m) for m in grid.rows[2]],lag_ratio=.15),
                  until="d09:extra:three",window="powers_of_two")
        self.extra(c,bid,"three")
        self.move(c,1.25,LaggedStart(*[FadeIn(m) for m in grid.rows[3]],lag_ratio=.15),
                  until="d09:extra:other",window="powers_of_three")
        self.extra(c,bid,"other")
        self.move(c,1.5,FadeIn(grid.rows[5]),FadeIn(grid.rows[7]),FadeIn(note),until="d09:extra:twelve")
        self.check_layout(c,"integer_rows",title=grid_title,grid=grid.region(),note=note)
        self.extra(c,bid,"twelve")
        target=text_at("Can you make 12?",.5,.105,.86,.085,size="title")
        self.move(c,.6,FadeOut(grid_title),FadeIn(target),until="d09:shot:3")
        self.shot(c,bid,3)
        self.hold(c,bid,3)
        self.shot(c,bid,4)
        marks,product=self.selection(c,grid,(2,1,0,0),until="d09:extra:thirty",window="build_twelve")
        self.check_layout(c,"twelve",title=target,grid=VGroup(grid.region(),marks),product=product,note=note)
        self.extra(c,bid,"thirty")
        target30=text_at("What about 30?",.5,.105,.86,.085,size="title")
        self.move(c,.6,FadeOut(target),FadeIn(target30),FadeOut(marks),FadeOut(product),
                  until="d09:hold:4:start")
        self.hold(c,bid,4)
        self.shot(c,bid,5)
        marks,product=self.selection(c,grid,(1,1,1,0),until="d09:extra:unique",window="build_thirty")
        self.extra(c,bid,"unique")
        unique=text_at("One choice for each integer",.5,.105,.86,.085,size="title")
        self.move(c,.6,FadeOut(target30),FadeIn(unique),FadeOut(marks),FadeOut(product),until="d09:extra:one")
        marks,product=self.selection(c,grid,(2,1,1,0),until="d09:extra:one",window="unique_choice")
        self.check_layout(c,"unique",title=unique,grid=VGroup(grid.region(),marks),product=product,note=note)
        self.extra(c,bid,"one")
        self.move(c,.4,FadeOut(marks),FadeOut(product),until="d09:shot:6")
        marks,product=self.selection(c,grid,(0,0,0,0),until="d09:shot:6",window="choose_no_prime")
        self.shot(c,bid,6)
        # Explicit examples, not an unexplained finite-looking set.
        # All omitted prime rows contribute 1.
        example_note=text_at("Examples: multiply the chosen powers; all other rows contribute 1.",.5,.885,.88,.065,size="caption",role="muted")
        self.move(c,.45,FadeOut(marks),FadeOut(product),FadeOut(note),FadeIn(example_note),until="d10:extra:enter")
        start=c.cursor;end=min(self.phase_end(c,"d10:extra:enter",9.0),c.schedule.event("d10:extra:enter").frame-round(.4*c.schedule.fps))
        if end-start<24:
            raise ValueError("Insufficient integer example window")
        examples=VGroup()
        for i,(a,b) in enumerate(((1,1),(2,1),(1,3),(4,1),(1,5),(2,3))):
            # Two explicit factors; the displayed integer is their product.
            # Use two rows of three, with the ellipsis on the last row.
            x=.24+.25*(i%3);y=.745+.065*(i//3)
            expr=eq_at(rf"{a}\times{b}={a*b}",x,y,.22,.055)
            sources=[grid.cells[2,0 if a==1 else 1 if a==2 else 2],
                     grid.cells[5,1] if b==5 else grid.cells[3,1 if b==3 else 0]]
            focus=VGroup(*[SurroundingRectangle(m,color=gold,buff=.12,stroke_width=2.2) for m in sources])
            stop=start+round((end-start)*(i+1)/6)
            mid=c.cursor+max(1,round((stop-c.cursor)*.40))
            c.play_until(mid,FadeIn(focus))
            c.play_until(stop,FadeOut(focus),FadeIn(expr))
            examples.add(expr)
        dots=eq_at(r"\ldots",.88,.81,.07,.045)
        self.move(c,.35,FadeIn(dots),until="d10:extra:enter")
        self.review_motion(c,"integer_examples",start)
        self.check_layout(c,"integer_examples",title=unique,grid=grid.region(),
                          examples=VGroup(examples,dots),note=example_note)
        self.extra(c,"d10","enter")
        self.move(c,.5,*[FadeOut(m) for m in examples],FadeOut(dots),FadeOut(example_note),until="d10:shot:1")
        self.shot(c,"d10",1)
        powers_title=text_at("Turn each choice into a reciprocal power",.5,.105,.86,.085,size="title")
        hint=eq_at(r"4^{-s}=\frac1{4^s},\qquad 3^{-s}=\frac1{3^s}",.5,.79,.85,.11)
        self.move(c,2.0,FadeOut(unique),FadeIn(powers_title),*grid.reciprocal_transforms(),FadeIn(hint),
                  until="d10:extra:brackets",window="integer_to_reciprocal")
        self.check_layout(c,"reciprocal_rows",title=powers_title,grid=grid.region(),meaning=hint)
        self.extra(c,"d10","brackets")
        bracket=eq_at(r"(1+2^{-s}+4^{-s}+\cdots)(1+3^{-s}+9^{-s}+\cdots)",.5,.79,.88,.11)
        self.move(c,1.2,FadeOut(hint),FadeIn(bracket),until="d10:shot:2")
        self.shot(c,"d10",2)
        # A genuine 3 by 3 distributive expansion. Highlight one factor pair
        # at a time; the products are calculated from the displayed choices.
        mh,ms,mc=integer_matrix(True)
        matrix_title=text_at("Multiply every choice by every choice",.5,.105,.86,.085,size="title")
        bracket_top=eq_at(r"(1+2^{-s}+4^{-s})(1+3^{-s}+9^{-s})",.5,.19,.85,.095)
        finite_caption=text_at("Finite illustration: only the first three choices of each infinite row.",.5,.885,.88,.065,role="muted",size="caption")
        self.move(c,1.0,FadeOut(powers_title),FadeIn(matrix_title),
                  *[FadeOut(row) for row in grid.rows.values()],FadeOut(grid.headers),
                  Transform(bracket,bracket_top),FadeIn(mh),FadeIn(ms),FadeIn(finite_caption),
                  until="d10:shot:3",window="brackets_to_matrix")
        start=c.cursor;end=c.schedule.event("d10:shot:3").frame
        # Traverse the actual Cartesian product, showing the arithmetic before
        # each entry is deposited. Never morph two objects into a full formula.
        budget=min(end-start,round(10.8*c.schedule.fps))
        if budget<36:
            raise ValueError("Insufficient time for the nine distributive products")
        for index,(j,i) in enumerate((j,i) for j in range(3) for i in range(3)):
            a,b=(1,2,4)[i],(1,3,9)[j]
            self.pair_product(c,mh[i],ms[j],mc[a,b],end=start+round(budget*(index+1)/9))
        self.review_motion(c,"expand_nine_products",start)
        self.check_layout(c,"finite_product",title=matrix_title,brackets=bracket,
                          matrix=VGroup(mh,ms,*mc.values()),note=finite_caption)
        self.shot(c,"d10",3)
        focus=VGroup(*[SurroundingRectangle(m,color=gold,buff=.13,corner_radius=.06,stroke_width=2.6)
                       for m in (mh[2],ms[1],mc[4,3])])
        equation=eq_at(r"4^{-s}\times3^{-s}=12^{-s}",.5,.78,.80,.11)
        self.move(c,.8,FadeIn(focus),FadeIn(equation),
                  until="d10:hold:3:start",window="one_product_term")
        self.check_layout(c,"twelve_reciprocal",title=matrix_title,brackets=bracket,
                          matrix=VGroup(mh,ms,*mc.values(),focus),equation=equation,note=finite_caption)
        self.hold(c,"d10",3)
        self.extra(c,"d10","thirty")
        five=eq_at(r"5^{-s}",.865,.53,.105,.08)
        five_label=text_at("5 row",.865,.43,.12,.06,role="prime_arithmetic",size="caption")
        eq30=eq_at(r"2^{-s}\times3^{-s}\times5^{-s}=30^{-s}",.5,.78,.84,.11)
        newfocus=VGroup(*[SurroundingRectangle(m,color=gold,buff=.13,corner_radius=.06,stroke_width=2.6)
                          for m in (mh[1],ms[1],five)])
        self.move(c,.9,FadeOut(equation),FadeOut(focus),FadeIn(five),FadeIn(five_label),until="d10:shot:4")
        self.move(c,1.25,FadeIn(newfocus),FadeIn(eq30),
                  until="d10:shot:4",window="include_five")
        self.check_layout(c,"thirty_reciprocal",title=matrix_title,brackets=bracket,
                          matrix=VGroup(mh,ms,*mc.values(),newfocus,five,five_label),equation=eq30,note=finite_caption)
        self.shot(c,"d10",4)
        all_title=text_at("Every integer appears exactly once",.5,.105,.86,.085,size="title")
        # Infinite factors remain visible, unlike the deliberately finite grid.
        cells={};rows=VGroup()
        for i,p in enumerate(grid.primes):
            y=.26+.105*i
            for k,x in enumerate((.33,.46,.61)):
                cells[p,k]=eq_at("1" if k==0 else rf"{p**k}^{{-s}}",x,y,.11,.08)
            rows.add(VGroup(eq_at("(",.27,y,.04,.085),cells[p,0],
                            eq_at("+",.395,y,.035,.06),cells[p,1],
                            eq_at("+",.535,y,.035,.06),cells[p,2],
                            eq_at(r"+\cdots",.73,y,.11,.07),eq_at(")",.81,y,.04,.085)))
        multiply=VGroup(*[eq_at(r"\times",.20,.26+.105*i,.06,.065) for i in range(1,4)])
        more=eq_at(r"\vdots",.5,.685,.07,.05)
        explanation=text_at("One term per prime; unused primes contribute 1. Valid when the real part of s exceeds 1.",.5,.885,.88,.065,role="muted",size="caption")
        self.move(c,1.25,FadeOut(matrix_title),FadeIn(all_title),FadeOut(bracket),
                  FadeOut(mh),FadeOut(ms),*[FadeOut(m) for m in mc.values()],FadeOut(eq30),FadeOut(finite_caption),
                  FadeOut(five),FadeOut(five_label),FadeOut(newfocus),
                  FadeIn(rows),FadeIn(multiply),FadeIn(more),FadeIn(explanation),
                  until="d10:shot:5",window="return_to_prime_rows")
        # Terms appear in increasing integer order, with their factorization
        # explicitly displayed above the growing sum. All six are computed.
        terms=VGroup(*[eq_at("1" if n==1 else rf"{n}^{{-s}}",.5,.80,.13,.085)
                       for n in range(1,7)])
        pluses=VGroup(*[eq_at("+",.5,.80,.06,.085) for _ in range(5)])
        tail=eq_at(r"+\cdots",.5,.80,.15,.085)
        eqsign=eq_at("=", .5,.80,.06,.085)
        expression=VGroup(eqsign,*[m for i,term in enumerate(terms) for m in ((term,pluses[i]) if i<5 else (term,))],tail)
        compact_expression(list(expression),y=.80,width=.88,height=.095)
        # Temporarily use the space beneath the last factor for a worked product.
        selections=INITIAL_CHOICES
        start=c.cursor;end=c.schedule.event("d10:shot:5").frame
        budget=min(end-start-round(.5*c.schedule.fps),round(12.0*c.schedule.fps))
        if budget<36:
            raise ValueError("Insufficient full-product expansion window")
        self.remove(more)
        for i,choices in enumerate(selections):
            value=chosen_product(choices)
            if value!=i+1:
                raise ValueError("Full product example is out of order")
            selected=[cells[p,k] for p,k in zip(grid.primes,choices)]
            xs_work=(.21,.34,.47,.60)
            slots=[eq_at("1" if k==0 else rf"{p**k}^{{-s}}",x,.685,.10,.065)
                   for p,k,x in zip(grid.primes,choices,xs_work)]
            ops=VGroup(*[eq_at(r"\cdot",(a+b)/2,.685,.03,.045) for a,b in zip(xs_work,xs_work[1:])],
                       eq_at(r"\cdots =",.72,.685,.10,.055))
            output=terms[i].copy().move_to(normalized_point(.83,.685))
            highlighted=VGroup(*[SurroundingRectangle(m,color=gold,buff=.06,stroke_width=1.6) for m in selected])
            stop=start+round(budget*(i+1)/6)
            mid=c.cursor+max(1,round((stop-c.cursor)*.45))
            reveal=c.cursor+max(2,round((stop-c.cursor)*.74))
            c.play_until(mid,FadeIn(highlighted),FadeIn(ops),
                         *[TransformFromCopy(src,dst) for src,dst in zip(selected,slots)])
            c.play_until(reveal,FadeIn(output))
            animations=[TransformFromCopy(output,terms[i]),FadeOut(output),FadeOut(highlighted),
                        FadeOut(ops),*[FadeOut(m) for m in slots]]
            animations.append(FadeIn(pluses[i-1] if i else eqsign))
            c.play_until(stop,*animations)
        self.move(c,.4,FadeIn(tail),FadeIn(more),until="d10:shot:5")
        self.review_motion(c,"expand_all_primes",start)
        sumline=VGroup(eqsign,*terms,*pluses,tail)
        self.remove(eqsign,*terms,*pluses,tail);self.add(sumline)
        self.check_layout(c,"all_integer_terms",title=all_title,rows=VGroup(rows,multiply,more),sum=sumline,note=explanation)
        self.shot(c,"d10",5)
        geometric_title=text_at("An infinite row becomes one fraction",.5,.105,.86,.085,size="title")
        # Equal powers occupy exactly the same columns; the shifted row has
        # an empty first column. Cancellation is a visible operation.
        powers=("1","r","r^2","r^3",r"\cdots")
        row_terms=[eq_at(v,.28+.14*i,.38,.10,.08) for i,v in enumerate(powers)]
        shift_terms=[eq_at(v,.28+.14*i,.52,.10,.08) for i,v in enumerate(powers) if i]
        row=VGroup(eq_at(r"S=",.15,.38,.11,.08),*row_terms,
                   *[eq_at("+",.28+.14*(i+.5),.38,.035,.06) for i in range(4)])
        shifted=VGroup(eq_at(r"rS=",.15,.52,.11,.08),*shift_terms,
                       *[eq_at("+",.28+.14*(i+.5),.52,.035,.06) for i in range(1,4)])
        # Isolate the first infinite factor, keeping its identity as it
        # becomes S. Introduce the shifted copy only after the row is visible.
        start=c.cursor;end=self.phase_end(c,"d10:extra:geometric_ratio",2.5)
        if end-start<4:
            raise ValueError("Insufficient geometric isolation time")
        mid=start+round((end-start)*.52)
        self.remove(rows);self.add(*rows)
        c.play_until(mid,FadeOut(all_title),FadeIn(geometric_title),
                     Transform(rows[0],row),*[FadeOut(m) for m in rows[1:]],FadeOut(multiply),FadeOut(more),
                     FadeOut(explanation),FadeOut(sumline))
        self.remove(rows[0]);self.add(row)
        c.play_until(end,TransformFromCopy(row,shifted))
        self.review_motion(c,"geometric_shift",start)
        self.extra(c,"d10","geometric_ratio")
        ratio=eq_at(r"r=2^{-s},\quad |r|<1",.5,.22,.85,.095)
        subtract=eq_at(r"S-rS=1",.5,.69,.78,.115)
        cancels=VGroup(*[Line(m.get_corner(DOWN+LEFT),m.get_corner(UP+RIGHT),color=gold,stroke_width=3)
                          for m in (*row_terms[1:],*shift_terms)])
        self.move(c,1.1,FadeIn(ratio),LaggedStart(*[Create(l) for l in cancels],lag_ratio=.08),
                  FadeIn(subtract),until="d10:extra:geometric_sum",window="cancel_matching_powers")
        self.extra(c,"d10","geometric_sum")
        solved=eq_at(r"S=\frac{1}{1-r}=\frac{1}{1-2^{-s}}",.5,.69,.85,.14)
        self.move(c,.9,Transform(subtract,solved),until="d10:extra:three_fraction",window="solve_geometric_series")
        self.check_layout(c,"geometric_series",title=geometric_title,ratio=ratio,rows=VGroup(row,shifted,cancels),solution=subtract)
        self.extra(c,"d10","three_fraction")
        original_rows=VGroup(*[eq_at(rf"(1+{p}^{{-s}}+{p*p}^{{-s}}+\cdots)",.34,.29+.135*i,.49,.10)
                               for i,p in enumerate(grid.primes)])
        simplified=VGroup(*[eq_at(rf"\frac{{1}}{{1-{p}^{{-s}}}}",.76,.29+.135*i,.24,.115)
                             for i,p in enumerate(grid.primes)])
        equals=VGroup(*[eq_at("=", .59,.29+.135*i,.05,.06) for i in range(4)])
        first_note=text_at("Apply the same geometric-series identity to each prime.",.5,.885,.88,.06,size="caption",role="muted")
        start=c.cursor;end=c.schedule.event("d10:extra:contract").frame
        if end-start<8:
            raise ValueError("Insufficient time to connect the first two geometric factors")
        mid=start+round((end-start)*.35)
        c.play_until(mid,FadeOut(row),FadeOut(shifted),FadeOut(cancels),FadeOut(ratio),
                     FadeIn(original_rows),FadeIn(first_note),FadeIn(equals[0]),
                     Transform(subtract,simplified[0]))
        self.remove(subtract);self.add(simplified[0])
        box=SurroundingRectangle(original_rows[1],color=gold,buff=.10,stroke_width=2.2)
        stop=start+round((end-start)*.56)
        c.play_until(stop,FadeIn(box),FadeIn(equals[1]))
        c.play_until(end,TransformFromCopy(original_rows[1],simplified[1]),FadeOut(box))
        self.extra(c,"d10","contract")
        begin=c.cursor;end=c.schedule.event("d10:hold:5:start").frame
        if end-begin<8:
            raise ValueError("Insufficient remaining geometric contraction time")
        for j,i in enumerate((2,3)):
            stop=begin+round((end-begin)*(j+1)/2)
            mid=c.cursor+max(1,round((stop-c.cursor)*.35))
            box=SurroundingRectangle(original_rows[i],color=gold,buff=.10,stroke_width=2.2)
            c.play_until(mid,FadeIn(box),FadeIn(equals[i]))
            c.play_until(stop,TransformFromCopy(original_rows[i],simplified[i]),FadeOut(box))
        self.check_layout(c,"individual_geometric_factors",title=geometric_title,
                          originals=original_rows,solutions=simplified,equals=equals,note=first_note)
        c.wait_until("d10:hold:5:start")
        # Preserve the integer sum alongside the now simplified product. The
        # two sides are recognizably the same expressions, not new slides.
        begin=c.cursor;end=c.schedule.event("d10:hold:5:end").frame
        if end-begin<12:
            raise ValueError("Insufficient final factor assembly window")
        explicit_sum=eq_at(r"1+2^{-s}+3^{-s}+4^{-s}+5^{-s}+6^{-s}+\cdots",.5,.33,.88,.10)
        eq=eq_at("=", .105,.58,.06,.08)
        fractions=VGroup(*[eq_at(rf"\frac{{1}}{{1-{p}^{{-s}}}}",.5,.58,.17,.14) for p in grid.primes])
        times=VGroup(*[eq_at(r"\times",.5,.58,.06,.07) for _ in range(3)])
        continuation=eq_at(r"\cdots",.5,.58,.08,.07)
        arranged=VGroup(eq,*[m for i,frac in enumerate(fractions) for m in ((frac,times[i]) if i<3 else (frac,))],continuation)
        compact_expression(list(arranged),y=.58,width=.88,height=.18,buff=.18)
        compact_note=text_at("The same sum over integers, now written as a product over primes.",.5,.885,.88,.06,size="caption",role="muted")
        c.play_until(begin+round((end-begin)*.60),FadeOut(original_rows),FadeOut(first_note),*[FadeOut(m) for m in equals],
                     *[Transform(m,t) for m,t in zip(simplified,fractions)],FadeIn(times),FadeIn(continuation),FadeIn(eq),
                     FadeIn(explicit_sum),FadeIn(compact_note))
        factors=VGroup(eq,*simplified,*times,continuation)
        self.remove(eq,*simplified,times,continuation);self.add(factors)
        self.review_motion(c,"contract_rows",start)
        self.check_layout(c,"contracted_prime_product",title=geometric_title,sum=explicit_sum,product=factors,note=compact_note)
        c.wait_until("d10:hold:5:end")
        self.shot(c,"d10",6)
        final_title=text_at("Euler's product formula",.5,.105,.86,.085,size="title")
        lhs=eq_at(r"\zeta(s)=\sum_{n=1}^{\infty} n^{-s}",.5,.34,.86,.14)
        rhs=eq_at(r"=\prod_{p}\frac{1}{1-p^{-s}}",.5,.57,.86,.18)
        domain=eq_at(r"\operatorname{Re}(s)>1",.5,.82,.68,.10)
        # Compact the two already-visible sides separately. Keep the sum
        # and product in their original positions and highlight the bridge.
        start=c.cursor;end=c.schedule.event("d10:hold:6:start").frame
        if end-start<4:
            raise ValueError("Insufficient time for Euler notation")
        mid=start+round((end-start)*.48)
        c.play_until(mid,FadeOut(geometric_title),FadeIn(final_title),Transform(explicit_sum,lhs),FadeOut(compact_note))
        c.play_until(end,Transform(factors,rhs),FadeIn(domain))
        self.remove(explicit_sum,factors);self.add(lhs,rhs)
        self.review_motion(c,"reveal_euler_identity",start)
        self.check_layout(c,"euler_identity",title=final_title,integer_sum=lhs,prime_product=rhs,domain=domain)
        self.hold(c,"d10",6)
        self.shot(c,"d10",7)
        left=text_at("All positive integers",.5,.225,.8,.045,role="muted",size="caption")
        right=text_at("Only prime numbers",.5,.71,.8,.06,role="prime_arithmetic",size="caption")
        self.move(c,1.15,FadeIn(left),FadeIn(right),until="d10:extra:domain",window="meaning_of_bridge")
        self.extra(c,"d10","domain")
        self.check_layout(c,"bridge_domain",title=final_title,left=left,integer_sum=lhs,prime_product=rhs,right=right,domain=domain)
        if connected:
            from chapter_two_layout import euler_boundary
            # Retain exactly the settled visible composition as the reusable
            # starting state for Chapter 3 (no cut or rearrangement).
            anchor=install_anchor(self,euler_boundary())
            record_anchor(self,anchor,"exit")

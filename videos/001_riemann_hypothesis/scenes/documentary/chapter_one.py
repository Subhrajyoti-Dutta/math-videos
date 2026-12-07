"""First continuous chapter: concrete arithmetic before abstract notation."""
import math
import numpy as np
from manim import (VGroup, Line, Dot, Rectangle, Arrow, FadeIn, FadeOut, Create,
                   Transform, TransformFromCopy, LaggedStart, Indicate, UP, DOWN)
from shared.core.documentary_scene import DocumentaryPrototype
from shared.core.anchors import install_anchor,record_anchor
from shared.core.layout import normalized_point,place_in_box
from shared.components.visuals import tile,label
from shared.components.factor_tree import factor_layout,tree_group,LEAF_ORDER
from chapter_one_layout import density_diagram
from chapter_one_layout import (text_at,eq_at,heading,caption,graph,integer_strip,
    factor_multiset,number_line,prime_number_line,count_parts,plot_group,
    count_and_estimate,residual_parts,residual_group,integer_ruler,difference_inset)


class ChapterBeat(DocumentaryPrototype):
    def begin(self,c,anchor):
        state=install_anchor(self,anchor)
        record_anchor(self,state,"entry")
        return state.objects

    def settle(self,c,anchor):
        state=install_anchor(self,anchor)
        record_anchor(self,state,"exit")

    def first(self,c,key):
        c.wait_until(key)
        c.wait_until(max(c.cursor,3))

    def two_stage(self,c,first,second,*,until,window,seconds=2.5):
        """Reserve frames for both actions even on a short provider cue window."""
        start=c.cursor
        end=min(c.schedule.event(until).frame,start+max(2,round(seconds*c.schedule.fps)))
        if end-start<2:
            raise ValueError(f"Insufficient two-stage animation budget before {until}")
        middle=start+max(1,(end-start)//2)
        c.play_until(middle,*first)
        c.play_until(end,*second)
        self.review_motion(c,window,start)

    def fade_to(self,c,old,new,*,until,window,seconds=1.2):
        self.move(c,seconds,*[FadeOut(m) for m in old],*[FadeIn(m) for m in new],
                  until=until,window=window)


class ArithmeticIngredients(ChapterBeat):
    def animate_timed(self,c):
        th=self.theme
        start=self.begin(c,integer_strip())
        title=start["title"];numbers=start["numbers"]
        self.first(c,"d02:shot:1")
        # Extract the already-visible primes; do not introduce a second,
        # unrelated copy of the number line.
        originals=list(numbers)
        self.remove(numbers)
        self.add(*originals)
        chosen=[originals[n-1] for n in (2,3,5)]
        dest=[tile(n,role="prime_arithmetic",width=1.0,height=1.0)
              .move_to(normalized_point(x,.36)) for n,x in zip((2,3,5),(.25,.50,.75))]
        name=heading("The ingredients of multiplication")
        self.move(c,1.5,FadeOut(title),FadeIn(name),
                  *[FadeOut(m) for m in originals if all(m is not obj for obj in chosen)],
                  *[Transform(m,t) for m,t in zip(chosen,dest)],
                  until="d02:extra:two",window="extract_ingredients")
        self.extra(c,"d02","two")
        a=tile(2,role="prime_arithmetic",width=.90,height=.90).move_to(normalized_point(.29,.64))
        b=a.copy().move_to(normalized_point(.46,.64))
        op=eq_at(r"\times",.375,.64,.07,.07)
        equals=eq_at(r"=", .55,.64,.07,.07)
        answer=tile(4,role="muted",width=.90,height=.90).move_to(normalized_point(.64,.64))
        self.move(c,1.4,TransformFromCopy(chosen[0],a),TransformFromCopy(chosen[0],b),
                  FadeIn(op),FadeIn(equals),FadeIn(answer),until="d02:extra:six",window="multiply_two_twos")
        self.check_layout(c,"two_twos",title=name,ingredients=VGroup(*chosen),equation=VGroup(a,b,op,equals,answer))
        self.extra(c,"d02","six")
        b3=tile(3,role="prime_arithmetic",width=.90,height=.90).move_to(b.get_center())
        answer6=tile(6,role="muted",width=.90,height=.90).move_to(answer.get_center())
        self.move(c,1.1,FadeOut(b),TransformFromCopy(chosen[1],b3),FadeOut(answer),FadeIn(answer6),until="d02:extra:five",window="multiply_two_and_three")
        b,answer=b3,answer6
        self.extra(c,"d02","five")
        message=text_at("5 cannot be made from smaller integers greater than 1.",.5,.70,.86,.10)
        self.move(c,1.3,*[FadeOut(m) for m in (a,b,op,equals,answer)],
                  Indicate(chosen[2],color=th["prime_arithmetic"]),FadeIn(message),until="d02:extra:one",
                  window="recognize_five")
        self.extra(c,"d02","one")
        prime_title=heading("Prime numbers")
        one=tile(1,role="muted",width=.90,height=.90).move_to(normalized_point(.16,.64))
        one_note=text_at("1 is not prime: multiplying by it changes nothing.",.58,.64,.66,.085,size="body")
        self.move(c,1.0,FadeOut(name),FadeIn(prime_title),FadeOut(message),FadeIn(one),FadeIn(one_note),
                  until="d02:shot:2")
        self.check_layout(c,"prime_and_one",title=prime_title,ingredients=VGroup(*chosen),one=one,note=one_note)
        self.shot(c,"d02",2)
        lay=factor_layout();left,right=lay["trees"]
        self.move(c,1.2,*[FadeOut(m) for m in (prime_title,*chosen,one,one_note)],
                  FadeIn(lay["title"]),FadeIn(left["root"]),FadeIn(right["root"]),
                  until="d02:extra:left",window="introduce_sixty")
        self.extra(c,"d02","left")
        self.move(c,1.0,*[Create(e) for e in left["top_edges"]],*[FadeIn(m) for m in left["parents"]],
                  until="d02:extra:right",window="first_factor_tree")
        self.extra(c,"d02","right")
        self.move(c,1.1,*[Create(e) for e in right["top_edges"]],*[FadeIn(m) for m in right["parents"]],
                  until="d02:extra:break",window="second_factor_tree")
        self.extra(c,"d02","break")
        # Show the actual breakdown while the narrator explains it, not
        # only after the viewer has been asked to compare the leaves.
        self.move(c,2.1,LaggedStart(*[LaggedStart(*[Create(e) for e in t["leaf_edges"]],
                          *[FadeIn(m) for m in t["leaves"]],lag_ratio=.08) for t in (left,right)],lag_ratio=.25),
                  until="d02:shot:3",window="reveal_prime_leaves")
        self.shot(c,"d02",3)
        self.move(c,.65,FadeIn(lay["question"]),until="d02:hold:3:start")
        self.check_layout(c,"factor_trees",title=lay["title"],left=tree_group(left),right=tree_group(right),question=lay["question"])
        c.wait_until("d02:hold:3:start")
        end=c.schedule.event("d02:hold:3:end").frame
        start_frame=c.cursor
        rows=[[t["leaves"][i] for i in order] for t,order in zip((left,right),LEAF_ORDER)]
        # Matching primes move on separate paths to the two comparison rows.
        transforms=[Transform(m,target,path_arc=(.40 if r==1 and i==1 else -.40 if r==1 and i==2 else 0))
                    for r,(row,targets) in enumerate(zip(rows,lay["aligned"]))
                    for i,(m,target) in enumerate(zip(row,targets))]
        branches=[m for t in (left,right) for m in (t["root"],*t["parents"],*t["top_edges"],*t["leaf_edges"])]
        c.play_until(start_frame+max(1,round((end-start_frame)*.66)),
                     *transforms,*[FadeOut(m) for m in branches],FadeOut(lay["question"]),
                     *[FadeIn(m) for m in lay["labels"]])
        self.review_motion(c,"align_matching_prime_multisets",start_frame)
        self.check_layout(c,"matching_leaves",title=lay["title"],first=VGroup(*rows[0]),
                          second=VGroup(*rows[1]),first_label=lay["labels"][0],second_label=lay["labels"][1])
        c.wait_until("d02:hold:3:end")
        self.extra(c,"d02","match")
        self.move(c,1.25,Indicate(rows[0][0],color=th["prime_arithmetic"]),
                  Indicate(rows[0][1],color=th["prime_arithmetic"]),
                  Indicate(rows[1][0],color=th["prime_arithmetic"]),Indicate(rows[1][1],color=th["prime_arithmetic"]),
                  until="d02:shot:4",window="retain_duplicate_twos")
        self.shot(c,"d02",4)
        self.move(c,1.3,FadeOut(lay["title"]),FadeIn(lay["theorem"]),FadeIn(lay["condition"]),
                  FadeIn(lay["product"]),until="d02:shot:5")
        self.check_layout(c,"unique_factorisation",title=lay["theorem"],condition=lay["condition"],
                          first=VGroup(*rows[0]),second=VGroup(*rows[1]),first_label=lay["labels"][0],
                          second_label=lay["labels"][1],product=lay["product"])
        self.shot(c,"d02",5)
        target=factor_multiset()
        self.move(c,1.65,*[Transform(m,t) for m,t in zip(rows[0],target.objects["factors"])],
                  *[FadeOut(m) for m in (*rows[1],*lay["labels"],lay["theorem"],lay["condition"])],
                  Transform(lay["product"],target.objects["product"]),FadeIn(target.objects["title"]),
                  window="retain_prime_ingredients")
        self.settle(c,target)


class InfinitePrimes(ChapterBeat):
    def animate_timed(self,c):
        th=self.theme;gold=th["prime_arithmetic"]
        state=self.begin(c,factor_multiset())
        self.first(c,"d03:extra:question")
        question=heading("Could there be a last prime?")
        self.move(c,1.0,FadeOut(state["title"]),FadeIn(question),until="d03:extra:assumption",window="ask_about_last_prime")
        self.extra(c,"d03","assumption")
        factors=list(state["factors"])
        self.remove(state["factors"]);self.add(*factors)
        selected=[factors[i] for i in (0,2,3)]
        title=heading("Suppose this is every prime")
        targets=[tile(n,role="prime_arithmetic",width=.92,height=.92).move_to(normalized_point(x,.36))
                 for n,x in zip((2,3,5),(.24,.38,.52))]
        dots=eq_at(r"\cdots",.65,.36,.10,.08)
        last=eq_at(r"p_k",.78,.36,.12,.10)
        self.move(c,1.5,FadeOut(question),FadeOut(state["product"]),FadeIn(title),FadeOut(factors[1],shift=selected[0].get_center()-factors[1].get_center()),
                  *[Transform(m,t) for m,t in zip(selected,targets)],FadeIn(dots),FadeIn(last),
                  until="d03:shot:1",window="hypothetical_finite_list")
        self.shot(c,"d03",1)
        product=eq_at(r"P=p_1p_2\cdots p_k",.5,.61,.8,.13)
        self.move(c,1.1,FadeIn(product),until="d03:extra:plus")
        self.extra(c,"d03","plus")
        plus=eq_at(r"N=P+1",.5,.79,.8,.12)
        self.move(c,.9,FadeIn(plus),until="d03:extra:divides",window="one_more_than_product")
        self.extra(c,"d03","divides")
        example_title=heading("For example, divide by 3")
        example=eq_at(r"2\times3\times5=30",.5,.23,.8,.11)
        # Ten triples (30 dots) and one extra dot, all explicitly counted.
        blocks=[]
        for i in range(10):
            x=.16+.073*i
            rect=Rectangle(width=.87,height=.50,color=th["axes"],stroke_width=1.6)
            rect.move_to(normalized_point(x,.50))
            dots3=VGroup(*[Dot(rect.get_center()+np.array([(j-1)*.20,0.,0.]),radius=.061,color=gold)
                           for j in range(3)])
            blocks.append(VGroup(rect,dots3))
        block_group=VGroup(*blocks)
        self.move(c,1.3,*[FadeOut(m) for m in (*selected,dots,last,title,product,plus)],
                  FadeIn(example_title),FadeIn(example),LaggedStart(*[FadeIn(m) for m in blocks],lag_ratio=.08),
                  until="d03:shot:2",window="divisible_blocks")
        self.shot(c,"d03",2)
        extra=Dot(np.array(normalized_point(.91,.50)),radius=.082,color=th["analytic_trend_real"])
        result=eq_at(r"31=3\cdot10+1",.5,.67,.8,.12)
        general=eq_at(r"N\bmod p_i=1",.5,.81,.8,.10)
        self.move(c,.75,FadeIn(extra),FadeIn(result),FadeIn(general),until="d03:hold:2:start",window="one_left_over")
        self.check_layout(c,"remainder_one",title=example_title,example=example,
                          blocks=VGroup(block_group,extra),result=result,general=general)
        self.hold(c,"d03",2)
        self.extra(c,"d03","factor")
        proof=heading("The list was not complete")
        conclusion=eq_at(r"q\mid N,\quad q\notin\{p_1,\ldots,p_k\}",.5,.43,.85,.14)
        note=text_at("N need not itself be prime. A prime divisor is missing from the list.",.5,.68,.86,.10)
        self.fade_to(c,[example_title,example,block_group,extra,result,general],[proof,conclusion,note],
                     until="d03:shot:3",window="euclid_contradiction")
        self.check_layout(c,"euclid",title=proof,conclusion=conclusion,note=note)
        self.shot(c,"d03",3)
        anchor=prime_number_line(self.arrays)
        line=anchor.objects["line"];line_title=anchor.objects["title"]
        self.fade_to(c,[proof,conclusion,note],[line_title,line],until="d03:extra:gap2",window="return_to_prime_line")
        self.extra(c,"d03","gap2")
        def bracket(a,b,number):
            x=lambda n:.085+(n-1)*.83/29
            p=np.array(normalized_point(x(a),.44));q=np.array(normalized_point(x(b),.44))
            h=Line(p,q,color=gold,stroke_width=3)
            ticks=[Line(m+UP*.07,m+DOWN*.07,color=gold,stroke_width=3) for m in (p,q)]
            lab=label(number,role="prime_arithmetic",size="body").next_to((p+q)/2,UP,buff=.12)
            return VGroup(h,*ticks,lab)
        gaps=VGroup(bracket(11,13,2),bracket(23,29,6))
        self.move(c,1.25,LaggedStart(*[FadeIn(m) for m in gaps],lag_ratio=.35),
                  until="d03:extra:factorial",window="unequal_prime_gaps")
        self.check_layout(c,"gaps",title=line_title,number_line=VGroup(line,gaps))
        self.extra(c,"d03","factorial")
        ftitle=heading("Construct a gap")
        formula=eq_at(r"6!=1\cdot2\cdot3\cdot4\cdot5\cdot6",.5,.29,.86,.12)
        self.fade_to(c,[line_title,line,gaps],[ftitle,formula],until="d03:shot:4",window="factorial_construction")
        self.shot(c,"d03",4)
        exact=eq_at(r"6!=720",.5,.29,.8,.12)
        self.move(c,.85,Transform(formula,exact),until="d03:extra:offsets")
        self.extra(c,"d03","offsets")
        xs=[.16+.17*i for i in range(5)]
        offsets=VGroup(*[eq_at(f"720+{k}",x,.44,.155,.09) for x,k in zip(xs,range(2,7))])
        numbers=VGroup(*[eq_at(str(720+k),x,.56,.15,.09) for x,k in zip(xs,range(2,7))])
        self.two_stage(c,[LaggedStart(*[FadeIn(m) for m in offsets],lag_ratio=.15)],
                       [LaggedStart(*[TransformFromCopy(o,n) for o,n in zip(offsets,numbers)],lag_ratio=.12)],
                       until="d03:extra:divisible",window="five_consecutive_integers",seconds=2.6)
        self.extra(c,"d03","divisible")
        divisors=VGroup(*[eq_at(rf"\div {k}={int((720+k)/k)}",x,.68,.15,.09)
                          for x,k in zip(xs,range(2,7))])
        composite=caption("All five are composite.",role="prime_arithmetic")
        self.move(c,2.1,LaggedStart(*[FadeIn(m) for m in divisors],lag_ratio=.23),FadeIn(composite),
                  until="d03:extra:general",window="show_each_divisibility")
        self.check_layout(c,"consecutive_composites",title=ftitle,formula=formula,offsets=offsets,
                          integers=numbers,divisions=divisors,caption=composite)
        self.extra(c,"d03","general")
        formula2=eq_at(r"k\mid(n!+k)\quad(2\leq k\leq n)",.5,.46,.86,.14)
        note2=text_at("Arbitrarily long stretches without primes",.5,.70,.86,.10)
        self.fade_to(c,[formula,offsets,numbers,divisors,composite],[formula2,note2],
                     until="d03:shot:5",window="generalize_composite_run")
        self.shot(c,"d03",5)
        target=prime_number_line(self.arrays)
        self.move(c,1.2,FadeOut(ftitle),FadeOut(formula2),FadeOut(note2),
                  *[FadeIn(m) for m in target.objects.values()],until="d03:hold:5:start",
                  window="infinite_irregular_primes")
        self.settle(c,target)
        self.hold(c,"d03",5)


class CountingPrimes(ChapterBeat):
    def animate_timed(self,c):
        th=self.theme;gold=th["prime_arithmetic"];cyan=th["analytic_trend_real"]
        start=self.begin(c,prime_number_line(self.arrays))
        self.first(c,"d04:extra:intro")
        title=heading("Instead of predicting, count")
        self.move(c,.85,FadeOut(start["title"]),FadeIn(title),until="d04:shot:1")
        self.shot(c,"d04",1)
        parts=count_parts(self.arrays,10)
        ax=parts["axes"]
        # The same x-axis is the walking ruler and the finished graph.
        # Mark the actual prime positions before making any steps.
        ticks=VGroup(*[Line(ax.c2p(n,0)+UP*.065,ax.c2p(n,0)+DOWN*.065,
                            color=th["axes"],stroke_width=1.5) for n in range(11)])
        numbers=VGroup(*[label(n,size="caption",role="prime_arithmetic" if n in (2,3,5,7) else "muted")
                         .next_to(ax.c2p(n,0),DOWN,buff=.16) for n in range(11)])
        prime_dots=VGroup(*[Dot(ax.c2p(n,0),radius=.065,color=gold) for n in (2,3,5,7)])
        from manim import Circle
        cursor=Circle(radius=.13,color=cyan,stroke_width=3).move_to(ax.c2p(0,0))
        counter=text_at("0 primes",.5,.22,.60,.075,role="prime_arithmetic",size="title")
        self.move(c,1.1,FadeOut(start["line"]),FadeIn(ax.x_axis),FadeIn(ticks),FadeIn(numbers),
                  FadeIn(prime_dots),FadeIn(cursor),FadeIn(counter),until="d04:extra:increment",
                  window="counting_ruler")
        self.extra(c,"d04","increment")
        end=c.schedule.event("d04:extra:stairs").frame
        begin=c.cursor
        segments=[];jump_dots=[]
        old_n=0
        # Make each horizontal and vertical step with the counter itself.
        # At 10 there is no jump, so retain the count of four.
        for i,n in enumerate((2,3,5,7,10)):
            target=cursor.copy().move_to(ax.c2p(n,0))
            boundary=begin+round((end-begin)*(i+1)/5)
            horizontal=Line(ax.c2p(old_n,i),ax.c2p(n,i),color=gold,stroke_width=3)
            segments.append(horizontal)
            if n==10:
                c.play_until(boundary,Transform(cursor,target),Create(horizontal))
            else:
                travel_end=c.cursor+max(1,round((boundary-c.cursor)*.60))
                if travel_end>=boundary:
                    raise ValueError("Insufficient frames for a visible count increment")
                c.play_until(travel_end,Transform(cursor,target),Create(horizontal),
                             *([FadeIn(ax.y_axis)] if i==0 else []))
                vertical=Line(ax.c2p(n,i),ax.c2p(n,i+1),color=gold,stroke_width=3)
                dot=Dot(ax.c2p(n,i+1),radius=.067,color=gold)
                segments.append(vertical);jump_dots.append(dot)
                new_counter=text_at(f"{i+1} prime" if i==0 else f"{i+1} primes",.5,.22,.60,.075,
                                    role="prime_arithmetic",size="title")
                c.play_until(boundary,Create(vertical),FadeIn(dot),FadeOut(counter),FadeIn(new_counter))
                counter=new_counter
            old_n=n
        self.review_motion(c,"count_each_prime_once",begin)
        self.extra(c,"d04","stairs")
        # Consolidate exactly coincident step geometry. Keep the four jump
        # endpoints, and let the narrator name the discovered staircase.
        new_title=heading("One step for each prime")
        self.move(c,.8,FadeOut(title),FadeIn(new_title),FadeOut(cursor),FadeOut(prime_dots),
                  FadeOut(ticks),FadeOut(numbers),FadeOut(counter),FadeIn(parts["labels"]),
                  until="d04:extra:ten",window="primes_become_staircase")
        self.remove(ax.x_axis,ax.y_axis,*segments)
        self.add(ax,parts["curves"])
        self.remove(ax,parts["labels"],parts["curves"])
        plot=plot_group(parts)
        self.add(plot)
        ends=jump_dots
        self.check_layout(c,"first_staircase",title=new_title,plot=VGroup(plot,*ends))
        self.extra(c,"d04","ten")
        count_label=caption("At 10, exactly 4 primes",role="prime_arithmetic")
        self.move(c,.65,FadeIn(count_label),until="d04:shot:2")
        self.shot(c,"d04",2)
        next_parts=count_parts(self.arrays,100);next_plot=plot_group(next_parts)
        next_caption=caption("At 100, exactly 25 primes",role="prime_arithmetic")
        self.move(c,1.2,FadeOut(plot),*[FadeOut(m) for m in ends],FadeIn(next_plot),
                  FadeOut(count_label),FadeIn(next_caption),until="d04:extra:thousand",window="scale_to_hundred")
        plot,count_label=next_plot,next_caption
        self.extra(c,"d04","thousand")
        next_parts=count_parts(self.arrays,1000);next_plot=plot_group(next_parts)
        next_caption=caption("At 1,000, exactly 168 primes",role="prime_arithmetic")
        self.move(c,1.1,FadeOut(plot),FadeIn(next_plot),FadeOut(count_label),FadeIn(next_caption),
                  until="d04:extra:name",window="scale_to_thousand")
        plot,count_label=next_plot,next_caption
        self.extra(c,"d04","name")
        formula=eq_at(r"\pi(x)=\#\{p\leq x\}",.5,.22,.85,.10)
        self.move(c,1.0,FadeIn(formula),until="d04:extra:million")
        self.extra(c,"d04","million")
        million=count_parts(self.arrays,1_000_000)
        large=place_in_box(plot_group(million),(.35,.535),(.56,.49))
        # Keep the actual sampled count and exact inset in distinct regions;
        # never cover the high-end count with a decorative callout.
        inset=place_in_box(plot_group(count_parts(self.arrays,30)),(.80,.535),(.24,.26))
        inset_title=text_at("Exact steps to 30",.80,.36,.25,.06,size="caption")
        mini=VGroup(inset_title,inset)
        cap=caption("At 1,000,000: exactly 78,498 primes (sampled curve)",role="prime_arithmetic")
        self.move(c,1.8,FadeOut(plot),FadeIn(large),FadeIn(mini),FadeOut(count_label),FadeIn(cap),
                  until="d04:hold:2:start",window="scale_to_million")
        self.check_layout(c,"million",title=new_title,formula=formula,large_plot=large,inset=mini,caption=cap)
        self.hold(c,"d04",2)
        self.shot(c,"d04",3)
        density_title=heading("Primes become less common")
        windows=[(1,100),(1001,1100),(100001,100100)]
        primes=np.asarray(self.arrays["primes"])
        rows=[]
        for j,(a,b) in enumerate(windows):
            n=int(np.searchsorted(primes,b,side="right")-np.searchsorted(primes,a,side="left"))
            y=.34+.18*j
            desc=text_at(f"{a:,} to {b:,}",.21,y,.27,.07,size="caption")
            origin=np.array(normalized_point(.39,y))
            end=np.array(normalized_point(.83,y))
            base=Line(origin,end,color=th["axes"],stroke_width=12)
            fill=Line(origin,origin+(end-origin)*(n/100),color=gold,stroke_width=12)
            value=text_at(f"{n} / 100",.87,y-.055,.14,.05,role="prime_arithmetic",size="caption")
            rows.append(VGroup(desc,base,fill,value))
        bars=VGroup(*rows)
        density_note=caption("Three equal-size windows; the measured fractions vary")
        self.fade_to(c,[new_title,formula,large,mini,cap],[density_title,bars,density_note],
                     until="d04:extra:density",window="measure_density")
        self.check_layout(c,"density_windows",title=density_title,windows=bars,caption=density_note)
        self.extra(c,"d04","density")
        density=density_diagram()
        self.fade_to(c,[density_title,bars,density_note],list(density.values()),until="d04:extra:trend",
                     window="density_to_curve")
        self.check_layout(c,"density_curve",**density)
        self.extra(c,"d04","trend")
        trend=count_parts(self.arrays,1_000_000,trend=True)
        trend_title=heading("An estimate from the average density")
        trend_formula=eq_at(r"\pi(x)\approx \frac{x}{\ln x}",.5,.22,.85,.10)
        trend_plot=plot_group(trend)
        trend_cap=caption("Gold: sampled count    |    Cyan: x / ln x")
        self.fade_to(c,list(density.values()),[trend_title,trend_formula,trend_plot,trend_cap],
                     until="d04:extra:better",window="first_counting_estimate")
        self.extra(c,"d04","better")
        area=density_diagram(0)
        self.fade_to(c,[trend_title,trend_formula,trend_plot,trend_cap],list(area.values()),
                     until="d04:shot:4",window="return_to_density")
        self.shot(c,"d04",4)
        # One fixed coordinate system, progressively finer rectangle
        # partitions. All heights are evaluated at their own left endpoints.
        coarse=density_diagram(4)
        slices=coarse["slices"]
        finer=density_diagram(16)
        self.two_stage(c,[LaggedStart(*[FadeIn(rect) for rect in slices],lag_ratio=.15)],
                       [FadeOut(slices),FadeIn(finer["slices"])],
                       until="d04:extra:integral",window="accumulate_density_slices",seconds=2.4)
        self.check_layout(c,"density_slices",title=area["title"],formula=area["formula"],
                          plot=VGroup(area["plot"],finer["slices"]),caption=area["caption"])
        self.extra(c,"d04","integral")
        estimate=count_and_estimate(self.arrays)
        self.fade_to(c,[*area.values(),finer["slices"]],list(estimate.objects.values()),until="d04:shot:5",
                     window="integral_to_count_overlay")
        self.shot(c,"d04",5)
        # The theorem concerns x/ln x, not the integral's absolute error.
        pnt_title=heading("The prime number theorem (1896)")
        pnt_formula=eq_at(r"\frac{\pi(x)}{x/\ln x}\longrightarrow1",.5,.22,.85,.10)
        pnt_caption=caption("1896: Hadamard and de la Vallée Poussin | Gold: count, cyan: x / ln x")
        pnt_plot=plot_group(count_parts(self.arrays,1_000_000,trend=True))
        self.fade_to(c,list(estimate.objects.values()),[pnt_title,pnt_formula,pnt_plot,pnt_caption],
                     until="d04:hold:5:start",window="state_prime_number_theorem")
        # Replace the theorem-only overlay with the canonical integral
        # comparison during its authored observation window.
        c.wait_until("d04:hold:5:start")
        end=c.schedule.event("d04:hold:5:end").frame
        c.wait_until(c.cursor+max(1,round((end-c.cursor)*.70)))
        current=[pnt_title,pnt_formula,pnt_plot,pnt_caption]
        target=count_and_estimate(self.arrays)
        c.play_until(end-1,*[FadeOut(m) for m in current],*[FadeIn(m) for m in target.objects.values()])
        self.check_layout(c,"count_estimate_exit",**target.objects)
        self.settle(c,target)
        c.wait_until("d04:hold:5:end")


class MissingInformation(ChapterBeat):
    def animate_timed(self,c):
        th=self.theme;purple=th["zeros_imaginary"];gold=th["prime_arithmetic"];cyan=th["analytic_trend_real"]
        state=self.begin(c,count_and_estimate(self.arrays))
        self.first(c,"d05:extra:intro")
        self.shot(c,"d05",1)
        relative=heading("A small relative error can still matter")
        self.move(c,.9,FadeOut(state["title"]),FadeIn(relative),until="d05:extra:distance")
        self.extra(c,"d05","distance")
        example=eq_at(r"\frac{100}{1,000,000}=0.01\%",.5,.45,.82,.16)
        explanation=text_at("A hundred metres is still a hundred metres.",.5,.68,.86,.10)
        illustrative=caption("Illustrative distance, not a measured prime-counting error")
        self.fade_to(c,[state["formula"],state["plot"],state["legend"]],
                     [example,explanation,illustrative],until="d05:extra:subtract",window="relative_error_example")
        self.check_layout(c,"relative_error",title=relative,equation=example,explanation=explanation,caption=illustrative)
        self.extra(c,"d05","subtract")
        parts=count_parts(self.arrays,1_000_000,overlay=True);plot=plot_group(parts)
        title=heading("Subtract the smooth estimate")
        formula=eq_at(r"\pi(x)-L_2(x)",.5,.22,.85,.10)
        note=caption("Gold: sampled count    |    Cyan: integral estimate from 2")
        self.fade_to(c,[relative,example,explanation,illustrative],[title,formula,plot,note],
                     until="d05:shot:2",window="return_to_count_overlay")
        self.shot(c,"d05",2)
        x=np.asarray(self.arrays["prime_x"]);y=np.asarray(self.arrays["prime_pi"])
        li=np.asarray(self.arrays["li_from_two"])
        ix=np.unique([int(np.argmin(abs(x-a))) for a in (100000,250000,400000,600000,800000,950000)])
        ix=[i for i in ix if abs(y[i]-li[i])>1e-8]
        if not len(ix):
            raise ValueError("No nonzero sampled prime-count differences")
        focus=max(ix,key=lambda i:abs(y[i]-li[i]))
        small=place_in_box(plot.copy(),(.325,.535),(.49,.49))
        inset=difference_inset(float(x[focus]),float(y[focus]),float(li[focus]))
        start=c.cursor
        end=c.schedule.event("d05:extra:transfer").frame
        # Reserve a second action before the cue, even for fast provider speech.
        finish=min(end,start+round(2.6*c.schedule.fps))
        if finish-start<2:
            raise ValueError("No time to magnify the difference")
        middle=start+(finish-start)//2
        c.play_until(middle,Transform(plot,small),FadeIn(inset))
        lines=VGroup(*[Line(parts["axes"].c2p(x[i],li[i]),parts["axes"].c2p(x[i],y[i]),
                            color=purple,stroke_width=4) for i in ix])
        # These lines are intentionally tiny on the overview. The labelled
        # inset shows the very same difference at a legible vertical scale.
        c.play_until(finish,LaggedStart(*[Create(m) for m in lines],lag_ratio=.12))
        self.review_motion(c,"signed_vertical_differences",start)
        self.check_layout(c,"magnified_difference",title=title,formula=formula,
                          overview=VGroup(plot,lines),inset=inset,caption=note)
        self.extra(c,"d05","transfer")
        r=residual_parts(self.arrays,wide=True)
        rplot=VGroup(r["axes"],r["labels"])
        endpoints=VGroup(*[Line(r["axes"].c2p(x[i],0),r["axes"].c2p(x[i],y[i]-li[i]),
                                color=purple,stroke_width=4) for i in ix])
        residual_title=heading("The leftover information")
        residual_caption=caption("Same x coordinates; signed differences relative to zero")
        self.move(c,1.4,FadeOut(title),FadeIn(residual_title),FadeOut(plot),FadeIn(rplot),
                  Transform(lines,endpoints),FadeOut(inset),FadeOut(note),FadeIn(residual_caption),
                  until="d05:shot:3",window="transfer_to_zero_baseline")
        self.shot(c,"d05",3)
        self.move(c,1.0,Create(r["curve"]),until="d05:hold:3:start",window="reveal_residual_trace")
        self.remove(rplot,r["curve"]);rplot=residual_group(r);self.add(rplot)
        c.wait_until("d05:hold:3:start")
        end=c.schedule.event("d05:hold:3:end").frame
        begin=c.cursor
        close=residual_parts(self.arrays);close_plot=residual_group(close)
        # The horizontal scale is unchanged. The actual residual values are
        # reprojected to a larger vertical scale, not replaced by fake waves.
        c.play_until(begin+round((end-begin)*.44),Transform(rplot,close_plot),FadeOut(lines))
        self.review_motion(c,"magnify_actual_residual",begin)
        self.check_layout(c,"magnified_residual",title=residual_title,formula=formula,plot=rplot,caption=residual_caption)
        c.wait_until("d05:hold:3:end")
        self.extra(c,"d05","irregular")
        self.shot(c,"d05",4)
        # Recall the real opening data, but do not equate psi with pi-L2.
        from prototypes import wave_data
        from shared.components.visuals import plot_axes
        wx,waves,base,vertices=wave_data(self.arrays)
        ax=plot_axes(x_range=[0,60,20],y_range=[0,65,20],x_length=4.8,y_length=2.2)
        ax.move_to(normalized_point(.75,.53))
        stair=graph(ax,vertices[:,0],vertices[:,1],gold,2.3)
        reconstructed=graph(ax,wx,base+waves[:20].sum(axis=0),cyan,2.4)
        recall=VGroup(ax,stair,reconstructed)
        recall_title=text_at("Opening: weighted count",.75,.31,.40,.07,size="caption")
        left=place_in_box(rplot.copy(),(.255,.54),(.39,.30))
        left_title=text_at("Prime-count residual",.25,.31,.40,.07,size="caption")
        question=heading("Could the irregularity be understood as waves?")
        caption2=caption("Different counting functions; the relationship is still to be explained")
        self.move(c,1.4,FadeOut(residual_title),FadeIn(question),FadeOut(formula),Transform(rplot,left),
                  FadeIn(recall),FadeIn(recall_title),FadeIn(left_title),FadeOut(residual_caption),FadeIn(caption2),
                  until="d05:extra:direction",window="recall_opening_mystery")
        self.check_layout(c,"two_questions",title=question,left=VGroup(rplot,left_title),
                          right=VGroup(recall,recall_title),caption=caption2)
        self.extra(c,"d05","direction")
        self.shot(c,"d05",5)
        target=integer_ruler(self.arrays)
        self.move(c,1.8,*[FadeOut(m) for m in (question,rplot,recall,recall_title,left_title,caption2)],
                  *[FadeIn(m) for m in target.objects.values()],window="from_residual_to_integer_sum")
        self.settle(c,target)

"""Keep the integer tiles and physically rearrange them into the Ulam spiral."""
import numpy as np
from manim import VGroup,FadeIn,FadeOut,Transform,ReplacementTransform,LaggedStart
from shared.core.compact_scene import CompactPrototype
from shared.core.anchors import install_anchor,record_anchor
from shared.core.layout import place_in_box
from shared.components.visuals import label
from shared.components.prime_field import prime_field
from anchors import prime_row,factor_seed,integer_tile,SPIRAL_CENTER


class PrimeSpiral(CompactPrototype):
    def animate_timed(self,c):
        th=self.theme
        row=install_anchor(self,prime_row())
        record_anchor(self,row,"entry")
        xy=self.arrays["spiral_xy"];mask=self.arrays["spiral_prime"]
        tiles=list(row.objects.values())
        c.wait_until(self.cue(1))
        # First 5 are retained as the same objects, not recreated in a new shot.
        selected=[t.copy().scale(1.85).move_to([(i-2)*1.25,1.25,0]) for i,t in enumerate(tiles[:5])]
        rule=place_in_box(label("Prime: greater than 1; only 1 and itself divide it",size="body"),(.5,.18),(.88,.09))
        detail=place_in_box(label("1 is neither prime nor composite     •     4 = 2 × 2",size="caption"),(.5,.76),(.85,.08))
        self.brief_play(c,1.4,*[Transform(t,p) for t,p in zip(tiles[:5],selected)],
            *[t.animate.set_opacity(.32) for t in tiles[5:]],FadeIn(rule),until=self.cue(2))
        self.brief_play(c,.6,FadeIn(detail),until=self.cue(2))
        self.check_layout(c,"prime_definition",rule=rule,detail=detail,tiles=VGroup(*tiles))
        c.wait_until(self.cue(2))
        def pos(n,spacing):
            return SPIRAL_CENTER+np.r_[xy[n-1]*spacing,0.]
        # Original 30 numerical labels travel to their actual spiral positions.
        self.brief_play(c,2.0,FadeOut(rule),FadeOut(detail),
            *[Transform(t,integer_tile(n,.51).move_to(pos(n,.59))) for n,t in enumerate(tiles,1)],until=self.phase(1,1,"start"))
        c.wait_until(self.phase(1,1,"start"))
        extra=[integer_tile(n,.51).move_to(pos(n,.59)) for n in range(31,82)]
        # First reveal the 9x9 integer construction. Then zoom to the computed
        # 101x101 pattern on the same origin; no random decorative points.
        end=c.schedule.event(self.phase(1,1,"end")).frame
        middle=c.cursor+(end-c.cursor)//2
        c.play_until(middle,LaggedStart(*[FadeIn(t) for t in extra],lag_ratio=.025))
        tiles.extend(extra)
        side=int(round(len(xy)**.5))
        spacing=5.8/side
        # The previous combined raster FadeIn + 81 independent tiny-text
        # transforms stalled at this exact phase locally. Preserve the true
        # positions with one group zoom, then reveal a merged vector field.
        # No ImageMobject resampling or per-tile target construction.
        group=VGroup(*tiles)
        self.remove(*tiles)
        self.add(group)
        finish=c.schedule.event(self.phase(1,1,"end")).frame
        zoom_end=c.cursor+max(1,(finish-c.cursor)*2//3)
        if zoom_end>=finish:
            raise ValueError("Insufficient spiral zoom budget")
        c.play_until(zoom_end,group.animate.scale(spacing/.59,about_point=SPIRAL_CENTER))
        field=prime_field(xy,mask,SPIRAL_CENTER,spacing,th["prime_arithmetic"])
        c.play_until(self.phase(1,1,"end"),FadeOut(group),FadeIn(field))
        c.wait_until(self.phase(1,2,"start"))
        c.wait_until(self.phase(1,2,"end"))
        c.wait_until(self.cue(3))
        c.wait_until(self.cue(4))
        heading=place_in_box(label("The Ulam spiral",size="title"),(.5,.105),(.70,.10))
        desc=place_in_box(label("Gold = prime   •   1 to 10,201",role="muted",size="caption"),(.5,.91),(.66,.06))
        self.brief_play(c,.8,FadeIn(heading),FadeIn(desc),until="transition_start")
        self.check_layout(c,"spiral",heading=heading,field=field,legend=desc)
        # Highlight a real diagonal in the field, not a purported prime-only ray.
        from manim import Line
        diagonal=Line(pos(1,spacing)+np.array([-2.7,-2.7,0]),pos(1,spacing)+np.array([2.7,2.7,0]),
                      color=th["analytic_trend_real"],stroke_width=2,stroke_opacity=.65)
        self.brief_play(c,1.2,FadeIn(diagonal),until="transition_start")
        self.brief_play(c,1.0,FadeOut(diagonal),until="transition_start")
        c.wait_until("transition_start")
        target=factor_seed()
        extracted={n:integer_tile(n,max(.045,spacing*.86)).move_to(pos(n,spacing)) for n in (60,2,3,5)}
        self.add(*extracted.values())
        c.play_until("transition_motion_end",FadeOut(field),FadeOut(heading),FadeOut(desc),
            *[ReplacementTransform(extracted[n],target.objects[f"integer_{n}"]) for n in (60,2,3,5)])
        settled=install_anchor(self,target)
        record_anchor(self,settled,"exit")

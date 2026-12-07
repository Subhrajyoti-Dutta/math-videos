"""Keep the integer tiles and physically rearrange them into the Ulam spiral."""
import numpy as np
from manim import VGroup,FadeIn,FadeOut,Transform,ReplacementTransform,LaggedStart
from shared.core.compact_scene import CompactPrototype
from shared.core.anchors import install_anchor,record_anchor
from shared.core.layout import place_in_box
from shared.components.visuals import label
from shared.components.prime_field import ulam_display,split_prime_field,neutral_cell
from anchors import prime_row,factor_seed,integer_tile,SPIRAL_CENTER


class PrimeSpiral(CompactPrototype):
    def animate_timed(self,c):
        th=self.theme
        row=install_anchor(self,prime_row())
        record_anchor(self,row,"entry")
        xy=self.arrays["spiral_xy"];mask=self.arrays["spiral_prime"]
        # Preflight the actual finished composition before spending time rendering.
        _,heading,desc,spacing=ulam_display(xy,mask,SPIRAL_CENTER)
        rest,cells=split_prime_field(xy,mask,SPIRAL_CENTER,spacing,th["prime_arithmetic"],(2,3,5))
        field=VGroup(rest,*cells.values())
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
        row_start=c.cursor
        self.brief_play(c,2.0,FadeOut(rule),FadeOut(detail),
            *[Transform(t,integer_tile(n,.51).move_to(pos(n,.59))) for n,t in enumerate(tiles,1)],until=self.phase(1,1,"start"))
        self.review_motion(c,"integer_row_to_spiral",row_start)
        c.wait_until(self.phase(1,1,"start"))
        extra=[integer_tile(n,.51).move_to(pos(n,.59)) for n in range(31,82)]
        # First reveal the 9x9 integer construction. Then zoom to the computed
        # 101x101 pattern on the same origin; no random decorative points.
        end=c.schedule.event(self.phase(1,1,"end")).frame
        middle=c.cursor+(end-c.cursor)//2
        c.play_until(middle,LaggedStart(*[FadeIn(t) for t in extra],lag_ratio=.025))
        tiles.extend(extra)
        # Crossfade during the group zoom, not after the tiny glyphs have
        # collapsed into a bright cluster. Scale outline stroke widths as well
        # as geometry; otherwise Cairo's pixel strokes remain disproportionately
        # thick at the final tiny cell sizes.
        zoom_start=c.cursor
        group=VGroup(*tiles)
        self.remove(*tiles)
        self.add(group)
        ratio=spacing/.59
        tiny=group.copy().scale(ratio,about_point=SPIRAL_CENTER)
        for t in tiny:
            t[0].set_stroke(width=th["stroke_width"]*ratio)
        tiny.set_opacity(0)
        c.play_until(self.phase(1,1,"end"),Transform(group,tiny),FadeIn(field))
        self.remove(group)
        self.review_motion(c,"spiral_zoom_crossfade",zoom_start)
        c.wait_until(self.phase(1,2,"start"))
        c.wait_until(self.phase(1,2,"end"))
        c.wait_until(self.cue(3))
        c.wait_until(self.cue(4))
        self.brief_play(c,.8,FadeIn(heading),FadeIn(desc),until="transition_start")
        self.check_layout(c,"spiral",heading=heading,field=field,legend=desc)
        # Highlight a real diagonal in the field, not a purported prime-only ray.
        from manim import Line
        radius=(int(round(len(xy)**.5))//2)*spacing
        diagonal=Line(pos(1,spacing)+np.array([-radius,-radius,0]),pos(1,spacing)+np.array([radius,radius,0]),
                      color=th["analytic_trend_real"],stroke_width=2,stroke_opacity=.65)
        self.brief_play(c,1.2,FadeIn(diagonal),until="transition_start")
        self.brief_play(c,1.0,FadeOut(diagonal),until="transition_start")
        c.wait_until("transition_start")
        start=c.cursor
        finish=c.schedule.event("transition_motion_end").frame
        reveal=start+round((finish-start)*.20)
        spread=start+round((finish-start)*.70)
        target=factor_seed()
        # These three cells were visible from the first wide field frame.
        # Ungroup without introducing any duplicate stroke or glyph.
        self.remove(field)
        self.add(rest,*cells.values())
        if mask[59]:
            raise ValueError("60 must be composite")
        markers={60:neutral_cell(xy,60,SPIRAL_CENTER,spacing,th["muted"]),**cells}
        # 60 has no gold cell: fade in a neutral square at its real location.
        # Do not create a tiny full-size text tile with thick outlines.
        c.play_until(reveal,FadeIn(markers[60]),FadeOut(heading),FadeOut(desc))
        # As the rest recedes, move the actual cells apart and enlarge them.
        c.play_until(spread,FadeOut(rest),
            *[m.animate.move_to(target.objects[f"integer_{n}"].get_center()).scale_to_fit_width(.68)
              for n,m in markers.items()])
        # Introduce readable numbers only after the cells are separated.
        # Crossfade each plain square into its final labelled tile.
        c.play_until("transition_motion_end",*[FadeOut(m) for m in markers.values()],
            *[FadeIn(m) for m in target.objects.values()])
        settled=install_anchor(self,target)
        record_anchor(self,settled,"exit")
        self.review_motion(c,"spiral_to_factor_seed",start)

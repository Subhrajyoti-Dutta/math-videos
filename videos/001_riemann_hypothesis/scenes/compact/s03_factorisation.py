"""Discover the matching prime multiset before naming the general theorem."""
from manim import VGroup,FadeIn,FadeOut,Transform,TransformFromCopy,Create
from shared.core.compact_scene import CompactPrototype
from shared.core.anchors import install_anchor,record_anchor
from shared.core.layout import normalized_point
from shared.core.layout_audit import check_regions
from shared.components.factor_tree import factor_layout,tree_group,aligned_regions,LEAF_ORDER
from anchors import factor_seed,factor_leaf_row


class Factorisation(CompactPrototype):
    def animate_timed(self,c):
        seed=install_anchor(self,factor_seed())
        record_anchor(self,seed,"entry")
        layout=factor_layout()
        left,right=layout["trees"]
        # Preflight real Tex and tile bounds, including the final theorem state.
        check_regions(dict(title=layout["title"],left=tree_group(left),right=tree_group(right),
                           question=layout["question"]),margin=self.theme["safe_margin_fraction"])
        check_regions(aligned_regions(layout),margin=self.theme["safe_margin_fraction"])
        root=seed.objects["integer_60"]
        supply=[seed.objects[f"integer_{n}"] for n in (2,3,5)]
        c.wait_until(self.cue(1))
        start=c.cursor
        self.brief_play(c,1.0,Transform(root,left["root"]),
                        *[m.animate.move_to(normalized_point(x,.83)) for m,x in zip(supply,(.37,.50,.63))],
                        FadeIn(layout["title"]),until=self.cue(2))
        self.review_motion(c,"seed_to_first_root",start)
        left["root"]=root
        c.wait_until(self.cue(2))
        self.brief_play(c,1.0,*[FadeIn(p) for p in left["parents"]],
                        *[Create(e) for e in left["top_edges"]],until=self.cue(3))
        c.wait_until(self.cue(3))
        self.brief_play(c,1.2,TransformFromCopy(root,right["root"]),
                        *[FadeIn(p) for p in right["parents"]],
                        *[Create(e) for e in right["top_edges"]],until=self.phase(1,1,"start"))
        c.wait_until(self.phase(1,1,"start"))
        start=c.cursor
        finish=c.schedule.event(self.phase(1,1,"end")).frame
        middle=start+(finish-start)//2
        # Reuse the three prime tiles from s02; introduce the second 2 at its
        # actual separate leaf position. No glyph is inserted at a tiny scale.
        l=left["leaves"]
        c.play_until(middle,Transform(supply[0],l[0]),FadeIn(l[1]),
                     Transform(supply[1],l[2]),Transform(supply[2],l[3]),
                     *[Create(e) for e in left["leaf_edges"]])
        left["leaves"]=[supply[0],l[1],supply[1],supply[2]]
        c.play_until(self.phase(1,1,"end"),*[FadeIn(m) for m in right["leaves"]],
                     *[Create(e) for e in right["leaf_edges"]],FadeIn(layout["question"]))
        self.review_motion(c,"complete_factor_trees",start)
        self.check_layout(c,"two_exact_trees",title=layout["title"],left=tree_group(left),
                          right=tree_group(right),question=layout["question"])
        c.wait_until(self.phase(1,2,"start"))
        start=c.cursor
        rows=[[tree["leaves"][i] for i in order] for tree,order in zip((left,right),LEAF_ORDER)]
        # Branches retract as leaves travel to the comparison rows. The
        # right-hand 3 and second 2 take distinct curved paths when swapping.
        movements=[]
        for j,row in enumerate(rows):
            for i,(m,target) in enumerate(zip(row,layout["aligned"][j])):
                arc=(.50 if i==1 else -.50 if i==2 else 0) if j==1 else 0
                movements.append(Transform(m,target,path_arc=arc))
        trunks=[m for t in (left,right) for m in [t["root"],*t["parents"],*t["top_edges"],*t["leaf_edges"]]]
        c.play_until(self.phase(1,2,"end"),*movements,*[FadeOut(m) for m in trunks],
                     FadeOut(layout["question"]),*[FadeIn(m) for m in layout["labels"]])
        self.review_motion(c,"align_equal_prime_leaves",start)
        c.wait_until(self.phase(1,3,"start"))
        c.wait_until(self.phase(1,3,"end"))
        c.wait_until(self.cue(4))
        self.brief_play(c,.8,FadeIn(layout["product"]),until=self.cue(5))
        c.wait_until(self.cue(5))
        self.brief_play(c,1.1,Transform(layout["title"],layout["theorem"]),FadeIn(layout["condition"]),
                        until="transition_start")
        # Show uniqueness up to order explicitly; the two trees are an example,
        # not a proof of the fundamental theorem of arithmetic.
        self.check_layout(c,"matching_multisets",title=layout["title"],condition=layout["condition"],
                          first_label=layout["labels"][0],second_label=layout["labels"][1],
                          first_row=VGroup(*rows[0]),second_row=VGroup(*rows[1]),product=layout["product"])
        c.wait_until("transition_start")
        start=c.cursor
        target=factor_leaf_row()
        leaves=list(target.objects.values())[:4]
        c.play_until("transition_motion_end",*[Transform(m,t) for m,t in zip(rows[0],leaves)],
                     *[FadeOut(m) for m in rows[1]],FadeOut(layout["title"]),FadeOut(layout["condition"]),
                     *[FadeOut(m) for m in layout["labels"]],Transform(layout["product"],target.objects["factor_product"]))
        settled=install_anchor(self,target)
        record_anchor(self,settled,"exit")
        self.review_motion(c,"retain_prime_multiplicity",start)

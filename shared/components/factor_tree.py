"""Two exact factorizations of 60 and reusable settled visual compositions."""
from collections import Counter
from manim import Line,VGroup
from shared.components.visuals import label,math_label,tile
from shared.core.layout import normalized_point,place_in_box
from shared.core.theme import load_theme

# Node positions are explicit, not inferred from tree traversal or glyph sizes.
TREES=((4,15,2,2,3,5),(6,10,2,3,2,5))
LEAF_ORDER=((0,1,2,3),(0,2,1,3))
ALIGNED_X=(.34,.46,.58,.70)

def validate_factor_data():
    for a,b,w,x,y,z in TREES:
        if a*b!=60 or w*x!=a or y*z!=b or Counter((w,x,y,z))!=Counter((2,2,3,5)):
            raise ValueError("Invalid factor tree")
    for tree,order in zip(TREES,LEAF_ORDER):
        if tuple(tree[2+i] for i in order)!=(2,2,3,5):
            raise ValueError("Invalid matching leaf order")

def factor_tile(n,width=.78):
    return tile(n,role="prime_arithmetic" if n in (2,3,5) else "muted",width=width,height=width)

def edge(parent,child):
    theme=load_theme()
    return Line(parent.get_bottom(),child.get_top(),color=theme["axes"],
                stroke_width=theme["stroke_width"]).set_z_index(-1)

def factor_layout():
    validate_factor_data()
    trees=[]
    for side,values in enumerate(TREES):
        shift=.5*side
        root=factor_tile(60,.86).move_to(normalized_point(.25+shift,.23))
        parents=[factor_tile(n).move_to(normalized_point(x+shift,.39))
                 for n,x in zip(values[:2],(.15,.35))]
        leaves=[factor_tile(n).move_to(normalized_point(x+shift,.57))
                for n,x in zip(values[2:],(.10,.20,.30,.40))]
        top_edges=[edge(root,p) for p in parents]
        leaf_edges=[edge(parents[i//2],leaf) for i,leaf in enumerate(leaves)]
        trees.append(dict(root=root,parents=parents,leaves=leaves,top_edges=top_edges,
                          leaf_edges=leaf_edges))
    title=place_in_box(label("Two ways to factor 60",size="title"),(.5,.10),(.85,.08))
    question=place_in_box(label("Do the prime factors match?",size="body"),(.5,.80),(.85,.08))
    theorem=place_in_box(label("Fundamental theorem of arithmetic",size="title"),(.5,.10),(.87,.08))
    condition=place_in_box(label("Every integer greater than 1: unique prime factors up to order",size="body"),
                           (.5,.21),(.88,.08))
    labels=[place_in_box(math_label(t),(.15,y),(.17,.09)) for t,y in ((r"4\times15",.39),(r"6\times10",.62))]
    aligned=[[factor_tile(n,.86).move_to(normalized_point(x,y)) for n,x in zip((2,2,3,5),ALIGNED_X)]
             for y in (.39,.62)]
    product=place_in_box(math_label(r"60=2^2\times3\times5"),(.5,.83),(.78,.10))
    return dict(trees=trees,title=title,question=question,theorem=theorem,condition=condition,
                labels=labels,aligned=aligned,product=product)

def tree_group(t):
    return VGroup(t["root"],*t["parents"],*t["leaves"],*t["top_edges"],*t["leaf_edges"])

def aligned_regions(layout):
    return {"title":layout["theorem"],"condition":layout["condition"],
            "first_label":layout["labels"][0],"second_label":layout["labels"][1],
            "first_row":VGroup(*layout["aligned"][0]),"second_row":VGroup(*layout["aligned"][1]),
            "product":layout["product"]}

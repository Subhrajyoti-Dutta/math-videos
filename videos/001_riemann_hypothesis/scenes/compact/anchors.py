"""Fresh shared mathematical states, identical across independent renders."""
import numpy as np
from shared.components.visuals import tile
from shared.core.anchors import Anchor
from shared.core.layout import normalized_point
from shared.mathematics.number_theory import primes_up_to

PRIMES=set(primes_up_to(81))
SPIRAL_CENTER=np.array([0.,-.25,0.])
ROW_CENTER=np.array(normalized_point(.5,.51))


def integer_role(n):
    return "prime_arithmetic" if n in PRIMES else ("text" if n==1 else "muted")


def integer_tile(n,width=.38):
    return tile(n,role=integer_role(n),width=width,height=width)


def prime_row():
    return Anchor("prime_row_1_30",{
        f"integer_{n}":integer_tile(n).move_to(ROW_CENTER+np.array([(n-15.5)*.417,0.,0.]))
        for n in range(1,31)})


def factor_seed():
    return Anchor("prime_tiles_factor_60",{
        f"integer_{n}":integer_tile(n,.92).move_to(normalized_point(x,y))
        for n,x,y in ((60,.5,.30),(2,.37,.60),(3,.5,.60),(5,.63,.60))})

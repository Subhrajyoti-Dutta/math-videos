"""Diagnostic outgoing clip: prime tiles travel to actual number-line positions."""
from shared.core.base_scene import MovingMathScene
from shared.core.anchors import install_anchor, record_anchor
from shared.animations.transitions import morph_to_anchor
from shared.mathematics.number_theory import primes_up_to
from qa_transition_anchors import tile_row, prime_cursor


class PrimeTransitionOut(MovingMathScene):
    def construct(self):
        start = install_anchor(self, tile_row())
        self.wait(.6)
        primes = set(primes_up_to(13))
        end = morph_to_anchor(self, start, prime_cursor(), duration=1.8,
                             fade_in=("axes", "cursor"),
                             fade_out=tuple(f"integer_{n}" for n in range(1, 14) if n not in primes))
        record_anchor(self, end, "exit")
        self.wait(.4)

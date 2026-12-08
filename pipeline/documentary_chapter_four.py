"""The hidden rhythm: the six canonical Chapter 4 beats."""
SCENES={
    "d16":{"sample":"d16","beats":("d16",),"class":"WeightedPrimeCount"},
    "d17":{"sample":"d17","beats":("d17",),"class":"LogDerivative"},
    "d18":{"sample":"d18","beats":("d18",),"class":"ExplicitFormula"},
    "d19":{"sample":"d19","beats":("d19",),"class":"ZeroWaves"},
    "d20":{"sample":"d20","beats":("d20",),"class":"Reconstruction"},
    "d21":{"sample":"d21","beats":("d21",),"class":"WhyHalfMatters"},
}
CHAPTER_CONCEPT_ENDINGS={}
CHAPTER_CUES={
    "d16":{"psi":"Mathematicians call it Chebyshev's psi function."},
    "d17":{"rows":"Look at the row for two."},
    "d18":{"half":"If the index is exactly x","path":"An integration path originally to the right of one"},
    "d19":{"log":"If we use the logarithm of x as our horizontal coordinate",
           "ordinary":"on an ordinary x axis the spacing is not uniform"},
    "d20":{"twenty":"And now add twenty pairs.","fifty":"Increase the number of pairs again."},
    "d21":{"theorem":"In fact, the Riemann hypothesis is equivalent to saying",
           "log_bound":"There is a more precise classical bound involving logarithms."},
}

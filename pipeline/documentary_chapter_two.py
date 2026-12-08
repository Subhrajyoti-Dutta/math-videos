"""Second documentary chapter: preserve the approved Euler and Basel audio."""
from pipeline.documentary_timing import PROTOTYPES,EXTRA
SCENES={
    "d06":{"sample":"d06","beats":("d06",),"class":"InfiniteSums"},
    "d07":{"sample":"02_basel_to_zeta","beats":("d07",),"class":"BaselToZeta"},
    "d08":{"sample":"d08","beats":("d08",),"class":"ConvergenceBoundary"},
    "euler":{**PROTOTYPES["euler"],"class":"DocumentaryEulerRevised"},
}
REUSE={"d07":"02_basel_to_zeta","euler":"03_euler_bridge"}
CHAPTER_CONCEPT_ENDINGS={
    "d06":("The individual distances get smaller.","We can make infinitely many groups, each contributing at least a half."),
    "d08":("We already know that it diverges.","Where could the primes be hidden?"),
}
CHAPTER_CUES={
    "d06":{
        "half":"Move halfway towards it.",
        "distances":"The first movement takes you half a metre.",
        "shrink":"The interesting thing is that smaller and smaller terms",
        "groups":"If we group the terms from one third to one quarter",
        "double":"Keep doubling the size of the groups.",
        "diverge":"So the sum grows without bound",
    },
    "d07":{
        "finite":"These lengths shrink quickly enough",
        "circle":"The constant associated with circles",
        "basel":"This was the famous Basel problem.",
        "variable":"Now rather than choosing an exponent once and for all",
        "function":"Call the resulting function zeta of s.",
        "three":"If we change it to three",
        "four":"At four, it is closer still to one.",
    },
    "d08":{
        "larger":"As it becomes larger",
        "smaller":"If we go the other way",
        "line":"For now, imagine a line drawn",
        "extension":"But we will eventually discover",
        "primes":"We still owe ourselves an explanation",
    },
    "d09":EXTRA["d09"],"d10":{**EXTRA["d10"],"three_fraction":"The three row has the corresponding fraction for three"},
}

def chapter_config(number):
    if number==1:
        from pipeline import documentary_chapter as ch
        return ch.SCENES,ch.CHAPTER_CUES,ch.CHAPTER_CONCEPT_ENDINGS,{"opening":"01_opening"}
    if number==2:
        return SCENES,CHAPTER_CUES,CHAPTER_CONCEPT_ENDINGS,REUSE
    if number==3:
        from pipeline import documentary_chapter_three as ch
        return ch.SCENES,ch.CHAPTER_CUES,ch.CHAPTER_CONCEPT_ENDINGS,{}
    if number==4:
        from pipeline import documentary_chapter_four as ch
        return ch.SCENES,ch.CHAPTER_CUES,ch.CHAPTER_CONCEPT_ENDINGS,{}
    raise ValueError("Only documentary chapters 1–4 are implemented")

def scene_file(number,name):
    if number==2 and name=="euler":
        return "euler_revision.py"
    if name in ("opening","euler"):
        return "prototypes.py"
    return {1:"chapter_one.py",2:"chapter_two.py",3:"chapter_three.py",4:"chapter_four.py"}[number]

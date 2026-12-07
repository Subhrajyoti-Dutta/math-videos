"""Editorial scope for the first continuous documentary chapter."""
from pipeline.documentary_timing import PROTOTYPES, EXTRA

SCENES = {
    "opening": PROTOTYPES["opening"],
    "d02": {"sample":"d02", "beats":("d02",), "class":"ArithmeticIngredients"},
    "d03": {"sample":"d03", "beats":("d03",), "class":"InfinitePrimes"},
    "d04": {"sample":"d04", "beats":("d04",), "class":"CountingPrimes"},
    "d05": {"sample":"d05", "beats":("d05",), "class":"MissingInformation"},
}
CHAPTER_CONCEPT_ENDINGS = {
    "d02": ("Five has to be supplied as an ingredient in its own right.",
            "The order of the ingredients can change, but their multiplicities cannot."),
    "d03": ("Now add one.", "All five are composite."),
    "d04": ("The mathematical name for this counter is pi of x, not to be confused with the constant from circles.",
            "Mathematicians call that the logarithmic integral."),
    "d05": ("That does not make the hundred metres disappear.",),
}
CHAPTER_CUES = {
    "d01": EXTRA["d01"],
    "d02": {
        "two": "If you have the number two",
        "six": "If you have two and three",
        "five": "But there is no way to make five",
        "one": "The number one is not included",
        "left": "Maybe you notice that it is four times fifteen.",
        "right": "Someone else might notice that it is six times ten.",
        "break": "If both of you keep breaking the factors apart",
        "match": "Two copies of the number two",
    },
    "d03": {
        "question": "You might wonder whether the universe",
        "assumption": "But imagine that you have found every prime there is.",
        "plus": "Now add one.",
        "divides": "Every prime on your list divides the product perfectly",
        "factor": "Yet the new number is greater than one",
        "gap2": "The first gap is two",
        "factorial": "For a small example, multiply all the integers",
        "offsets": "Add two to it",
        "divisible": "Each resulting number is divisible",
        "general": "A larger factorial creates a longer stretch.",
    },
    "d04": {
        "intro": "There is a different way to look at this",
        "increment": "Every time you pass a prime",
        "stairs": "it creates a staircase.",
        "ten": "At ten, you have met four primes.",
        "thousand": "And at a thousand",
        "name": "The mathematical name for this counter is pi of x",
        "million": "look as far as a million.",
        "density": "Near a large number x",
        "estimate": "So rather than predicting individual primes",
        "trend": "One approximation is x divided by log x.",
        "better": "A better approximation accumulates the changing density",
        "integral": "Mathematicians call that the logarithmic integral.",
    },
    "d05": {
        "intro": "From far away, this picture seems to solve our problem.",
        "distance": "If I have a distance of a million metres",
        "subtract": "Take the smooth estimate and subtract it",
        "transfer": "Then give these little distances a graph of their own.",
        "irregular": "Notice that the fluctuations are not just a single repeating wave.",
        "direction": "If we could find the right mathematical object",
    },
}

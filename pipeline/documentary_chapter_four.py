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
    "d16": {
        "bar_two": "The bar at two has height log two.",
        "bar_three": "At three, draw a slightly taller bar",
        "bar_five_seven": "At five and seven, draw their own logarithmic weights.",
        "copy_four": "Copy the bar at two to four.",
        "copy_eight": "Copy it again to eight.",
        "copy_nine": "Now copy the bar at three to nine.",
        "lambda_rule": "We give this weight function the name capital lambda",
        "step_2": "At two, the line rises by log two.",
        "step_3": "At three, it rises again, by log three.",
        "step_4": "At four, add another log two.",
        "step_5": "At five, add log five.",
        "step_6": "At six, there is nothing to add",
        "step_7": "At seven, add log seven.",
        "step_8": "At eight, add log two again.",
        "step_9": "At nine, add log three again.",
        "step_rest": "Continue through the remaining integers.",
        "expand_range": "As we expand the range",
        "trend_line": "From farther away, its staircase follows",
        "product": "They were already inside Euler's product."
    },
    "d17": {
        "geometric_powers": "The powers give one over two to the s",
        "copy_log_two": "The log two outside the brackets is copied into every term.",
        "three_denominators": "The denominators are three, nine, twenty-seven",
        "coefficient_2": "At two, the coefficient is log two.",
        "coefficient_3": "At three, it is log three.",
        "coefficient_4": "At four, it is log two again.",
        "coefficient_5": "At five, it is log five.",
        "coefficient_6": "At six, the coefficient is zero.",
        "coefficient_7": "At seven, it is log seven.",
        "coefficient_8": "At eight, it is log two.",
        "coefficient_9": "At nine, it is log three.",
    },
    "d18": {
        "surface_orbit": "As we turn the surface, look at the peaks.",
        "residue_rule": "For a simple pole at a,",
        "target_numerators": "Our target numbers are five and three.",
        "residue_two": "To find the residue at two,",
        "residue_four": "Now do the same at four.",
        "enclose_one": "Draw a loop around two,",
        "local_derivative": "Its negative logarithmic derivative is minus one over s minus rho",
        "zero_integrand": "Multiply by x to the s over s to get F.",
        "zero_cancel": "Multiply F by s minus rho.",
        "enclose_both": "Expand it to include four as well.",
        "pair": "But what does one of those corrections actually look like?"
    },
    "d19": {},
    "d20": {
        "twenty": "Then twenty in total."
    },
    "d21": {}
}


# The script and TTS remain the six canonical beats above. Only the renderer
# partitions D18; no new audio padding, speech synthesis or editorial beats.
D18_PARTS=(
    ("d18a",1,4,"PerronCountingSwitch"),
    ("d18b",5,7,"PerronIntegral"),
    ("d18c",8,10,"ResidueTheorem"),
    ("d18d",11,13,"ContourAndZeroResidues"),
    ("d18e",14,16,"PoleAndOriginResidues"),
    ("d18f",17,20,"ExplicitFormulaAssembly"),
)
D18_WINDOWS=(
    "theorem","counting_gate","kernel","kernel_substitution","split_kernel","substitute_kernel",
    "two_evaluations","pole_surface","residue_theorem","residue_definition",
    "contour_bridge","contour_limit","zero_correction","pole_order_one",
    "pole_at_one","origin_residue","trivial_residues","collect_residues",
    "complete_formula","explicit_formula_pair",
)


def render_schedules(chapter,specs,source_plans):
    """Partition an already measured schedule without changing its duration.

    Each internal cut is three frames before the next spoken cue. The
    preceding scene settles three frames before its end; the new scene
    holds the same anchor for three frames before it begins its motion.
    Frame cuts are contiguous; PCM is assembled from the original source
    schedules, not padded again per render job.
    """
    if chapter!=4:
        return specs,source_plans
    from dataclasses import replace
    from shared.core.timing import SceneSchedule
    if list(specs)!=list(source_plans) or "d18" not in specs:
        raise ValueError("Chapter 4 source schedule mismatch")
    original=source_plans["d18"]
    fps=original.fps
    cuts=[0]+[original.event(f"d18:shot:{first}").frame-3
              for _,first,_,_ in D18_PARTS[1:]]+[original.frames]
    if any(b-a<12 for a,b in zip(cuts,cuts[1:])):
        raise ValueError("D18 render partition is too short for settled boundaries")
    render_specs={};plans={}
    for name,spec in specs.items():
        if name!="d18":
            render_specs[name]=spec;plans[name]=source_plans[name]
            continue
        for i,(sid,first,last,cls) in enumerate(D18_PARTS):
            a,b=cuts[i:i+2]
            events=tuple(replace(e,frame=e.frame-a,global_seconds=e.global_seconds-a/fps)
                         for e in original.events if a<=e.frame<b)
            expected={f"d18:shot:{k}" for k in range(first,last+1)}
            actual={e.id for e in events if e.id.startswith("d18:shot:")}
            if actual!=expected:
                raise ValueError(f"D18 cue partition mismatch: {sid}")
            if i and events[0].frame<3:
                raise ValueError("D18 incoming anchor needs three settled frames")
            render_specs[sid]={**spec,"class":cls,"source_scene":"d18","shot_range":(first,last)}
            duration=(b-a)/fps
            plans[sid]=SceneSchedule(sid,"d18",fps,0,b-a,0.,duration,0.,duration,events)
    pieces=[plans[sid] for sid,_,_,_ in D18_PARTS]
    if sum(p.frames for p in pieces)!=original.frames:
        raise ValueError("D18 frame total changed")
    if [e.id for p in pieces for e in p.events]!=[e.id for e in original.events]:
        raise ValueError("D18 partition dropped or duplicated an event")
    return render_specs,plans

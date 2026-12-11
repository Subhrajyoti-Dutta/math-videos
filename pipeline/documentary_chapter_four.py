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
        "product": "They were already inside Euler's product."
    },
    "d17": {
        "bridge": "Can we use those singularities to recover the staircase?"
    },
    "d18": {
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
    "theorem","counting_gate","kernel","kernel_half","midpoint","substitute_kernel",
    "two_evaluations","residue_definition","higher_poles","residue_theorem",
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

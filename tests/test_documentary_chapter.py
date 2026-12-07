import json
import math
from pipeline.project import project_dir
from pipeline.audition_documentary import groups_for
from pipeline.documentary_chapter import SCENES,CHAPTER_CUES,CHAPTER_CONCEPT_ENDINGS
from pipeline.documentary_timing import schedule_for
from shared.narration.cache import SAMPLE_RATE


def test_chapter_one_canonical_coverage_and_sample_grid():
    chapter=json.loads((project_dir("001")/"editions/documentary/chapters/ch01.json").read_text())
    beats={b["id"]:b for b in chapter["beats"]}
    assert [b for spec in SCENES.values() for b in spec["beats"]]==list(beats)
    assert all(a["exit"]==b["entry"] for a,b in zip(chapter["beats"],chapter["beats"][1:]))
    for name,spec in SCENES.items():
        bid=spec["beats"][0]
        groups,targets=groups_for([beats[bid]],**({"concept_endings":CHAPTER_CONCEPT_ENDINGS} if bid!="d01" else {}))
        actual=[];cursor=0
        for g,target in zip(groups,targets):
            words=[{"word":w,"start":cursor+.1+j*.35,"duration":.25}
                   for j,w in enumerate(g["text"].split())]
            duration=words[-1]["start"]+.25-cursor+.1
            actual.append({**g,"start":cursor,"duration":duration,"words":words})
            cursor=words[-1]["start"]+.25+target-.1
        frames=math.ceil((cursor+.1)*SAMPLE_RATE)
        sample={"beats":list(spec["beats"]),"planned":{"groups":actual,"frames":frames}}
        for fps in (30,60):
            plan,holds=schedule_for(name,beats,sample,fps,specification=spec,extra_cues=CHAPTER_CUES)
            assert plan.frames*SAMPLE_RATE//fps>=frames
            assert len(holds)==sum(bool(x["hold_after_seconds"]) for x in beats[bid]["shots"])
            assert all(e.frame<plan.frames and e.required for e in plan.events)

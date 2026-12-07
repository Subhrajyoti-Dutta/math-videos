import json
from pipeline.project import project_dir
from pipeline.audition_documentary import SAMPLES, groups_for


def test_audition_exact_text_and_sentence_holds():
    root=project_dir("001")/"editions/documentary/chapters"
    beats={b["id"]:b for p in sorted(root.glob("ch*.json"))
           for b in json.loads(p.read_text())["beats"]}
    assert [ids for _,ids in SAMPLES]==[("d01",),("d07",),("d09","d10")]
    for _,ids in SAMPLES:
        selected=[beats[bid] for bid in ids]
        groups,targets=groups_for(selected)
        assert len(groups)==len(targets)
        assert " ".join(" ".join(g["text"].split()) for g in groups)==" ".join(
            " ".join(b["narration"].split()) for b in selected)
        for beat in selected:
            for shot in beat["shots"]:
                if shot["hold_after_seconds"]:
                    assert any(g["beat_id"]==beat["id"] and
                               g["text"].endswith(shot["pause_after"]) and
                               t==shot["hold_after_seconds"]
                               for g,t in zip(groups,targets))
        assert all(g["text"][-1] in ".!?" for g in groups)

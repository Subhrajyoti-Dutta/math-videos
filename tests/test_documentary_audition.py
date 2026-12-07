import json
from pipeline.project import project_dir
from pipeline.audition_documentary import SAMPLES, groups_for, listening_targets, PAUSE_POLICY, CONCEPT_ENDINGS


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



def test_balanced_preserves_paragraphs_and_full_visual_budgets():
    root=project_dir("001")/"editions/documentary/chapters"
    beats={b["id"]:b for p in sorted(root.glob("ch*.json")) for b in json.loads(p.read_text())["beats"]}
    for _,ids in SAMPLES:
        groups,targets=groups_for([beats[i] for i in ids])
        balanced=listening_targets(groups,targets)
        assert len(balanced)==len(targets)
        assert all(0<a<=b for a,b in zip(balanced,targets))
        assert any(g["pause_kind"]=="paragraph" for g in groups)
        assert any(g["pause_kind"]=="visual" and t>PAUSE_POLICY["listening_visual_max_seconds"] for g,t in zip(groups,targets))
        for g,short,full in zip(groups,balanced,targets):
            if g["pause_kind"]=="visual":
                assert short==min(full,PAUSE_POLICY["listening_visual_max_seconds"])
            else:
                assert short==full
        for bid in ids:
            for ending in CONCEPT_ENDINGS.get(bid,()):
                assert any(g["beat_id"]==bid and g["text"].endswith(ending) for g in groups)
            for para in beats[bid]["narration"].split("\n\n"):
                assert any(g["beat_id"]==bid and para.strip().endswith(g["text"]) for g in groups)

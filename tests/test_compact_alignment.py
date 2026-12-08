import json
import pytest
from pipeline.project import ROOT,project_dir,read_yaml, project_input
from pipeline.align_compact import find_word,build,RATE
from pipeline.generate_paced_narration import group_rows


def test_exact_provider_token_matching():
    words=[{"word":"In 1896"},{"word":"the"},{"word":"prime"},{"word":"number"},{"word":"theorem"}]
    assert find_word(words,"In 1896")==0
    assert find_word(words,"prime number theorem")==2
    with pytest.raises(ValueError):
        find_word(words,"1896")
    with pytest.raises(ValueError):
        find_word(words+[{"word":"prime"}],"prime")


def test_synthetic_compact_grid():
    root=project_dir("001")
    plan=json.loads((root/"archive/Compact_Edition/pacing_plan.json").read_text())
    spec=json.loads((root/"archive/Compact_Edition/word_cues.json").read_text())
    rows=group_rows(plan,read_yaml(ROOT/"config/pacing.yaml"))
    cursor=0;groups=[];segments=[]
    for s,g,i,t in rows:
        words=g["text"].split()
        if not segments or segments[-1]["id"]!=s["segment_id"]:
            segments.append({"id":s["segment_id"],"text":" ".join(q["text"] for q in s["groups"]),"start":cursor/RATE,"duration":0.,"words":[]})
        starts=[{"word":w,"start":cursor/RATE+.1+j*.3,"duration":.2} for j,w in enumerate(words)]
        groups.append({"id":f"{s['segment_id']}_g{i:02d}","scene_id":s["scene_id"],"text":g["text"],
                       "words":starts,"editorial":t})
        segments[-1]["words"].extend(starts)
        cursor+=round(len(words)*.3*RATE)
        segments[-1]["duration"]=cursor/RATE-segments[-1]["start"]
        cursor+=round((t["target_seconds"]-.1)*RATE)
    cursor+=round(.1*RATE)
    data={"scope":"compact","sample_rate":RATE,"frames":cursor,"segments":segments,"groups":groups,
          "identity":{"edition":"compact"},"script_hash":"synthetic","settings_hash":"synthetic"}
    board,trans,schedules,report=build(read_yaml(project_input(root,"storyboard.yaml")),
        json.loads((project_input(root,"transitions.json")).read_text()),plan,spec,data,"synthetic")
    assert report["scene_count"]==41 and report["visual_holds"]==44
    assert report["word_cues"]==85+len(spec["cues"])
    assert report["frames_60"]==2*report["frames_30"]
    assert sum(s["audio_end_frame"]-s["audio_start_frame"] for s in board["scenes"])==cursor
    assert report["minimum_settled_frames_30"]>=3
    assert all(s["pad_samples"]>=0 for s in board["scenes"])

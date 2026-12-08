import json
import wave
from pathlib import Path
import pytest
from pipeline.project import project_dir,ROOT,read_yaml, project_input
from pipeline.generate_paced_narration import group_rows,write_assembled
from pipeline.retime_paced_storyboard import match_cue,retime
from shared.narration.cache import SAMPLE_RATE


def test_pcm_assembly_preserves_segments(tmp_path):
    plan={"segments":[{"segment_id":"ch01_p001","scene_id":"s01","groups":[
        {"text":"First.","gap_after":"question","visual_intent":"Think."},
        {"text":"Second.","gap_after":"ordinary","visual_intent":"Observe."}]}]}
    config=read_yaml(ROOT/"config/pacing.yaml")
    rows=group_rows(plan,config);cached=[]
    for i,word in enumerate(("First","Second")):
        path=tmp_path/f"{i}.wav"
        with wave.open(str(path),"wb") as w:
            w.setnchannels(1);w.setsampwidth(2);w.setframerate(SAMPLE_RATE)
            w.writeframes(b"\x01\x00"*SAMPLE_RATE)
        cached.append((str(i),path,{"frames":SAMPLE_RATE,"words":[{"word":word,"start":.1,"duration":.7}]}))
    data=write_assembled(tmp_path,rows,cached,{"script_hash":"test","settings_hash":"test"},tmp_path)
    assert data["speech_pcm_frames"]==2*SAMPLE_RATE
    assert len(data["segments"])==1
    assert data["groups"][1]["gap_before_frames"]==26400
    assert data["groups"][1]["words"][0]["start"]==pytest.approx(2.2)
    assert data["frames"]==84000
    with wave.open(str(tmp_path/"narration_full.wav"),"rb") as w:
        assert w.readframes(w.getnframes()).count(b"\x01\x00")==48000


def test_word_matching_uses_actual_boundaries():
    seg={"id":"p","start":10.,"duration":4.,"words":[{"word":"one","start":10.2},{"word":"half","start":10.5},
            {"word":"one","start":12.8},{"word":"half","start":13.0}]}
    assert match_cue(seg,"one half",{"source_seconds":3.},{"source_start":0.,"source_end":4.})==12800
    with pytest.raises(ValueError,match="Unmatched"):
        match_cue(seg,"not present",{"source_seconds":1.},{"source_start":0.,"source_end":4.})


def test_full_synthetic_retime(tmp_path):
    """Test all legacy scenes and transition windows with deterministic synthetic metadata.
    This is not a real TTS timing or word-alignment test.
    """
    import hashlib
    import yaml
    from pipeline.validate_storyboard import validate
    from shared.core.timing import compile_board
    root=project_dir("001")
    plan=json.loads((project_input(root,"pacing_plan.json")).read_text())
    legacy=read_yaml(project_input(root,"storyboard.yaml"))
    transitions=json.loads((project_input(root,"transitions.json")).read_text())
    rows=group_rows(plan,read_yaml(ROOT/"config/pacing.yaml"))
    cursor=0
    segments=[]
    groups=[]
    for s,g,i,t in rows:
        words=g["text"].split()
        # integer millisecond synthetic metadata; preserve actual spoken phrase order
        start=cursor/1000
        length=300*len(words)+200
        w=[{"word":word,"start":(cursor+100+j*300)/1000,"duration":.2} for j,word in enumerate(words)]
        if not segments or segments[-1]["id"]!=s["segment_id"]:
            segments.append({"id":s["segment_id"],"start":start,"duration":0.,
                             "text":" ".join(x["text"] for x in s["groups"]),"words":[]})
        segments[-1]["words"].extend(w)
        groups.append({"id":f"{s['segment_id']}_g{i:02d}","segment_id":s["segment_id"],
                       "start_frame":cursor*24,"words":w,"editorial":t})
        cursor+=length
        segments[-1]["duration"]=round(cursor/1000-segments[-1]["start"],3)
        cursor+=round(t["target_seconds"]*1000)
    chapters=[]
    for seg in segments:
        cid=seg["id"].split("_")[0]
        if not chapters or chapters[-1]["id"]!=cid:
            chapters.append({"id":cid,"segments":[]})
        chapters[-1]["segments"].append(seg)
    data={"status":"generated","scope":"full","script_hash":"synthetic","settings_hash":"synthetic",
          "duration_seconds":cursor/1000,"segments":segments,"chapters":chapters,"groups":groups}
    timestamps=tmp_path/"timestamps.json"
    timestamps.write_text(json.dumps(data))
    board,new_transitions=retime(legacy,transitions,data,hashlib.sha256(timestamps.read_bytes()).hexdigest())
    (tmp_path/"storyboard.yaml").write_text(yaml.safe_dump(board,sort_keys=False))
    (tmp_path/"transitions.json").write_text(json.dumps(new_transitions))
    validate(tmp_path/"storyboard.yaml",timestamps,project_input(root,"sources.yaml"))
    assert len(board["scenes"])==41
    assert len(new_transitions["transitions"])==40
    assert sum(len(b["editorial_holds"]) for s in board["scenes"] for b in s["beats"])==70
    for fps in (30,60):
        assert sum(s.frames for s in compile_board(board,new_transitions["transitions"],fps))==board["target_duration_seconds"]*fps

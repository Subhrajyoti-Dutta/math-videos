import json
import math
import wave
from pathlib import Path
from pipeline.project import project_dir
from pipeline.audition_documentary import groups_for
from pipeline.documentary_timing import PROTOTYPES, schedule_for, encode_schedule, decode_schedule
from shared.narration.cache import SAMPLE_RATE


def canonical():
    folder=project_dir("001")/"editions/documentary/chapters"
    return {b["id"]:b for p in sorted(folder.glob("ch*.json"))
            for b in json.loads(p.read_text())["beats"]}


def synthetic(name, beats):
    ids=PROTOTYPES[name]["beats"]
    gs,targets=groups_for([beats[i] for i in ids])
    groups=[];cursor=0
    for g,t in zip(gs,targets):
        words=[{"word":w,"start":cursor+.1+j*.35,"duration":.25}
               for j,w in enumerate(g["text"].split())]
        duration=words[-1]["start"]+.25-cursor+.1
        groups.append({**g,"start":cursor,"duration":duration,"words":words})
        cursor=words[-1]["start"]+.25+t-.1
    frames=math.ceil((cursor+.1)*SAMPLE_RATE)
    return {"beats":list(ids),"planned":{"groups":groups,"frames":frames}}


def test_documentary_measured_schedule_all_shots_and_holds():
    beats=canonical()
    for name in PROTOTYPES:
        sample=synthetic(name,beats)
        for fps in (30,60):
            schedule,holds=schedule_for(name,beats,sample,fps)
            assert decode_schedule(encode_schedule(schedule))==schedule
            assert schedule.frames*SAMPLE_RATE//fps>=sample["planned"]["frames"]
            assert all(e.required and 0<=e.frame<schedule.frames for e in schedule.events)
            assert len(holds)==sum(bool(s["hold_after_seconds"]) for bid in PROTOTYPES[name]["beats"] for s in beats[bid]["shots"])
            for h in holds:
                prefix=f"{h['beat']}:hold:{h['shot']}"
                assert schedule.event(prefix+":end").frame>schedule.event(prefix+":start").frame
                assert h["metadata_gap_seconds"]>=h["requested_seconds"]-.20


def test_padded_voice_preserves_every_original_pcm_sample(tmp_path):
    from pipeline.preview_documentary import padded_voice
    source=tmp_path/"source.wav";target=tmp_path/"padded.wav"
    pcm=b"\x10\x00\xef\xff"*401
    with wave.open(str(source),"wb") as w:
        w.setnchannels(1);w.setsampwidth(2);w.setframerate(SAMPLE_RATE);w.writeframes(pcm)
    from shared.core.timing import SceneSchedule
    schedule=SceneSchedule("sample","sample",30,0,5,0.,5/30,0.,len(pcm)/2/SAMPLE_RATE,())
    values=padded_voice(source,target,schedule)
    with wave.open(str(target),"rb") as w:
        data=w.readframes(w.getnframes())
    assert data[:len(pcm)]==pcm
    assert data[len(pcm):]==bytes(len(data)-len(pcm))
    assert len(values)==4000

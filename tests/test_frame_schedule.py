from dataclasses import asdict
import pytest
from pipeline.project import project_dir
from pipeline.timing_plan import plans, verify_report
from shared.core.timing import frame_at


@pytest.mark.parametrize("fps",[30,60])
def test_full_frame_schedule(fps):
    p=plans(project_dir("001"),fps)
    full=[s for k,s in p.items() if k.startswith("s")]
    assert len(full)==41
    assert sum(s.frames for s in full)==2640*fps
    assert all(a.end_frame==b.start_frame for a,b in zip(full,full[1:]))
    assert sum(e.required for s in full for e in s.events)==87
    assert all(abs((s.start_frame+e.frame)/fps-e.global_seconds)<=.5/fps+1e-9
               for s in full for e in s.events)
    q=p["qa05"]
    assert q.source_scene=="s12"
    assert len([e for e in q.events if e.required])==3
    assert q.event("ch02_p023:cue:2").frame==frame_at(678.635,fps)-q.start_frame
    assert q.audio_start==587.507


def test_timing_report_rejects_bad_actions_and_missing_cues():
    s=plans(project_dir("001"),60)["qa05"]
    marks={e.id:e.frame for e in s.events if e.required}
    report=dict(scene_id=s.scene_id,fps=s.fps,schedule_hash=s.fingerprint(),
                frames=s.frames,marks=marks,actions=[dict(start=0,end=s.frames,kind="hold")])
    verify_report(s,report)
    with pytest.raises(ValueError,match="Required cue"):
        verify_report(s,dict(report,marks={}))
    with pytest.raises(ValueError,match="gap"):
        verify_report(s,dict(report,actions=[dict(start=1,end=s.frames)]))
    with pytest.raises(ValueError,match="Stale"):
        verify_report(s,dict(report,frames=s.frames+1))

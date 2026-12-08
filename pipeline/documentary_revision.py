"""Documentary visual revisions: insert silence only at validated PCM group boundaries.

Keep all source speech samples and original audition/chapter bundles intact.
Synthetic preflight uses exactly the same edit schedule, without WAV IO.
"""
from copy import deepcopy
import wave
from pathlib import Path
from shared.narration.cache import SAMPLE_RATE,frame_count

REVISION=7
MAX_OBSERVATION_SECONDS=2.5
MAX_PAUSE_SECONDS=3.0
# An explicit, animated demonstration, not an ordinary editorial pause.
CRITICAL_LINE_MOTION_PHRASE="their horizontal coordinates agree."
CRITICAL_LINE_MOTION_SECONDS=7.0
LATER_CHAPTER_LEAD=2.0
OPENING_BLANK=2.5
CHAPTER_CARD=3.5
OPENING_LEAD=OPENING_BLANK+CHAPTER_CARD

# Additional seconds, not replacements for the approved provider gaps.
EXTENSIONS={
    "opening": {"Watch the little details that begin to appear.":4.0},
    "d02": {"compare what is left.":2.0},
    "d03": {"leaves a remainder of one.":3.0},
    "d04": {
        "From this distance, all those little steps begin to look like a smooth curve.":4.0,
        "Near a large number x, the fraction of numbers that are prime behaves on average roughly like one divided by the natural logarithm of x.":3.0,
        "Mathematicians call that the logarithmic integral.":3.0,
    },
}


def revise_sample(name,sample,source=None,destination=None,*,chapter=1):
    """Return adjusted group metadata and optional edited PCM, sample exact."""
    if chapter>=2:
        return cap_sample(name,sample,source,destination,chapter=chapter)
    original=sample["planned"]
    result=deepcopy(sample)
    planned=result["planned"]
    groups=planned["groups"]
    requested=EXTENSIONS.get(name,{})
    additions={}
    for phrase,seconds in requested.items():
        matches=[i for i,g in enumerate(groups) if g["text"].endswith(phrase)]
        if len(matches)!=1 or matches[0]+1>=len(groups):
            raise ValueError(f"Missing safe revision pause boundary {name}: {phrase}")
        additions[matches[0]]=round(seconds*SAMPLE_RATE)
    lead=round((OPENING_LEAD if name=="opening" else 0)*SAMPLE_RATE)
    edits=[(0,lead)] if lead else []
    shifted=lead
    windows={}
    for i,g in enumerate(groups):
        if i and i-1 in additions:
            n=additions[i-1]
            at=round(original["groups"][i]["start"]*SAMPLE_RATE)
            edits.append((at,n))
            # The entire inserted window lies after the previous PCM chunk.
            windows[str(i)]=[(at+shifted)/SAMPLE_RATE,(at+shifted+n)/SAMPLE_RATE]
            shifted+=n
            g["inserted_before_seconds"]=g.get("inserted_before_seconds",0)+n/SAMPLE_RATE
        g["start"]+=shifted/SAMPLE_RATE
        for w in g["words"]:
            w["start"]+=shifted/SAMPLE_RATE
    planned["frames"]+=shifted
    planned["duration_seconds"]=planned["frames"]/SAMPLE_RATE
    planned["inserted_silence_seconds"]=planned.get("inserted_silence_seconds",0)+shifted/SAMPLE_RATE
    result["visual_revision"]={"revision":REVISION,"lead_seconds":lead/SAMPLE_RATE,"blank_seconds":OPENING_BLANK if name=="opening" else .5,
                              "extended_after":requested,"insertions":edits,"windows":windows}
    if (source is None)!=(destination is None):
        raise ValueError("Both source and destination WAV are required")
    if source is not None:
        source,destination=Path(source),Path(destination)
        if source.resolve()==destination.resolve():
            raise ValueError("Revision may not overwrite original audio")
        with wave.open(str(source),"rb") as src:
            params=src.getparams()
            pcm=src.readframes(src.getnframes())
        if (params.nchannels,params.sampwidth,params.framerate,params.nframes)!=(1,2,SAMPLE_RATE,original["frames"]):
            raise ValueError("Invalid source PCM")
        pieces=[];cursor=0
        for at,n in edits:
            if not cursor<=at<=params.nframes:
                raise ValueError("Unordered/out-of-range edit")
            pieces.extend([pcm[2*cursor:2*at],b"\0\0"*n]);cursor=at
        pieces.append(pcm[2*cursor:])
        with wave.open(str(destination),"wb") as out:
            out.setparams(params)
            out.writeframes(b"".join(pieces))
        if frame_count(destination)!=planned["frames"]:
            raise ValueError("Revision PCM mismatch")
    return result



def cap_sample(name,sample,source=None,destination=None,*,chapter):
    """Shorten only known inserted zero padding, never provider audio.

    Word metadata estimates the audible gap; PCM checks prove that the
    removed samples are inserted silence. Preserve source files and voice.
    """
    import math
    old=sample["planned"]
    result=deepcopy(sample)
    planned=result["planned"]
    groups=planned["groups"]
    originals=old["groups"]
    if not groups:
        raise ValueError("Missing thought groups")
    if (source is None)!=(destination is None):
        raise ValueError("Both source and destination WAV are required")
    lead=round(LATER_CHAPTER_LEAD*SAMPLE_RATE) if name==f"d{(chapter-1)*5+1:02d}" else 0
    # In chapter 2 d06, chapter 3 d11; other units have no title lead.
    edits=[]
    if lead:
        edits.append((0,0,lead))
    shift=lead
    removed=0
    motion_boundary=None
    motion_seconds=0.
    if chapter==3 and name=="d15":
        matches=[i+1 for i,g in enumerate(originals[:-1])
                 if g["text"].endswith(CRITICAL_LINE_MOTION_PHRASE) and g["pause_kind"]=="visual"]
        if len(matches)!=1:
            raise ValueError("Missing critical-line visual motion boundary")
        motion_boundary=matches[0]
        motion_seconds=CRITICAL_LINE_MOTION_SECONDS
    def end_word(g):
        return min(g["start"]+g["duration"],max(w["start"]+w["duration"] for w in g["words"]))
    for i,(before,after) in enumerate(zip(originals,groups)):
        if i:
            prev=originals[i-1]
            at=round(before["start"]*SAMPLE_RATE)
            padding=round(before.get("inserted_before_seconds",
                          max(0,before["start"]-prev["start"]-prev["duration"]))*SAMPLE_RATE)
            if padding<0 or at-padding<round((prev["start"]+prev["duration"])*SAMPLE_RATE)-1:
                raise ValueError("Invalid inter-group padding")
            gap=before["words"][0]["start"]-end_word(prev)
            n=min(padding,max(0,math.ceil((gap-MAX_OBSERVATION_SECONDS)*SAMPLE_RATE)))
            if n:
                edits.append((at-n,n,0))
                shift-=n
                removed+=n
            extra=round(motion_seconds*SAMPLE_RATE) if i==motion_boundary else 0
            if extra:
                edits.append((at,0,extra))
                shift+=extra
            after["inserted_before_seconds"]=(padding-n+extra)/SAMPLE_RATE
        after["start"]+=shift/SAMPLE_RATE
        for w in after["words"]:
            w["start"]+=shift/SAMPLE_RATE
    tail_start=round((originals[-1]["start"]+originals[-1]["duration"])*SAMPLE_RATE)
    tail=max(0,old["frames"]-tail_start)
    tail_padding=round(old.get("trailing_inserted_seconds",tail/SAMPLE_RATE)*SAMPLE_RATE)
    if abs(tail-tail_padding)>1:
        raise ValueError("Invalid trailing padding")
    # Keep a short inter-scene handoff, not another full observation hold.
    tail_gap=old["frames"]/SAMPLE_RATE-end_word(originals[-1])
    n=min(tail,max(0,math.ceil((tail_gap-.8)*SAMPLE_RATE)))
    if n:
        edits.append((old["frames"]-n,n,0))
        shift-=n
        removed+=n
    planned["frames"]=old["frames"]+shift
    planned["duration_seconds"]=planned["frames"]/SAMPLE_RATE
    planned["trailing_inserted_seconds"]=(tail-n)/SAMPLE_RATE
    planned["inserted_silence_seconds"]=max(0,old.get("inserted_silence_seconds",sum(
        g.get("inserted_before_seconds",0) for g in originals)+tail/SAMPLE_RATE)+lead/SAMPLE_RATE-removed/SAMPLE_RATE+motion_seconds)
    gaps=[b["words"][0]["start"]-end_word(a) for a,b in zip(groups,groups[1:])]
    # Provider silence is not trimmed. A long provider-native break needs
    # listening review rather than silently deleting nonzero speech samples.
    if any(g>MAX_PAUSE_SECONDS+(motion_seconds if i==motion_boundary else 0)+1/SAMPLE_RATE
           for i,g in enumerate(gaps,1)) or groups[0]["words"][0]["start"]>MAX_PAUSE_SECONDS or planned["frames"]/SAMPLE_RATE-end_word(groups[-1])>MAX_PAUSE_SECONDS:
        raise ValueError("Provider-native boundary exceeds three seconds; inspect original narration")
    result["visual_revision"]={"revision":REVISION,"lead_seconds":lead/SAMPLE_RATE,
        "blank_seconds":.5,"max_hold_seconds":MAX_OBSERVATION_SECONDS,
        "removed_inserted_seconds":removed/SAMPLE_RATE,"pcm_edits":edits,
        "max_estimated_inter_group_gap_seconds":max(gaps,default=0),
        "extended_after":{CRITICAL_LINE_MOTION_PHRASE:motion_seconds} if motion_seconds else {},
        "hold_caps":{CRITICAL_LINE_MOTION_PHRASE:MAX_OBSERVATION_SECONDS+motion_seconds} if motion_seconds else {},
        "animated_extension_seconds":motion_seconds,"windows":{}}
    if source is not None:
        source,destination=Path(source),Path(destination)
        if source.resolve()==destination.resolve():
            raise ValueError("Revision may not overwrite original audio")
        with wave.open(str(source),"rb") as src:
            params=src.getparams()
            pcm=src.readframes(src.getnframes())
        if (params.nchannels,params.sampwidth,params.framerate,params.nframes)!=(1,2,SAMPLE_RATE,old["frames"]):
            raise ValueError("Invalid source PCM")
        pieces=[];cursor=0
        for at,drop,add in edits:
            if not cursor<=at<=at+drop<=old["frames"]:
                raise ValueError("Invalid silence edit")
            if any(pcm[2*at:2*(at+drop)]):
                raise ValueError("Refusing to remove nonzero PCM")
            pieces.extend([pcm[2*cursor:2*at],b"\0\0"*add])
            cursor=at+drop
        pieces.append(pcm[2*cursor:])
        with wave.open(str(destination),"wb") as out:
            out.setparams(params)
            out.writeframes(b"".join(pieces))
        if frame_count(destination)!=planned["frames"]:
            raise ValueError("Capped PCM length mismatch")
    return result

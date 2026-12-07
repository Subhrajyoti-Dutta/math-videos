"""Documentary visual revisions: insert silence only at validated PCM group boundaries.

Keep all source speech samples and original audition/chapter bundles intact.
Synthetic preflight uses exactly the same edit schedule, without WAV IO.
"""
from copy import deepcopy
import wave
from pathlib import Path
from shared.narration.cache import SAMPLE_RATE,frame_count

REVISION=3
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
    original=sample["planned"]
    result=deepcopy(sample)
    planned=result["planned"]
    groups=planned["groups"]
    requested=EXTENSIONS.get(name,{}) if chapter==1 else {
        "d06":{"the total is exactly one.":2.0,"The next four terms also add to at least a half, because each is at least one eighth.":2.0},
        "d07":{"Euler found that the sum of all the reciprocal squares is pi squared divided by six.":2.0},
        "d08":{"On this side of the line, the sum is perfectly well behaved.":2.0},
        "euler":{"That is the mechanism behind Euler's discovery.":2.0,
                 "We can see that happen with just a few entries.":4.0,
                 "On the other we have a product of sums built from primes.":4.0,
                 "Each enormous row contracts to a single factor.":4.0},
    }.get(name,{})
    additions={}
    for phrase,seconds in requested.items():
        matches=[i for i,g in enumerate(groups) if g["text"].endswith(phrase)]
        if len(matches)!=1 or matches[0]+1>=len(groups):
            raise ValueError(f"Missing safe revision pause boundary {name}: {phrase}")
        additions[matches[0]]=round(seconds*SAMPLE_RATE)
    lead=round((OPENING_LEAD if name=="opening" else CHAPTER_CARD+0.5 if (chapter,name) in ((2,"d06"),(3,"d11")) else 0)*SAMPLE_RATE)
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

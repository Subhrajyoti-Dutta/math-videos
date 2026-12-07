"""Audit within-thought narration gaps and actual quiet PCM windows without editing audio.

Provider word boundaries are estimates. Punctuation-aware flags and waveform
measurements are review evidence, not automatic judgments of naturalness.
"""
import argparse
from collections import Counter
from difflib import SequenceMatcher
from hashlib import sha256
import json
import math
from pathlib import Path
import re
import unicodedata
import wave

import numpy as np


def norm(text):
    return "".join(c for c in unicodedata.normalize("NFKC", text).casefold() if c.isalnum())


def boundaries(group):
    """Align script tokens to provider tokens without guessing unmatched punctuation."""
    tokens=group["text"].split()
    words=group["words"]
    matcher=SequenceMatcher(None,[norm(t) for t in tokens],
                            [norm(w["word"]) for w in words],autojunk=False)
    mapping={}
    for a,b,n in matcher.get_matching_blocks():
        for i in range(n):
            mapping[b+i]=tokens[a+i]
    return mapping


def kind(token):
    if token is None:
        return "unknown"
    token=token.rstrip("\"'’”)]")
    if token.endswith((".", "!", "?")):
        return "sentence"
    if token.endswith((",", ";", ":", "—", "–")):
        return "clause"
    return "unpunctuated"


def quiet_metrics(samples, rate, threshold_db=-45):
    """Non-overlapping 10 ms RMS windows; quiet is not necessarily silence."""
    n=max(1,round(rate*.01))
    if len(samples)==0:
        return {"rms_dbfs":None,"longest_quiet_seconds":0.0,"quiet_fraction":None}
    values=samples.astype(np.float64)/32768
    rms=float(np.sqrt(np.mean(values**2)))
    quiet=[]
    for i in range(0,len(values),n):
        window=values[i:i+n]
        quiet.append((len(window),float(np.mean(window**2))<=10**(threshold_db/10)))
    longest=run=total=0
    for size,is_quiet in quiet:
        if is_quiet:
            run+=size
            total+=size
            longest=max(longest,run)
        else:
            run=0
    return {"rms_dbfs":round(20*math.log10(max(rms,1e-12)),2),
            "longest_quiet_seconds":round(longest/rate,4),
            "quiet_fraction":round(total/len(values),4)}


def audit(data, pcm=None, *, threshold=.20, clause_threshold=.35):
    rate=data["sample_rate"]
    if rate<=0 or not 0<threshold<=clause_threshold:
        raise ValueError("Invalid sample rate or thresholds")
    if pcm is not None and len(pcm)!=data["frames"]:
        raise ValueError("PCM and metadata frame counts differ")
    counts=Counter()
    report=[]
    for group in data["groups"]:
        words=group["words"]
        mapping=boundaries(group)
        start=group["start_frame"]
        end=start+group["frames"]
        if not 0<=start<end<=data["frames"]:
            raise ValueError("Group outside PCM timeline")
        gaps=[]
        candidates=[]
        for i,(left,right) in enumerate(zip(words,words[1:])):
            a=left["start"]+left["duration"]
            b=right["start"]
            gap=b-a
            if not math.isfinite(gap):
                raise ValueError("Nonfinite word gap")
            counts["intervals"]+=1
            if gap>=.4:
                counts["at_least_400ms"]+=1
            if gap<threshold:
                continue
            punctuation=kind(mapping.get(i))
            counts["long_"+punctuation]+=1
            candidate=punctuation!="sentence" and (
                punctuation=="unpunctuated" or gap>=clause_threshold)
            next_gap=(words[i+2]["start"]-right["start"]-right["duration"]
                      if i+2<len(words) else None)
            entry={"word_index":i,"left":left["word"],"right":right["word"],
                   "start_seconds":round(a,6),"gap_seconds":round(gap,6),
                   "next_gap_seconds":round(next_gap,6) if next_gap is not None else None,
                   "boundary":punctuation,"candidate":candidate,
                   "context":" ".join(w["word"] for w in words[max(0,i-3):i+5])}
            if pcm is not None:
                lo=max(start,min(end,round(a*rate)))
                hi=max(lo,min(end,round(b*rate)))
                entry["pcm_gap"]=quiet_metrics(pcm[lo:hi],rate)
            gaps.append(entry)
            if candidate:
                candidates.append(entry)
        counts["words"]+=len(words)
        counts["unmatched_tokens"]+=len(words)-len(mapping)
        counts["candidate_intervals"]+=len(candidates)
        entry={"id":group["id"],"scene_id":group["scene_id"],"text":group["text"],
               "start_seconds":start/rate,"duration_seconds":group["frames"]/rate,
               "candidate_count":len(candidates),"gaps":gaps}
        if pcm is not None:
            entry["pcm_group"]=quiet_metrics(pcm[start:end],rate)
        report.append(entry)
    return {"groups":len(report),"counts":dict(counts),"threshold_seconds":threshold,
            "clause_threshold_seconds":clause_threshold,"waveform_checked":pcm is not None,
            "limitations":"Provider boundaries are estimates; sentence gaps and editorial gaps are not flagged. "
                          "Short word intervals do not prove rushed articulation. "
                          "Quiet RMS windows are not forced alignment or a listening judgment.",
            "thought_groups":report}


def read_pcm(bundle,data):
    with wave.open(str(bundle/"narration_full.wav"),"rb") as src:
        if (src.getnchannels(),src.getsampwidth(),src.getframerate(),src.getnframes())!=(1,2,data["sample_rate"],data["frames"]):
            raise ValueError("Unexpected narration PCM format or frame count")
        raw=src.readframes(src.getnframes())
    if len(raw)!=2*data["frames"] or sha256(raw).hexdigest()!=data["pcm_sha256"]:
        raise ValueError("Narration PCM checksum mismatch")
    return np.frombuffer(raw,dtype="<i2")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video_id")
    parser.add_argument("--bundle",type=Path,help="Explicit archived bundle; defaults to latest compact")
    parser.add_argument("--metadata-only",action="store_true")
    parser.add_argument("--threshold",type=float,default=.20)
    parser.add_argument("--clause-threshold",type=float,default=.35)
    parser.add_argument("--clips",action="store_true",help="Export flagged full thought groups for listening")
    args=parser.parse_args()
    from pipeline.project import project_dir
    from pipeline.generate_paced_narration import latest
    from shared.narration.cache import write_json
    bundle=args.bundle or latest(project_dir(args.video_id),edition="compact")
    data=json.loads((bundle/"timestamps.json").read_text())
    if data["scope"]!="compact":
        raise ValueError("Expected compact narration metadata")
    pcm=None if args.metadata_only else read_pcm(bundle,data)
    result=audit(data,pcm,threshold=args.threshold,clause_threshold=args.clause_threshold)
    result["identity"]=data["identity"]
    result["timestamp_sha256"]=sha256((bundle/"timestamps.json").read_bytes()).hexdigest()
    result["bundle"]=str(bundle)
    out=bundle/"delivery_audit"
    out.mkdir(exist_ok=True)
    if args.clips and pcm is None:
        parser.error("--clips requires waveform access")
    if args.clips:
        for group,entry in zip(data["groups"],result["thought_groups"]):
            if entry["candidate_count"]:
                path=out/(group["id"]+".wav")
                with wave.open(str(path),"wb") as clip:
                    clip.setnchannels(1)
                    clip.setsampwidth(2)
                    clip.setframerate(data["sample_rate"])
                    a=group["start_frame"]
                    clip.writeframes(pcm[a:a+group["frames"]].tobytes())
                entry["clip"]=path.name
    write_json(out/"report.json",result)
    print(f"Audited {result['groups']} groups: {result['counts']}")
    print(f"Waveform checked: {result['waveform_checked']}")
    print(f"Report: {out/'report.json'}")
    print(result["limitations"])


if __name__=="__main__":
    main()

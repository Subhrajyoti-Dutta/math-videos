"""Sample-aligned schedule for the isolated documentary audiovisual prototypes."""
from dataclasses import asdict
import math
from pipeline.align_compact import find_word
from shared.core.timing import Event, SceneSchedule, frame_at
from shared.narration.cache import SAMPLE_RATE, validate_words

PROTOTYPES = {
    "opening": {"sample":"01_opening", "beats":("d01",), "class":"DocumentaryOpening"},
    "euler": {"sample":"03_euler_bridge", "beats":("d09","d10"), "class":"DocumentaryEuler"},
}
# Supplemental spoken anchors clarify actual motion, without editing narration.
EXTRA = {
    "d01": {
        "thirteen": "Yet these waves know something about the number thirteen.",
        "right": "On the other side of the screen",
        "explain": "The more waves we include",
        "title": "That question takes us into the story",
    },
    "d09": {
        "choices": "Imagine giving each prime a row of choices.",
        "three": "The three row contains one, three, nine",
        "other": "Make similar rows for five, seven",
        "twelve": "Let's try making twelve.",
        "thirty": "What if we wanted thirty?",
        "unique": "The interesting thing is that there is exactly one such selection",
        "one": "including one, which comes from choosing one everywhere.",
    },
    "d10": {
        "enter": "There is a beautiful little trick here.",
        "brackets": "Now imagine adding the entries in each row",
        "thirty": "If we include the five row as well",
        "geometric_ratio": "The two row has ratio",
        "geometric_sum": "Its sum is one divided by one minus that ratio.",
        "contract": "Each enormous row contracts to a single factor.",
        "domain": "The equality is valid where the original series converges absolutely",
    },
}


def schedule_for(name, beats, sample, fps, *, specification=None, extra_cues=None):
    """Use provider word onsets and decoded PCM duration, never old scene times.

    Return a separate sample timeline. Holds use the actual available gap and
    expose its measured metadata duration; do not extend or shorten speech.
    """
    if fps not in (30,60):
        raise ValueError("Documentary prototype uses 30/60fps")
    ids=(PROTOTYPES[name] if specification is None else specification)["beats"]
    extra=EXTRA if extra_cues is None else extra_cues
    if tuple(sample["beats"]) != ids:
        raise ValueError("Wrong audition sample")
    result=sample["planned"]
    groups=result["groups"]
    frames=int(result["frames"])
    total=math.ceil(frames*fps/SAMPLE_RATE)+3
    duration=total/fps
    if not groups or frames<=0:
        raise ValueError("Missing PCM timeline")
    events=[];holds=[]
    def add(key,seconds,description):
        if not math.isfinite(seconds) or not 0<=seconds<duration:
            raise ValueError(f"Cue outside prototype: {key}")
        events.append(Event(key,frame_at(seconds,fps),float(seconds),description,True))
    for bid in ids:
        beat=beats[bid]
        bg=[g for g in groups if g["beat_id"]==bid]
        if " ".join(" ".join(g["text"].split()) for g in bg)!=" ".join(beat["narration"].split()):
            raise ValueError(f"Stale audition wording: {bid}")
        words=[w for g in bg for w in g["words"]]
        validate_words(words,frames)
        def onset(phrase):
            return words[find_word(words,phrase)]["start"]
        for i,shot in enumerate(beat["shots"],1):
            add(f"{bid}:shot:{i}",onset(shot["cue"]),shot["cue"])
            if not shot["hold_after_seconds"]:
                continue
            candidates=[g for g in bg if g["text"].endswith(shot["pause_after"]) and
                        g["pause_kind"]=="visual"]
            if len(candidates)!=1:
                raise ValueError(f"Missing measured hold {bid}:{i}")
            g=candidates[0];j=groups.index(g)
            # Word boundaries can overshoot decoded PCM slightly. The estimate
            # is used for scheduling, with the physical source length as guard.
            word_end=max(w["start"]+w["duration"] for w in g["words"])
            begin=min(word_end,g["start"]+g["duration"])
            next_onset=groups[j+1]["words"][0]["start"] if j+1<len(groups) else frames/SAMPLE_RATE
            extension=sample.get("visual_revision",{}).get("extended_after",{}).get(shot["pause_after"],0)
            requested=shot["hold_after_seconds"]+extension
            revision=sample.get("visual_revision",{})
            cap=revision.get("hold_caps",{}).get(shot["pause_after"],revision.get("max_hold_seconds"))
            if cap is not None:
                requested=min(requested,cap,max(0.,next_onset-begin))
            end=min(begin+requested,next_onset,frames/SAMPLE_RATE)
            if end-begin < requested-.20:
                raise ValueError(f"Measured hold too short {bid}:{i}: {end-begin:.3f}s")
            add(f"{bid}:hold:{i}:start",begin,shot["pause_after"])
            add(f"{bid}:hold:{i}:end",end,"End of observation")
            holds.append({"beat":bid,"shot":i,"requested_seconds":requested,
                          "metadata_gap_seconds":end-begin})
        for key,phrase in extra.get(bid,{}).items():
            add(f"{bid}:extra:{key}",onset(phrase),phrase)
    revision=sample.get("visual_revision",{})
    for i,(start,end) in revision.get("windows",{}).items():
        add(f"revision:pause:{i}:start",start,"Additional observation window")
        add(f"revision:pause:{i}:end",end,"End of additional observation window")
        # These are optional diagnostic events; the canonical shot/hold
        # and spoken cue events remain required.
        events[-2:]=[Event(e.id,e.frame,e.global_seconds,e.description,False) for e in events[-2:]]
    if revision.get("lead_seconds"):
        add("revision:blank:end",revision.get("blank_seconds",2.5),"End of quiet opening")
        add("revision:card:end",revision["lead_seconds"],"End of chapter title")
    if len({e.id for e in events})!=len(events):
        raise ValueError("Duplicate cue ID")
    return SceneSchedule(name,name,fps,0,total,0.,duration,0.,frames/SAMPLE_RATE,
                         tuple(sorted(events,key=lambda e:e.frame))),holds


def encode_schedule(s):
    return asdict(s)


def decode_schedule(data):
    return SceneSchedule(**{**data,"events":tuple(Event(**e) for e in data["events"])})

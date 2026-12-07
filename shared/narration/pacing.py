"""Measured thought-group gaps; preserve all source PCM and word boundaries.

Word-gap measurements are based on provider metadata, not forced alignment.
The comparison and paced versions use exactly the same speech samples.
"""
import math
from pathlib import Path
import wave
import numpy as np
from shared.narration.cache import SAMPLE_RATE, frame_count, assemble, validate_words


def pause_plan(groups, config):
    """Compile editorial visual budgets into minimum word-gap targets.

    Visual phases are sequential; overlapping actions belong in one phase.
    Defaults are floors, not compulsory holds or a maximum duration.
    Long holds are flagged for playback review rather than silently capped.
    """
    threshold = config["review_hold_above_seconds"]
    if not math.isfinite(threshold) or threshold <= 0:
        raise ValueError("Invalid long-hold review threshold")
    result = []
    for i, group in enumerate(groups, 1):
        base = config["minimum_gaps_seconds"][group["gap_after"]]
        if not math.isfinite(base) or base < 0:
            raise ValueError("Invalid default gap")
        hold = group.get("visual_hold")
        phases = []
        reason = group["visual_intent"]
        if hold is not None:
            reason = hold["reason"]
            phases = hold["phases"]
            if not isinstance(reason, str) or not reason.strip() or not phases:
                raise ValueError("Visual hold requires purpose and phases")
            for phase in phases:
                seconds = phase["seconds"]
                if (type(seconds) not in (int, float) or not math.isfinite(seconds)
                        or seconds <= 0 or not isinstance(phase["action"], str)
                        or not phase["action"].strip()):
                    raise ValueError("Invalid visual hold phase")
        visual = math.fsum(phase["seconds"] for phase in phases)
        target = max(base, visual)
        result.append({"group_id": i, "category": group["gap_after"],
                       "default_seconds": base, "visual_budget_seconds": visual,
                       "target_seconds": target, "reason": reason, "phases": phases,
                       "review_required": target > threshold})
    return result


def gap_frames(previous, following, minimum_seconds):
    if not math.isfinite(minimum_seconds) or minimum_seconds < 0:
        raise ValueError("Invalid minimum word gap")
    tail = previous["frames"] - round(max(w["start"]+w["duration"] for w in previous["words"])*SAMPLE_RATE)
    lead = round(following["words"][0]["start"]*SAMPLE_RATE)
    # Metadata may extend slightly past decoded PCM. Never remove any samples.
    natural = max(0,tail) + max(0,lead)
    return max(0, round(minimum_seconds*SAMPLE_RATE)-natural), natural


def build_version(groups, cached, targets, destination):
    if len(groups) != len(cached) or not groups or len(targets) != len(groups):
        raise ValueError("Missing thought groups")
    parts, entries, cursor = [], [], 0
    for i, (group, item) in enumerate(zip(groups,cached)):
        wav, saved = item
        frames = frame_count(wav)
        if frames != saved["frames"]:
            raise ValueError("Cached PCM length mismatch")
        validate_words(saved["words"],frames)
        pause,natural = (0,0) if not i else gap_frames(cached[i-1][1],saved,targets[i-1])
        cursor += pause
        words = [dict(w,start=w["start"]+cursor/SAMPLE_RATE) for w in saved["words"]]
        entries.append({"id":i+1,"text":group["text"],"visual_intent":group["visual_intent"],
                        "start":cursor/SAMPLE_RATE,"duration":frames/SAMPLE_RATE,
                        "inserted_before_seconds":pause/SAMPLE_RATE,
                        "estimated_natural_gap_before_seconds":natural/SAMPLE_RATE,
                        "words":words})
        parts.append((wav,pause))
        cursor += frames
    # Preserve a short thought hold after the final question as well.
    tail = max(0,cached[-1][1]["frames"]-round(max(w["start"]+w["duration"] for w in cached[-1][1]["words"])*SAMPLE_RATE))
    extra = max(0,round(targets[-1]*SAMPLE_RATE)-tail)
    actual=assemble(parts,destination)
    if actual != cursor:
        raise ValueError("Assembly length mismatch")
    if extra:
        # Append silence to a separate completed WAV; no speech is trimmed.
        with wave.open(str(destination),"rb") as src:
            params=src.getparams()
            pcm=src.readframes(src.getnframes())
        with wave.open(str(destination),"wb") as out:
            out.setparams(params)
            out.writeframes(pcm+b"\0\0"*extra)
    if frame_count(destination)!=cursor+extra:
        raise ValueError("Paced output sample count mismatch")
    return {"frames":cursor+extra,"duration_seconds":(cursor+extra)/SAMPLE_RATE,
            "inserted_silence_seconds":(sum(p for _,p in parts)+extra)/SAMPLE_RATE,
            "trailing_inserted_seconds":extra/SAMPLE_RATE,"groups":entries}


def mix_music(voice, music, groups, settings, rate=SAMPLE_RATE, *, reference_samples=None):
    """Stereo float PCM preview: relative RMS bed level, smooth ducking and fades.

    Voice is mono, music is stereo with matching duration. No speech stretching.
    Global peak gain is reported and applied equally to both stems.
    """
    voice=np.asarray(voice,dtype=np.float64)
    music=np.asarray(music,dtype=np.float64)
    if voice.ndim!=1 or music.shape!=(len(voice),2) or not len(voice):
        raise ValueError("Music must match narration duration and stereo format")
    if not np.isfinite(voice).all() or not np.isfinite(music).all():
        raise ValueError("Nonfinite PCM")
    speaking=np.zeros(len(voice),dtype=bool)
    for group in groups:
        a=max(0,round(group["words"][0]["start"]*rate))
        b=min(len(voice),round(max(w["start"]+w["duration"] for w in group["words"])*rate))
        speaking[a:b]=True
    if not speaking.any():
        raise ValueError("No speech interval")
    ref=len(voice) if reference_samples is None else reference_samples
    if not isinstance(ref,int) or not 0<ref<=len(voice) or not speaking[:ref].any():
        raise ValueError('Invalid music reference interval')
    vrms=float(np.sqrt(np.mean(voice[:ref][speaking[:ref]]**2)))
    mrms=float(np.sqrt(np.mean(music[:ref]**2)))
    if min(vrms,mrms)<1e-8:
        raise ValueError("Silent narration or music")
    low=10**(settings["speech_relative_db"]/20)
    high=low*settings["pause_gain_multiplier"] if "pause_gain_multiplier" in settings else 10**(settings["pause_relative_db"]/20)
    if not 0<low<=high<1:
        raise ValueError("Music levels must be below speech and duck during speech")
    lifted=[]
    if "pause_gain_multiplier" in settings:
        from shared.narration.music import pause_envelope
        gain,lifted=pause_envelope(len(voice),groups,settings,rate)
        envelope=gain*low*vrms/mrms
    else:
        # Smooth control at 100 Hz, with anticipation before the next thought group.
        hop=max(1,rate//100)
        grid=np.arange(0,len(voice),hop)
        attack=max(1,round(settings["attack_seconds"]*rate))
        release=max(1,round(settings["release_seconds"]*rate))
        targets=np.array([low if speaking[i:min(len(voice),i+hop+attack)].any() else high for i in grid])
        gains=np.empty_like(targets)
        value=low
        for i,target in enumerate(targets):
            tau=attack if target<value else release
            value=target+(value-target)*math.exp(-hop/tau)
            gains[i]=value
        envelope=np.interp(np.arange(len(voice)),grid,gains)*vrms/mrms
    fade=max(1,round(settings["fade_seconds"]*rate))
    ramp=np.minimum(1,np.minimum(np.arange(len(voice))/fade,np.arange(len(voice)-1,-1,-1)/fade))
    stereo=voice[:,None]+music*(envelope*ramp)[:,None]
    peak=float(np.max(np.abs(stereo)))
    limit=float(settings["peak_limit"])
    if not 0<limit<=1:
        raise ValueError("Invalid peak limit")
    scale=min(1.,limit/max(peak,1e-12))
    return stereo*scale, {"voice_rms":vrms,"music_rms_before_gain":mrms,"peak_gain":scale,"reference_samples":ref,
                          "speech_relative_db":settings["speech_relative_db"],
                          "pause_relative_db":20*math.log10(high),
                          "pause_gain_multiplier":high/low,
                          "music_policy_revision":settings.get("revision",1),
                          "lifted_intervals":lifted}

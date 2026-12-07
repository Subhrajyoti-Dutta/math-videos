"""Independent, configurable music envelope with word-level speech protection."""
import math
import numpy as np
from shared.core.theme import ROOT
from shared.narration.cache import SAMPLE_RATE


def load_music_settings():
    import yaml
    settings=yaml.safe_load((ROOT/"config/music_mix.yaml").read_text())
    validate_music_settings(settings)
    return settings


def validate_music_settings(settings):
    low=10**(settings["speech_relative_db"]/20)
    multiplier=settings["pause_gain_multiplier"]
    if not math.isfinite(low) or not math.isfinite(multiplier) or not 0<low<=low*multiplier<1:
        raise ValueError("Invalid music bed or pause multiplier")
    if multiplier<1:
        raise ValueError("Pause gain cannot be below speech gain")
    for key in ("minimum_pause_seconds","speech_guard_seconds","attack_seconds","release_seconds","fade_seconds"):
        if not math.isfinite(settings[key]) or settings[key]<0:
            raise ValueError(f"Invalid {key}")
    if not settings["attack_seconds"]>0 or not settings["release_seconds"]>0:
        raise ValueError("Music ramps must have positive durations")
    if not 0<settings["peak_limit"]<=1:
        raise ValueError("Invalid peak limit")


def protected_intervals(groups,length,rate,guard):
    """Provider boundaries are estimates; guard each word and merge overlaps."""
    intervals=[]
    for group in groups:
        for word in group["words"]:
            start=word["start"]
            duration=word["duration"]
            if not math.isfinite(start) or not math.isfinite(duration) or duration<0:
                raise ValueError("Invalid word timing")
            a=max(0,min(length,math.floor(start*rate)-guard))
            b=max(0,min(length,math.ceil((start+duration)*rate)+guard))
            if b>a:
                intervals.append((a,b))
    merged=[]
    for a,b in sorted(intervals):
        if merged and a<=merged[-1][1]:
            merged[-1]=(merged[-1][0],max(merged[-1][1],b))
        else:
            merged.append((a,b))
    if not merged:
        raise ValueError("No protected speech intervals")
    return merged


def pause_envelope(length,groups,settings,rate=SAMPLE_RATE):
    """Gain relative to the normal bed. Exactly 1 during protected speech.

    Ignore short gaps; use smooth cosine ramps in longer gaps, returning to
    exactly 1 before the next protected speech interval. Never stretch voice.
    """
    validate_music_settings(settings)
    guard=round(settings["speech_guard_seconds"]*rate)
    intervals=protected_intervals(groups,length,rate,guard)
    minimum=math.ceil(settings["minimum_pause_seconds"]*rate)
    rise=max(1,round(settings["release_seconds"]*rate))
    fall=max(1,round(settings["attack_seconds"]*rate))
    gain=np.ones(length,dtype=np.float64)
    lifted=[]
    cursor=0
    for a,b in [*intervals,(length,length)]:
        n=a-cursor
        if n>=max(minimum,rise+fall+1):
            # Use full ramp durations so short gaps do not pump abruptly.
            excess=settings["pause_gain_multiplier"]-1
            shape=np.ones(n,dtype=float)
            shape[:rise]=.5-.5*np.cos(np.linspace(0,math.pi,rise))
            shape[-fall:]=.5+.5*np.cos(np.linspace(0,math.pi,fall))
            gain[cursor:a]+=excess*shape
            lifted.append({"start":cursor/rate,"end":a/rate})
        cursor=max(cursor,b)
    return gain,lifted

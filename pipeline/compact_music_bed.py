"""Sample-exact continuous multi-track review music; no loop or TTS."""
import math
import numpy as np
from shared.narration.cache import SAMPLE_RATE
from pipeline.audition_music import acquire,decode_track


def append_crossfade(left,right,overlap):
    left=np.asarray(left);right=np.asarray(right)
    if left.ndim!=2 or right.ndim!=2 or left.shape[1]!=2 or right.shape[1]!=2:
        raise ValueError("Expected stereo beds")
    if not 1<overlap<min(len(left),len(right)):
        raise ValueError("Invalid crossfade length")
    # Complementary smooth cosine gains prevent an abrupt source change.
    weight=(.5-.5*np.cos(np.linspace(0,np.pi,overlap)))[:,None]
    return np.concatenate((left[:-overlap],left[-overlap:]*(1-weight)+right[:overlap]*weight,right[overlap:]))


def build_bed(tracks,count,crossfade_seconds,*,rate=SAMPLE_RATE,acquire_track=acquire,decode=decode_track):
    overlap=round(crossfade_seconds*rate)
    if count<=0 or overlap<2:
        raise ValueError("Invalid requested bed")
    bed=None; placements=[]
    for track in tracks:
        path,record=acquire_track(track)
        # Keep a small codec end margin; decode_track rejects any short output.
        available=math.floor((record["duration_seconds"]-.25)*rate)
        start=0 if bed is None else len(bed)-overlap
        need=count-start
        length=min(available,need)
        if length<=0 or (bed is not None and length<=overlap):
            raise ValueError("Music source too short for crossfade")
        part=decode(path,length)
        if len(part)!=length:
            raise ValueError("Decoded music sample mismatch")
        if bed is None:
            bed=part
        else:
            bed=append_crossfade(bed,part,overlap)
        placements.append(dict(record,start_sample=start,end_sample=start+length,
                               source_start_sample=0,source_end_sample=length,
                               crossfade_in_samples=0 if len(placements)==0 else overlap))
        if len(bed)>=count:
            return bed[:count],placements
    raise ValueError("Selected licensed music tracks do not cover the connected preview")

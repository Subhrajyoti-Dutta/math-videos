"""Continuous, explicitly programmed chapter soundtracks."""
import json
from pipeline.audition_music import LIBRARY,CACHE,write_pcm
from pipeline.compact_music_bed import build_bed
from pipeline.render import output_lock
from pipeline.preview_compact import mux
from shared.narration.pacing import mix_music
from shared.narration.music import load_music_settings

OPENING_ORDER=("cylinder_01","cylinder_02","cylinder_05","cylinder_09","cylinder_03")
LATER_ORDER=("cylinder_05","cylinder_09","cylinder_03","cylinder_01","cylinder_02")
# A deliberate new score passage in a different order. These are whole
# recordings, crossfaded and cut only at the end, not short audio loops.
CHAPTER_FOUR_REPRISE=("cylinder_05","cylinder_03","cylinder_09","cylinder_02","cylinder_01")


def track_order(chapter):
    if chapter==1:
        return OPENING_ORDER
    if chapter==4:
        return LATER_ORDER+CHAPTER_FOUR_REPRISE
    return LATER_ORDER


def mix_chapter_score(chapter,voice,groups,reference_samples,silent,audio_dir,out):
    lib=json.loads(LIBRARY.read_text())
    tracks=[next(t for t in lib["tracks"] if t["id"]==tid) for tid in track_order(chapter)]
    CACHE.mkdir(parents=True,exist_ok=True)
    with output_lock(CACHE):
        music,placements=build_bed(tracks,len(voice),4.0)
    mixed,mix=mix_music(voice,music,groups,load_music_settings(),reference_samples=reference_samples)
    write_pcm(audio_dir/"Narration_and_Music.wav",mixed)
    review=out/"Narration_and_Music.mp4"
    mux(silent,audio_dir/"Narration_and_Music.wav",review)
    info={"placements":placements,"mix":mix,"artist":lib["artist"],
          "artist_source":lib["artist_source"],"license":lib["license"],
          "license_url":lib["license_url"],"changes":"Edited excerpts, fades, crossfades and gain; Chapter 4 uses a programmed full-track reprise.",
          "programmed_track_order":list(track_order(chapter))}
    return review,info

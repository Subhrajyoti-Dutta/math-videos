def validate_interval(start, end):
    """Validate a narration interval in seconds."""
    if not 0 <= start < end:
        raise ValueError("Expected 0 <= start < end")
    return end - start


from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP
from hashlib import sha256
import json


def frame_at(seconds, fps):
    """Round an absolute timeline boundary once; never round scene lengths separately."""
    if type(fps) is not int or fps <= 0:
        raise ValueError("FPS must be a positive integer")
    value = Decimal(str(seconds))
    if not value.is_finite() or value < 0:
        raise ValueError("Invalid timeline timestamp")
    return int((value*fps).to_integral_value(rounding=ROUND_HALF_UP))


@dataclass(frozen=True)
class Event:
    id: str
    frame: int
    global_seconds: float
    description: str
    required: bool = False


@dataclass(frozen=True)
class SceneSchedule:
    scene_id: str
    source_scene: str
    fps: int
    start_frame: int
    end_frame: int
    start_seconds: float
    end_seconds: float
    audio_start: float
    audio_end: float
    events: tuple

    @property
    def frames(self):
        return self.end_frame-self.start_frame

    def event(self, key):
        matches = [e for e in self.events if e.id == key]
        if len(matches) != 1:
            raise ValueError(f"Unknown/ambiguous timing event: {key}")
        return matches[0]

    def fingerprint(self):
        from dataclasses import asdict
        return sha256(json.dumps(asdict(self),sort_keys=True,separators=(",",":")).encode()).hexdigest()


def compile_scene(board_scene, transition, fps, *, scene_id=None, start=None, end=None):
    """Compile a full scene or a diagnostic excerpt from the tracked timeline."""
    a,b = board_scene["video_start"],board_scene["video_end"]
    start = a if start is None else start
    end = b if end is None else end
    if not a <= start < end <= b:
        raise ValueError("Excerpt must lie inside its source scene")
    if scene_id is None and (start!=a or end!=b):
        raise ValueError("An excerpt requires its own diagnostic ID")
    origin, finish = frame_at(start,fps),frame_at(end,fps)
    if finish <= origin:
        raise ValueError("Scene collapses to zero frames")
    events=[]
    def add(key,t,desc,required=False):
        if start<=t<=end:
            f=frame_at(t,fps)-origin
            if required and f==finish-origin:
                raise ValueError(f"Required cue has no visible frame: {key}")
            events.append(Event(key,f,float(t),desc,required))
    add("entry",start,"Start composition")
    for beat in board_scene["beats"]:
        sid=beat["segment_id"]
        add(f"{sid}:start",beat["video_start"],"Narration segment starts")
        add(f"{sid}:first_word",beat["first_word_video"],"First spoken word")
        add(f"{sid}:end",beat["video_end"],"Narration segment ends")
        for i,cue in enumerate(beat["cues"],1):
            add(f"{sid}:cue:{i}",cue["video_seconds"],cue["phrase"]+" | "+cue["event"],True)
    for group in board_scene.get("editorial_groups", []):
        add(group["id"]+":speech_start",group["speech_start"],"Thought starts")
        add(group["id"]+":gap_start",group["gap_start"],"Deliberate gap begins")
        for phase in group["phases"]:
            add(phase["id"]+":start",phase["start"],phase["action"],True)
            add(phase["id"]+":end",phase["end"],"End visual phase")
        add(group["id"]+":gap_end",group["gap_end"],"Minimum gap completed")
    for i,shot in enumerate(board_scene["choreography"]["shots"],1):
        add(f"shot:{i}:start",shot["start"],shot["action"])
        add(f"shot:{i}:end",shot["end"],"End shot")
    add("pause_start",board_scene["pause_start"],"Additional silent visual time begins")
    if transition:
        add("transition_start",transition["start"],transition["title"])
        add("transition_motion_end",transition["motion_end"],"Settle into shared anchor")
    add("exit",end,"Exclusive end of clip")
    if len({e.id for e in events})!=len(events):
        raise ValueError("Duplicate timing event IDs")
    audio_start = min(board_scene["audio_end"],board_scene["audio_start"]+start-a)
    audio_end = min(board_scene["audio_end"],board_scene["audio_start"]+end-a)
    return SceneSchedule(scene_id or board_scene["id"],board_scene["id"],fps,origin,finish,
                         float(start),float(end),audio_start if "audio_start_frame" in board_scene else round(audio_start,3),
                         audio_end if "audio_end_frame" in board_scene else round(audio_end,3),
                         tuple(sorted(events,key=lambda e:e.frame)))


def compile_board(board, transitions, fps):
    lookup={t["from_scene"]:t for t in transitions}
    schedules=tuple(compile_scene(s,lookup.get(s["id"]),fps) for s in board["scenes"])
    if not schedules or schedules[0].start_frame!=0 or schedules[-1].end_frame!=frame_at(board["target_duration_seconds"],fps):
        raise ValueError("Timeline endpoints mismatch")
    if any(a.end_frame!=b.start_frame for a,b in zip(schedules,schedules[1:])):
        raise ValueError("Gap or overlap in quantized scene timeline")
    if len({s.scene_id for s in schedules})!=len(schedules):
        raise ValueError("Duplicate timed scene IDs")
    for s in schedules:
        if sum(e.id=="transition_start" for e in s.events):
            if s.event("transition_start").frame>=s.event("transition_motion_end").frame:
                raise ValueError("Transition collapses at this frame rate")
            if s.frames-s.event("transition_motion_end").frame<3:
                raise ValueError("Need at least three settled frames at a transition boundary")
    return schedules

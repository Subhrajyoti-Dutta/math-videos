"""Compile the tracked narration-aligned storyboard into profile-specific frame schedules."""
import argparse
from dataclasses import asdict
import json
from pathlib import Path
import subprocess
import tempfile
import wave
from decimal import Decimal, ROUND_HALF_UP

from pipeline.project import project_dir, read_yaml, project_input
from pipeline.render_profiles import add_profile_arguments, load_profile, locate_video
from pipeline.normalize_render import probe, inspect
from pipeline.validate_storyboard import validate
from shared.core.timing import compile_board, compile_scene
from shared.narration.cache import write_json


def plans(root, fps):
    board=read_yaml(project_input(root,"storyboard.yaml"))
    if board.get("timing_status")!="narration_aligned":
        raise ValueError("Narration-aligned storyboard required")
    transitions=json.loads(project_input(root,board["transition_plan"]).read_text())["transitions"]
    result={s.scene_id:s for s in compile_board(board,transitions,fps)}
    lookup={s["id"]:s for s in board["scenes"]}
    for scene in read_yaml(root/"video.yaml")["scenes"]:
        if "timing_excerpt" in scene:
            e=scene["timing_excerpt"]
            result[scene["id"]]=compile_scene(lookup[e["scene"]],None,fps,
                scene_id=scene["id"],start=e["start"],end=e["end"])
    return result


def verify_report(schedule, report):
    if (report["schedule_hash"]!=schedule.fingerprint() or report["fps"]!=schedule.fps
            or report["frames"]!=schedule.frames or report["scene_id"]!=schedule.scene_id):
        raise ValueError("Stale or incorrect timing report")
    cursor=0
    for action in report["actions"]:
        if action["start"]!=cursor or not cursor<action["end"]<=schedule.frames:
            raise ValueError("Timing action gap, overlap or invalid duration")
        cursor=action["end"]
    if cursor!=schedule.frames:
        raise ValueError("Scene timing actions do not cover the full clip")
    marks=report["marks"]
    for key,frame in marks.items():
        if schedule.event(key).frame!=frame:
            raise ValueError(f"Incorrect executed cue: {key}")
    for event in schedule.events:
        if event.required and event.id not in marks:
            raise ValueError(f"Required cue was not explicitly executed: {event.id}")


def verify_rendered(root, scene_id, profile, preview):
    scene=next(s for s in read_yaml(root/"video.yaml")["scenes"] if s["id"]==scene_id)
    schedule=plans(root,profile.fps)[scene_id]
    folder=profile.media_dir(root,scene_id,preview)
    video=locate_video(folder,scene["class"])
    report=json.loads((folder/"timing_report.json").read_text())
    verify_report(schedule,report)
    data=probe(video)
    inspect(data,profile,exact=True)
    if len(data["packets"])!=schedule.frames:
        raise ValueError(f"Encoded frame count mismatch: {len(data['packets'])} != {schedule.frames}")
    from pipeline.render_progress import say
    say(f"Timing PASS: {scene_id}, {schedule.frames} frames, {len(report['marks'])} executed events, {profile.fps}fps")
    return schedule,video


def make_audio_preview(root,schedule,video,folder):
    """Mux real source narration into a diagnostic clip, never modify the original."""
    validate(project_input(root,"storyboard.yaml"),root/"audio/timestamps.json",project_input(root,"sources.yaml"))
    def samples(seconds,rate):
        return int((Decimal(str(seconds))*rate).to_integral_value(rounding=ROUND_HALF_UP))
    dest=Path(tempfile.mkdtemp(prefix="sync-preview-",dir=folder))
    with wave.open(str(root/"audio/narration_full.wav"),"rb") as src:
        rate=src.getframerate()
        start,end=samples(schedule.audio_start,rate),samples(schedule.audio_end,rate)
        total=samples(Decimal(schedule.frames)/schedule.fps,rate)
        if end>src.getnframes() or end<start or end-start>total:
            raise ValueError("Source audio exceeds the quantized clip; no audio truncation permitted")
        src.setpos(start)
        payload=src.readframes(end-start)
        silence=bytes((total-(end-start))*src.getnchannels()*src.getsampwidth())
        with wave.open(str(dest/"narration.wav"),"wb") as out:
            out.setparams(src.getparams())
            out.writeframes(payload+silence)
    target=dest/"preview_with_narration.mp4"
    subprocess.run(["ffmpeg","-nostdin","-v","error","-i",str(video),"-i",str(dest/"narration.wav"),
                    "-map","0:v:0","-map","1:a:0","-c:v","copy","-c:a","aac","-b:a","192k",
                    str(target)],check=True)
    print(f"Listen and review actual narrated preview: {target}")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video_id")
    parser.add_argument("--scene",help="Verify an already rendered timed scene")
    parser.add_argument("--final",action="store_true")
    parser.add_argument("--audio-preview",action="store_true",help="Mux original narration into a separate diagnostic preview")
    parser.add_argument("--check-source",action="store_true",help="Also verify original local narration timestamps")
    add_profile_arguments(parser)
    args=parser.parse_args()
    if args.audio_preview and not args.scene:
        parser.error("--audio-preview requires --scene")
    root=project_dir(args.video_id)
    profile=load_profile(not args.final,args.resolution,args.fps)
    if args.check_source:
        validate(project_input(root,"storyboard.yaml"),root/"audio/timestamps.json",project_input(root,"sources.yaml"))
    schedules=plans(root,profile.fps)
    if read_yaml(root/"video.yaml").get("narration_migration")=="pending":
        print("WARNING: these frame schedules are legacy Ava calibration only, not the revised Andrew timeline.")
    board_ids=[s["id"] for s in read_yaml(project_input(root,"storyboard.yaml"))["scenes"]]
    full=[schedules[s] for s in board_ids]
    out=root/"qa/generated"
    out.mkdir(parents=True,exist_ok=True)
    report=out/f"timing_plan_{profile.fps}fps.json"
    write_json(report,{"fps":profile.fps,"total_frames":sum(s.frames for s in full),
                       "scenes":[asdict(s) for s in schedules.values()]})
    print(f"Timeline PASS: {len(full)} production scenes, {sum(s.frames for s in full)} frames at {profile.fps}fps")
    print(f"Required word cues: {sum(e.required for s in full for e in s.events)}; plan: {report}")
    if args.scene:
        schedule,video=verify_rendered(root,args.scene,profile,not args.final)
        if args.audio_preview:
            make_audio_preview(root,schedule,video,out)
    print("Timing structure checked; pronunciation, actual word alignment and artistic quality require playback review.")


if __name__=="__main__":
    main()

"""Finish a retained narrated chapter after a soundtrack/assembly failure.

Never rerender or synthesize. Match the retained timing plan to the original
validated narration bundle, then verify the exact PCM and silent clip.
The separate recovery report does not pretend that post-mix visual QA ran.
"""
import argparse
import json
import wave
from pathlib import Path
import numpy as np
from pipeline.project import project_dir
from pipeline.preview_paths import chapter_previews
from pipeline.render_retention import family_lock
from pipeline.output_versions import is_version_name
from pipeline.chapter_output_layout import audio_folder,report_folder,scene_folder,timed_narration
from pipeline.documentary_chapter_two import chapter_config
from pipeline.documentary_timing import schedule_for,decode_schedule,encode_schedule
from pipeline.documentary_revision import revise_sample
from pipeline.generate_documentary_chapter import latest,validate_bundle
from pipeline.audition_documentary import file_hash
from pipeline.render_profiles import RenderProfile
from pipeline.normalize_render import probe,inspect
from pipeline.timing_plan import verify_report
from pipeline.documentary_music import mix_chapter_score
from pipeline.render import output_lock
from shared.narration.cache import SAMPLE_RATE,write_json


def read_pcm(path):
    with wave.open(str(path),"rb") as src:
        if (src.getnchannels(),src.getsampwidth(),src.getframerate())!=(1,2,SAMPLE_RATE):
            raise ValueError(f"Unexpected mono PCM format: {path}")
        return src.readframes(src.getnframes())


def recover(root,chapter,version,audio_version=None):
    if not is_version_name(version):
        raise ValueError("Select an existing numbered preview version, such as V4")
    with family_lock(chapter_previews(root,chapter)):
        out=chapter_previews(root,chapter)/version
        reports=report_folder(out);audio_dir=audio_folder(out)
        stored=json.loads((reports/"Timing_Plan.json").read_text())
        if stored["edition"]!="documentary" or stored["chapter"]!=f"ch{chapter:02d}":
            raise ValueError("Wrong chapter timing plan")
        specs,cues,_,_=chapter_config(chapter)
        source_plans={k:decode_schedule(v) for k,v in stored.get("source_schedules",stored["schedules"]).items()}
        plans={k:decode_schedule(v) for k,v in stored["schedules"].items()}
        if list(source_plans)!=list(specs):
            raise ValueError("Source narration plan does not match the active chapter")
        fps=next(iter(plans.values())).fps
        if any(p.fps!=fps for p in [*plans.values(),*source_plans.values()]):
            raise ValueError("Inconsistent stored frame rates")
        if audio_version is None:
            bundle=latest(root,chapter=chapter)
        else:
            if not is_version_name(audio_version):
                raise ValueError("Invalid source audio version")
            bundle=root/"audio"/f"documentary_ch{chapter:02d}"/audio_version
        audio,beats=validate_bundle(root,bundle,chapter=chapter)
        if audio["audition_identity"]!=stored["identity"]:
            raise ValueError("Stored audition identity differs from source narration")
        results=json.loads((reports/"Render_Results.json").read_text())
        if [r["scene"] for r in results]!=list(plans) or not all(r["ok"] for r in results):
            raise ValueError("Not all retained render jobs passed")
        silent=out/"Animation_Only.mp4"
        data=probe(silent)
        stream=next(s for s in data["streams"] if s["codec_type"]=="video")
        profile=RenderProfile(stream["height"],fps)
        inspect(data,profile,exact=True)
        total=sum(p.frames for p in plans.values())
        if len(data["packets"])!=total or sum(p.frames for p in source_plans.values())!=total:
            raise ValueError("Retained video frame count mismatch")
        for result in results:
            name=result["scene"]
            video=Path(result["video"])
            if not video.resolve().is_relative_to(out.resolve()):
                raise ValueError("Render result is outside retained version")
            folder=Path(result["log"]).parent
            verify_report(plans[name],json.loads((folder/"timing_report.json").read_text()))
        chunks=[];groups=[];cursor=0
        for name,spec in specs.items():
            revised=revise_sample(name,audio["samples"][name],chapter=chapter)
            plan,_=schedule_for(name,beats,revised,fps,specification=spec,extra_cues=cues)
            if encode_schedule(plan)!=encode_schedule(source_plans[name]):
                raise ValueError(f"Retained timing differs for {name}; select its original --audio-version")
            # These were created by the original render job before mixing.
            timed=read_pcm(timed_narration(out,name,spec["class"]))
            pcm=read_pcm(scene_folder(out,name,spec["class"])/"Narration.wav")
            expected=plan.frames*SAMPLE_RATE//fps
            if len(pcm)!=expected*2 or len(timed)>len(pcm) or pcm[:len(timed)]!=timed or any(pcm[len(timed):]):
                raise ValueError(f"Retained narration padding differs for {name}")
            for g in revised["planned"]["groups"]:
                groups.append({"words":[dict(w,start=w["start"]+cursor/SAMPLE_RATE) for w in g["words"]]})
            chunks.append(pcm)
            cursor+=expected
        original=read_pcm(audio_dir/"Narration.wav")
        if original!=b"".join(chunks) or cursor*fps!=total*SAMPLE_RATE:
            raise ValueError("Retained chapter PCM does not match its scene narration")
        voice=np.frombuffer(original,dtype="<i2").astype(float)/32768.
        target=out/"Narration_and_Music.mp4"
        with output_lock(out):
            if target.exists():
                raise ValueError(f"Mixed video already exists: {target}; refusing to overwrite")
            review,info=mix_chapter_score(chapter,voice,groups,len(chunks[0])//2,silent,audio_dir,out)
            report={"status":"soundtrack_recovered","chapter":chapter,"source_preview":version,
                    "source_audio":bundle.name,"source_audio_report_sha256":file_hash(bundle/"report.json"),
                    "frames":total,"audio_samples":cursor,"profile":profile.tag,
                    "animation_sha256":file_hash(silent),"narration_sha256":file_hash(audio_dir/"Narration.wav"),
                    "music":info,"review_video":review.name,"review_sha256":file_hash(review),
                    "limitations":"No render or speech synthesis. Existing render/timing and assembled PCM verified. Post-mix layout/motion contact sheets and normal Chapter_Report are not created by this recovery."}
            write_json(reports/"Music_Recovery_Report.json",report)
        print(f"Chapter {chapter} soundtrack recovered without rerendering: {review}")
        print(f"Report: {reports/'Music_Recovery_Report.json'}")
        return review



def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video_id")
    parser.add_argument("--chapter",type=int,choices=(1,2,3,4),required=True)
    parser.add_argument("--version",required=True)
    parser.add_argument("--audio-version",help="Original narration bundle if it is no longer latest")
    args=parser.parse_args()
    recover(project_dir(args.video_id),args.chapter,args.version,args.audio_version)


if __name__=="__main__":
    main()

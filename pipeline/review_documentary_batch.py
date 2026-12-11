"""Review selected implemented documentary chapters as a single batch."""
import argparse
import subprocess
import sys

from pipeline.project import project_dir
from pipeline.render_batch import render_worker_settings
from pipeline.preflight_documentary_chapter import check_scene_syntax


def command(module,video_id,chapter,workers,resolution=None,*,reuse=False):
    args=[sys.executable,"-m",module,video_id,"--chapter",str(chapter)]
    if workers is not None:
        args.extend(("--workers",str(workers)))
    if resolution is not None:
        args.extend(("--resolution",str(resolution)))
    if reuse:
        args.append("--reuse-audio")
    return args


def run(video_id,workers=None,*,preflight_only=False,refresh_chapter_three=False,chapters=(1,2,3)):
    if not chapters or len(set(chapters))!=len(chapters) or any(c not in (1,2,3,4) for c in chapters):
        raise ValueError("Select distinct implemented chapters 1–4")
    # Resolve once so both subprocess stages receive the same worker budget.
    workers,_=render_worker_settings(workers)
    # Reject syntax errors before rendering even the first chapter.
    check_scene_syntax(project_dir(video_id))
    # All offline gates must pass before any measured audio/render work.
    for chapter in chapters:
        subprocess.run(command("pipeline.preflight_documentary_chapter",video_id,chapter,workers,270),check=True)
    if not preflight_only:
        for chapter in chapters:
            subprocess.run(command("pipeline.preview_documentary_chapter",video_id,chapter,workers,reuse=chapter!=4 and not (chapter==3 and refresh_chapter_three)),check=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video_id")
    parser.add_argument("--workers",type=int,help="Override both preflight and rendering workers (default: config/rendering.yaml)")
    parser.add_argument("--chapters",type=int,nargs="+",choices=(1,2,3,4),default=(1,2,3),help="Choose chapters; Chapter 4 prepares new audio from cache")
    parser.add_argument("--preflight-only",action="store_true")
    parser.add_argument("--refresh-chapter-three",action="store_true",help="Regenerate changed Chapter 3 groups from the existing speech cache")
    args=parser.parse_args()
    if args.workers is not None and args.workers<1:
        parser.error("--workers must be positive")
    run(args.video_id,args.workers,preflight_only=args.preflight_only,refresh_chapter_three=args.refresh_chapter_three,chapters=args.chapters)


if __name__=="__main__":
    main()

"""Review the three implemented documentary chapters as a single batch."""
import argparse
import subprocess
import sys

from pipeline.project import project_dir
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


def run(video_id,workers=None,*,preflight_only=False,refresh_chapter_three=False):
    # Reject syntax errors before rendering even the first chapter.
    check_scene_syntax(project_dir(video_id))
    # All offline gates must pass before any measured audio/render work.
    for chapter in (1,2,3):
        subprocess.run(command("pipeline.preflight_documentary_chapter",video_id,chapter,workers,270),check=True)
    if not preflight_only:
        for chapter in (1,2,3):
            subprocess.run(command("pipeline.preview_documentary_chapter",video_id,chapter,workers,reuse=not (chapter==3 and refresh_chapter_three)),check=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video_id")
    parser.add_argument("--workers",type=int)
    parser.add_argument("--preflight-only",action="store_true")
    parser.add_argument("--refresh-chapter-three",action="store_true",help="Regenerate changed Chapter 3 groups from the existing speech cache")
    args=parser.parse_args()
    if args.workers is not None and args.workers<1:
        parser.error("--workers must be positive")
    run(args.video_id,args.workers,preflight_only=args.preflight_only,refresh_chapter_three=args.refresh_chapter_three)


if __name__=="__main__":
    main()

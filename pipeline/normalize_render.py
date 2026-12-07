"""Lossless MP4 timestamp repair for small Manim concatenation rounding errors.

The video frames are never re-encoded, dropped, duplicated or interpolated.
Refuse ambiguous timing, missing frames, wrong dimensions or audio streams.
"""
import argparse
from fractions import Fraction
import json
import os
from pathlib import Path
import subprocess
import tempfile

from pipeline.project import project_dir, read_yaml
from pipeline.render_profiles import add_profile_arguments, load_profile, locate_video


def probe(path, hashes=False):
    cmd = ["ffprobe", "-v", "error", "-show_streams", "-show_packets",
           "-show_entries", "stream=index,codec_type,width,height,time_base,avg_frame_rate,r_frame_rate,nb_frames,duration_ts:packet=stream_index,pts,dts,duration,data_hash",
           "-of", "json"]
    if hashes:
        cmd += ["-show_data_hash", "sha256"]
    return json.loads(subprocess.check_output([*cmd, str(path)]))


def inspect(data, profile, *, exact=False):
    streams = data["streams"]
    if len(streams) != 1 or streams[0]["codec_type"] != "video":
        raise ValueError("Timing normalization requires one video stream and no audio/other streams")
    stream = streams[0]
    if (stream["width"], stream["height"]) != (profile.width, profile.height):
        raise ValueError("Render profile mismatch: incorrect resolution")
    tb = Fraction(stream["time_base"])
    if tb <= 0:
        raise ValueError("Invalid stream time base")
    scale = tb * profile.fps
    packets = data["packets"]
    if not packets:
        raise ValueError("No video packets")
    if stream.get("nb_frames") not in (None, "N/A") and int(stream["nb_frames"]) != len(packets):
        raise ValueError("Frame/packet count mismatch")
    # Manim MP4 contains one video access unit per packet. Require a unique
    # contiguous presentation grid, including when B-frames reorder packets.
    # A quarter frame is a strict upper bound, not a rate tolerance.
    tolerance = Fraction(0) if exact else Fraction(1, 4)
    def frame_index(ticks):
        value = int(ticks) * scale
        target = round(value)
        if abs(value-target) > tolerance:
            raise ValueError(f"Timestamp {value} is too far from the expected {profile.fps}fps grid")
        return target

    pts = [frame_index(p["pts"]) for p in packets]
    dts = [frame_index(p["dts"]) for p in packets]
    if sorted(pts) != list(range(len(packets))):
        raise ValueError("Missing or duplicate presentation frame; refusing timing repair")
    if dts != list(range(dts[0], dts[0]+len(packets))):
        raise ValueError("Non-contiguous decode timestamps; refusing timing repair")
    for p in packets:
        if p.get("duration") not in (None, "N/A"):
            if abs(int(p["duration"])*scale - 1) > tolerance:
                raise ValueError("Unexpected packet duration; refusing timing repair")
        elif exact:
            raise ValueError("Missing exact packet duration")
    # MP4 container/edit-list duration may disagree with the actual contiguous
    # packet grid by up to one frame. Only the pre-remux check permits this;
    # repaired output must have exactly the packet-count duration.
    duration_tolerance = Fraction(0) if exact else Fraction(1)
    discrepancy = abs(int(stream["duration_ts"])*scale - len(packets))
    if discrepancy > duration_tolerance:
        raise ValueError(f"Unexpected total duration ({float(discrepancy):.6f} frames); refusing timing repair")
    if exact:
        profile.validate_stream(stream)
    return pts, dts


def normalize_video(path, profile):
    """Check exact frame timing and repair only safe subframe container drift."""
    path = Path(path)
    original = probe(path)
    indexes = inspect(original, profile)
    try:
        inspect(original, profile, exact=True)
        return False
    except ValueError:
        pass
    # Hash encoded packet payloads before/after stream copy. No image changes.
    original = probe(path, hashes=True)
    indexes = inspect(original, profile)
    hashes = [p["data_hash"] for p in original["packets"]]
    ticks = 512
    timescale = profile.fps * ticks
    expression = (
        f"setts=pts=round(PTS*TB*{profile.fps})*{ticks}:"
        f"dts=round(DTS*TB*{profile.fps})*{ticks}:"
        f"duration={ticks}:time_base=1/{timescale}"
    )
    fd, filename = tempfile.mkstemp(prefix=".retime-", suffix=".mp4", dir=path.parent)
    os.close(fd)
    temporary = Path(filename)
    try:
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y",
                        "-copyts", "-i", str(path), "-map", "0:v:0",
                        "-c:v", "copy", "-bsf:v", expression,
                        "-avoid_negative_ts", "disabled",
                        "-video_track_timescale", str(timescale),
                        "-movie_timescale", str(timescale),
                        str(temporary)], check=True)
        fixed = probe(temporary, hashes=True)
        if inspect(fixed, profile, exact=True) != indexes:
            raise ValueError("Timing repair changed frame ordering")
        if [p["data_hash"] for p in fixed["packets"]] != hashes:
            raise ValueError("Timing repair changed encoded video payloads")
        os.replace(temporary, path)
        print(f"Lossless timestamp repair: {path.name}, {len(hashes)} frames, exactly {profile.fps}fps", flush=True)
        return True
    finally:
        temporary.unlink(missing_ok=True)


def validate_timing(path, profile):
    inspect(probe(path), profile, exact=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video_id")
    parser.add_argument("--scenes", nargs="+", required=True)
    parser.add_argument("--preview", action="store_true")
    add_profile_arguments(parser)
    args = parser.parse_args()
    from pipeline.render import output_lock
    root = project_dir(args.video_id)
    profile = load_profile(args.preview, args.resolution, args.fps)
    registered = {s["id"]: s for s in read_yaml(root / "video.yaml")["scenes"]}
    for sid in args.scenes:
        if sid not in registered:
            raise ValueError(f"Unknown scene: {sid}")
        folder = profile.media_dir(root, sid, args.preview)
        with output_lock(folder):
            path = locate_video(folder, registered[sid]["class"])
            normalize_video(path, profile)
            validate_timing(path, profile)
        print(f"{sid}: exact {profile.width}x{profile.height} at {profile.fps}fps PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

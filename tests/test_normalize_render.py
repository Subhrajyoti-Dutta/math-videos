from copy import deepcopy
from fractions import Fraction
import shutil
import subprocess

import pytest

from pipeline.normalize_render import inspect, normalize_video, probe
from pipeline.render_profiles import RenderProfile


def synthetic():
    return {"streams": [{"codec_type": "video", "width": 960, "height": 540,
                         "time_base": "1/15360", "avg_frame_rate": "30/1",
                         "nb_frames": "3", "duration_ts": 1536}],
            "packets": [{"pts": i*512, "dts": i*512, "duration": 512}
                        for i in range(3)]}


def test_frame_grid_and_failures():
    p = RenderProfile(540, 30)
    data = synthetic()
    inspect(data, p, exact=True)
    data["packets"][1]["pts"] -= 2
    inspect(data, p)
    with pytest.raises(ValueError):
        inspect(data, p, exact=True)
    container_drift = synthetic()
    container_drift["streams"][0]["duration_ts"] -= 300
    inspect(container_drift, p)
    with pytest.raises(ValueError):
        inspect(container_drift, p, exact=True)
    for mutate in (
        lambda d: d["packets"][1].update(pts=0),
        lambda d: d["packets"][1].update(pts=768),
        lambda d: d["packets"][1].update(dts=1024),
        lambda d: d["streams"][0].update(width=1920),
        lambda d: d["streams"].append({"codec_type": "audio"}),
        lambda d: d["streams"][0].update(duration_ts=2560),
    ):
        altered = deepcopy(synthetic())
        mutate(altered)
        with pytest.raises(ValueError):
            inspect(altered, p)


@pytest.mark.parametrize("fps", [30, 60])
@pytest.mark.parametrize("frames", [61, 62])
def test_lossless_remux_real_mp4(tmp_path, fps, frames):
    if not (shutil.which("ffmpeg") and shutil.which("ffprobe")):
        pytest.skip("FFmpeg/ffprobe unavailable")
    source = tmp_path / "source.mp4"
    drift = tmp_path / "drift.mp4"
    scale = 512*fps
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i",
                    f"testsrc2=size=320x180:rate={fps}", "-frames:v", str(frames),
                    "-c:v", "libx264", "-threads", "1",
                    "-video_track_timescale", str(scale), str(source)], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(source),
                    "-map", "0:v:0", "-c:v", "copy",
                    "-bsf:v", "setts=pts=PTS-2*floor(PTS/2048):dts=DTS-2*floor(DTS/2048):duration=DURATION",
                    "-video_track_timescale", str(scale), str(drift)], check=True)
    profile = RenderProfile(180, fps)
    before = probe(drift, hashes=True)
    assert Fraction(before["streams"][0]["avg_frame_rate"]) != fps
    assert normalize_video(drift, profile)
    after = probe(drift, hashes=True)
    assert Fraction(after["streams"][0]["avg_frame_rate"]) == fps
    assert [p["data_hash"] for p in before["packets"]] == [p["data_hash"] for p in after["packets"]]
    assert not normalize_video(drift, profile)

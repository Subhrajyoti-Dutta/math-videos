import json
import pytest
from pipeline.preview_documentary_chapter import recover_latest
from pipeline.chapter_output_layout import create_folders,report_folder
from pipeline.audition_documentary import file_hash


def test_recover_completed_preview_without_render(tmp_path):
    parent=tmp_path/"previews/Chapter_04"
    out=parent/"V7"
    create_folders(out)
    video=out/"Narration_and_Music.mp4"
    video.write_bytes(b"completed video")
    report=report_folder(out)/"Chapter_Report.json"
    report.write_text(json.dumps({"edition":"documentary","chapter":"ch04",
        "status":"rendered_candidate","scenes":[{"ok":True}],
        "review_video":video.name,"review_sha256":file_hash(video)}))
    assert recover_latest(tmp_path,4,"V7")==video
    locator=json.loads((parent/"latest.json").read_text())
    assert locator["folder"]=="V7"
    assert locator["report_sha256"]==file_hash(report)
    video.write_bytes(b"damaged")
    with pytest.raises(ValueError,match="checksum"):
        recover_latest(tmp_path,4,"V7")
    assert json.loads((parent/"latest.json").read_text())==locator

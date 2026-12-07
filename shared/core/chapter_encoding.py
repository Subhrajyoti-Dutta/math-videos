"""Documentary-only encoding QA for Manim CE 0.20.1 Cairo.

Capture actual input frames, not a reconstruction of the anchor. Lossless
H.264 compression preserves converted YUV420 samples; RGB chroma conversion
still occurs. Do not silently use this private API with a different version.
"""
from importlib.metadata import version
from pathlib import Path
import numpy as np
from PIL import Image


class EdgeCapture:
    def __init__(self,total):
        if total<6:
            raise ValueError("Chapter clip too short for edge capture")
        self.total=total
        self.count=0
        self.frames={}
        self.indices=set(range(3)) | set(range(total-3,total))

    def observe(self,frame,num_frames):
        if not isinstance(frame,np.ndarray) or frame.ndim!=3 or frame.shape[2]!=4 or frame.dtype!=np.uint8:
            raise ValueError("Expected Cairo RGBA input frames")
        n=int(num_frames)
        if n!=num_frames or n<=0 or self.count+n>self.total:
            raise ValueError("Invalid input frame count")
        for i in self.indices:
            if self.count<=i<self.count+n:
                self.frames[i]=frame[:,:,:3].copy()
        self.count+=n

    def save(self,folder):
        if self.count!=self.total or set(self.frames)!=self.indices:
            raise ValueError(f"Raw edge capture incomplete: {self.count}/{self.total}")
        for edge,start in (("entry",0),("exit",self.total-3)):
            for i in range(3):
                Image.fromarray(self.frames[start+i]).save(Path(folder)/f"raw_{edge}_{i+1}.png")


def configure_chapter_writer(writer,total):
    if version("manim")!="0.20.1":
        raise RuntimeError("Connected documentary writer requires Manim CE 0.20.1; review encoder adapter before upgrading")
    capture=EdgeCapture(total)
    original_open=writer.open_partial_movie_stream
    original_write=writer.write_frame

    def open_stream(file_path=None):
        # Original method creates the stream and starts a worker that waits
        # on an empty queue. Configure before any frame is sent.
        original_open(file_path=file_path)
        ctx=writer.video_stream.codec_context
        if ctx.name!="libx264" or ctx.pix_fmt!="yuv420p" or ctx.is_open:
            writer.close_partial_movie_stream()
            raise RuntimeError("Unexpected chapter encoder initialization")
        options=dict(ctx.options or {})
        options.pop("crf",None)
        options.update(qp="0",preset="veryfast",bf="0")
        ctx.options=options

    def write_frame(frame_or_renderer,num_frames=1):
        capture.observe(frame_or_renderer,num_frames)
        return original_write(frame_or_renderer,num_frames)

    writer.open_partial_movie_stream=open_stream
    writer.write_frame=write_frame
    return capture

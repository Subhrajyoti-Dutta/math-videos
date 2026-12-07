"""Extract actual frames THROUGH a transition, not just settled boundaries.

Contact sheets aid human review. They do not prove temporal smoothness;
inspect the complete rendered sequence at its intended playback speed too.
"""
from pathlib import Path
import subprocess
from PIL import Image,ImageDraw


def sample_frames(start,end,total):
    if not 0<=start<end<=total:
        raise ValueError("Invalid transition review window")
    return sorted({max(0,start-1),start,
                   *(min(total-1,start+round((end-start)*f)) for f in (.1,.25,.5,.75,.9)),
                   end-1,min(total-1,end)})


def contact_sheet(clip,out,scene_id,window,profile,total):
    frames=sample_frames(window["start_frame"],window["end_frame"],total)
    name=f"{scene_id}_motion_{window['name']}"
    folder=out/name
    folder.mkdir()
    # Decode exact frame indices in one pass. No seek rounding at the boundary.
    select="+".join(f"eq(n\\,{n})" for n in frames)
    subprocess.run(["ffmpeg","-nostdin","-v","error","-i",str(clip),
        "-vf",f"select={select}","-fps_mode","passthrough","-frames:v",str(len(frames)),
        str(folder/"frame_%02d.png")],check=True)
    paths=sorted(folder.glob("frame_*.png"))
    if len(paths)!=len(frames):
        raise ValueError(f"Missing transition review frames: {name}")
    width=min(480,profile.width)
    height=round(width*profile.height/profile.width)
    stride=height+24
    sheet=Image.new("RGB",(width*3,stride*((len(frames)+2)//3)),(16,23,34))
    draw=ImageDraw.Draw(sheet)
    for i,(frame,path) in enumerate(zip(frames,paths)):
        x=(i%3)*width;y=(i//3)*stride
        with Image.open(path) as image:
            sheet.paste(image.convert("RGB").resize((width,height),Image.Resampling.LANCZOS),(x,y))
        draw.text((x+8,y+height+5),f"Frame {frame} | {frame/profile.fps:.3f}s",fill=(243,244,246))
    path=out/(name+".png")
    sheet.save(path)
    return dict(window,sample_frames=frames,contact_sheet=path.name)

"""Isolated listening audition from the documentary's canonical text.

Only d01, d07 and d09–d10. No full-edition synthesis, timing promotion,
production render, or modification of earlier audio. Retain source PCM.
"""
import argparse
import asyncio
from hashlib import sha256
from importlib.metadata import version
import json
from pathlib import Path
import tempfile

from pipeline.project import ROOT, project_dir, read_yaml
from pipeline.validate_documentary import validate
from pipeline.generate_narration import load_settings
from pipeline.preview_pacing import resolve_voice
from pipeline.render import output_lock
from shared.narration.cache import SAMPLE_RATE, cached_segment, fingerprint, write_json
from shared.narration.edge_provider import synthesize
from shared.narration.pacing import build_version

SAMPLES = (
    ("01_opening", ("d01",)),
    ("02_basel_to_zeta", ("d07",)),
    ("03_euler_bridge", ("d09", "d10")),
)


def groups_for(beats, minimum_boundary_gap=.60):
    """Split only at intentional sentence-end holds or between complete beats.

    Paragraphs without an authored hold stay in a continuous synthesis request.
    The exact wording survives; only surrounding whitespace is removed.
    """
    groups, targets = [], []
    for beat in beats:
        text = beat["narration"]
        cuts = {}
        for shot in beat["shots"]:
            hold = shot["hold_after_seconds"]
            if not hold:
                continue
            start = text.index(shot["cue"])
            phrase = shot["pause_after"]
            end = text.index(phrase, start) + len(phrase)
            if end in cuts:
                raise ValueError(f"Duplicate pause boundary: {beat['id']}")
            cuts[end] = (float(hold), shot["visual"])
        if len(text) not in cuts:
            cuts[len(text)] = (minimum_boundary_gap, "Complete thought")
        start = 0
        for end, (target, intent) in sorted(cuts.items()):
            chunk = text[start:end].strip()
            if not chunk:
                raise ValueError(f"Empty thought group: {beat['id']}")
            groups.append({"text":chunk,"visual_intent":intent,"beat_id":beat["id"]})
            targets.append(target)
            start = end
        if " ".join(" ".join(g["text"].split()) for g in groups if g["beat_id"] == beat["id"]) != " ".join(text.split()):
            raise ValueError(f"Audition wording mismatch: {beat['id']}")
    return groups, targets


def file_hash(path):
    h = sha256()
    with path.open("rb") as stream:
        while chunk := stream.read(1024 * 1024):
            h.update(chunk)
    return h.hexdigest()


async def audition(root, settings, provider_version, *, provider=synthesize):
    summary = validate(root)
    edition = root / "editions/documentary"
    beats = {b["id"]: b for path in sorted((edition / "chapters").glob("ch*.json"))
             for b in json.loads(path.read_text())["beats"]}
    parent = root / "audio/documentary_auditions"
    parent.mkdir(parents=True, exist_ok=True)
    identity = {"edition":"documentary", "scope":"listening_audition_only",
                "script_sha256":file_hash(edition / "script.md"),
                "chapter_hash":fingerprint(beats),
                "voice":settings["voice"],"rate":settings["rate"],"pitch":settings["pitch"],
                "volume":settings["volume"],"provider_version":provider_version}
    records = []
    with output_lock(parent):
        out = Path(tempfile.mkdtemp(prefix="review-",dir=parent))
        for name, ids in SAMPLES:
            selected = [beats[bid] for bid in ids]
            groups, targets = groups_for(selected)
            cached = []
            cache_rows = []
            print(f"\n{name}: {' + '.join(ids)}; {len(groups)} connected thought groups",flush=True)
            for i, group in enumerate(groups,1):
                key, path, _, saved, hit = await cached_segment(
                    group["text"],settings,parent/".cache",provider_version,provider)
                cached.append((path,saved))
                cache_rows.append({"beat_id":group["beat_id"],"key":key,"cached":hit})
                print(f"  {i}/{len(groups)}: {'cached' if hit else 'generated'}",flush=True)
            # Same decoded speech for both versions; only added silence differs.
            natural = out / f"{name}_natural.wav"
            paced = out / f"{name}_planned.wav"
            n = build_version(groups,cached,[0.0]*len(groups),natural)
            p = build_version(groups,cached,targets,paced)
            for result in (n,p):
                for entry,group,target in zip(result["groups"],groups,targets):
                    entry["beat_id"] = group["beat_id"]
                    entry["planned_gap_after_seconds"] = target
            text_path = out / f"{name}.txt"
            text_path.write_text("\n\n".join(b["narration"] for b in selected)+"\n",encoding="utf-8")
            records.append({"id":name,"beats":list(ids),"words":sum(len(b["narration"].split()) for b in selected),
                            "cache":cache_rows,"natural_file":natural.name,"planned_file":paced.name,
                            "natural_sha256":file_hash(natural),"planned_sha256":file_hash(paced),
                            "natural":n,"planned":p,"text_file":text_path.name,
                            "shot_directions":{b["id"]:b["shots"] for b in selected}})
            print(f"  Natural: {n['duration_seconds']:.2f}s | Planned: {p['duration_seconds']:.2f}s "
                  f"| Added silence: {p['inserted_silence_seconds']:.2f}s",flush=True)
        for variant in ("natural","planned"):
            (out/f"{variant}.m3u").write_text("#EXTM3U\n"+"\n".join(r[f"{variant}_file"] for r in records)+"\n",encoding="utf-8")
        report = {"identity":identity,"documentary_words":summary["words"],
                  "sample_words":sum(r["words"] for r in records),"samples":records,
                  "limitations":"Voice-only listening samples, not finished audiovisual work. Planned silence is for unseen demonstrations. Natural is the same segmented provider PCM with no inserted silence, not a single uninterrupted provider request. Word boundaries are estimates, not forced alignment. No full synthesis or approval."}
        write_json(out/"report.json",report)
        write_json(parent/"latest.json",{"folder":out.name,"report_sha256":file_hash(out/"report.json")})
    print(f"\nListening audition: {out}")
    print(f"Natural playlist: {out/'natural.m3u'}")
    print(f"Planned-pause playlist: {out/'planned.m3u'}")
    print("Listen to the natural version first; long planned pauses represent visual demonstrations not yet rendered.")
    print("No full narration generated. Previous editions untouched.")
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video_id")
    parser.add_argument("--voice",help="Exact previously approved Andrew voice")
    args = parser.parse_args()
    root = project_dir(args.video_id)
    config = read_yaml(ROOT/"config/pacing.yaml")
    voice = resolve_voice(root,config,args.voice)
    settings = dict(load_settings(),voice=voice,pitch=config["pitch"],rate=config["rate"],volume=config["volume"])
    asyncio.run(audition(root,settings,version("edge-tts")))


if __name__ == "__main__":
    main()

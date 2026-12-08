"""Isolated listening audition from the documentary's canonical text.

Only d01, d07 and d09–d10. No full-edition synthesis, timing promotion,
production render, or modification of earlier audio. Retain source PCM.
"""
import argparse
import asyncio
from hashlib import sha256
from importlib.metadata import version
import json
import re
from pathlib import Path
from pipeline.output_versions import new_version, is_version_name

from pipeline.project import ROOT, project_dir, read_yaml, edition_dir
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


# Only the documentary audition uses this policy. Earlier editions' settings
# and identity-bearing config remain unchanged.
PAUSE_POLICY = {
    "revision": 2,
    "paragraph_seconds": 1.10,
    "question_seconds": 1.50,
    "concept_seconds": 1.40,
    "beat_seconds": 1.60,
    "listening_visual_max_seconds": 2.50,
}
CONCEPT_ENDINGS = {
    "d01": ("Yet these waves know something about the number thirteen.",),
    "d07": ("If we put s equal to two, we recover the Basel problem we have just seen.",),
    "d09": ("The one in each row is important: it means we can choose not to use that prime.",),
    "d10": ("On one side we have a sum over all integers. On the other we have a product of sums built from primes.",),
}


def groups_for(beats, minimum_boundary_gap=PAUSE_POLICY["beat_seconds"], *, concept_endings=CONCEPT_ENDINGS):
    """Split at complete paragraph/selected concept endings and authored holds.

    Return the full visual-gap targets; balanced listening targets are derived
    separately. No splits inside lists, clauses, or mathematical expressions.
    """
    groups, targets = [], []
    for beat in beats:
        text = beat["narration"]
        cuts = {}
        def add_cut(end, target, intent, kind):
            if end <= 0 or text[end-1] not in ".!?":
                raise ValueError(f"Pause must follow complete sentence: {beat['id']}")
            cuts[end] = (target, intent, kind)

        for match in re.finditer(r"\n\s*\n", text):
            end = match.start()
            while end > 0 and text[end-1].isspace():
                end -= 1
            target = PAUSE_POLICY["question_seconds"] if text[end-1] == "?" else PAUSE_POLICY["paragraph_seconds"]
            add_cut(end,target,"Allow the previous thought to settle","paragraph")
        for phrase in concept_endings.get(beat["id"], ()):
            if text.count(phrase) != 1:
                raise ValueError(f"Missing/ambiguous concept ending: {beat['id']}")
            end = text.index(phrase)+len(phrase)
            if end not in cuts:
                add_cut(end,PAUSE_POLICY["concept_seconds"],"Allow the key connection to settle","concept")
        add_cut(len(text),minimum_boundary_gap,"Complete narrative beat","beat")

        visual_ends = set()
        for shot in beat["shots"]:
            hold = shot["hold_after_seconds"]
            if not hold:
                continue
            start = text.index(shot["cue"])
            phrase = shot["pause_after"]
            end = text.index(phrase,start)+len(phrase)
            if end in visual_ends:
                raise ValueError(f"Duplicate pause boundary: {beat['id']}")
            visual_ends.add(end)
            # Authored demonstration budgets take precedence over a short
            # paragraph pause, rather than adding the two gaps together.
            add_cut(end,float(hold),shot["visual"],"visual")
        start = 0
        for end,(target,intent,kind) in sorted(cuts.items()):
            chunk = text[start:end].strip()
            if not chunk:
                raise ValueError(f"Empty thought group: {beat['id']}")
            groups.append({"text":chunk,"visual_intent":intent,"beat_id":beat["id"],"pause_kind":kind})
            targets.append(target)
            start=end
        if " ".join(" ".join(g["text"].split()) for g in groups if g["beat_id"]==beat["id"]) != " ".join(text.split()):
            raise ValueError(f"Audition wording mismatch: {beat['id']}")
    return groups,targets


def listening_targets(groups, targets):
    """Short listening-review gaps; never truncate actual provider PCM.

    Full authored visual holds remain available in the planned variant.
    These are minimum word-boundary gaps, not extra silence durations.
    """
    if len(groups) != len(targets):
        raise ValueError("Missing gap targets")
    return [min(t,PAUSE_POLICY["listening_visual_max_seconds"]) if g["pause_kind"]=="visual" else t
            for g,t in zip(groups,targets)]


def file_hash(path):
    h = sha256()
    with path.open("rb") as stream:
        while chunk := stream.read(1024 * 1024):
            h.update(chunk)
    return h.hexdigest()


async def audition(root, settings, provider_version, *, provider=synthesize):
    summary = validate(root)
    edition = edition_dir(root,"documentary")
    beats = {b["id"]: b for path in sorted((edition / "chapters").glob("ch*.json"))
             for b in json.loads(path.read_text())["beats"]}
    parent = root / "audio/documentary_auditions"
    parent.mkdir(parents=True, exist_ok=True)
    identity = {"edition":"documentary", "scope":"listening_audition_only",
                "script_sha256":file_hash(edition / "script.md"),
                "chapter_hash":fingerprint(beats),"pause_policy":PAUSE_POLICY,
                "concept_endings_hash":fingerprint(CONCEPT_ENDINGS),
                "voice":settings["voice"],"rate":settings["rate"],"pitch":settings["pitch"],
                "volume":settings["volume"],"provider_version":provider_version}
    records = []
    with output_lock(parent):
        out = new_version(parent)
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
            # All three variants use identical decoded speech for this revision.
            natural = out / f"{name}_natural.wav"
            balanced = out / f"{name}_balanced.wav"
            paced = out / f"{name}_planned.wav"
            short_targets = listening_targets(groups,targets)
            n = build_version(groups,cached,[0.0]*len(groups),natural)
            b = build_version(groups,cached,short_targets,balanced)
            p = build_version(groups,cached,targets,paced)
            for result,variant_targets in ((n,[0.0]*len(groups)),(b,short_targets),(p,targets)):
                for entry,group,target,full in zip(result["groups"],groups,variant_targets,targets):
                    entry["beat_id"] = group["beat_id"]
                    entry["pause_kind"] = group["pause_kind"]
                    entry["target_gap_after_seconds"] = target
                    entry["planned_gap_after_seconds"] = full
            text_path = out / f"{name}.txt"
            text_path.write_text("\n\n".join(b["narration"] for b in selected)+"\n",encoding="utf-8")
            records.append({"id":name,"beats":list(ids),"words":sum(len(b["narration"].split()) for b in selected),
                            "cache":cache_rows,"natural_file":natural.name,"balanced_file":balanced.name,"planned_file":paced.name,
                            "natural_sha256":file_hash(natural),"balanced_sha256":file_hash(balanced),"planned_sha256":file_hash(paced),
                            "natural":n,"balanced":b,"planned":p,"text_file":text_path.name,
                            "shot_directions":{b["id"]:b["shots"] for b in selected}})
            print(f"  Natural: {n['duration_seconds']:.2f}s | Balanced: {b['duration_seconds']:.2f}s "
                  f"| Planned: {p['duration_seconds']:.2f}s",flush=True)
            print(f"  Added silence: balanced {b['inserted_silence_seconds']:.2f}s; planned {p['inserted_silence_seconds']:.2f}s",flush=True)
        for variant in ("natural","balanced","planned"):
            (out/f"{variant}.m3u").write_text("#EXTM3U\n"+"\n".join(r[f"{variant}_file"] for r in records)+"\n",encoding="utf-8")
        report = {"identity":identity,"documentary_words":summary["words"],
                  "sample_words":sum(r["words"] for r in records),"samples":records,
                  "limitations":"Voice-only listening samples, not finished audiovisual work. Balanced caps authored listening-only gap targets at 2.5s, while planned preserves full visual budgets. Natural is the same newly segmented provider PCM with no inserted silence, not a single uninterrupted provider request. Compared with revision 1, revised synthesis boundaries may change provider prosody despite unchanged voice settings. Word boundaries are estimates, not forced alignment. No full synthesis or approval."}
        write_json(out/"report.json",report)
        write_json(parent/"latest.json",{"folder":out.name,"report_sha256":file_hash(out/"report.json")})
    print(f"\nListening audition: {out}")
    print(f"Balanced playlist: {out/'balanced.m3u'}")
    print(f"Natural playlist: {out/'natural.m3u'}")
    print(f"Planned-pause playlist: {out/'planned.m3u'}")
    print("Listen to the balanced version first. Planned retains full demonstration holds; natural has no inserted silence.")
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

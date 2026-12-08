"""Validate narration-aligned storyboard timing and source coverage (offline).

From repository root: python -m pipeline.validate_storyboard 001
Standalone: python validate_storyboard.py 001 --storyboard storyboard.yaml --timestamps timestamps.json
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys
import yaml


def ms(value):
    return round(float(value) * 1000)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def norm(value):
    return re.sub(r'[^a-z0-9]+', ' ', value.lower()).strip()


def valid_cue(segment, cue):
    target = norm(cue['phrase'])
    words = segment['words']
    for i, word in enumerate(words):
        if ms(word['start']) != ms(cue['source_seconds']):
            continue
        phrase = ''
        for next_word in words[i:i + 12]:
            phrase = (phrase + ' ' + norm(next_word['word'])).strip()
            if phrase == target:
                return True
            if not target.startswith(phrase):
                break
        if target in norm(word['word']).split():
            return True
    return False


def validate_transitions(board, plan):
    """Check planned handoffs; no rendered-frame claim."""
    scenes = board['scenes']
    transitions = plan['transitions']
    require(plan['version'] == 3, 'Unexpected transition plan version.')
    require(len(transitions) == len(scenes) - 1, 'Transition count must match scene boundaries.')
    seen = set()
    reserved = heroes = 0
    for i, t in enumerate(transitions):
        a, b = scenes[i:i+2]
        label = t['id']
        require(label not in seen, 'Duplicate transition ID.')
        seen.add(label)
        require((t['from_scene'], t['to_scene']) == (a['id'], b['id']), f'{label}: nonadjacent transition.')
        require(t['anchor'] == a['choreography']['exit_anchor'] == b['choreography']['entry_anchor'], f'{label}: transition anchor mismatch.')
        start, end, boundary = (ms(t[k]) for k in ('start', 'motion_end', 'boundary'))
        require(boundary == ms(a['video_end']) == ms(b['video_start']), f'{label}: incorrect boundary.')
        require(ms(a['pause_start']) <= start < end < boundary, f'{label}: transition outside outgoing pause.')
        require(boundary-end >= 90, f'{label}: missing settle interval.')
        require(t['status'] == 'planned', f'{label}: unexpected transition status.')
        require(t['priority'] in ('hero', 'standard'), f'{label}: unknown transition priority.')
        heroes += t['priority'] == 'hero'
        reserved += boundary-start
        for key in ('title', 'outgoing', 'incoming', 'guard'):
            require(isinstance(t[key], str) and bool(t[key].strip()), f'{label}: missing {key}.')
        o = t['object']
        x, y = o['center']
        w, h = o['max_size']
        require(w > 0 and h > 0 and x-w/2 >= .05-1e-8 and x+w/2 <= .95+1e-8 and y-h/2 >= .05-1e-8 and y+h/2 <= .95+1e-8, f'{label}: anchor object outside safe area.')
        require(bool(o['id'].strip()) and bool(o['description'].strip()), f'{label}: empty anchor object.')
    require(reserved <= ms(board['added_visual_seconds']), 'Transition reservation exceeds pause budget.')
    print(f'Transitions PASS: {len(transitions)} handoffs, {heroes} hero transitions, {reserved/1000:.3f}s reserved inside existing pauses.')
    print('Layout and timing checked; actual continuity requires rendered paired clips.')


def validate_transition_file(board, root):
    if board.get('visual_revision', 0) >= 3:
        require(board.get('transition_plan') == 'transitions.json', 'Missing transition plan reference.')
        plan = json.loads((root / 'transitions.json').read_text(encoding='utf-8'))
        validate_transitions(board, plan)


def validate_choreography(board):
    """Check revised visual planning without requiring local audio or rendering."""
    if board.get('visual_revision', 0) < 2:
        return
    previous = 'opening_dark_canvas'
    shot_count = 0
    for scene in board['scenes']:
        label = scene['id']
        plan = scene['choreography']
        require(plan['entry_anchor'] == previous, f'{label}: discontinuous entry anchor.')
        for key in ('entry_anchor', 'exit_anchor', 'viewer_question', 'pause_action', 'visual_acceptance'):
            require(isinstance(plan[key], str) and bool(plan[key].strip()), f'{label}: missing {key}.')
        require(scene['visual_pause'] == plan['pause_action'], f'{label}: conflicting pause directions.')
        beats = scene['beats']
        by_id = {b['segment_id']: b for b in beats}
        seen = []
        for shot in plan['shots']:
            ids = shot['segments']
            require(bool(ids) and all(i in by_id for i in ids), f'{label}: invalid shot beat IDs.')
            require(bool(shot['action'].strip()), f'{label}: empty shot action.')
            require(ms(shot['start']) == ms(by_id[ids[0]]['video_start']), f'{label}: shot start not aligned.')
            require(ms(shot['end']) == ms(by_id[ids[-1]]['video_end']), f'{label}: shot end not aligned.')
            require(ms(scene['video_start']) <= ms(shot['start']) < ms(shot['end']) <= ms(scene['pause_start']), f'{label}: shot outside narrated interval.')
            seen.extend(ids)
            shot_count += 1
        require(seen == [b['segment_id'] for b in beats], f'{label}: choreography coverage missing, duplicated or reordered.')
        previous = plan['exit_anchor']
    require(previous == 'end_credits', 'Final anchor must be end_credits.')
    print(f'Choreography PASS: {len(board["scenes"])} scenes, {shot_count} shot windows, continuous named anchors.')


def validate(storyboard_path, timestamp_path, source_path=None):
    board = yaml.safe_load(storyboard_path.read_text(encoding='utf-8'))
    validate_choreography(board)
    validate_transition_file(board, storyboard_path.parent)
    raw = timestamp_path.read_bytes()
    timestamps = json.loads(raw)
    require(board['script_hash'] == timestamps['script_hash'], 'Script hash mismatch: regenerate the storyboard for the current narration.')
    require(board['settings_hash'] == timestamps['settings_hash'], 'Narration settings hash mismatch.')
    require(board['timestamp_file_sha256'] == hashlib.sha256(raw).hexdigest(), 'Timestamp file bytes changed; verify alignment before updating the hash.')
    require(timestamps['status'] == 'generated' and timestamps['scope'] == 'full', 'Expected full generated narration.')
    source_segments = [s for c in timestamps['chapters'] for s in c['segments']]
    require(source_segments == timestamps['segments'], 'Chapter and global segment records differ.')
    by_id = {s['id']: s for s in source_segments}
    require(len(by_id) == len(source_segments), 'Duplicate source segment IDs.')
    source_ids = None
    if source_path and source_path.exists():
        source_ids = {s['id'] for s in yaml.safe_load(source_path.read_text(encoding='utf-8'))['sources']}
    source_end = final_end = pause_total = cues = 0
    seen = []
    scenes = board['scenes']
    require(len({s['id'] for s in scenes}) == len(scenes), 'Duplicate scene IDs.')
    require('s00' not in {s['id'] for s in scenes}, 'Smoke test must not be in final storyboard.')
    for scene in scenes:
        label = scene['id']
        a, b = ms(scene['audio_start']), ms(scene['audio_end'])
        v, w = ms(scene['video_start']), ms(scene['video_end'])
        pause = ms(scene['extra_pause_seconds'])
        require(a == source_end and v == final_end, f'{label}: gap or overlap in source/final timeline.')
        require(b > a and w > v and pause >= 0, f'{label}: invalid interval.')
        require(w-v == b-a+pause == ms(scene['duration_seconds']), f'{label}: duration mismatch.')
        require(ms(scene['pause_start']) == v+b-a, f'{label}: pause must follow source audio.')
        require(scene['beats'] and scene['qa'] and scene['visual_pause'], f'{label}: missing beat, QA or pause plan.')
        require(all(c in board['reusable_components'] for c in scene['components']), f'{label}: unknown component.')
        if source_ids is not None:
            require(set(scene['sources']) <= source_ids, f'{label}: unknown source ID.')
        last_beat_end = a
        for beat in scene['beats']:
            seg_id = beat['segment_id']
            require(seg_id in by_id, f'{label}: unknown narration segment {seg_id}.')
            seg = by_id[seg_id]
            x, y = ms(seg['start']), ms(seg['start']) + ms(seg['duration'])
            require(seg_id.startswith(scene['chapter_id']+'_'), f'{label}: incorrect chapter.')
            require(a <= last_beat_end <= x < y <= b, f'{seg_id}: source interval outside scene or overlap.')
            require((ms(beat['source_start']), ms(beat['source_end'])) == (x,y), f'{seg_id}: source timestamp mismatch.')
            require((ms(beat['video_start']), ms(beat['video_end'])) == (v+x-a,v+y-a), f'{seg_id}: final timestamp mismatch.')
            require(beat['narration'] == seg['text'], f'{seg_id}: narration text changed.')
            require(ms(beat['first_word_video']) == v+ms(seg['words'][0]['start'])-a, f'{seg_id}: first-word cue mismatch.')
            require(bool(beat['visual'].strip()), f'{seg_id}: missing visual direction.')
            for cue in beat['cues']:
                c = ms(cue['source_seconds'])
                require(x <= c < y and valid_cue(seg, cue), f'{seg_id}: word cue is not grounded: {cue["phrase"]}')
                require(ms(cue['video_seconds']) == v+c-a, f'{seg_id}: mapped word cue mismatch.')
                cues += 1
            seen.append(seg_id)
            last_beat_end = y
        require(ms(scene['beats'][0]['source_start']) == a, f'{label}: first beat does not start source scene.')
        source_end, final_end = b, w
        pause_total += pause
    require(seen == [s['id'] for s in source_segments], 'Narration coverage missing, duplicated, or reordered.')
    require(source_end == ms(timestamps['duration_seconds']) == ms(board['narration_seconds']), 'Full source duration mismatch.')
    require(final_end == ms(board['target_duration_seconds']), 'Final duration mismatch.')
    require(pause_total == final_end-source_end == ms(board['added_visual_seconds']), 'Pause total mismatch.')
    require(sum(s['estimated_seconds'] for s in scenes) == board['target_duration_seconds'], 'Legacy integer duration sum mismatch.')
    require([c['id'] for c in board['chapters']] == [c['id'] for c in timestamps['chapters']], 'Chapter sequence mismatch.')
    require([s['chapter_id'] for s in scenes] == sorted(s['chapter_id'] for s in scenes), 'Chapters out of order.')
    for chapter in board['chapters']:
        ss = [s for s in scenes if s['chapter_id'] == chapter['id']]
        require(ss and len(ss) == chapter['scenes'], f'{chapter["id"]}: scene count mismatch.')
        require(ms(chapter['video_start']) == ms(ss[0]['video_start']) and ms(chapter['video_end']) == ms(ss[-1]['video_end']), 'Chapter boundaries mismatch.')
        require(ms(chapter['duration_seconds']) == ms(ss[-1]['video_end'])-ms(ss[0]['video_start']), 'Chapter duration mismatch.')
        require(ms(chapter['audio_seconds']) == ms(ss[-1]['audio_end'])-ms(ss[0]['audio_start']), 'Chapter audio duration mismatch.')
        require(ms(chapter['extra_pause_seconds']) == sum(ms(s['extra_pause_seconds']) for s in ss), 'Chapter pause mismatch.')
    print(f'Storyboard PASS: {len(scenes)} scenes, {len(seen)} narration beats, {cues} word cues.')
    print(f'Source {source_end/1000:.3f}s + extra {pause_total/1000:.3f}s = final {final_end/1000:.3f}s.')
    print('Structural/timing validation only; mathematical, auditory and visual QA remain required.')
    if source_ids is None:
        print('Source ID cross-check skipped: source register not supplied.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('video_id')
    parser.add_argument('--storyboard', type=Path)
    parser.add_argument('--timestamps', type=Path)
    parser.add_argument('--sources', type=Path)
    args = parser.parse_args()
    matches = sorted(Path('videos').glob(f'{args.video_id}_*'))
    root = matches[0] if len(matches) == 1 else None
    if (args.storyboard is None or args.timestamps is None) and root is None:
        parser.error('Run from repository root or provide --storyboard and --timestamps.')
    # Explicit file arguments retain standalone behavior. Resolve defaults
    # from the archived edition and shared source register when present.
    legacy=(root/"archive/Legacy_Edition" if (root/"archive/Legacy_Edition").is_dir() else
            root/"editions/legacy" if (root/"editions/legacy").is_dir() else root) if root else None
    evidence=root/"research" if root and (root/"research").is_dir() else root
    try:
        validate(args.storyboard or legacy/'storyboard.yaml', args.timestamps or root/'audio'/'timestamps.json', args.sources or (evidence/'sources.yaml' if evidence else None))
    except (ValueError, KeyError, OSError, TypeError) as exc:
        print(f'Storyboard FAIL: {exc}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())

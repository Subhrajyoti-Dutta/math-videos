# Previews

Generated low-resolution previews stay local.


### Owner Preference: Clean Production Folders (2026-12-08)

Keep the active review area intuitive: `previews/Chapter_01/V1`, `Chapter_02/V1`, `Chapter_03/V1`, and so on. Only active chapter output categories belong at this level. Superseded compact and exploratory documentary prototypes belong in `previews/Archive/Compact_Prototypes` and `previews/Archive/Documentary_Prototypes`; scene calibration and smoke-test previews belong in `qa/generated/Scene_Previews`. Runs without completion reports that are not the current latest target are retained in the corresponding `Incomplete_Runs/Vn` directory; never reuse an archived version number. Successful versions remain available, with descriptive media names. Preserve stable scene IDs, technical reports and provenance. Do not delete unknown local folders, required legacy inputs, audio, or caches merely to tidy the Explorer. The tracked legacy root script, storyboard, timing and source manifests still serve older validators; a future structural source migration requires updating every consumer before moving those files. Run `python -m pipeline.organize_previews 001` to inspect moves and then `python -m pipeline.organize_previews 001 --apply` with all renders stopped. No media regeneration or deletion. Existing known report paths and latest-report hashes are updated, but archived external references in old logs may still show the original paths. New outputs use the organized names when the legacy category is absent.

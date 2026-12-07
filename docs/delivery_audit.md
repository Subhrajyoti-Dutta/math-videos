# Full narration delivery audit

Run `python -m pipeline.audit_delivery 001 --clips` from the repository root before and after regeneration. By default uses the current compact bundle locator. Use `--bundle PATH` to audit an archived bundle regardless of source revision, or `--metadata-only` without audio. Verifies the waveform PCM checksum, records word-gap candidates and actual quiet RMS windows, and optionally exports flagged full thought groups. Reports are written under each bundle's ignored delivery_audit/ folder. Compare reports and listen; punctuation-aware thresholds are heuristics, not an automatic acceptance gate. Never trim silence based only on approximate provider offsets.

For the targeted delivery revision, use the existing cached compact synthesis and validate_all compact-audio / compact-timing stages; do not force regeneration or use the legacy narration. Review the resulting runtime and visual holds before rendering. Keep the approved -8% rate, -5Hz pitch and actual Andrew ShortName.


## Repository-local storage (owner requirement, 2026-12-07)

Keep every project-specific output, including temporary exports, upload ZIPs, reports, media and scratch work, inside the math-videos repository checkout. Never direct project outputs to ~/Downloads, ~/Desktop or other external user folders. Use the existing ignored audio/, previews/, renders/, .cache/ and qa/generated/ locations for their intended purposes; use root .tmp/ for disposable archives and scratch files. Create it with mkdir -p .tmp when necessary. The root /.tmp/ is Git-ignored; never commit its contents. Do not move or delete existing user files without permission.

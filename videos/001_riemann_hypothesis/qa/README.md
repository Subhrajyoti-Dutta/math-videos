# QA log

## Infrastructure validation — 2026-12-07

Source baseline: 4521b6622adaf58eb2032ec4da6b1aad94c20cb1. Local test snapshot: 17 relevant files verified against GitHub blob SHA-1 hashes.

- Python 3.13.5, pytest 9.0.2, PyYAML 6.0.3.
- `python -m pytest -q tests`: 5 passed (0.09 s).
- `python -m pipeline.validate`: project 001 valid, one registered scene.
- Python compilation of snapshot files: passed.
- FFmpeg and LaTeX executables available.
- `python -m pipeline.render 001 --scene s00 --preview`: blocked by missing Manim (No module named manim). Network access unavailable in local environment.

GitHub Actions runtime workflow added in commit e8aa1287242e1016b40215ffa4aec4f0926160db. [Run 47719750318](https://github.com/Subhrajyoti-Dutta/math-videos/actions/runs/47719750318) was in progress at the time of this log; system dependencies installed successfully. It tests and renders the smoke scene and extracts frames.

No rendered frames have been visually inspected yet. Do not mark the preview or final video QA as passed until a real render is available and reviewed. Script, timing and full mathematical validation remain pending.

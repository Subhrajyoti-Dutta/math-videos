# Video 001 | The Riemann Hypothesis

## Active production

| What you need | Location |
| --- | --- |
| Current narration | [documentary/script.md](documentary/script.md) |
| Current storyboard | [documentary/storyboard.md](documentary/storyboard.md) |
| Chapter review videos | previews/Chapter_XX/Vn/Narration_and_Music.mp4 |
| Research and source register | [research/](research/) |
| Animation source | scenes/documentary/ |
| Audio and cached speech | audio/ |
| Technical validation | qa/generated/ |
| Production-quality output | renders/ |
| Historical editions and experiments | archive/ |

The three playable videos are visible at the top of each Vn folder. Supporting audio, scene files and reports are under Production_Files. Numbered versions are never overwritten; latest.json locates the last completed run.

## Organize existing local outputs

Stop render processes, then run from the repository root:

```bash
python -m pipeline.organize_previews 001
python -m pipeline.organize_previews 001 --apply
```

The first command is a dry run. Existing audio and video bytes are retained. The source relocation itself is handled by git pull.

## Active workflow

```bash
python -m pipeline.validate_all 001
python -m pipeline.review_documentary_batch 001
```

The first command checks the project and active edition; the second runs offline preflights and renders narrated chapter previews from validated audio. It is not necessary to run either rendering or synthesis just to rename files. Historical validators are retained for compatibility.

"""Read only explicitly marked spoken passages; reject ambiguous scripts."""
from dataclasses import dataclass
import re

START = "<!-- narration:start -->"
END = "<!-- narration:end -->"
CHAPTER = re.compile(r"^Chapter ID:\s*\x60(ch\d{2,})\x60(?:\s*\||\s*$)")


@dataclass(frozen=True)
class Chapter:
    id: str
    paragraphs: tuple[str, ...]


def parse_script(text: str) -> list[Chapter]:
    result = []
    current = None
    lines = None
    for line in text.splitlines():
        stripped = line.strip()
        if stripped == START:
            if current is None or lines is not None:
                raise ValueError("Narration start requires a chapter ID and no open block")
            lines = []
        elif stripped == END:
            if lines is None:
                raise ValueError("Unexpected narration end marker")
            paragraphs = tuple(
                " ".join(p.split())
                for p in re.split(r"\n\s*\n", "\n".join(lines))
                if p.strip()
            )
            if not paragraphs:
                raise ValueError(f"{current}: empty narration")
            if any(c.id == current for c in result):
                raise ValueError(f"Duplicate narration chapter: {current}")
            result.append(Chapter(current, paragraphs))
            current, lines = None, None
        elif lines is not None:
            if stripped.startswith("#") or "<!--" in stripped:
                raise ValueError("Headings or comments are not allowed inside narration")
            lines.append(line)
        else:
            match = CHAPTER.match(stripped)
            if match:
                if current is not None:
                    raise ValueError(f"{current}: missing narration block")
                current = match.group(1)
    if current is not None or lines is not None:
        raise ValueError("Unclosed chapter or narration block")
    if not result:
        raise ValueError("No narration blocks found; draft script first")
    return result

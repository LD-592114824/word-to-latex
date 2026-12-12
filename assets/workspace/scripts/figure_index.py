"""Extract and validate the main titles used in the Chinese figure index."""

import re
from pathlib import Path


REFERENCE_NUMBER = re.compile(
    r"[\[［【]\s*[1-9]\d*(?:\s*[,，、;；\-－–—~～]\s*[1-9]\d*)*\s*[\]］】]"
)
CITATION_COMMAND = re.compile(r"\\[A-Za-z]*cite[A-Za-z]*\b", re.IGNORECASE)
PANEL_MARKER = re.compile(r"(?<![A-Za-z0-9_])[（(]\s*[A-Za-z]\s*[)）]")
FIGURE_ENTRY = re.compile(r"^\s*\\contentsline\s*\{(figure|subfigure)\}")


def main_figure_title(caption: str) -> str:
    """Derive a list title from a caption with optional Word reference numbers."""
    title = REFERENCE_NUMBER.sub("", caption)
    title = PANEL_MARKER.split(title, maxsplit=1)[0]
    title = re.sub(r" {2,}", " ", title).strip().rstrip("：:，,。．.；;、").rstrip()
    if not title:
        raise ValueError("A figure with a panel caption needs a Chinese main title for the figure index.")
    return title


def figure_index_issues(path: Path) -> list[str]:
    if not path.is_file():
        return []
    issues = []
    for number, line in enumerate(path.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
        match = FIGURE_ENTRY.match(line)
        if match and (match[1] == "subfigure" or PANEL_MARKER.search(line)
                      or REFERENCE_NUMBER.search(line) or CITATION_COMMAND.search(line)):
            issues.append(f"{path.name}:{number} must contain only the figure number and Chinese main title.")
    return issues

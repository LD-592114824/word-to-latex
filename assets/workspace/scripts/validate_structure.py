from __future__ import annotations

import json
import re
import sys
from pathlib import Path


def validate(root):
    root = Path(root)
    manifest = json.loads(
        (root / "build/document_manifest.json").read_text(encoding="utf-8")
    )
    project = root / "output/project"
    chapter_paths = sorted((project / "contents").glob("chapter*.tex"))
    chapter_texts = {
        path: path.read_text(encoding="utf-8", errors="ignore")
        for path in chapter_paths
    }
    texts = "\n".join(chapter_texts.values())

    result = {
        "chapters": {
            "word": manifest["structure"]["chapters"],
            "latex": len(re.findall(r"\\chapter\{", texts)),
        },
        "tables": {
            "word": manifest["objects"]["tables"],
            "latex": len(re.findall(r"\\begin\{cqu(?:long)?table", texts)),
        },
        "figures": {
            "word": manifest["objects"]["figures"],
            "latex": len(re.findall(r"\\includegraphics", texts)),
        },
        "citations": {
            "word": manifest["references"]["in_text_citations"],
            "latex": sum(
                len(keys.split(","))
                for keys in re.findall(r"\\cite\{([^}]*)\}", texts)
            ),
        },
    }
    result["warnings"] = [
        key
        for key, value in result.items()
        if isinstance(value, dict) and value["word"] != value["latex"]
    ]

    blank_before_equations = []
    for path, text in chapter_texts.items():
        lines = text.splitlines()
        for index, line in enumerate(lines):
            if (
                re.match(r"^\s*\\begin\{equation\*?\}", line)
                and index
                and not lines[index - 1].strip()
            ):
                blank_before_equations.append(f"{path.name}:{index + 1}")

    result["display_equation_spacing"] = {
        "blank_lines_before": blank_before_equations
    }
    result["blocking"] = bool(blank_before_equations)
    report = json.dumps(result, ensure_ascii=False, indent=2)
    (root / "build/structure_validation.json").write_text(
        report, encoding="utf-8"
    )
    (root / "build/structure_validation.md").write_text(
        "# 结构完整性检查\n\n```json\n" + report + "\n```\n",
        encoding="utf-8",
    )
    if blank_before_equations:
        raise RuntimeError(
            "Blank source line before display equation: "
            + ", ".join(blank_before_equations)
        )
    return result


if __name__ == "__main__":
    print(json.dumps(validate(sys.argv[1]), ensure_ascii=False, indent=2))

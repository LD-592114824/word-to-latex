from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from thesis_dataset import validate_project
from float_layout import spacing_issues
from appendix_parts import FILES, blind_project, review_files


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

    appendix = manifest.get('appendix', {})
    blind = blind_project(project)
    validate_project(project)
    parts = {}
    for name in (() if blind else FILES):
        src = project/'contents'/name
        if src.is_file():
            parts[name[:-4]] = '\n'.join(l for l in src.read_text(encoding='utf-8').splitlines()
                                        if not l.lstrip().startswith('%'))
    app_text = '\n'.join(parts.values())
    app_count = len(re.findall(r'\\(?:begin\{cquoriginaltable\}|cquReferenceDataset\b)', app_text))
    result = {
        "chapters": {
            "word": manifest["structure"]["chapters"],
            "latex": len(re.findall(r"\\chapter\{", texts)),
        },
        "tables": {
            "word": manifest["objects"]["tables"] - len(appendix.get('tables', [])),
            "latex": len(re.findall(r"\\begin\{cqu(?:long)?table", texts)),
        },
        "appendix_tables": {"word": len(appendix.get('tables', [])), "latex": app_count},
        "figures": {
            "word": manifest["objects"]["figures"],
            "latex": len(re.findall(r"\\(?:includegraphics|cqufigureimage)\b", texts)) + 2*len(re.findall(r"\\cqufigurepairrow\b", texts)),
        },
        "citations": {
            "word": manifest["references"]["in_text_citations"],
            "latex": sum(
                len(keys.split(","))
                for keys in re.findall(r"\\cite\{([^}]*)\}", texts)
            ),
        },
    }
    if blind:
        result["appendix_omitted_for_review"] = list(appendix.get('parts', {}))
        result["appendix_tables"]["omitted"] = result["appendix_tables"]["word"]
        result["appendix_tables"]["word"] = 0
        if review_files(project):
            raise RuntimeError("双盲工程 contents/ 中仍有附录或致谢文件，请移出后重新校验。")
    result["warnings"] = [
        key
        for key, value in result.items()
        if isinstance(value, dict) and value["word"] != value["latex"]
    ]

    result["appendix_pending"] = [] if blind else [k+'.tex' for k in appendix.get('parts', {})
                                  if not parts.get(k, '').strip()]
    if result['appendix_pending']:
        result['warnings'].append('appendix_pending')
    blank_before_equations = []
    for path, text in chapter_texts.items():
        lines = text.splitlines()
        for index, line in enumerate(lines):
            if (
                re.match(r"^\s*\\begin\{(?:equation|multline)\*?\}", line)
                and index
                and not lines[index - 1].strip()
            ):
                blank_before_equations.append(f"{path.name}:{index + 1}")

    result["display_equation_spacing"] = {
        "blank_lines_before": blank_before_equations
    }
    spacing = [msg for path,text in chapter_texts.items()
               for msg in spacing_issues(text,path.name)]
    result["prose_spacing_issues"] = spacing
    result["blocking"] = bool(blank_before_equations or spacing)
    report = json.dumps(result, ensure_ascii=False, indent=2)
    (root / "build/structure_validation.json").write_text(
        report, encoding="utf-8"
    )
    (root / "build/structure_validation.md").write_text(
        "# 结构完整性检查\n\n```json\n" + report + "\n```\n",
        encoding="utf-8",
    )
    if spacing:
        raise RuntimeError("\n".join(spacing))
    if blank_before_equations:
        raise RuntimeError(
            "Blank source line before display equation: "
            + ", ".join(blank_before_equations)
        )
    return result


if __name__ == "__main__":
    print(json.dumps(validate(sys.argv[1]), ensure_ascii=False, indent=2))

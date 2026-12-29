"""Conservative semantic DOCX-to-template conversion with in-place object anchors."""
from __future__ import annotations

import re
import shutil
import sys
import zipfile
from pathlib import Path

from docx import Document
from appendix_parts import scan_appendix, bodies

from figure_index import main_figure_title
from word_figure_preflight import FIGURE, scan_word_figures
from paper_profile import PaperProfile, REVIEW_OMISSIONS, make_project, read_profile, template_path

ESC = str.maketrans({
    "&": r"\&", "%": r"\%", "#": r"\#", "_": r"\_", "{": r"\{",
    "}": r"\}", "~": r"\textasciitilde{}", "^": r"\textasciicircum{}",
    "\\": r"\textbackslash{}",
})
TABLE_MARKER = chr(0x8868)
OLE_TAG = "{urn:schemas-microsoft-com:office:office}OLEObject"

# This manuscript stores equations as legacy MathType OLE objects rather than
# OMML.  They have no text representation through python-docx, so each source
# object has been transcribed from the Word rendering into editable LaTeX.
DISPLAY_EQUATIONS = {
    88: r"""\begin{cquequation}\label{eq:coordinate-transform}
\cqumathgathered{
\bar{\mathbf{P}}_i^S = \begin{bmatrix}P_{i,x}^S \\ P_{i,y}^S \\ P_{i,z}^S \\ 1\end{bmatrix},\\
\bar{\mathbf{P}}_i^M = \mathbf{T}_{MS}\bar{\mathbf{P}}_i^S
= \begin{bmatrix}\mathbf{R}_{MS} & \mathbf{t}_{MS}\\ \mathbf{0}_{1\times3} & 1\end{bmatrix}
\begin{bmatrix}P_{i,x}^S \\ P_{i,y}^S \\ P_{i,z}^S \\ 1\end{bmatrix}.
}
\end{cquequation}""",
    90: r"""\begin{cquequation}\label{eq:homogeneous-transform}
\mathbf{T}_{MS}=\begin{bmatrix}\mathbf{R}_{MS} & \mathbf{t}_{MS}\\ \mathbf{0}_{1\times3} & 1\end{bmatrix}\in\mathbb{R}^{4\times4}
\end{cquequation}""",
    97: r"""\begin{cquequation}\label{eq:ransac-ground}
\cqumathgathered{
\mathbf{n} = (A\mathord{,}B\mathord{,}C)=(\mathbf{p}_2-\mathbf{p}_1)\times(\mathbf{p}_3-\mathbf{p}_1)\\
Ax+By+Cz+D=0,\qquad D=-(Ax_1+By_1+Cz_1)\\
d_i=\frac{\lvert Ax_i+By_i+Cz_i+D\rvert}{\sqrt{A^2+B^2+C^2}}\\
\mathbf{p}_i\in G\Longleftrightarrow d_i<\tau_{\mathrm{ground}}
}
\end{cquequation}""",
    102: r"""\begin{cquequation}\label{eq:elevation-noise}
\cqumathgathered{
d_j^{\mathrm{meas}}=\sqrt{p_{j,x}^2+p_{j,y}^2+p_{j,z}^2},\\
\theta_j=\arctan\!\left(\frac{\sqrt{p_{j,x}^2+p_{j,y}^2}}{p_{j,z}}\right),\\
\sigma_{j,z}=\sqrt{(\sin\theta_j\,\sigma_d)^2+(d_j^{\mathrm{meas}}\cos\theta_j\,\sigma_a)^2}.
}
\end{cquequation}""",
    107: r"""\begin{cquequation}\label{eq:weighted-elevation}
\mu=\frac{\sum_{j=1}^{k}\dfrac{p_{j,z}}{\sigma_{j,z}^{2}}}{\sum_{j=1}^{k}\dfrac{1}{\sigma_{j,z}^{2}}}
\end{cquequation}""",
    109: r"""\begin{cquequation}\label{eq:elevation-variance}
\hat{\sigma}^{2}=\frac{1}{k}\sum_{j=1}^{k}(p_{j,z}-\mu)^2
\end{cquequation}""",
    123: r"""\begin{cquequation}\label{eq:vehicle-kinematics}
\cqumathgathered{
\dot{x}=v\cos\gamma,\\
\dot{y}=v\sin\gamma,\\
\dot{\gamma}=v\tan\delta_f/l_{wb}.
}
\end{cquequation}""",
    125: r"""\begin{cquequation}\label{eq:wheel-elevation}
h_e=\frac{\sum_i\omega_i h_i}{\sum_i\omega_i},\qquad \omega_i=e^{-\alpha d_i}
\end{cquequation}""",
    152: r"""\begin{cquequation}\label{eq:rmse}
\mathrm{RMSE}=\sqrt{\frac{1}{N}\sum_{i=1}^{N}(\hat{h}_i-h_i)^2}
\end{cquequation}""",
    178: r"""\begin{cquequation}\label{eq:road-preview-input}
z_r(t)=h(s_0+vt)
\end{cquequation}""",
    183: r"""\begin{cquequation}\label{eq:bouc-wen-force}
F=c\dot{x}+k(x-x_0)+\alpha z
\end{cquequation}""",
}
TEXT_WITH_MATH = {
    91: r"\(\mathbf{P}_i^S=[P_{i,x}^S,P_{i,y}^S,P_{i,z}^S]^T\) 是第 \(i\) 个 LiDAR 点在传感器坐标系 \(S\) 下的三维坐标；\(\bar{\mathbf{P}}_i^S\) 对应其齐次坐标形式；\(\bar{\mathbf{P}}_i^M\) 是该点转换到地图坐标系 \(M\) 后的齐次坐标；\(\mathbf{R}_{MS}\in\mathbb{R}^{3\times3}\) 是从传感器坐标系 \(S\) 到地图坐标系 \(M\) 的旋转矩阵；\(\mathbf{t}_{MS}\in\mathbb{R}^{3\times1}\) 是从传感器坐标系 \(S\) 到地图坐标系 \(M\) 的平移向量；\(\mathbf{T}_{MS}\) 是旋转和平移组合成的齐次变换矩阵。",
    96: r"复现代码中实现了 RANSAC 地面分割函数，其基本思想是随机选取三个点拟合平面，计算其他点到该平面的距离，若距离小于地面阈值 \(\tau_{\mathrm{ground}}\)，则判定为地面内点。经过多次迭代后，选择内点数量最多的平面作为地面模型。",
    103: r"在假设每个点的高程测量服从独立高斯分布的情况下，网格真实高程 \(\mu\) 可通过加权最大似然估计得到。复现代码中对应实现为：",
    142: r"复现实验构造了一个 \(2\,\mathrm{m}\times2\,\mathrm{m}\) 的道路区域，并随机生成 20,000 个点云点。道路主体为近似平坦平面，在 \(x\in[0.8,1.2]\)、\(y\in[0.5,1.5]\) 区域内叠加局部减速带形貌。减速带高程由余弦函数生成，峰值高度约为 \(0.15\,\mathrm{m}\)，同时点云自身包含约 \(0.01\,\mathrm{m}\) 的随机高程扰动，用于模拟测量噪声。",
    182: r"若采用 Bouc--Wen 模型描述 MR 阻尼器，可将阻尼力写为粘性项、弹性项和迟滞项之和。控制器根据道路预瞄输入和车辆状态预测未来车身响应，求解期望阻尼力 \(F_d^*\)，再通过阻尼器逆模型或电流分配策略得到目标电流 \(I^*\)。",
}


def tex(text: str) -> str:
    return text.translate(ESC)


def cite(text: str) -> str:
    """Convert numeric Word citations, including comma-separated ranges, to template cites."""
    def keys(match: re.Match[str]) -> str:
        result: list[str] = []
        for part in re.split(r"[,，]", match.group(1)):
            numbers = re.findall(r"\d+", part)
            if not numbers:
                continue
            if "-" in part or "–" in part:
                result.extend(f"ref{i}" for i in range(int(numbers[0]), int(numbers[-1]) + 1))
            else:
                result.extend(f"ref{i}" for i in numbers)
        return r"\cite{" + ",".join(result) + "}"

    return re.sub(r"\[([0-9,，\-–\s]+)\]", keys, tex(text))


def caption_text(caption: str) -> str:
    """Remove Word numbering and terminal sentence punctuation from a caption."""
    cleaned = re.sub(r"^.{0,8}?\d+(?:\.\d+)+[.．、:：]?\s*", "", caption).strip()
    return cleaned.rstrip("。．.")


def ole_formula_paragraphs(doc: Document) -> dict[int, int]:
    """Return paragraph positions and object counts for legacy MathType equations."""
    return {
        index: sum(1 for node in paragraph._p.iter() if node.tag == OLE_TAG)
        for index, paragraph in enumerate(doc.paragraphs)
        if any(node.tag == OLE_TAG for node in paragraph._p.iter())
    }


def table_source(table, index: int, caption: str) -> str:
    rows = [[cite(cell.text.strip()) for cell in row.cells] for row in table.rows]
    columns = max(len(row) for row in rows)
    from table_layout import initial_columns
    # The compile stage fits the provisional widths using the real preamble.
    spec = initial_columns(columns)
    caption = caption_text(caption)
    if len(rows) > 20:
        header_row = rows[0]
        header = " & ".join(header_row + [""] * (columns - len(header_row)))
        # Word may materialize a repeated page header as another XML table row.
        # longtable already repeats its declared header, so retaining such rows in
        # the body creates an orphan duplicate header near a page break.
        body_rows = [row for row in rows[1:] if row != header_row]
        body = "\n".join(
            " & ".join(row + [""] * (columns - len(row))) + r" \\" for row in body_rows
        )
        column_spec = spec
        return (
            r"\begin{cqulongtable}{tab:auto-%d}{%s}{Migrated Word Table}{%s}{%s}" "\n%s\n"
            r"\end{cqulongtable}"
        ) % (index + 1, tex(caption), column_spec, header, body)


    header = " & ".join(rows[0] + [""] * (columns - len(rows[0]))) + r" \\"
    body = "\n".join(
        " & ".join(row + [""] * (columns - len(row))) + r" \\" for row in rows[1:]
    )
    table_rows = header + "\n" + r"\midrule"
    if body:
        table_rows += "\n" + body
    return (
        r"\begin{cqutable}" "\n"
        r"\cqubicaption{%s}{Migrated Word Table}" "\n"
        r"\label{tab:auto-%d}" "\n"
        r"\begin{tabular}{%s}" "\n"
        r"\toprule" "\n%s\n" r"\bottomrule" "\n"
        r"\end{tabular}" "\n" r"\end{cqutable}"
    ) % (tex(caption), index + 1, spec, table_rows)


def figure_source(index: int, figure: dict) -> str:
    segment = figure["segments"][0]
    layout = figure["layout"]
    source_caption = segment["caption"]
    start = FIGURE.match(source_caption).end()
    full_title = source_caption[start:].strip(" ：:、．.。")
    from image_fidelity import output_name
    images = [output_name(record) for record in segment["assets"]]
    flex = layout.get("flex",0)
    if layout["kind"] == "pair":
        out = [
            r"\begin{cqupairedfigure}[H]"
            f"{{{layout['left_mm']:.6f}mm}}{{{layout['right_mm']:.6f}mm}}"
        ]
        if flex:out[0]+=f"[{flex}]"
        for row, height in enumerate(layout["heights_mm"]):
            pair = []
            for offset in range(2):
                n = 2 * row + offset
                letter = chr(ord("a") + n)
                title = segment["titles"].get(letter)
                if not title:
                    title = f"分图 {n + 1}"
                pair.extend((images[n], f"({letter}) {tex(title)}"))
            out.append(
                r"\cqufigurepairrow" + "".join(f"{{{arg}}}" for arg in (f"{height:.6f}mm", *pair))
            )
        end = r"\end{cqupairedfigure}"
    else:
        from image_fidelity import width_limit
        out = [r"\begin{figure}[H]% cqu-auto", width_limit(segment["assets"][0], images[0]),
               r"\cqufigureimage" + f"{{{layout['kind']}}}{{{layout['width_mm']:.6f}mm}}{{{images[0]}}}"]
        if flex:out.insert(1,r"\cquFigureFlex{"+str(flex)+"}")
        end = r"\end{figure}"
    out.extend((
        r"\cqufigurecaption{%s}{%s}{Migrated Word Figure}" %
        (tex(main_figure_title(full_title)), tex(full_title)),
        r"\label{fig:auto-%d}" % (index + 1),
        end,
    ))
    return "\n".join(out)


def is_code_line(text: str) -> bool:
    return bool(re.match(r"^(weights\s*=|elevation\s*=|if\s+variance|else:|stop splitting|split into)", text))


def join_latex_blocks(blocks: list[str]) -> str:
    """Keep paragraph separation except immediately before display equations."""
    if not blocks:
        return ""
    output = blocks[0].rstrip()
    for block in blocks[1:]:
        block = block.strip()
        separator = "\n" if re.match(r"^\\begin\{(?:cquequation|equation|multline)\*?\}", block) else "\n\n"
        output += separator + block
    return output + "\n"


def convert(root: Path, reference_layout: bool = False, profile: PaperProfile | None = None):
    source = root / "input/manuscript.docx"
    if reference_layout:
        project = root / "output/project"
        if project.resolve() != root.resolve() / "output/project":
            raise ValueError(f"Unexpected project directory: {project.resolve()}")
        if project.exists():
            shutil.rmtree(project)
        shutil.copytree(
            template_path(root), project,
            ignore=shutil.ignore_patterns(
                "*.aux", "*.log", "main.pdf", "*.xdv", "*.bbl", "*.blg", "*.fls",
                "*.fdb_latexmk", "*.toc", "*.lof", "*.lot", "*.out", "*.thm",
            ),
        )
        (root / "build/conversion_report.md").write_text(
            "# Conversion report\n\nReference-layout mode retained the template source files.\n",
            encoding="utf-8",
        )
        return project

    profile = profile or read_profile(root / "migration_config.yaml")
    doc = Document(source)
    paragraphs = list(doc.paragraphs)
    appendix = scan_appendix(doc)
    appendix_indices = set(appendix['paragraphs'])
    formula_paragraphs = set(ole_formula_paragraphs(doc)) - appendix_indices
    mapped_formula_paragraphs = set(DISPLAY_EQUATIONS) | set(TEXT_WITH_MATH)
    unmapped_formula_paragraphs = set(formula_paragraphs) - mapped_formula_paragraphs
    if unmapped_formula_paragraphs:
        raise RuntimeError(
            "Legacy MathType equations require editable LaTeX transcription before conversion: "
            + ", ".join(map(str, sorted(unmapped_formula_paragraphs)))
        )
    title = next((p.text.strip() for p in paragraphs if p.text.strip()), "Untitled manuscript")
    figures = scan_word_figures(source)
    figure_issues = []
    for figure in figures["figures"]:
        problem = figure.get("issue")
        if not problem and len(figure["segments"]) > 1:
            problem = "续图需使用完整行保留原有标号"
        if not problem and any(
            asset["rotation"] or asset["flipped"] or any(asset["crop"].values())
            or Path(asset["part"]).suffix.lower() not in (".png", ".jpg", ".jpeg", ".pdf", ".svg")
            for asset in figure["segments"][0]["assets"]
        ):
            problem = "图片含裁切、方向或格式需保留，请用 prepare 路径按原稿处理"
        if problem:
            figure_issues.append(f"图 {figure['number']} · {problem}")
    if figures["unmatched_body_anchors"]:
        figure_issues.append("有图片尚未匹配图题，请核对原稿位置后使用 prepare 路径迁移")
    from image_fidelity import vector_inputs
    vector_files, missing = vector_inputs(root, figures)
    figure_issues.extend(missing)
    if figure_issues:
        raise RuntimeError("以下插图需要核对或重构\n" + "\n".join(figure_issues))
    figure_at_caption = {
        figure["segments"][0]["paragraph"]: (index, figure)
        for index, figure in enumerate(figures["figures"])
    }
    table_captions = [
        index for index, paragraph in enumerate(paragraphs)
        if index not in appendix_indices and paragraph.text.strip().startswith(TABLE_MARKER)
    ]
    table_at_caption = {
        caption_index: index
        for caption_index, index in zip(table_captions,
            (i for i in range(len(doc.tables)) if i not in appendix['tables']))
    }

    # Record Word caption positions before moving to template floats. Link only
    # exact, unambiguous, chapter-qualified numbers; never invent a reference.
    import json
    from collections import defaultdict
    anchor_rows = []
    by_number = defaultdict(list)
    for kind, items in (('fig', figure_at_caption), ('tab', table_at_caption)):
        for pos, item in items.items():
            ident = item[0] if kind == 'fig' else item
            key = f"{kind}:auto-{ident+1}"
            match = re.match(r'^\s*([图表])\s*(\d+(?:\.\d+)+)(?![\d.])', paragraphs[pos].text)
            number = ''.join(match.groups()) if match else ''
            if number:by_number[number].append(key)
            anchor_rows.append(dict(key=key,caption_paragraph=pos,number=number,ref_paragraphs=[]))
    anchor_by_key={row['key']:row for row in anchor_rows}
    def linked_body(raw,paragraph_index):
        def repl(m):
            keys=by_number.get(m[1]+m[3],[])
            if len(keys)!=1:return m[0]
            anchor_by_key[keys[0]]['ref_paragraphs'].append(paragraph_index)
            return m[1]+m[2]+r'\ref{'+keys[0]+'}'
        return re.sub(r'([图表])([ \t]*)(\d+(?:\.\d+)+)(?![\d.])',repl,cite(raw))
    blocks = bodies(appendix, paragraphs, root/"input", profile.blind_review, tex)
    if profile.blind_review and appendix["parts"]:
        print("双盲稿按要求省略整个附录。原稿附录部件已在预检中记录。")
    current: int | str | None = None
    in_references = False
    skipped = 0
    code_no = 0
    code_lines: list[str] = []

    def flush_code_lines() -> None:
        nonlocal code_no
        if code_lines and current is not None:
            code_no += 1
            source_code = "\n".join(code_lines)
            blocks[current].append(
                r"\begin{cqulisting}[language=Python]{算法关键代码}{Algorithm source excerpt}{lst:auto-%d}" "\n%s\n"
                r"\end{cqulisting}" % (code_no, source_code)
            )
            code_lines.clear()

    for paragraph_index, paragraph in enumerate(paragraphs):
        raw = paragraph.text.strip()
        if re.fullmatch(r"参\s*考\s*文\s*献", raw):
            flush_code_lines()
            current = None
            in_references = True
            continue
        if paragraph_index in appendix_indices:
            flush_code_lines()
            current = None
            continue
        if re.fullmatch(r"致\s*谢", raw):
            flush_code_lines()
            current = 'ack.tex'
            in_references = False
            blocks.setdefault(current, [])
            continue
        if in_references:
            continue
        if paragraph_index in DISPLAY_EQUATIONS:
            flush_code_lines()
            if current is not None:
                blocks[current].append(DISPLAY_EQUATIONS[paragraph_index])
            continue
        if paragraph_index in TEXT_WITH_MATH:
            flush_code_lines()
            if current is not None:
                blocks[current].append(TEXT_WITH_MATH[paragraph_index])
            continue
        if not raw or raw.startswith("目录") or paragraph.style.name.startswith("toc"):
            continue
        if is_code_line(raw):
            code_lines.append(raw)
            continue
        flush_code_lines()
        if paragraph_index in table_at_caption:
            if current is not None:
                table_index = table_at_caption[paragraph_index]
                blocks[current].append(table_source(doc.tables[table_index], table_index, raw))
            continue
        if paragraph_index in figure_at_caption:
            if current is not None:
                figure_index, figure = figure_at_caption[paragraph_index]
                blocks[current].append(figure_source(figure_index, figure))
            continue

        match = re.match(r"^(\d+)(?:\.(\d+))?(?:\.(\d+))?\s+(.+)", raw)
        if match and match.group(2) is None and not isinstance(current, str):
            current = int(match.group(1))
            blocks[current] = [r"\chapter{" + tex(match.group(4)) + "}"]
            continue
        if match and match.group(2) is not None and current is not None:
            command = "section" if match.group(3) is None else "subsection"
            blocks[current].append("\\" + command + "{" + tex(match.group(4)) + "}")
            continue
        if current is None or raw in (title, "摘要") or raw.startswith("关键词"):
            skipped += 1
            continue
        blocks[current].append(linked_body(raw, paragraph_index))
    flush_code_lines()

    chapters = tuple(key for key in blocks if isinstance(key, int))
    project = make_project(root, profile, tex(title), chapters, replace=True)
    for key, lines in blocks.items():
        if profile.blind_review and key in REVIEW_OMISSIONS:
            continue
        destination = project / "contents" / (f"chapter{key}.tex" if isinstance(key, int) else key)
        if lines and not destination.exists():
            content = "\n".join(lines)+"\n" if isinstance(key,str) and key != "ack.tex" else join_latex_blocks(lines)
            destination.write_text(content, encoding="utf-8")
    with zipfile.ZipFile(source) as archive:
        for name in archive.namelist():
            if name.startswith("word/media/"):
                (project / "figures" / ("word_" + Path(name).name)).write_bytes(archive.read(name))
    for filename, original in vector_files.items():
        (project / "figures" / filename).write_bytes(original.read_bytes())


    (root / "build/float_word_anchors.json").write_text(
        json.dumps(sorted(anchor_rows,key=lambda x:x["caption_paragraph"]),ensure_ascii=False,indent=2),encoding="utf8")
    (root / "build/conversion_report.md").write_text(
        f"# Conversion report\n\nTitle: {title}\n\nFormat: {profile.kind}. "
        f"Degree: {profile.degree or 'not applicable'}.\n\nChapters: {len(chapters)}. "
        f"Skipped front-matter paragraphs: {skipped}.\n"
        "Review publications, achievements, projects, code, dataset and acknowledgments against the source.\n"
        "Review cover-info.tex, both abstracts, and the references against the source.\n",
        encoding="utf-8",
    )
    return project


if __name__ == "__main__":
    print(convert(Path(__file__).resolve().parents[1], reference_layout="--reference-layout" in sys.argv[1:]))

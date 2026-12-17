"""Inspect DOCX structure and OOXML objects without modifying the source."""
from __future__ import annotations
import json, re, sys, zipfile
from collections import Counter
from pathlib import Path
from docx import Document
from appendix_parts import scan_appendix
from lxml import etree
from word_figure_preflight import scan_word_figures

NS={"w":"http://schemas.openxmlformats.org/wordprocessingml/2006/main","a":"http://schemas.openxmlformats.org/drawingml/2006/main","o":"urn:schemas-microsoft-com:office:office"}
def citation_key_count(text: str) -> int:
    total=0
    for match in re.finditer(r"\[([0-9,\-\s]+)\]",text):
        for part in match.group(1).split(","):
            part=part.strip()
            if not part: continue
            if "-" in part:
                left,right=part.split("-",1)
                if left.strip().isdigit() and right.strip().isdigit(): total+=abs(int(right)-int(left))+1
            elif part.isdigit(): total+=1
    return total
def inspect(path: Path, build: Path) -> dict:
    doc=Document(path); build.mkdir(parents=True,exist_ok=True)
    texts=[p.text.strip() for p in doc.paragraphs if p.text.strip()]
    headings=Counter(); refs=[]
    for p in doc.paragraphs:
        t=p.text.strip(); m=re.match(r"^(\d+)(?:\.(\d+))?(?:\.(\d+))?\s+(.+)",t)
        if m and not p.style.name.lower().startswith("toc"): headings[str(sum(bool(x) for x in m.groups()[:3]))]+=1
        if re.search(r"\[[0-9,\-– ]+\]",t): refs.append(t)
    citation_count=sum(citation_key_count(p.text) for p in doc.paragraphs)
    with zipfile.ZipFile(path) as z:
        names=z.namelist(); xml=etree.fromstring(z.read("word/document.xml"))
        media=[n for n in names if n.startswith("word/media/")]
        drawings=xml.xpath(".//a:blip",namespaces=NS)
        crops=xml.xpath(".//a:srcRect",namespaces=NS)
        formulas=len(xml.xpath(".//m:oMath|.//m:oMathPara",namespaces={**NS,"m":"http://schemas.openxmlformats.org/officeDocument/2006/math"}))
        ole_equations=len(xml.xpath(".//o:OLEObject[@ProgID='Equation.DSMT4']",namespaces=NS))
        footnotes="word/footnotes.xml" in names; endnotes="word/endnotes.xml" in names
    manifest={"source":str(path),"document_type":{"detected":None,"confidence":0.0,"reason":["Confirm the target format and degree with the user."]},"metadata":{"title":texts[0] if texts else "","author":doc.core_properties.author},"structure":{"paragraphs":len(doc.paragraphs),"headings":dict(headings),"chapters":headings.get("1",0),"sections":headings.get("2",0)},"objects":{"figures":len(drawings),"tables":len(doc.tables),"equations":formulas+ole_equations,"algorithms":0,"listings":0},"references":{"bibliography_entries":sum(1 for p in doc.paragraphs if p.style.name.startswith("List")),"in_text_citations":citation_count},"ooxml":{"styles":len(doc.styles),"embedded_media":len(media),"cropped_images":len(crops),"omml_equations":formulas,"legacy_mathtype_equations":ole_equations,"footnotes":footnotes,"endnotes":endnotes,"hyperlinks":len(xml.xpath(".//w:hyperlink",namespaces=NS)),"bookmarks":len(xml.xpath(".//w:bookmarkStart",namespaces=NS))},"warnings":[]}
    manifest["appendix"] = scan_appendix(doc)
    (build/"appendix_preflight.json").write_text(json.dumps(manifest["appendix"], ensure_ascii=False, indent=2), encoding="utf-8")
    if manifest["appendix"]["tables"]:
        manifest["warnings"].append("学位论文数据集仅提取字段并调用五号参考表单。其他附录表保留 Word 网格与对齐，统一用五号，包括无题注表。表索引从 0 开始。")
    if crops: manifest["warnings"].append("Word images contain crop metadata; conversion preserves media but needs visual crop review.")
    if ole_equations: manifest["warnings"].append("Word contains legacy MathType OLE equations; transcribe each to editable LaTeX and block delivery if any object is unhandled.")
    figure_layout = scan_word_figures(path)
    (build/"figure_layout_preflight.json").write_text(
        json.dumps(figure_layout, ensure_ascii=False, indent=2), encoding="utf-8")
    lines = ["# 插图排版预检", "", "核对原稿图题与可见分图后再采用下列布局。", ""]
    for figure in figure_layout["figures"]:
        layout = figure.get("layout", {})
        finding = figure.get("issue")
        if finding:
            summary = f"待重新构图或核对图源。{finding}"
        elif layout["kind"] == "pair":
            summary = (f"左右列参考宽度 {layout['left_mm']:.2f} mm 和 {layout['right_mm']:.2f} mm，"
                       f"图间距 6 mm，列边缘最大偏差 {layout['column_edge_delta_mm']:.4f} mm。")
        else:
            summary = f"整图宽 {layout['width_mm']:.2f} mm，保留图片对象及其内部构图。"
        lines.append(f"- 图 {figure['number']}。{summary}")
        for segment in figure["segments"]:
            for asset in segment["assets"]:
                lines.append(f"  - {asset['part']} · {asset.get('kind', '需核对')} · "
                             f"原始尺寸 {asset.get('native_size')} {asset.get('units', '')} · Word 宽 {asset.get('word_width_mm')} mm "
                             f"· 兼容预览 {asset.get('fallback') or '无'}")
    if figure_layout["unmatched_body_anchors"]:
        lines.extend(("", "另有图片尚未匹配图题，请核对图内分图及 Word 中的浮动位置。"))
    (build/"figure_layout_preflight.md").write_text("\n".join(lines)+"\n", encoding="utf-8")
    (build/"document_manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding="utf-8")
    report="# Word 预检报告\n\n```json\n"+json.dumps(manifest,ensure_ascii=False,indent=2)+"\n```\n"
    (build/"document_preflight_report.md").write_text(report,encoding="utf-8")
    return manifest
if __name__=="__main__":
    root=Path(__file__).resolve().parents[1]; p=Path(sys.argv[1]) if len(sys.argv)>1 else root/"input/manuscript.docx"; print(json.dumps(inspect(p,root/"build"),ensure_ascii=False,indent=2))

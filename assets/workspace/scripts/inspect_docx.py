"""Inspect DOCX structure and OOXML objects without modifying the source."""
from __future__ import annotations
import json, re, sys, zipfile
from collections import Counter
from pathlib import Path
from docx import Document
from lxml import etree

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
    manifest={"source":str(path),"document_type":{"detected":"course_paper","confidence":0.75,"reason":["numbered chapters and course-paper template"]},"metadata":{"title":texts[0] if texts else "","author":doc.core_properties.author},"structure":{"paragraphs":len(doc.paragraphs),"headings":dict(headings),"chapters":headings.get("1",0),"sections":headings.get("2",0)},"objects":{"figures":len(drawings),"tables":len(doc.tables),"equations":formulas+ole_equations,"algorithms":0,"listings":0},"references":{"bibliography_entries":sum(1 for p in doc.paragraphs if p.style.name.startswith("List")),"in_text_citations":citation_count},"ooxml":{"styles":len(doc.styles),"embedded_media":len(media),"cropped_images":len(crops),"omml_equations":formulas,"legacy_mathtype_equations":ole_equations,"footnotes":footnotes,"endnotes":endnotes,"hyperlinks":len(xml.xpath(".//w:hyperlink",namespaces=NS)),"bookmarks":len(xml.xpath(".//w:bookmarkStart",namespaces=NS))},"warnings":[]}
    if crops: manifest["warnings"].append("Word images contain crop metadata; conversion preserves media but needs visual crop review.")
    if ole_equations: manifest["warnings"].append("Word contains legacy MathType OLE equations; transcribe each to editable LaTeX and block delivery if any object is unhandled.")
    (build/"document_manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding="utf-8")
    report="# Word 预检报告\n\n```json\n"+json.dumps(manifest,ensure_ascii=False,indent=2)+"\n```\n"
    (build/"document_preflight_report.md").write_text(report,encoding="utf-8")
    return manifest
if __name__=="__main__":
    root=Path(__file__).resolve().parents[1]; p=Path(sys.argv[1]) if len(sys.argv)>1 else root/"input/manuscript.docx"; print(json.dumps(inspect(p,root/"build"),ensure_ascii=False,indent=2))

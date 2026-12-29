"""Match DOCX drawing sources with actual placed PDF objects, never page previews."""
from __future__ import annotations

import base64
import hashlib
import json
import math
import re
from collections import Counter
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

import pymupdf as fitz
from lxml import etree
from PIL import Image


def digest(data):
    return hashlib.sha256(data).hexdigest()


def svg_root(data):
    root = etree.fromstring(data, etree.XMLParser(resolve_entities=False, no_network=True))
    if etree.QName(root).localname != "svg":
        raise ValueError("图源不是 SVG")
    return root


def svg_payloads(root):
    for el in root.xpath("//*[local-name()='image']"):
        href = el.get("href") or el.get("{http://www.w3.org/1999/xlink}href", "")
        header, _, value = href.partition(",")
        if not header.startswith("data:image/") or ";base64" not in header:
            raise ValueError("SVG 引用外部图片或嵌套格式，需提供完整内嵌图源")
        yield base64.b64decode(re.sub(r"\s+", "", value), validate=True)


def source_info(data, part):
    ext = Path(part).suffix.lower()
    meta = {"sha256": digest(data)}
    if ext == ".svg":
        root = svg_root(data)
        view = re.split(r"[,\s]+", root.get("viewBox", "").strip())
        if len(view) == 4:
            w, h = map(float, view[2:])
        else:
            w, h = (float(root.get(k, "0").removesuffix("px")) for k in ("width", "height"))
        count = sum(1 for _ in svg_payloads(root))
        meta.update(kind="svg", native_size=[round(w*1000), round(h*1000)],
                    raster_parts=count, units="viewBox/1000")
    elif ext == ".pdf":
        with fitz.open(stream=data, filetype="pdf") as source:
            w, h = source[0].rect.width, source[0].rect.height
            meta.update(kind="pdf", native_size=[round(w*1000), round(h*1000)],
                        raster_parts=len(source[0].get_image_info()), units="bp/1000")
    else:
        with Image.open(BytesIO(data)) as im:
            meta.update(kind="bitmap", native_size=list(im.size), raster_parts=1, units="px")
    return meta


def output_name(asset):
    return "word_" + Path(asset["part"]).name + (".pdf" if asset["kind"] == "svg" else "")


def width_limit(asset, name):
    if asset["word_width_mm"]:
        return r"\cquFigureSourceWidth{%s}{%.6fmm}" % (name, asset["word_width_mm"])
    return "% Native vector artwork"


def numbered(figures):
    for fig in figures["figures"]:
        for segment in fig["segments"]:
            for asset in segment["assets"]:
                yield fig["number"], asset


def vector_inputs(root, figures):
    files, missing = {}, []
    for number, a in numbered(figures):
        if a.get("kind") != "svg":
            continue
        name = output_name(a)
        path = root / "input" / "vector" / name
        if not path.is_file():
            missing.append(f"图 {number} 请将 {a['part']} 保真转成 {path}，不得用 Word 兼容位图代替")
        else:
            files[name] = path
    return files, missing


def expected(data):
    with Image.open(BytesIO(data)) as im:
        if im.format == "JPEG":
            return ("jpeg", im.size, digest(data)), None
        if im.mode.startswith(("I", "F")) or (im.format == "PNG" and data[24] > 8):
            raise ValueError("高位深原图须另行核对，禁止自动降位深")
        alpha = im.convert("RGBA").getchannel("A")
        mask = digest(alpha.tobytes()) if alpha.getextrema() != (255, 255) else None
        return ("rgb", im.size, digest(im.convert("RGB").tobytes())), mask


def actual(doc, xref, smask):
    if xref and (doc.xref_get_key(xref, "Mask")[0] != "null" or
                 doc.xref_get_key(xref, "Decode")[0] != "null"):
        raise ValueError("特殊色彩映射或色键蒙版需要另行核验")
    if not xref:
        raise ValueError("内联 PDF 图片无法逐对象核验")
    pix = fitz.Pixmap(doc, xref)
    size = (pix.width, pix.height)
    if "DCTDecode" in doc.xref_get_key(xref, "Filter")[1]:
        key = ("jpeg", size, digest(doc.xref_stream_raw(xref)))
    else:
        if pix.n != 3:
            pix = fitz.Pixmap(fitz.csRGB, pix)
        key = ("rgb", size, digest(pix.samples))
    alpha = fitz.Pixmap(doc, smask).samples if smask else None
    return key, digest(alpha) if alpha and alpha.count(255) != len(alpha) else None


def vector_evidence(data, kind):
    colors, masks = Counter(), Counter()
    if kind == "pdf":
        with fitz.open(stream=data, filetype="pdf") as doc:
            page = doc[0]
            sm = {a[0]: a[1] for a in page.get_images()}
            for record in page.get_image_info(xrefs=True):
                key, mask = actual(doc, record["xref"], sm.get(record["xref"]))
                colors[key] += 1
                if mask:
                    masks[mask] += 1
            return bool(page.get_drawings() or page.get_text().strip()), colors, masks
    root = svg_root(data)
    refs = {v.lstrip("#") for x in root.xpath("//*[local-name()='mask']//*[local-name()='use']")
            for k,v in x.attrib.items() if k.endswith("href")}
    nodes = root.xpath("//*[local-name()='image']")
    for node, payload in zip(nodes, svg_payloads(root), strict=True):
        with Image.open(BytesIO(payload)) as im:
            ident = node.get("id")
            if im.mode == "L" and ((ident and ident in refs) or node.xpath("ancestor::*[local-name()='mask']")):
                if im.getextrema() != (255, 255):
                    masks[digest(im.tobytes())] += 1
                continue
        key, alpha = expected(payload)
        colors[key] += 1
        if alpha:
            masks[alpha] += 1
    return True, colors, masks


def measure(doc, names, line, data, a, cache):
    ident, wt, ht, filename = line.split("|", 3)
    ref = names.get("cquimage." + ident)
    if not ref or ref["page"] < 0:
        raise ValueError("缺少插图位置锚点，请更新模板并重新编译")
    pg = doc[ref["page"]]
    x, y = ref["to"]
    y = pg.rect.height - y
    w, h = (float(v.removesuffix("pt")) * 72/72.27 for v in (wt, ht))
    frame = fitz.Rect(x, y, x+w, y+h)
    if pg.number not in cache:
        cache[pg.number] = (pg.get_image_info(xrefs=True), {a[0]:a[1] for a in pg.get_images()},
                            pg.get_drawings(), pg.get_text("words"))
    info, sm, paths, words = cache[pg.number]
    placed = [s for s in info if frame.contains(fitz.Rect(s["bbox"]).tl +
              (fitz.Rect(s["bbox"]).br - fitz.Rect(s["bbox"]).tl)*0.5)]
    details = {"page":pg.number+1, "file":filename, "width_mm":round(w*25.4/72,3),
               "word_mm":a["word_width_mm"], "kind":a["kind"], "images":[]}
    if not a["word_width_mm"]:
        raise ValueError("缺少 Word 原始显示宽度，无法比较有效 PPI")
    details["flex_percent"]=a.get("flex_percent",0)
    if w*25.4/72 > a["word_width_mm"]*(100+details["flex_percent"])/100+0.02:
        raise ValueError("图宽超过原 Word 宽度及本图获准的弹性阈值")
    colors, masks = Counter(), Counter()
    for s in placed:
        key, alpha = actual(doc, s["xref"], sm.get(s["xref"]))
        colors[key] += 1
        if alpha:
            masks[alpha] += 1
        A,B,C,D,_,_ = s["transform"]
        ppi = [round(s["width"]*72/math.hypot(A,B)), round(s["height"]*72/math.hypot(C,D))]
        details["images"].append({"px":key[1], "ppi":ppi, "sha256":key[2]})
    if a["kind"] == "bitmap":
        key, alpha = expected(data)
        if not placed or colors != Counter([key]) or masks != Counter([alpha] if alpha else []):
            raise ValueError("位图缺失、像素/透明度不一致或 JPEG 被重新编码")
        if not any(a["crop"].values()) and not a["rotation"]:
            A,B,C,D,_,_ = placed[0]["transform"]
            dw,dh = math.hypot(A,B), math.hypot(C,D)
            if abs(dw-w)>0.4 or abs(dh-h)>0.4:
                raise ValueError("实际位图尺寸不符合模板记录")
            if abs(dw/dh/float(a["aspect"][0])*a["aspect"][1]-1) > 0.005:
                raise ValueError("位图纵横比被改变")
        return details
    vector, originals, alphas = vector_evidence(data, a["kind"])
    if vector and not (any(frame.intersects(path["rect"]+(-0.05,-0.05,0.05,0.05)) for path in paths)
                       or any(frame.intersects(fitz.Rect(word[:4])) for word in words)):
        raise ValueError("矢量图缺少矢量路径或文字，疑似被栅格化")
    if originals != colors or alphas != masks:
        raise ValueError(f"矢量图内嵌位图或蒙版不一致，需核对原始对象与最终像素 ({sum(originals.values())}/{len(placed)})")
    return details


def audit(root):
    from word_figure_preflight import scan_word_figures
    source = root / "input/manuscript.docx"
    project = root / "output/project"
    build = root / "build"
    build.mkdir(exist_ok=True)
    figures = scan_word_figures(source)
    assets = list(numbered(figures))
    ledger = project / "main.cquimg"
    lines = ledger.read_text(encoding="utf8").splitlines() if ledger.exists() else []
    errors, details, cache = [], [], {}
    import float_layout as fl
    objects, _ = fl.scan(project)
    columns = [c for obj in objects for c in obj.get("columns",[])]
    if len(columns)!=len(assets):errors.append("图宽登记数与原稿不符")
    for (_,asset),column in zip(assets,columns):
        asset["flex_percent"]=column.get("flex",0)
        if column.get("source_mm") is not None and abs(column["source_mm"]-(asset.get("word_width_mm") or 0))>.01:
            errors.append("Word 原宽登记不符 "+asset["part"])
    if figures["unmatched_body_anchors"]:
        errors.append("存在未匹配的图源，请核对原稿锚点和题注")
    if len(assets) != len(lines):
        errors.append(f"Word 插图数 {len(assets)} 与实际模板记录数 {len(lines)} 不符，请使用新版插图宏并重新编译")
    with ZipFile(source) as archive, fitz.open(project / "main.pdf") as doc:
        names = doc.resolve_names()
        for idx, ((num, a), line) in enumerate(zip(assets, lines)):
            try:
                if a.get("problem"):
                    raise ValueError(a["problem"])
                row = measure(doc, names, line, archive.read(a["part"]), a, cache)
                details.append(dict(number=num, source=a["part"], **row))
            except (ValueError, KeyError, OSError, RuntimeError, ZeroDivisionError, etree.XMLSyntaxError) as exc:
                errors.append(f"图 {num} · {a.get('part')} · {exc}")
    result = {"checked_objects":details, "errors":errors}
    (build/"image_fidelity.json").write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf8")
    report = ["# 插图保真核对", "", "像素与矢量结构检查不代替放大目视复核。PPI 按成稿实际尺寸计算。",""]
    for item in details:
        brief = ", ".join(sorted({str(min(x["ppi"])) for x in item["images"]})) or "矢量"
        metric = f"{brief} PPI" if item["images"] else "矢量"
        report.append(f"- 图 {item['number']}，PDF 第 {item['page']} 页，{item['kind']}，"
                      f"Word 宽 {item['word_mm']} mm，成稿宽 {item['width_mm']} mm，阈值 {item['flex_percent']}%，{metric}")
    report.extend(["",*(f"- 待处理 · {error}" for error in errors)])
    (build/"image_fidelity.md").write_text("\n".join(report)+"\n",encoding="utf8")
    if errors:
        raise SystemExit("插图保真核对未通过，停止打包。详见 build/image_fidelity.md\n"+"\n".join(errors))
    return result


if __name__ == "__main__":
    import sys
    audit(Path(sys.argv[1]).resolve() if len(sys.argv)>1 else Path(__file__).resolve().parents[1])

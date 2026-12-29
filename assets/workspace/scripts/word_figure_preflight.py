"""Collect numbered Word figures and propose a ratio-preserving CQU layout."""
from collections import defaultdict
from fractions import Fraction
from io import BytesIO
from pathlib import Path
import posixpath
import re
from zipfile import ZipFile

from lxml import etree
from PIL import Image

from figure_layout import (
    BODY_WIDTH_MM, Panel, RedesignRequired, native_aspect,
    select_pair_grid, select_single_width,
)

NS = {
    "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
    "wp": "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing",
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "pic": "http://schemas.openxmlformats.org/drawingml/2006/picture",
}
FIGURE = re.compile(r"^\s*图\s*(?:([A-Z0-9]+)\s*[.．-]\s*(\d+)|(\d+)(?=[\s：:、]|$))")
MARKER = re.compile(r"(?<![A-Za-z0-9_])[（(]\s*([a-z])\s*[）)]", re.IGNORECASE)
EMU_PER_MM = 36000


def xp(node, path):
    return node.xpath(path, namespaces=NS)


def text(node):
    return "".join(xp(node, ".//w:t/text()")).strip()


def extract_assets(node, archive, relationships, word_text_width):
    assets = []
    for blip in xp(node, ".//w:drawing//pic:pic//a:blip"):
        picture = next(iter(xp(blip, "ancestor::pic:pic[1]")))
        drawing = next(iter(xp(blip, "ancestor::w:drawing[1]")))
        rel_id = next(iter(xp(blip, "@r:embed")), None)
        part = relationships.get(rel_id)
        fallback = part
        svg = xp(blip, ".//*[local-name()='svgBlip']")
        if svg:
            part = relationships.get(svg[0].get('{'+NS['r']+'}embed'))
        extent = next(iter(xp(picture, "./pic:spPr/a:xfrm/a:ext")), None)
        if extent is None:
            extent = next(iter(xp(drawing, ".//wp:extent")), None)
        width = (int(extent.get("cx")) / EMU_PER_MM
                 if extent is not None and extent.get("cx") else None)
        preferred = width * BODY_WIDTH_MM / word_text_width if width else None
        crop_node = next(iter(xp(picture, ".//a:srcRect")), None)
        crop = {}
        if crop_node is not None:
            for key in ("l", "r", "t", "b"):
                value = crop_node.get(key, "0")
                crop[key] = (round(float(value[:-1]) * 1000) if value.endswith("%") else int(value))
        transform = next(iter(xp(picture, "./pic:spPr/a:xfrm")), None)
        rotation = int(transform.get("rot", "0")) if transform is not None else 0
        has_flip = (transform is not None
                    and any(transform.get(name) in ("1", "true") for name in ("flipH", "flipV")))
        record = {"part": part, "fallback": fallback if svg else None, "word_width_mm": width, "preferred_mm": preferred,
                  "crop": crop, "rotation": rotation, "flipped": has_flip}
        try:
            if part is None or rotation % (90 * 60000):
                raise ValueError("外链图像或任意角度旋转需要核对原始图源")
            from image_fidelity import source_info
            record.update(source_info(archive.read(part), part))
            aspect = native_aspect(*record["native_size"], crop, quarter_turn=bool(rotation % (180 * 60000)))
            record["aspect"] = [aspect.numerator, aspect.denominator]
        except (KeyError, OSError, ValueError, etree.XMLSyntaxError, Image.DecompressionBombError) as error:
            record["problem"] = str(error)
        assets.append(record)
    return assets


def make_plan(segments):
    for flex in (0,5,10):
        try:
            plan = _plan(segments,flex)
            if flex:plan["flex"] = flex
            return plan
        except RedesignRequired:
            if flex==10:raise

def _plan(segments,flex):
    # A single Word picture remains one picture, including any artwork assembled inside it.
    assets = [asset for segment in segments for asset in segment["assets"]]
    count = len(assets)
    if count > 1 and count % 2:
        raise RedesignRequired(f"分图共 {count} 幅，左右配对要求偶数幅")
    if not assets or any("problem" in asset for asset in assets):
        raise RedesignRequired("需要核对图源、原稿裁切或图片比例")
    panels = [Panel(Fraction(*asset["aspect"]), asset["preferred_mm"] or
                    (BODY_WIDTH_MM if count == 1 else 65.0)) for asset in assets]
    if count == 1:
        tier, width = select_single_width(panels[0], max_height_mm=242,flex=flex)
        return {"kind": tier, "width_mm": width}
    if any(len(segment["assets"]) % 2 for segment in segments):
        raise RedesignRequired("原稿续图在一对分图中间断开，需核对分图锚点并按完整行排版")
    # Intersect the geometric constraints with every source's registered width.
    from figure_layout import PAIR_GAP_MM
    available = BODY_WIDTH_MM
    for i in range(0, count, 2):
        pair_sum = panels[i].aspect + panels[i+1].aspect
        for j in (i, i+1):
            original = assets[j].get("word_width_mm")
            if original:
                available = min(available, PAIR_GAP_MM + original * (100+flex)/100 * float(pair_sum / panels[j].aspect))
    plan = select_pair_grid(panels, available_mm=available,flex=flex)
    if max(plan.heights_mm) > 242:
        raise RedesignRequired("原比例下有一排分图高于正文可放置高度")
    return {"kind": "pair", "left_mm": plan.left_mm, "right_mm": plan.right_mm,
            "heights_mm": list(plan.heights_mm), "row_left_mm": list(plan.row_left_mm),
            "row_right_mm": list(plan.row_right_mm),
            "column_edge_delta_mm": plan.column_edge_delta_mm}


def scan_word_figures(path):
    """Return candidate anchors and unresolved items for visual/semantic review."""
    doc = Path(path)
    groups = defaultdict(list)
    with ZipFile(doc) as archive:
        body = etree.fromstring(archive.read("word/document.xml")).find("w:body", namespaces=NS)
        rels = etree.fromstring(archive.read("word/_rels/document.xml.rels"))
        relationships = {
            node.get("Id"): posixpath.normpath(posixpath.join("word", node.get("Target")))
            if not node.get("Target").startswith("/") else node.get("Target").lstrip("/")
            for node in rels if node.get("Target") and node.get("TargetMode") != "External"
        }
        body_nodes = list(body)
        candidates, claimed, seen, paragraph = [], set(), set(), -1
        widths = [BODY_WIDTH_MM] * len(body_nodes)
        current_width = BODY_WIDTH_MM
        for index in range(len(body_nodes) - 1, -1, -1):
            section = next(iter(xp(body_nodes[index], "./w:pPr/w:sectPr|self::w:sectPr")), None)
            if section is not None:
                size = next(iter(xp(section, "w:pgSz")), None)
                margins = next(iter(xp(section, "w:pgMar")), None)
                if size is not None and margins is not None:
                    key = "{" + NS["w"] + "}"
                    twips = int(size.get(key + "w", "11906")) - sum(
                        int(margins.get(key + edge, "0")) for edge in ("left", "right", "gutter"))
                    current_width = twips * 25.4 / 1440 if twips > 0 else BODY_WIDTH_MM
            widths[index] = current_width
        for index, node in enumerate(body_nodes):
            is_paragraph = etree.QName(node).localname == "p"
            if is_paragraph:
                paragraph += 1
            raw = text(node)
            assets = extract_assets(node, archive, relationships, widths[index])
            if assets:
                candidates.append((index, assets))
                seen.add(index)
            match = FIGURE.match(raw) if is_paragraph else None
            style = next(iter(xp(node, "./w:pPr/w:pStyle/@w:val")), "")
            if match and not style.lower().startswith("toc") and candidates:
                number = f"{match[1]}.{match[2]}" if match[1] else match[3]
                panels = [asset for _, found in candidates for asset in found]
                claimed.update(anchor for anchor, _ in candidates)
                first = candidates[0][0] if candidates else index
                titles = {}
                for item in body_nodes[first:index+1]:
                    chunks = MARKER.split(text(item))
                    for letter, title in zip(chunks[1::2], chunks[2::2], strict=True):
                        title = title.strip(" ：:，,。．.;；")
                        if title:
                            titles[letter.lower()] = title
                groups[number].append({"paragraph": paragraph, "caption": raw,
                                       "titles": titles, "assets": panels})
                candidates = []
            elif raw and not MARKER.match(raw) and not assets:
                candidates = []
    result = []
    for number, segments in groups.items():
        item = {"number": number, "segments": segments}
        try:
            item["layout"] = make_plan(segments)
        except RedesignRequired as error:
            item["issue"] = str(error)
        result.append(item)
    return {"figures": result, "unmatched_body_anchors": sorted(seen - claimed)}
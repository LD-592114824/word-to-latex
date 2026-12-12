"""Locate actual appendix material in body order, even after the bibliography."""
import re

TITLES = {
    'publications': '作者在攻读学位期间的论文目录',
    'achievements': '作者在攻读学位期间取得的科研成果目录',
    'projects': '作者在攻读学位期间参与的科研项目目录',
    'thesis-code': '学位论文相关代码',
    'dataset': '学位论文数据集',
}
FILES = tuple(k + '.tex' for k in (*TITLES, 'appendix'))
PATTERNS = (
    ('dataset', r'(?:学位)?论文数据集|数据集'),
    ('thesis-code', r'(?:(?:学位)?论文)?(?:相关)?(?:源|程序)?代码(?:清单|目录)?'),
    ('projects', r'(?:参与|参加|承担|主持)?的?(?:科研|研究)项目(?:目录|清单)?'),
    ('achievements', r'(?:取得|获得|完成)?的?(?:科研|学术|研究)?成果(?:目录|清单)?'),
    ('publications', r'(?:发表|撰写|投稿|发表及投稿)?的?(?:学术|研究)?论文(?:目录|清单)?'),
)

def classify(title):
    for key, canonical in TITLES.items():
        if title == canonical:
            return key
    short = re.sub(r'^(?:作者)?(?:在学期间|在校期间|在?攻读(?:博士|硕士|博[、和]硕士)?学位期间)', '', title)
    return next((k for k, pattern in PATTERNS if re.fullmatch(pattern, short)), None)

def scan_appendix(doc):
    from docx.table import Table
    active = False
    current = None
    pi = ti = -1
    parts, consumed, tables = {}, [], []
    for obj in doc.iter_inner_content():
        if isinstance(obj, Table):
            ti += 1
            if active:
                tables.append(ti)
                parts.setdefault(current or 'appendix', []).append(('table', ti))
            continue
        pi += 1
        if (obj.style.name or '').lower().startswith(('toc', '目录')):
            continue
        text = re.sub(r'\s+', '', obj.text).rstrip('：:')
        if text in ('致谢','参考文献','独创性声明','声明与授权书'):
            active, current = False, None
            continue
        if not active and re.search(r'\t\s*(?:\d+|[ivxIVX]+)\s*$',obj.text):
            continue
        parent = text.startswith('附录') and not text.endswith(('。','！','？')) and len(text)<55 and (text=='附录' or text[2:3] in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ.．、:' or classify(text[2:]) or obj.style.name.lower().startswith(('heading','标题')))
        title = text[2:] if parent else text
        label = re.match(r'^[A-Z][.．、:：]', title)
        if label:
            title = title[label.end():]
        elif parent:
            title = re.sub(r'^[A-Z]?[.．、:：]?', '', title)
        if not label and re.match(r'^[A-Z]',title) and classify(title[1:]):
            label = True
            title = title[1:]
        key = classify(title)
        if key and (parent or active or label or title in TITLES.values() or '期间' in title or title=='学位论文数据集'):
            active, current = True, key
            consumed.append(pi)
            continue
        if parent or (active and label and (obj.style.name.lower().startswith(('heading','标题')) or re.match(r'[\u4e00-\u9fff]',title)) and len(text)<45 and not text.endswith(('。','！','？'))):
            active, current = True, 'appendix'
            consumed.append(pi)
            if title:
                parts.setdefault(current, []).append(('heading', pi))
            continue
        if active:
            consumed.append(pi)
            if current == 'publications' and re.fullmatch(r'[①②]?已(?:发表|投稿)论文', text):
                kind = 'group'
            elif obj._p.xpath('.//w:drawing|.//w:object|.//w:pict|.//m:oMath|.//w:hyperlink'):
                kind = 'review'
            elif text:
                kind = 'paragraph'
            else:
                continue
            parts.setdefault(current, []).append((kind, pi))
    parts = {k:parts[k] for k in (*TITLES, 'appendix') if k in parts and
             any(t not in ('heading','group') for t, _ in parts[k])}
    return dict(parts=parts, paragraphs=consumed, tables=tables)

def bodies(scan, paragraphs, folder, blind, escape):
    """Plain lists only. A checked input file wins over generated text."""
    out = {}
    for key, events in scan['parts'].items():
        name = key + '.tex'
        # make_project handles the required university form for both prepare and convert.
        if blind or key == 'dataset' or (folder/name).is_file():
            continue
        if key == 'thesis-code' and all(t=='paragraph' for t,_ in events):
            lines = [r'\begin{enumerate}']
            items = []
            for _,i in events:
                text = paragraphs[i].text.strip()
                items.extend(l.strip() for l in text.splitlines() if l.strip())
            if len(items)%2==0 and all(re.fullmatch(r'https?://[^\s{}%\\#]+',url) for url in items[1::2]):
                for title,url in zip(items[::2],items[1::2]):
                    title = re.sub(r'^(?:\[\d+\]|\d+[.、．](?!\d))\s*', '', title)
                    lines.extend([r'\item '+escape(title)+r'\\',r'\url{'+url+'}'])
                out[name] = lines+[r'\end{enumerate}']
                continue
        if key == 'appendix' or any(t in ('review','heading') for t,_ in events):
            raise ValueError(f'请按原稿核对附录中的其他材料、链接或对象，提供 input/{name} 后再转换。')
        lines = []
        opened = False
        group = 0
        for t, i in events:
            if t == 'table':
                if opened:
                    lines.append(r'\end{enumerate}')
                    opened = False
                table = folder/f'appendix-table-{i+1}.tex'
                if not table.is_file():
                    raise ValueError(f'附录第 {i+1} 张表（按全文顺序）须保留原网格并统一五号，请先提供 input/{table.name} 或 input/{name}。')
                lines.append(table.read_text(encoding='utf-8-sig'))
                continue
            raw = paragraphs[i].text.strip()
            if re.match(r'^表\s*[A-Z0-9]',raw) or '$' in raw:
                raise ValueError(f'附录须核实表题或特殊字符，请提供 input/{name}。')
            if key == 'thesis-code':
                raise ValueError(f'请保留代码、网址或表题的原始结构，提供 input/{name}。')
            raw = re.sub(r'^(?:\[\d+\]|【\d+】|\d+[.、．](?!\d)|[（(]\d+[)）])\s*', '', raw)
            if key=='publications' and re.fullmatch(r'[①②]?\s*已(?:发表|投稿)论文[：:]?', raw):
                if opened:
                    lines.append(r'\end{enumerate}')
                    opened = False
                group += 1
                lines.append(r'\circled{'+str(group)+'}'+raw.lstrip('①② ').rstrip('：:'))
                continue
            if not opened:
                lines.append(r'\begin{enumerate}')
                opened = True
            lines.append(r'\item '+escape(raw))
        if opened:
            lines.append(r'\end{enumerate}')
        out[name] = lines
    return out

def blind_project(project):
    source = (project / 'main.tex').read_text(encoding='utf-8')
    source = re.sub(r'(?m)%.*$', '', source)
    cls = re.search(r'\\documentclass\s*\[([^]]*)\]', source)
    return bool(cls and re.search(r'(?:^|,)\s*blindtrail(?:\s*=\s*true)?\s*(?:,|$)', cls[1]))

def review_files(project):
    return [p for key in (*FILES, 'ack.tex') for name in (key, 'blind-'+key)
            if (p := project/'contents'/name).is_file()]

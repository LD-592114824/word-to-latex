"""The CQU thesis dataset is a named form, never a facsimile of a Word table."""
import re
from pathlib import Path

FIELDS = dict(zip(
    'keywords security classification university universitycode category level title parallel '
    'language author studentid institution institutioncode major direction duration year submitted '
    'supervisor rank chair formats'.split(),
    '关键词 密级 中图分类号 学位授予单位名称 学位授予单位代码 学位类别 学位级别 论文题名 并列题名 论文语种 '
    '作者姓名 学号 培养单位名称 培养单位代码 学科专业 研究方向 学制 学位授予年 论文提交日期 导师姓名 职称 '
    '答辩委员会主席 电子版论文提交格式'.split()))
LABELS = {v:k for k,v in FIELDS.items()}
LABELS.update({'论文总页数':'pages','论文页数':'pages','总页数':'pages','关键字':'keywords',
               '论文标题':'title','论文题目':'title','指导教师姓名':'supervisor','研究生学号':'studentid',
               '学位授予年份':'year','研究生姓名':'author','导师职称':'rank'})
FORM = r'\cquReferenceDataset'
ERROR = '请核实学位论文数据集，按 examples/components/dataset.tex 填写 input/dataset.tex，禁止复制原表。'

def label(text):
    return LABELS.get(re.sub(r'\s+', '', text).rstrip(':：'))

def read_table(table):
    """Match labels across two rows or in alternating label/value pairs."""
    if table._tbl.xpath('.//w:drawing|.//w:object|.//w:pict|.//m:oMath|.//w:tbl|.//w:checkBox|.//w:sdt'):
        raise ValueError('数据集含复杂对象。'+ERROR)
    result = {}
    previous = None
    def store(key,value):
        if key in result:
            raise ValueError('数据集有重复字段。'+ERROR)
        result[key] = ' '.join(value.split())
    for row in table.rows:
        cells = [cell.text.strip() for cell in {c._tc:c for c in row.cells}.values()]
        if previous is not None:
            if len(previous)!=len(cells):
                raise ValueError('数据集字段数量不匹配。'+ERROR)
            for key,value in zip(previous,cells):
                store(key,value)
            previous = None
            continue
        if not any(cells):
            continue
        if len(cells)==1 and cells[0].startswith(FIELDS['formats']) and label(cells[0]) is None:
            store('formats',cells[0][len(FIELDS['formats']):].lstrip(' ：:\n'))
            continue
        keys = [label(v) for v in cells]
        if all(keys):
            previous = keys
        elif len(keys)%2==0 and all(keys[::2]):
            for key,value in zip(keys[::2],cells[1::2]):
                store(key,value)
        else:
            raise ValueError('数据集存在未匹配的表格行。'+ERROR)
    if previous is not None:
        raise ValueError('数据集表头缺少对应的值行。'+ERROR)
    result.pop('pages',None)
    return result

def escape(value):
    mapping = {ord(k):'\\'+k for k in '&%$#_{}'}
    mapping.update({92:r'\textbackslash{}',94:r'\textasciicircum{}',126:r'\textasciitilde{}'})
    return value.translate(mapping)

def render(fields):
    if not any(v.strip() for v in fields.values()):
        return ''
    lines = []
    for k in FIELDS:
        v = escape(fields.get(k,''))
        if k=='formats':
            v=re.sub(r'(?<=）)\s*(?=[一-龥])',lambda m:r'\quad ',v)
        lines.append(r'\cquDatasetField{'+k+'}{'+v+'}')
    return '\n'.join(lines+[FORM,''])

def check_form(text):
    lines = [l.strip() for l in text.splitlines() if l.strip() and not l.lstrip().startswith('%')]
    if not lines:
        return False
    if lines[-1]!=FORM:
        raise ValueError(ERROR)
    used = set()
    nonempty = False
    for line in lines[:-1]:
        match = re.fullmatch(r'\\cquDatasetField\{([a-z]+)\}\{(.*)\}',line)
        if (not match or match[1] not in FIELDS or match[1] in used or
                re.search(r'\\(?:begin|includegraphics|input|resizebox|scalebox|fontsize|zihao|cquReferenceDataset)\b',line)):
            raise ValueError(ERROR)
        nonempty |= bool(match[2].strip())
        used.add(match[1])
    if not nonempty:
        raise ValueError('不得插入空数据集表单。'+ERROR)
    return True

def source_for(folder, blind=False):
    """Used for both prepare and convert. Never read identity fields in blind mode."""
    if blind:
        return ''
    folder = Path(folder)
    explicit = folder/'dataset.tex'
    if explicit.exists():
        data = explicit.read_text(encoding='utf-8-sig')
        if check_form(data):
            return data
    manuscript = folder/'manuscript.docx'
    if not manuscript.is_file():
        return ''
    from docx import Document
    from appendix_parts import scan_appendix
    doc = Document(manuscript)
    events = scan_appendix(doc)['parts'].get('dataset',[])
    if not events:
        return ''
    if len(events)!=1 or events[0][0]!='table':
        raise ValueError('数据集需逐项核实。'+ERROR)
    result = render(read_table(doc.tables[events[0][1]]))
    check_form(result)
    return result

def validate_project(project):
    from appendix_parts import blind_project
    if blind_project(project):
        return
    file = project/'contents/dataset.tex'
    present = file.is_file() and check_form(file.read_text(encoding='utf-8-sig'))
    # A deleted dataset must not silently disappear from a non-blind conversion.
    folder = project.parent.parent/'input'
    if not present and (folder/'manuscript.docx').is_file() and source_for(folder):
        raise ValueError('原稿含数据集但输出工程缺少参考表单。'+ERROR)

"""Bounded float placement for CQU. Keep Word order; rank only measured PDFs."""
from __future__ import annotations
import re, json, hashlib, shutil, argparse
from pathlib import Path
from functools import lru_cache
import layout_search as search
import pymupdf as pdf

ENV = re.compile(r'\\begin\{(figure\*?|cqupairedfigure|cqutable|table\*?|cqulongtable|cquheretable|longtable)\}(\[[^]]*\])?(.*?)\\end\{\1\}', re.S)
LABEL = re.compile(r'\\label\{([^}]+)\}|\\cquPairedFigureStart\{[^\n]*\}\{([^}]+)\}')
CN = {'figure':'图','table':'表'}
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def chapters(p):
    main = (p/'main.tex').read_text(encoding='utf-8-sig')
    files = [p/(s.removesuffix('.tex')+'.tex') for s in re.findall(r'(?m)^\s*\\(?:include|input)\{(contents/chapter[^}]*)\}',main)]
    return files or sorted((p/'contents').glob('chapter*.tex')) or [p/'main.tex']

def single_band(tier,mm,flex=0):
    if flex not in (0,5,10) or mm>150:return False
    if tier=='medium':
        return 120*(100-flex)/100<=mm and (mm<140 if not flex else mm<=140*(100+flex)/100)
    return tier=='full' and 140*(100-flex)/100<=mm

def figure_columns(block,key,issues):
    """Read the column before TeX applies a registered source width."""
    result=[]
    marks=search.FLEX.findall(block)
    if len(marks)!=block.count(r'\cquFigureFlex') or len(marks)>1:
        issues.append(key+' 每幅图只允许一个 0、5 或 10 的局部阈值')
    flex=int(marks[0]) if marks else 0
    if block.startswith(r'\begin{cqupairedfigure}'):
        m=search.HEAD.match(block)
        if not m:
            issues.append(key+' 无法识别双列栏宽，请按模板使用 mm');return []
        left,right=map(float,m.groups()[:2])
        if marks or block[m.end():].lstrip().startswith('['):
            issues.append(key+' 双列阈值只能写在两栏宽之后，取 [0]、[5] 或 [10]')
        flex=int(m[3] or 0)
        lo,hi=60*(100-flex)/100,75*(100+flex)/100
        if not (lo<=left<=hi and lo<=right<=hi and left+right<=144.000001):
            issues.append(key+' 双列超出许可范围，含 6 mm 间距整排不得超过 150 mm')
        return [dict(tier='pair',column_mm=w,flex=flex) for _ in range(block.count(search.ROW)) for w in (left,right)]
    for m in search.SINGLE.finditer(block):
        tier,num,name=m.groups();mm=float(num)
        if not single_band(tier,mm,flex):issues.append(f'{key} {tier} 栏宽 {num} mm 超出该档范围')
        cap=re.search(r'\\cquFigureSourceWidth\{'+re.escape(name)+r'\}\{([\d.]+)mm\}',block)
        if flex and (not cap or search.FLEX.search(block).start()>m.start()):
            issues.append(key+' 弹性单图须在图前登记真实 Word 宽度和阈值')
        result.append(dict(tier=tier,column_mm=mm,flex=flex,source_mm=float(cap[1]) if cap else None,filename=name))
    if len(result)!=block.count(r'\cqufigureimage'):
        issues.append(key+' 单图仅支持 medium [120,140) mm 和 full [140,150] mm，请核对档位与尺寸')
    return result

def check_widths(objects,lines,issues):
    """Compare requested columns with actual image boxes in the current TeX run."""
    boxes={}
    for line in lines:
        m=re.fullmatch(r'(\d+)\|([\d.]+)pt\|([\d.]+)pt\|(.+)',line)
        if m:boxes[int(m[1])]=(float(m[2])*25.4/72.27,float(m[3])*72/72.27,m[4])
    for obj in objects:
        if obj['type']!='figure':continue
        key=obj['key'];cols=obj.get('columns',[])
        if len(cols)!=obj['count']:issues.append(key+' 图宽记录数与图像数不一致');continue
        for offset,col in enumerate(cols):
            box=boxes.get(obj['first_image']+offset)
            if box is None:
                issues.append(key+' 缺少 main.cquimg 实测图宽，请重新编译');continue
            mm,h,name=box;flex=col.get('flex',0)
            col.update(actual_mm=mm)
            if col['tier']=='pair':
                if not 60*(100-flex)/100-.02<=mm<=75*(100+flex)/100+.02:issues.append(key+' 分图实测宽度越界')
                if offset%2:
                    total=cols[offset-1].get('actual_mm',0)+mm
                    if total>144.02:issues.append(key+' 分图实测总宽含间距超过 150 mm')
            else:
                target=col['column_mm']
                if col['source_mm'] is not None:target=min(target,col['source_mm']*(100+flex)/100)
                if name!=col['filename'] or mm<=0 or abs(target-mm)>.02:
                    issues.append(key+' 图源、登记宽度或实际排印尺寸不符')
                if obj['count']==1:obj.update(width_mm=mm,image_bp=h)

# Validate the source as well as the PDF. Caption line breaks survive even
# when the plain text extracted from two PDFs happens to be identical.
TITLE_OVERRIDE=re.compile(
    r'\\\\|\\(?:newline|linebreak|break|par|centering|raggedleft|raggedright|'
    r'captionsetup|vspace|hspace|hfill|vfill|looseness|allowbreak|mbox|makebox|parbox|'
    r'fontsize|zihao|linespread|setstretch|baselineskip|resizebox|scalebox|shortstack|'
    r'bfseries|itshape|small|footnotesize|scriptsize|tiny|large|Large|setlength)\b|'
    r'\\begin\{(?:center|flushleft|flushright|minipage|tabular)\}')
def caption_issues(raw,key):
    if re.search(r'\\(?:captionsetup|bicaption|captionof|caption|captionstyle)\b',raw):
        return [key+' 禁止局部改写图题样式，请用模板的 cqufigurecaption']
    titles=[]
    try:
        for tag,n,fields in [(search.CAP,2,(0,1)),(search.ROW,5,(2,4)),(search.START,2,(0,))]:
            for m in re.finditer(re.escape(tag)+r'(?![a-zA-Z])',raw):
                vals,rest=search.args(raw[m.end():],n)
                titles.extend(vals[i] for i in fields)
                if tag==search.CAP:
                    rest=rest.lstrip()
                    if rest.startswith('['):
                        optional,sep,rest=rest[1:].partition(']')
                        if not sep:raise ValueError('short title')
                        titles.append(optional)
                    vals,_=search.args(rest,1)
                    titles.append(vals[0])
    except (ValueError,IndexError):
        return [key+' 图题参数无法识别，请恢复模板原样并检查']
    if any(TITLE_OVERRIDE.search(value) or re.search(r'\n[ \t]*\n',value) for value in titles):
        return [key+' 图题格式固定，中英文各自连续自动折行，不得手动分行、装箱或修改格式']
    return []

# Detect local overrides in prose. Do not interpret examples or math as prose.
_NONPROSE = re.compile(
    r'\\begin\{(verbatim\*?|lstlisting|minted|cqulisting|cqulonglisting|'
    r'equation\*?|cquequation|align\*?|gather\*?|displaymath|math)\}.*?\\end\{\1\}'
    r'|\\verb\*?([^\s\w]).*?\2|\\\(.*?\\\)|\\\[.*?\\\]'
    r'|(?<!\\)\$\$.*?(?<!\\)\$\$|(?<!\\)\$[^\n$]*?(?<!\\)\$',re.S)
_SPACING_OVERRIDE = re.compile(
    r'\\(?:looseness|tolerance|pretolerance|spaceskip|xspaceskip|CJKglue|CJKecglue|'
    r'kanjiskip|xkanjiskip|ziju|CJKspace|textls|lsstyle|SetTracking)\b'
    r'|\\(?:addfontfeatures?|addCJKfontfeatures?|xeCJKsetup|microtypesetup)\s*\{'
    r'[^{}]*(?:LetterSpace|WordSpace|CJKglue|CJKecglue|tracking)\s*=')
def spacing_issues(source,filename):
    """Check common TeX controls. Complex macros still need visual review."""
    def mask(m):
        return re.sub(r'[^\n]', ' ',m[0])
    clean=re.sub(r'(?<!\\)%[^\n]*',mask,source)
    clean=_NONPROSE.sub(mask,clean)
    clean=ENV.sub(mask,clean)
    out=[]
    if re.search(r'\\mbox\s*\{[^{}\n]*\\ref\{[^}]+\}[^{}\n]*\\ref\{',clean):
        out.append(filename+' 禁止将相邻引用装箱调页')
    for m in _SPACING_OVERRIDE.finditer(clean):
        line=clean.count('\n',0,m.start())+1
        out.append(f'{filename}:{line} 正文字距或断行覆盖 {m[0]}，请恢复模板自然断行')
    return out

def scan(p):
    objects=[]; issues=[]; offset=0; refs={}; seq=0
    for f in chapters(p):
        issues.extend(spacing_issues(f.read_text(encoding='utf-8-sig'),f.name))
        text=re.sub(r'(?<!\\)%[^\n]*','',f.read_text(encoding='utf-8-sig'))
        body=ENV.sub(lambda m:' '*len(m[0]), text)
        if r'\cquFigureFlex' in body:issues.append(f'{f.name} 图宽阈值必须在图环境内局部设置')
        if re.search(r'\\captionsetup\s*(?:\[\s*(?:sub)?figure\s*\]|\{)',body):
            issues.append(f'{f.name} 禁止在正文覆盖模板的图题样式')
        for raw in re.finditer(r'([图表])[\s~]*(\d+(?:\.\d+)+)',body):
            issues.append(f'{f.name} 存在未链接的正文图表号 {raw[1]}{raw[2]}，请核实首引')
        for z in re.finditer(r'\\(?:ref|autoref|cref)\*?\{([^}]+)\}',body):
            refs.setdefault(z[1],[]).append([f.name,text.count('\n',0,z.start())+1])
        for m in ENV.finditer(text):
            # Require true paragraph separators, not just line breaks.
            before,after=text[:m.start()].rstrip(' \t'),text[m.end():].lstrip(' \t')
            if m[1]=='cqupairedfigure':
                if r'\cquContinuePairedFigure' in m[3] and before.rstrip().endswith(r'\end{cqupairedfigure}'):before=''
                if after.lstrip().startswith(r'\begin{cqupairedfigure}'):after=''
            if (before.strip() and not re.search(r'\n[ \t]*\n\Z|\\par\s*\Z',before)
                or after.strip() and not re.match(r'\n[ \t]*\n|\\par\b',after)):
                issues.append(f"{f.name} 第 {text.count(chr(10),0,m.start())+1} 行图表缺少独立段落边界，回查原稿，禁止拆段")
            kind='figure' if 'figure' in m[1] else 'table'
            k=LABEL.search(m[3])
            key=next(filter(None,k.groups())) if k else None
            if m[1]=='cqulongtable':
                arg=re.match(r'\s*\{([^}]+)\}',m[3])
                if arg:key=arg[1]
            n=m[3].count(r'\cqufigureimage')+2*m[3].count(r'\cqufigurepairrow')
            if kind=='figure':
                issues.extend(caption_issues(m[0],key or (objects[-1]['key'] if objects else f.name)))
            cols=figure_columns(m[0],key or (objects[-1]['key'] if objects else f.name),issues) if kind=='figure' else []
            if r'\cquContinuePairedFigure' in m[3] and objects and objects[-1]['type']=='figure':
                if cols and objects[-1]['columns'] and cols[0]['flex']!=objects[-1]['columns'][0]['flex']:
                    issues.append(objects[-1]['key']+' 续图必须沿用相同阈值')
                objects[-1]['columns'].extend(cols)
                objects[-1]['count']+=n;offset+=n;continue
            if not key:
                issues.append(f'{f.name} 有未登记标签的{CN[kind]}'); key=f'?{len(objects)}'
            if any(o['key']==key for o in objects):issues.append('标签重复 '+key)
            objects.append(dict(key=key,type=kind,file=f.name,line=text.count('\n',0,m.start())+1,
                                first_image=offset+1,count=n,columns=cols))
            offset+=n
    for o in objects:o['ref_lines']=refs.get(o['key'],[])
    return objects,issues

def geometry(log):
    v=re.findall(r'v-part:\(T,H,B\)=\(([\d.]+)pt,\s*([\d.]+)pt,',log)
    if not v:raise ValueError('不能从 main.log 确认版心高度')
    return tuple(float(x)*72/72.27 for x in v[-1])

def check_distance(a,b,h,cap=1.5):
    d=b[0]-a[0]+(b[1]-a[1])/h
    return d,0<=d<=min(cap,1.5)

HEADING=re.compile(r'(?:chapter\.\d+|section\.\d+\.\d+|subsection\.\d+\.\d+\.\d+|subsubsection\.\d+\.\d+\.\d+\.\d+)')
def heading_path(name):
    return tuple(name.split('.')[1:]) if HEADING.fullmatch(name) else ()

def in_figure_scope(owner,target):
    """Use numeric components. A heading owns its own text and its descendants."""
    a,b=heading_path(owner),heading_path(target)
    return bool(a) and b[:len(a)]==a

def visible_bottom(page,top,height):
    # Measure ink in the printable column, including clipped vector drawings.
    # Skip empty duplex versos. Search downward from the bottom in small bands.
    floor=top+height
    y=floor+6
    while y>top:
        start=max(top,y-(60 if y>=floor else 160))
        m=page.get_pixmap(matrix=pdf.Matrix(4,4),colorspace=pdf.csGRAY,alpha=False,
                          annots=False,clip=pdf.Rect(0,start,page.rect.width,y))
        buf=m.samples
        for i in range(m.height-1,-1,-1):
            if min(buf[i*m.stride:(i+1)*m.stride],default=255)<200:
                return (m.y+i+1)/4
        y=start
    return None

def audit(p, config=None, *, file=None, mapping=None):
    p=Path(p);cfg=config or {};limit=min(1.5,float(cfg.get('max_pages',1.5)))
    objects,issues=scan(p)
    for o in objects:
        if any(c['flex']>cfg.get('max_flex_percent',10) for c in o['columns']):
            issues.append(o['key']+' 图宽例外超过当前配置')
    labels={}
    for f in [p/'main.aux',*(p/'contents').glob('*.aux')]:
        if f.is_file():
            for line in f.read_text(encoding='utf8',errors='replace').splitlines():
                m=re.match(r'\\newlabel\{([^}]+)\}\{\{([^{}]+)\}\{([^}]+)\}.*?\}\{((?:figure|table|longtable)[^{}]*)\}\{',line)
                if m:labels[m[1]]=(m[2],m[4])
    if mapping is not None:labels=mapping
    log=(p/'main.log').read_text(encoding='utf8',errors='ignore')
    top,h=geometry(log)
    path=Path(file) if file else p/'main.pdf'
    doc=pdf.open(path);names=doc.resolve_names()
    if len(doc)==0:raise ValueError('PDF 未完成写入')
    def xy(k):
        d=names[k];i=d['page']
        if i<0:raise ValueError(k+' 的位置未知')
        return i,doc[i].rect.height-d['to'][1]
    cuts=sorted((xy(k),k) for k in names if HEADING.fullmatch(k))
    if any(o['type']=='figure' for o in objects):
        # Do not silently demote a subsection if its PDF destination is absent.
        bodytex='\n'.join(re.sub(r'(?<!\\)%[^\n]*','',f.read_text(encoding='utf-8-sig')) for f in chapters(p))
        for level in ('section','subsection','subsubsection'):
            expected=len(re.findall(r'(?m)^\s*\\'+level+r'\s*(?:\[[^\]]*\]\s*)?\{',bodytex))
            if expected>sum(k.startswith(level+'.') for _,k in cuts):
                issues.append(f'{level} 层级锚点缺失，不能可靠核验插图归属')
        if re.search(r'(?m)^\s*\\(?:sub)*section\s*\*\s*\{',bodytex):
            issues.append('正文有无编号小节，须补充边界锚点并复核插图归属')
    start=min((v[0] for v,k in cuts if k.startswith('chapter.')),default=0)
    if objects and not cuts:issues.append('缺少原生章、节定位标记，不能确认正文首引')
    end=min([page-1 for _,title,page in doc.get_toc() if re.sub(r'\s','',title) in ('参考文献','References','Bibliography') and page-1>start]+[len(doc)])
    pairs={}
    for k in names:
        match=re.fullmatch(r'cqupara\.(\d+)\.([be])',k)
        if match:pairs.setdefault(int(match[1]),{})[match[2]]=xy(k)
    paragraphs=[];interruptions=[]
    for serial,v in sorted(pairs.items()):
        if not any(start<=a[0]<end for a in v.values()):continue
        if set(v)!={'b','e'} or v['e']<v['b']:
            issues.append(f'段落 {serial} 的起止标记缺失或倒置')
            continue
        paragraphs.append((serial,v['b'],v['e']))
    if objects and not paragraphs:issues.append('缺少正文段落标记，须用新版模板重新编译')
    for a,b in zip(paragraphs,paragraphs[1:]):
        if b[0]!=a[0]+1:issues.append(f'段落编号在 {a[0]} 后不连续')
    def sec(x):return next((k for v,k in reversed(cuts) if v<=x),'')
    @lru_cache(None)
    def spans(i):
        return [s for b in doc[i].get_text('dict',flags=0)['blocks'] for l in b.get('lines',[]) for s in l['spans'] if s['text'].strip()]
    links={}; tails=[]
    chapters_at=[(x[0],k) for x,k in cuts if k.startswith('chapter.')]
    chapter_for=lambda page:next((k for j,k in reversed(chapters_at) if j<=page),'')
    # On duplex output the page before a new chapter can be a blank verso.
    # Count the last printed body page of each chapter instead.

    for i in range(start,end):
        page=doc[i]
        for l in page.get_links():
            k=l.get('nameddest','')
            if not k.startswith(('figure.','table.','longtable.')):continue
            rect=l['from']
            if not top-5 <= rect.y1 <= top+h+10:continue
            hits=[s for s in spans(i) if pdf.Rect(s['bbox']).intersects(rect)]
            if not hits:continue
            y=max(hits,key=lambda s:(pdf.Rect(s['bbox'])&rect).get_area())['origin'][1]
            links.setdefault(k,[]).append((i,y,rect.x0))
        bottom=visible_bottom(page,top,h)
        if bottom is not None:
            gap=top+h-bottom
            if gap<-.26:issues.append(f'PDF 第 {i+1} 页内容超出版心下缘 {-gap:.3f} bp')
            tails.append(dict(page=i+1,tail=max(0,gap)/h,gap_bp=max(0,gap),terminal=False,chapter=chapter_for(i)))
    for x in {v['chapter']:v for v in tails}.values():x['terminal']=True
    prev=None
    for o in objects:
        label=o['key']; kind=o['type']
        try:
            num,k=labels[label];o.update(number=num,destination=k)
            i,y=xy(k)
            if kind=='figure':
                if o['count']<1:raise ValueError('未登记图像上缘')
                anchors=[xy('cquimage.'+str(j)) for j in range(o['first_image'],o['first_image']+o['count'])]
                obj=anchors[0]
                if i!=obj[0] or abs(y-obj[1])>40:raise ValueError('图号链接与图片锚点不一致')
                if any(b[0]-a[0] not in (0,1) for a,b in zip(anchors,anchors[1:])):raise ValueError('续图不连续')
            else:
                candidates=[]
                for b in doc[i].get_text('blocks'):
                    if re.match(r'表\s*'+re.escape(num)+r'(?![\d.])',b[4].strip()) and abs(b[1]-y)<80:candidates.append(b[1])
                if not candidates:raise ValueError('不能确认中文表题上缘')
                obj=(i,min(candidates,key=lambda v:abs(v-y)));anchors=[obj]
            if prev and obj<prev:issues.append(label+' 图表顺序变化')
            prev=anchors[-1]
            refs=sorted(links.get(k,[]))
            if not refs:raise ValueError('未识别正文首引，请核对手写编号或缺失引用')
            if not o['ref_lines'] or len(refs)!=len(o['ref_lines']):
                issues.append(label+' 正文引用数与 PDF 链接数不一致，须复核')
            ref=refs[0][:2]
            rows=[];owner=sec(ref);targets=[]
            for anchor in anchors:
                value,ok=check_distance(ref,anchor,h,limit)
                if not ok:issues.append(f'{label} 第 {anchor[0]+1} 页图表距首引 {value:.6f} 页')
                target=sec(anchor)
                if target not in targets:targets.append(target)
                if chapter_for(ref[0])!=chapter_for(anchor[0]):
                    issues.append(label+' 跨章')
                elif kind=='figure':
                    if not in_figure_scope(owner,target):
                        o['outside_scope']=True
                        msg=f'{label} 第 {anchor[0]+1} 页越过首引所属小节 {owner} → {target}'
                        if msg not in issues:issues.append(msg)
                    elif owner!=target:o['in_descendant']=True
                elif heading_path(owner)[:2]!=heading_path(target)[:2]:
                    o['cross_section']=True
                    if not cfg.get('allow_cross_section',True):issues.append(label+' 越过所属节')
                for serial,left,right in paragraphs:
                    if left<anchor<right and (label,serial) not in interruptions:
                        interruptions.append((label,serial))
                        issues.append(f'{label} 插入段落 {serial} 中间')
                if not rows or rows[-1]['page']!=anchor[0]+1 or abs(rows[-1]['y']-anchor[1])>.1:
                    rows.append(dict(page=anchor[0]+1,y=anchor[1],distance=value,heading=target))
            o['rows']=rows
            d=rows[0]['distance'];dist=rows[-1]['distance']
            o.update(ref_page=ref[0]+1,ref_y=ref[1],page=obj[0]+1,y=obj[1],distance=d,last_distance=dist,
                     refs=len(refs),section=owner,placed_sections=targets,positions=[[a+1,b] for a,b in anchors])
        except (KeyError,ValueError,IndexError) as e:issues.append(f'{label} 定位失败 {e}')
    if len([k for k in names if k.startswith('cquimage.') and start<=names[k]['page']<end])!=sum(o['count'] for o in objects):
        issues.append('正文图像登记数与 PDF 不一致')
    for ext in ['lof','lot']:
        f=p/('main.'+ext)
        if f.exists() and not mapping:
            for k in re.findall(r'\}\{((?:figure|table|longtable)\.[^{}]+)\}',f.read_text(encoding='utf8')):
                if k in names and start<=names[k]['page']<end and not any(o.get('destination')==k for o in objects):
                    issues.append('索引对象未纳入源码清单 '+k)
    if not mapping and re.search(r'Overfull \\[hv]box|Float too large|There were undefined references|multiply defined|Label\(s\) may have changed|CQU print layout requires a rerun',log):
        issues.append('检查编译日志，存在越界或引用/印刷模式未稳定')
    chapter_files={chapter_for(o['ref_page']-1):o['file'] for o in objects if 'ref_page' in o}
    for v in tails:v['file']=chapter_files.get(v['chapter'],'')
    pitch=float(cfg.get('line_bp',20))
    if not 0<pitch<100:raise ValueError('请按正文行距设置 line_bp')
    threshold=pitch/h
    # Current TeX image dimensions are more accurate than the nominal width.
    dims=p/'main.cquimg'
    check_widths(objects,dims.read_text(encoding='utf8',errors='replace').splitlines() if dims.exists() else [],issues)
    for x in tails:
        x['lines']=x['gap_bp']/pitch
        x['over']=not x['terminal'] and x['gap_bp']>pitch
        x['level']='章末另计' if x['terminal'] else ('必须复排' if x['over'] else '达标')
        x['mm']=round(x['gap_bp']*25.4/72,2)
    score=search.rank(issues,tails,len(doc))
    support=[x for folder in ['contents','ref','figures'] for x in (p/folder).rglob('*') if x.is_file() and x.suffix.lower() in ('.tex','.bib','.pdf','.png','.jpg','.jpeg','.svg')]
    report=dict(flow_line_bp=pitch,over_pages=[x['page'] for x in tails if x['over']],pdf_sha256=sha(path),source_sha256={str(f.relative_to(p)):sha(f) for f in [p/'main.tex',*chapters(p),*support,*p.glob('*.cfg'),*p.glob('*.sty'),*p.glob('*.cls')]},
                body_start=start+1,body_end=end,pages=len(doc),top=top,height=h,limit=limit,objects=objects,issues=issues,
                paragraphs=json.loads(json.dumps(paragraphs)),interruptions=interruptions,score=score,tails=tails,warning_threshold=threshold)
    doc.close()
    return report

def write_report(r,build):
    build=Path(build);build.mkdir(parents=True,exist_ok=True)
    lines=['# 正文图表距离检查','',f"共 {len(r['objects'])} 个对象，问题 {len(r['issues'])} 项。页码为 PDF 物理页序，位置单位 bp。",'',
           '|标签|首次引用页|图表页|距首引（页）|末排距首引（页）|','|---|---:|---:|---:|---:|']
    for o in r['objects']:
        if 'distance' in o:lines.append('|{key}|{ref_page}|{page}|{distance:.5f}|{last_distance:.5f}|'.format(**o))
    lines+=['',f"已核对 {len(r['paragraphs'])} 对正文排版起止标记，段中插入 {len(r['interruptions'])} 处。标记含标题，源稿自然段需另行比对。"]
    for o in r['objects']:
        if len(o.get('rows',[]))>1:
            lines.append("- "+o['key']+" 各排距整组首引（页） "+' / '.join(f"{v['distance']:.6f}" for v in o['rows']))
    lines+=['','## 首引与实际落点的标题层级','',
            '|对象|首引所在标题|排版所在标题|结果|','|---|---|---|---|']
    for o in r['objects']:
        sec=o.get('section','')
        at=o.get('placed_sections',[])
        state=('待复核' if not sec or not at else '越界' if o.get('outside_scope') else
               '进入所属下级' if o.get('in_descendant') else '同节' if at==[sec] else '表格另计')
        lines.append('|'+o['key']+'|'+sec.partition('.')[2]+'|'+'、'.join(v.partition('.')[2] for v in at)+'|'+state+'|')
    lines+=['','## 图宽核验（mm）','','|对象|档位|栏宽|原登记宽|阈值|实测图宽|','|---|---|---:|---:|---:|---:|']
    for obj in r['objects']:
        for j,c in enumerate(obj.get('columns',[]),1):
            name=obj['key']+(f' / {j}' if obj['count']>1 else '')
            actual=f"{c['actual_mm']:.4f}" if 'actual_mm' in c else '缺测'
            lines.append(f"|{name}|{c['tier']}|{c['column_mm']:g}|{c.get('source_mm') or '—'}|{c['flex']}%|{actual}|")
    crossed=[o['key'] for o in r['objects'] if o.get('cross_section')]
    lines+=['','同章跨二级标题的表格 '+('、'.join(crossed) or '无'),'','## 待核实',*['- '+x for x in r['issues']],
            '',f"## 正文页尾余量（上限一行，即 {r['flow_line_bp']:g} bp，章末另计）",
            '','|PDF 页|余量 bp|折合行数|结果|','|---:|---:|---:|---|']
    special=['# 余量超过一行的非章末页','','按 PDF 物理页序列出。','']
    for x in r['tails']:
        lines.append('|{page}|{gap_bp:.3f}|{lines:.3f}|{level}|'.format(**x))
        if x['over']:
            neighbors=[o['key'] for o in r['objects'] if o.get('page') in (x['page'],x['page']+1) or o.get('ref_page')==x['page']]
            special.append(f"- PDF 第 {x['page']} 页余 {x['gap_bp']:.3f} bp，邻近图表 "+('、'.join(neighbors) or '无已登记对象'))
    if len(special)==4:special.append('无超标页。')
    r['whitespace_review']=search.review(r)
    for row in r['whitespace_review']:
        special.append(f"  * PDF 第 {row['page']} 页，{row['file']}。该章测量 {row['tested']} 组，硬约束通过 {row['valid']} 组。{row['reason']}")
    notes=r.get('search_notes' ,['当前仅检查，未运行联合试排。'])
    lines+=['',*notes,'','超过一行的页面详见 whitespace_review.md。']
    special+=['',*notes,'','完整候选与不合格原因见 float_layout.md。']
    (build/'float_layout.json').write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf8')
    (build/'whitespace_review.md').write_text('\n'.join(special)+'\n',encoding='utf8')
    if 'trials' in r:
        lines+=['','## 试排记录','采用 '+r['selected'],
                '依次比较硬约束问题数、超过一行的页数、总超额行数、最大超额行数、总页数、章内余量总行数。']
        for trial in r['trials']:
            lines.append('- '+trial['candidate']+' '+str(trial.get('score',''))+' '+str(trial['issues']))
    (build/'float_layout.md').write_text('\n'.join(lines)+'\n',encoding='utf8')

def options(p, config=None):
    import yaml
    f=Path(config) if config else Path(p).resolve().parents[1]/'migration_config.yaml'
    if not f.exists():f=Path(p)/'layout-policy.yaml'
    data=(yaml.safe_load(f.read_text(encoding='utf-8-sig')) or {}) if f.exists() else {}
    cfg=data.get('layout_policy',{})
    cfg.pop('paragraph_window',None) # legacy fixed windows must not cap adaptive moves
    if cfg.get('mode','bounded') not in ('bounded','locked','audit'):raise ValueError('layout_policy.mode')
    for key in ('ideal_fraction','normal_fraction','warn_fraction'):cfg.pop(key,None)
    cfg.setdefault('max_flex_percent',10)
    if type(cfg['max_flex_percent']) is not int or cfg['max_flex_percent'] not in (0,5,10):
        raise ValueError('max_flex_percent 应为 0、5 或 10')
    cfg.setdefault('linked_pages',True)
    cfg.setdefault('linked_beam',6)
    if type(cfg['linked_beam']) is not int or not 1<=cfg['linked_beam']<=32:
        raise ValueError('linked_beam 应为 1 至 32 的整数')
    cfg.setdefault('allow_resize',True)
    cfg.setdefault('figure_scope','subtree')
    if cfg['figure_scope']!='subtree':raise ValueError('figure_scope 须为 subtree')
    cfg.setdefault('allow_cross_section',True)
    cfg.setdefault('line_bp',20)
    cfg['min_width_mm']=max(120.,float(cfg.get('min_width_mm',120)))
    if cfg['min_width_mm']>150:raise ValueError('单图最小栏宽不能超过 150 mm')
    cfg.setdefault('allow_table_pitch',True)
    if not 0<float(cfg.get('max_pages',1.5))<=1.5:raise ValueError('max_pages 应在 0 至 1.5 之间')
    for name in ('linked_pages','allow_legacy_h','allow_resize','allow_cross_section','allow_table_pitch'):
        if name in cfg and not isinstance(cfg[name],bool):raise ValueError(name+' 必须是布尔值')
    return cfg

def optimize(p,build,engine,env,config=None):
    import sys
    p=Path(p).resolve();build=Path(build).resolve()
    build.mkdir(exist_ok=True,parents=True)
    return search.run(p,build,engine,env,options(p,config),sys.modules[__name__])

def runs_hash(src):
    return hashlib.sha256(b''.join(src.values())).hexdigest()[:16]

def gate(p,build,config=None):
    saved=Path(build)/'float_layout.json'
    if not saved.exists():raise SystemExit('请先运行 compile，缺少图表位置报告')
    old=json.loads(saved.read_text(encoding='utf8'))
    p=Path(p).resolve()
    cfg=options(p,config)
    result=audit(p,cfg)
    if result['over_pages']:
        write_report(result,Path(build)/'float_recheck')
        raise SystemExit('以下非章末页的余量超过一行，暂不打包 '+str(result['over_pages']))
    if result['issues'] or any(old.get(k)!=result[k] for k in ('source_sha256','pdf_sha256','objects','limit','paragraphs','interruptions')):
        write_report(result,Path(build)/'float_recheck')
        raise SystemExit('图表宽度、距离、位置或文件一致性核验未通过，请重新编译并检查 build/float_recheck')
    return result

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('project',type=Path)
    ap.add_argument('build',type=Path)
    ap.add_argument('--config')
    ap.add_argument('--optimize',action='store_true')
    args=ap.parse_args()
    if args.optimize:
        import os
        r=optimize(args.project,args.build,shutil.which('xelatex') or 'xelatex',os.environ.copy(),args.config)
    else:
        cfg=options(args.project,args.config)
        r=audit(args.project,cfg)
        saved=args.build/'float_layout.json'
        if saved.exists():
            prev=json.loads(saved.read_text(encoding='utf8'))
            if prev.get('policy_id')==search.policy_id(args.project,cfg) and all(prev.get(k)==r[k] for k in ('pdf_sha256','source_sha256','objects','score','paragraphs')):
                for field in ('flow_trace','trials','retried','policy_id','selected','limited','mode','baseline','search_notes'):
                    if field in prev:r[field]=prev[field]
        write_report(r,args.build)
    print(len(r['objects']),r['score'],r['issues'],'超一行的非章末页',r['over_pages'])
    raise SystemExit(bool(r['issues'] or r['over_pages']))

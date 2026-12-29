"""Search measured, paragraph-safe CQU layouts. Only a verified real PDF may win."""
from __future__ import annotations
import hashlib, itertools, json, re, shutil, subprocess, tempfile
from pathlib import Path
from dataclasses import dataclass
from table_layout import args, parse, ENV as TABLE

# Use the measured line pitch, independent of page size.
def exceeded(row):
    return not row['terminal'] and row['lines']>1

def rank(issues,tails,pages):
    g=[v['lines'] for v in tails if not v['terminal']]
    excess=[x-1 for x in g if x>1]
    return [len(issues),len(excess),round(sum(excess),6),round(max(excess,default=0),6),pages,round(sum(g),6)]

def digest(x):
    return hashlib.sha256(x).hexdigest()

def policy_id(p,cfg):
    lock=p/'table-layout.json'
    return digest(json.dumps([cfg,"linked-pages-v5",digest(Path(__file__).read_bytes()),digest(Path(__file__).with_name('linked_layout.py').read_bytes()),digest(lock.read_bytes()) if lock.is_file() else None],
                            sort_keys=True,ensure_ascii=False).encode())


def plain(s):
    s=s.strip()
    # Only this balanced, single-paragraph widow-control wrapper may move intact.
    wrapped=re.fullmatch(r'\\begingroup\\widowpenalty=10000\\relax\s+(.+?)\\par\\endgroup',s,re.S)
    if wrapped:s=wrapped[1].strip()
    return (bool(s) and s[0] not in '\\%{}$&' and '%' not in re.sub(r'(?<!\\)\\%', '', s) and
            not re.search(r'\\(?:begin|end|chapter|(?:sub)*section|paragraph|input|include|label|par|footnote|item|vspace|clearpage|newpage|cqu\w+|caption|FloatBarrier|pagebreak|(?:end|begin)group)\b|\\\[|\\\]|\$\$',s)
            and s.count('{')==s.count('}') and s.endswith(('。','！','？','”','.', '!', '?')))

PAIR='cqupairedfigure'
OPEN=r'\begin{cqupairedfigure}'
END=r'\end{cqupairedfigure}'
ROW=r'\cqufigurepairrow'
START=r'\cquPairedFigureStart'
CONT=r'\cquContinuePairedFigure'
CAP=r'\cqufigurecaption'
SINGLE=re.compile(r'\\cqufigureimage\{(medium|full)\}\{([0-9.]+)mm\}\{([^{}]+)\}')
FLEX=re.compile(r'\\cquFigureFlex\{(0|5|10)\}[ \t]*(?:\r?\n)?')
HEAD=re.compile(r'\\begin\{cqupairedfigure\}(?:\[[^]]*\])?\{([\d.]+)mm\}\{([\d.]+)mm\}(?:\[(0|5|10)\])?')
REF=re.compile(r'\\(?:ref|autoref|cref)\*?\{([^}]+)\}')
BLOCK=re.compile(r'(\r?\n[ \t]*\r?\n(?:[ \t]*\r?\n)*)')
def pieces(text):
    # Consecutive parts of one figure remain indivisible in the paragraph list.
    blocks=BLOCK.split(text)
    for i in range(len(blocks)-1,1,-2):
        if (blocks[i].lstrip().startswith(OPEN) and CONT in blocks[i].split(ROW)[0]
                and blocks[i-2].rstrip().endswith(END)):
            blocks[i-2:i+1]=[''.join(blocks[i-2:i+1])]
    return blocks

def group_data(s):
    """Only the canonical editable two-column template. No caption rewriting."""
    if '%' in s.replace(r'\%',''):return
    lines=[x.strip() for x in s.splitlines() if x.strip()]
    head=lines[0]; first=HEAD.fullmatch(head)
    if not first:return
    rows=[]; parts=[]; cap=None; key=None; short=None
    for j,chunk in enumerate(s.strip().split(END)[:-1]):
        lines=[x.strip() for x in chunk.splitlines() if x.strip()]
        if not lines or lines.pop(0)!=head or cap is not None:return
        if j:
            if not lines or lines.pop(0)!=CONT:return
        elif lines and lines[0].startswith(START):
            (short,key),rest=args(lines.pop(0)[len(START):],2)
            if rest.strip():return
        old=len(rows)
        while lines and lines[0].startswith(ROW):
            row=lines.pop(0)
            values,rest=args(row[len(ROW):],5)
            if rest.strip() or not re.fullmatch(r'[\d.]+mm',values[0]) or not all(values[i].strip() for i in (2,4)):return
            rows.append(row)
        parts.append(len(rows)-old)
        if not parts[-1]:return
        if lines and lines[0]==CAP+'boundary':lines.pop(0)
        if lines:
            cap=lines.pop(0)
            if not cap.startswith(CAP+'{'):return
            (title,cn,en),rest=args(cap[len(CAP):],3)
            if not key:
                short=title
                label=re.fullmatch(r'\\label\{([^}]+)\}',lines.pop(0) if lines else '')
                if not label:return
                key=label[1]
            if rest.strip() or short!=title or lines:return
    if not cap or not key or not s.rstrip().endswith(END):return
    return head,short,key,rows,tuple(parts),cap

def split_options(s,resize,level=0):
    try:data=group_data(s)
    except (ValueError,IndexError):return
    if not data:return
    head,short,key,rows,parts,cap=data
    n=len(rows)
    if n<1:return
    nl='\r\n' if '\r\n' in s else '\n'
    widths=list(map(float,HEAD.fullmatch(head).groups()[:2]))
    # Two-page partitions, existing splits and additional intact-row partitions.
    cuts=[parts]+[(i,n-i) for i in range(n-1,0,-1)]+[(n,)]
    for k in range(2,min(n,5)):
        for ab in itertools.islice(itertools.combinations(range(1,n),k),24):
            cuts.append(tuple(b-a for a,b in zip((0,)+ab,ab+(n,))))
    cuts=list(dict.fromkeys(cuts))
    baseline=int(HEAD.fullmatch(head)[3] or 0)
    scales=[1,.98,.95] if resize else [1]
    if resize and level:
        # With no per-panel source data in the TeX block, use the most
        # restrictive original cap consistent with the current allowance.
        scales.extend([60*(100-level)/100/min(widths),
                       min(144/sum(widths),75*(100+level)/100/max(widths),(100+level)/(100+baseline))])
    for scale in dict.fromkeys(scales):
        permitted=next((v for v in (0,5,10) if min(widths)*scale>=60*(100-v)/100-1e-7 and
                        max(widths)*scale<=75*(100+v)/100+1e-7 and scale*(100+baseline)<=100+v+1e-7),None)
        if permitted is None or permitted>max(level,baseline) or sum(widths)*scale>144.000001:continue
        h=head; lines=rows
        if scale!=1:
            mm=lambda x:f'{float(x)*scale:.6f}mm'
            h=OPEN+'[H]{'+mm(widths[0])+'}{'+mm(widths[1])+'}'
            if permitted:h+=f'[{permitted}]'
            lines=[re.sub(r'^\\cqufigurepairrow\{([\d.]+)mm\}',lambda m:ROW+'{'+mm(m[1])+'}',x) for x in rows]
        for count in cuts:
            if count==parts and scale==1:continue
            out=[];i=0
            for j,k in enumerate(count):
                out.append(h)
                if len(count)>1:out.append(CONT if j else START+'{'+short+'}{'+key+'}')
                out.extend(lines[i:i+k]);i+=k
                if i==n:
                    out.extend([CAP+'boundary',cap])
                    if len(count)==1:out.append(r'\label{'+key+'}')
                out.append(END)
            kind='分排' if scale==1 else '分排缩放'
            yield kind, '+'.join(map(str,count))+f'排 ×{scale:g}',nl.join(out)

def compact_table(block,record):
    """Only use widths measured with exactly this cell body and column groups."""
    m=TABLE.fullmatch(block)
    if not m or not record or '% cqu-width: lock' in block:return
    try:t=parse(m)
    except ValueError:return
    if record.get('body_hash')!=digest(t.render([0]*t.n).encode()):return
    current=next((x for x in record['candidates'] if x['widths']==t.old),None)
    if not current:return
    safe=[x for x in record['candidates'] if x['height_pt']<current['height_pt']-.1
          and x['overfull_pt']==0 and x['short_tails']<=current['short_tails']
          and sum(x['widths'])==10000 and min(x['widths'])>0 and len(x['widths'])==t.n
          and all(max(x['widths'][i-1] for i in g)-min(x['widths'][i-1] for i in g)<=1 for g in record['groups'])]
    if not safe:return
    alt=min(safe,key=lambda x:(x['height_pt'],x['score']))
    return block[:m.start(2)]+t.render(alt['widths'])+block[m.end(2):]

@dataclass(frozen=True)
class Edit:
    start:int
    stop:int
    replacement:tuple
    name:str
    kind:str
    priority:float

def flow_lengths(report,anchor,sign):
    """Estimate consecutive ordinary paragraphs next to a PDF object, in bp.
    Never use the estimate as a compliance check. Positions are zero-based here.
    """
    h=report['height'];top=report['top'];line=report.get('flow_line_bp',20.)
    paras=report['paragraphs']
    if sign<0:paras=reversed(paras)
    for _,b,e in paras:
        if (sign>0 and tuple(b)<=anchor) or (sign<0 and tuple(e)>=anchor):continue
        # Do not count unused tail or header/footer as paragraph ink.
        if b[0]==e[0]:yield max(line,e[1]-b[1]+line)
        else:
            first=max(1,round((top+h-b[1]+.5*line)/line))
            last=max(1,round((e[1]-top+.5*line)/line))
            yield (first+last)*line+max(0,e[0]-b[0]-1)*h

def flow_moves(units,i,size,keys,ref,objects,report,cfg,sign,trace):
    """Advance a contiguous prefix to the nearest useful break. No products."""
    data=[objects[k] for k in keys]
    measured=(report and report.get('height') and report.get('paragraphs') and
              all(o.get('rows') and 'last_distance' in o for o in data))
    if not measured:
        for n in range(1,max(1,min(6,int(cfg.get('fallback_paragraphs',3))))+1):
            yield n,None
        return
    h=report['height'];line=report.get('flow_line_bp',20.)
    cap=min(1.5,float(cfg.get('max_pages',1.5)))
    first=data[0];last=data[-1]['rows'][-1]
    anchor=(last['page']-1,last['y']) if sign>0 else (first['page']-1,first['y'])
    page=first['page']-1
    gap=next((v['tail']*h for v in report['tails'] if v['page']==page and not v['terminal']),0.)
    at_top=first['y']-report['top']<=line*1.7
    # Only a block at page top can absorb the previous tail without delaying it.
    room=gap if at_top and sign>0 else 0.
    margin=min(cap-o['last_distance'] for o in data)*h
    target=room if room else min(.32*h,max(line,margin)) if sign>0 else .32*h
    amount=0.
    for n,dh in enumerate(flow_lengths(report,anchor,sign),1):
        j=i+size+n-1 if sign>0 else i-n
        if j<0 or j>=len(units) or not plain(units[j]) or (sign<0 and j<=max(ref[k] for k in keys)):break
        amount+=dh
        delay=max(0.,amount-room) if sign>0 else 0.
        if sign>0 and delay>max(0.,margin)+.5*line:break
        # Keep the first crossing as a neighbouring trial for line rounding.
        gain=min(room,amount) if sign>0 else 0.
        merit=(gain-.82*abs(amount-target)-.45*delay)/h
        if sign>0 and room>0:merit+=.35+min(room/h,.4)
        if sign<0:merit=-.12-n*.012
        details=dict(keys=keys,paragraphs=sign*n,page=page if at_top else first['page'],
                     free_mm=round(room*25.4/72,2),text_mm=round(amount*25.4/72,2),
                     distance_room_pages=round(margin/h,5),estimated_delay_pages=round(delay/h,5),
                     merit=round(merit,5))
        if trace is not None:trace.append(details)
        yield n,details
        if amount>=target:break

SOURCE_HEAD=re.compile(r'(?m)^[ \t]*\\(chapter|section|subsection|subsubsection)\*?(?=\s*[\[{])')
def figure_owners(text,env,labels):
    # Identify headings by source order, independent of their printed titles.
    # Do not count commands inside objects or captions as manuscript headings.
    clean=re.sub(r'(?<!\\)%[^\n]*','',text)
    body=env.sub(lambda m:' '*len(m[0]),clean)
    levels={'chapter':1,'section':2,'subsection':3,'subsubsection':4}
    stack=[];refs={};events=[]
    for j,m in enumerate(SOURCE_HEAD.finditer(body),1):events.append((m.start(),'head',(levels[m[1]],j)))
    for m in REF.finditer(body):events.append((m.start(),'ref',m[1]))
    for m in env.finditer(clean):
        if 'figure' not in m[1]:continue
        label=labels.search(m[3])
        if label:events.append((m.start(),'figure',next(filter(None,label.groups()))))
    bad=set()
    for pos,kind,key in sorted(events):
        if kind=='head':
            while stack and stack[-1][0]>=key[0]:stack.pop()
            stack.append(key)
        elif kind=='ref':refs.setdefault(key,tuple(stack))
        elif key in refs and tuple(stack[:len(refs[key])])!=refs[key]:bad.add(key)
    return bad

def propose(text,objects,cfg,tables,env,labels,focus,report=None,trace=None):
    if any(k in text for k in (r'\cquNearStart',r'\cquDisableAutoFloatBarrier',r'\begin{verbatim}',r'\begin{lstlisting}',r'\begin{minted}')):return []
    blocks,units,ref,meta=eligible(text,objects,cfg,env,labels)
    edits=[]
    adaptive=bool(report and report.get('paragraphs'))
    def cost(key):
        item=objects[key]
        pages=[item.get('page',0),item.get('ref_page',0)]
        return min((abs(x-y)-v for x in pages for y,v in focus.items()),default=0)
    for i,(key,kind) in meta.items():
        raw=units[i].strip()
        def solo(t,desc,updated):
            edits.append(Edit(i,i+1,(units[i].replace(raw,updated,1),),key+' '+desc,t,cost(key)))
        if raw.startswith(OPEN):
            for t,desc,updated in split_options(raw,cfg.get('allow_resize',False),cfg.get('_flex',0)):solo(t,desc,updated)
        elif kind=='table':
            alt=compact_table(raw,tables.get(key))
            if alt:solo('列宽','紧凑列宽',alt)
            if (adaptive and cfg.get('allow_table_pitch') and cfg.get('_pitch_support')
                and key not in cfg.get('_table_locks',[]) and '% cqu-width: lock' not in raw
                and not re.search(r'\\(?:cquTablePitch|cquunifiedbaselineskip|multirow|multicolumn|arraystretch)\b',raw)
                and (tm:=TABLE.fullmatch(raw))
                and raw.count(r'\begin{tabular}')==1):
                try:parse(tm)
                except ValueError:pass
                else:
                    for pitch in (19,18,17):
                        marker=r'\begin{tabular}'
                        solo('表内行距',f'{pitch} bp',raw.replace(marker,r'\cquTablePitch{'+str(pitch)+'bp}\n'+marker,1))
        elif cfg.get('allow_resize',False):
            match=SINGLE.search(raw)
            if match and len(SINGLE.findall(raw))==1:
                width=float(match[2])
                source=re.search(r'\\cquFigureSourceWidth\{'+re.escape(match[3])+r'\}\{([\d.]+)mm\}',raw)
                previous=FLEX.search(raw)
                active=int(previous[1]) if previous else 0
                level=max(active,cfg.get('_flex',0)) if source else 0
                actual=min(width,float(source[1])*(100+active)/100) if source else width
                o=objects[key]
                mm=o.get('width_mm',actual)
                floor=max(120.,float(cfg.get('min_width_mm',120)))*(100-level)/100
                ceiling=min(150.,float(source[1])*(100+level)/100 if source else actual)
                if level and ceiling<floor and ceiling>mm+.08 and width>=floor:
                    updated=FLEX.sub('',raw).replace(match[0],r'\cquFigureFlex{'+str(level)+'}\n'+match[0])
                    solo('单图微调',f'原宽受限图 {mm:.2f}→{ceiling:.2f} mm',updated)
                targets=[]
                if adaptive and o.get('image_bp',0)>0:
                    pitch=report.get('flow_line_bp',20.)
                    def fit(delta):
                        targets.append((mm*(1+delta/o['image_bp']),'实测调宽'))
                    for row in report['tails']:
                        if row['terminal']:continue
                        gap=row.get('gap_bp',row['tail']*report['height'])
                        if gap<=pitch:continue
                        if row['page']==o.get('page'):
                            fit(gap-.4*pitch)
                            # Shrink to admit another line or an intact following block.
                            fit(-pitch)
                        elif row['page']+1==o.get('page') and o['y']<=report['top']+pitch*1.7:
                            fit(gap-o['image_bp']-3.5*pitch)
                    for item in objects.values():
                        if o.get('page')==item.get('page') and item.get('y',0)>o.get('y',0):
                            dist=item.get('last_distance',0)-float(cfg.get('max_pages',1.5))
                            if dist>0:fit(-dist*report['height']-2)
                if adaptive:
                    # Explore both directions, including original band boundaries.
                    for value in (floor,ceiling,140.,mm+2,mm+5,mm+10):
                        targets.append((value,'单图微调'))
                seen_widths=set()
                for val,typ in targets+[(mm-d,'单图微调') for d in (2,5,10,15,22)[:5 if adaptive else 2]]:
                    if ceiling<floor:continue
                    w=round(max(floor,min(ceiling,val)),4)
                    if not floor<=w<=ceiling+1e-7:continue
                    if abs(w-mm)<.08 or w in seen_widths:continue
                    seen_widths.add(w)
                    tier='full' if w>=140 else 'medium'
                    new=r'\cqufigureimage{'+tier+'}{'+f'{w:.4f}'.rstrip('0').rstrip('.')+'mm}{'+match[3]+'}'
                    if source:
                        use=next(v for v in (0,5,10) if w>=120*(100-v)/100 and w<=float(source[1])*(100+v)/100+1e-7)
                        if use:new=r'\cquFigureFlex{'+str(use)+'}\n'+new
                    solo(typ,f'{mm:.2f}→{w:g} mm',FLEX.sub('',raw).replace(match[0],new))
        if i+1 in meta and kind!=meta[i+1][1] and key in ref and ref[key]==ref.get(meta[i+1][0]):
            edits.append(Edit(i,i+2,(units[i+1],units[i]),key+' ↔ '+meta[i+1][0],'图表互换',cost(key)))
            pair=i if units[i].strip().startswith(OPEN) else i+1
            if adaptive and units[pair].strip().startswith(OPEN):
                for typ,desc,alt in split_options(units[pair].strip(),cfg.get('allow_resize',False),cfg.get('_flex',0)):
                    swapped=[units[i+1],units[i]]
                    swapped[1-(pair-i)]=alt
                    edits.append(Edit(i,i+2,tuple(swapped),key+' ↔ '+meta[i+1][0]+' '+desc,'互换并分排',cost(key)))
        for size in (1,2,3):
            if not all(j in meta for j in range(i,i+size)):break
            keys=[meta[j][0] for j in range(i,i+size)]
            if any(k not in ref for k in keys):continue
            for sign in (-1,1):
                for n,fit in flow_moves(units,i,size,keys,ref,objects,report,cfg,sign,trace):
                    lo,mid,hi=(i-n,i,i+size) if sign<0 else (i,i+size,i+size+n)
                    if lo<0 or hi>len(units) or max(ref[k] for k in keys)>=i+min(0,sign*n):break
                    para=units[lo:mid] if sign<0 else units[mid:hi]
                    if not all(map(plain,para)):break
                    if sign>0 and hi<len(units) and re.match(r'\\(?:begin\{(?:cquequation|equation|align)|\[)',units[hi].strip()):continue
                    if sign<0 and lo>0 and re.match(r'\\(?:sub)*section\b',units[lo-1].strip()):continue
                    label='联合移动' if size>1 else ('前移' if sign<0 else '后移')
                    edits.append(Edit(lo,hi,tuple(units[mid:hi]+units[lo:mid]),','.join(keys)+f' {sign*n:+}段',label,(cost(key)+n*.04 if fit is None else
                        (min(cost(a) for a in keys)*.12-fit['merit']+.004*size))))
        if adaptive and (kind=='figure' or cfg.get('allow_cross_section')) and key in ref:
            for direction in (-1,1):
                crossed=False
                for j in range(i+direction,len(units) if direction>0 else ref[key],direction):
                    u=units[j].strip()
                    heading=bool(re.fullmatch(r'\\(?:sub)*section\{[^{}]+\}(?:\\label\{[^{}]+\})?',u))
                    if not heading and not plain(u):break
                    crossed=crossed or heading
                    if not crossed:continue
                    if direction<0 and j>0 and not (plain(units[j-1]) or j-1 in meta):continue
                    if direction>0 and heading:continue
                    if direction>0 and j+1<len(units) and re.match(r'\\begin\{(?:cquequation|equation|align)',units[j+1].strip()):continue
                    new=units[j:i] if direction<0 else units[i+1:j+1]
                    parts=[units[i]]+new if direction<0 else new+[units[i]]
                    edits.append(Edit(min(j,i),max(j,i)+1,tuple(parts),key+f' {j-i:+}块','按标题层级整段移动',cost(key)+abs(j-i)*.02))
                    if abs(j-i)>=10:break
    def render(batch):
        result=blocks.copy()
        for e in batch:result[2*e.start:2*e.stop:2]=e.replacement
        return ''.join(result)
    queues={}
    for e in sorted(edits,key=lambda v:v.priority):
        queues.setdefault(e.kind,[]).append(e)
    result=[];seen={text}
    before_scope=figure_owners(text,env,labels)
    def put(batch):
        t=render(batch)
        if t not in seen:
            if figure_owners(t,env,labels)-before_scope:return
            result.append((' / '.join(e.kind+' '+e.name for e in batch),t));seen.add(t)
    if adaptive and before_scope:
        for e in edits:
            if e.kind=='按标题层级整段移动' and e.name.split()[0] in before_scope:
                if len(figure_owners(render([e]),env,labels))<len(before_scope):put([e])
    if adaptive:
        # Cover different bad pages before testing near-duplicates. Use only
        # disjoint, promising fills for one joint trial, never a Cartesian grid.
        moves=[e for e in edits if e.kind in ('前移','后移','联合移动')]
        rest=[e for e in edits if e not in moves]
        moves.sort(key=lambda e:e.priority)
        places={};alternates=[];batch=[]
        for e in moves:
            k=e.name.split()[0].split(',')[0];o=objects[k]
            pg=o.get('page',0)-int(o.get('y',1e6)-report['top']<=1.7*report.get('flow_line_bp',20.))
            if pg in places:alternates.append(e);continue
            places[pg]=e
            # Do not let one very tight first citation invalidate a whole
            # joint trial. It remains eligible for a separate real test.
            keys=e.name.split()[0].split(',')
            reserve=min(min(1.5,float(cfg.get('max_pages',1.5)))-objects[a].get('last_distance',1.5) for a in keys)
            if reserve>.08 and e.priority<-.15 and len(batch)<3 and all(e.start>=b.stop or e.stop<=b.start for b in batch):batch.append(e)
        if len(batch)>1:put(batch)
        order=('实测调宽','图表互换','互换并分排','列宽','按标题层级整段移动','分排','单图微调','分排缩放','表内行距')
        # Near the limit a swap can move a table before a paired figure.
        # Check complete row repartitions rather than just swapping existing pages.
        if any(o.get('last_distance',0)>cfg.get('max_pages',1.5) for o in objects.values()):
            for kind in ('图表互换','互换并分排','按标题层级整段移动'):
                for e in queues.get(kind,[])[:2]:put([e])
        for e in queues.get('实测调宽',[])[:2]:put([e])
        related=[]
        for e in (queues.get('实测调宽',[])+queues.get('单图微调',[])):
            if all(e.start!=v.start for v in related):related.append(e)
            if len(related)==3:break
        if len(related)>1:put(related)
        for move in moves[:2]:
            for size in queues.get('实测调宽',[])+queues.get('单图微调',[]):
                if move.start<=size.start<move.stop:
                    both=list(move.replacement)
                    both[both.index(units[size.start])]=size.replacement[0]
                    put([Edit(move.start,move.stop,tuple(both),move.name+' / '+size.name,'移动并调宽',move.priority)])
                    break
        fresh=list(places.values())
        for e in fresh[:4]:put([e])
        extra=[queues[k][0] for k in order if k in queues]
        if len(batch)==3:put([batch[0],batch[2]])
        for e in extra[:1]:put([e])
        for e in (alternates[:2]+fresh[4:6]+extra[1:]):put([e])
        for e in (fresh+alternates+sorted(rest,key=lambda e:e.priority)):put([e])
        return result
    # Round robin across operations, preferring size-neutral edits.
    order=('前移','后移','联合移动','图表互换','列宽','分排','单图微调','分排缩放')
    queues={k:queues[k] for k in order if k in queues}
    for j in range(max(map(len,queues.values()),default=0)):
        for group in queues.values():
            if j<len(group):put([group[j]])
        if j<3:
            batch=[]
            for group in queues.values():
                for e in group[j:]:
                    if all(e.start>=b.stop or e.stop<=b.start for b in batch):
                        batch.append(e);break
            if len(batch)>1:put(batch)
    return result


def fingerprint(text,env,labels):
    """Check prose, ordered content of each type, labels, panel sequence and captions."""
    blocks=pieces(text); body=[];figs=[];tabs=[]
    for unit in blocks[::2]:
        raw=unit.strip()
        if raw.startswith(OPEN):
            try:g=group_data(raw)
            except (ValueError,IndexError):g=None
            if g:
                _,short,key,rows,_,cap=g
                figs.append((key,short,tuple(re.sub(r'^\\cqufigurepairrow\{[\d.]+mm\}','',r) for r in rows),cap))
                continue
        raw=re.sub(r'\\cquTablePitch\{1[789]bp\}\r?\n(?=\\begin\{tabular\})','',raw)
        m=env.fullmatch(raw)
        if not m:body.append(raw);continue
        if m[1] in ('figure','figure*',PAIR):
            figs.append(SINGLE.sub(lambda x:x[3],FLEX.sub("",raw)))
        else:
            t=TABLE.fullmatch(raw)
            try:
                if t:
                    obj=parse(t)
                    tabs.append((obj.n,obj.bars,obj.render([0]*obj.n)));continue
            except ValueError:pass
            tabs.append(raw)
    return body,figs,tabs

def inventory(report):
    return [[(v['key'],v.get('number'),v['count'],v.get('refs')) for v in report['objects'] if v['type']==typ] for typ in ('figure','table')]

def assemble(q,engine,environment, *,draft=False):
    """Compile to stable links. Render once, in the temporary directory for drafts."""
    def state():
        return {x.relative_to(q):digest(x.read_bytes()) for x in
                [*q.glob('*.aux'),*(q/'contents').glob('*.aux'),*q.glob('main.*')]
                if x.suffix in ('.aux','.toc','.lof','.lot','.out','.cquprint')}
    driver=shutil.which('xdvipdfmx',path=str(Path(engine).parent)) or shutil.which('xdvipdfmx',path=environment.get('PATH'))
    def execute(cmd):
        r=subprocess.run(cmd,cwd=q,env=environment,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=240)
        if r.returncode:raise RuntimeError('编译失败 '+r.stdout[-380:].decode('utf8','replace'))
    last=state()
    for _ in range(4):
        execute([engine]+(['-no-pdf'] if driver else [])+['-halt-on-error','-interaction=nonstopmode','-file-line-error','main.tex'])
        now=state()
        if now==last:break
        last=now
    else:raise RuntimeError('交叉引用未稳定')
    if driver:execute([driver,'-q','-o','main.pdf','main.xdv'])

def run(p,build,engine,environment,cfg,api):
    current=api.audit(p,cfg); original=current
    trials=[dict(candidate='原位',score=current['score'],issues=current['issues'])]
    source={f.relative_to(p):f.read_bytes() for f in api.chapters(p) if f!=p/'main.tex'}
    policy=policy_id(p,cfg)
    selected=[];limits=[];status=[];tried=False;flow_trace={}
    mode=cfg.get('mode','bounded')
    objects={o['key']:o for o in current['objects']}
    priority=[v for v in current['tails'] if not v['terminal'] and exceeded(v)]
    enabled=(mode=='bounded' and (current['issues'] or priority) and source and objects
             and (p/'cquthesis.sty').is_file() and r'\patchcmd{\cqutable}' not in (p/'main.tex').read_text(encoding='utf8'))
    def record(what,r):
        trials.append(dict(candidate=what,score=r['score'],issues=r['issues'],
                           over_pages=[v['page'] for v in r['tails'] if not v['terminal'] and exceeded(v)]))
    if enabled:
        cfgfile=p/'table-layout.json'
        settings=json.loads(cfgfile.read_text(encoding='utf-8-sig')) if cfgfile.exists() else {}
        reportfile=build/'table_layout.json'
        tables=json.loads(reportfile.read_text(encoding='utf8')).get('tables',{}) if reportfile.exists() else {}
        tables={k:v for k,v in tables.items() if not settings.get(k,{}).get('lock')}
        best=source.copy()
        budget=max(1,min(200,int(cfg.get('max_trials_per_chapter',12))))
        with tempfile.TemporaryDirectory(prefix='cqu-layout-',dir=None if build.is_relative_to(p) else build) as directory:
            q=Path(directory)/'project'
            shutil.copytree(p,q,ignore=shutil.ignore_patterns('*.xdv','*.synctex.gz','__pycache__','float_originals'))
            style=q/'cqu-figure-layout.sty'
            # Suppress large embedded image streams in trials only. XeLaTeX still
            # measures the original graphic, preserving all width and ratio checks.
            if style.is_file():
                data=style.read_bytes()
                style.write_bytes(data.replace(rb'\usebox{\cqu@sourcebox}',rb'\rule{\wd\cqu@sourcebox}{\ht\cqu@sourcebox}'))
            todo=[]
            for path,src in source.items():
                chapter_objects={k:o for k,o in objects.items() if o['file']==path.name}
                if not chapter_objects:continue
                near={v['page']:v['tail'] for v in priority if v['file']==path.name}
                if not near and not current['issues']:continue
                todo.append((path,src,chapter_objects,near))
            for path,src,chapter_objects,near in todo:
                base=src.decode('utf8')
                chapter_objects={o['key']:o for o in current['objects'] if o['file']==path.name}
                near={v['page']:v['tail'] for v in current['tails'] if v['file']==path.name and not v['terminal'] and exceeded(v)}
                flow_trace[path.name]=[]
                key=path.name
                before=fingerprint(base,api.ENV,api.LABEL)
                local=dict(cfg,_table_locks=[k for k,v in settings.items() if isinstance(v,dict) and v.get('lock')],
                           _pitch_support=r'\newcommand{\cquTablePitch}' in (p/'cquthesis.sty').read_text(encoding='utf8'))
                visited={digest(base.encode())};count=0;pending=False
                # Each stage gets its own trial budget. Recompute from the original bounds.
                maximum=cfg.get('max_flex_percent',10) if cfg.get('allow_resize') else 0
                for level in (0,5,10):
                    if level>maximum:break
                    local['_flex']=level
                    stop=count+budget
                    while count<stop:
                        near={v['page']:v['tail'] for v in current['tails'] if v['file']==key and exceeded(v)}
                        chapter_objects={o['key']:o for o in current['objects'] if o['file']==key}
                        bad=[msg for msg in current['issues'] if key in msg or any(msg.startswith(k+' ') for k in chapter_objects)]
                        if not near and not bad:break
                        plans=linked_candidates(base,chapter_objects,local,api.ENV,api.LABEL,current,flow_trace[key]) if near else []
                        plans+=propose(base,chapter_objects,local,tables,api.ENV,api.LABEL,near,current,flow_trace[key])
                        improved=False
                        for name,text in plans:
                            sig=digest(text.encode())
                            if sig in visited:continue
                            if count>=stop:pending=True;break
                            visited.add(sig);title=key+' '+name
                            if before!=fingerprint(text,api.ENV,api.LABEL):
                                trials.append(dict(candidate=title,issues=['原文、图表内容或顺序不同']));continue
                            count+=1
                            print(f'{key} {count}/{stop} {level}% {name}',flush=True)
                            (q/path).write_bytes(text.encode('utf8'))
                            try:
                                assemble(q,engine,environment,draft=True)
                                test=api.audit(q,cfg);tried=True
                                if len(test['paragraphs'])!=len(original['paragraphs']) or inventory(test)!=inventory(original):
                                    trials.append(dict(candidate=title,issues=['段落数、图表、编号或引用数改变']));continue
                                record(title,test)
                                added=set(test['issues'])-set(current['issues'])
                                if (not added or len(test['issues'])<len(current['issues'])) and test['score']<current['score']:
                                    current=test;best[path]=text.encode('utf8');base=text
                                    selected.append(title);improved=True;break
                            except (RuntimeError,ValueError,subprocess.TimeoutExpired) as e:
                                trials.append(dict(candidate=title,issues=[str(e)]))
                        (q/path).write_bytes(best[path])
                        if not improved:break
                if (pending or count==stop) and any(v['file']==key and exceeded(v) for v in current['tails']):limits.append(key)
                status.append(f'{key} 实测试排 {count} 组')
            changed={path:v for path,v in best.items() if source[path]!=v}
            if changed:
                # Recheck with original image streams before any source is replaced.
                if style.exists():shutil.copy2(p/style.name,style)
                assemble(q,engine,environment)
                check=api.audit(q,cfg);record('原图合并复验',check)
                if check['issues'] or check['over_pages'] or len(check['paragraphs'])!=len(original['paragraphs']) or inventory(check)!=inventory(original) or check['score']>=original['score']:
                    status.append('原图复验仍有超标或未改善，保留原稿并记录候选')
                    for path in changed:
                        dst=build/'review_candidate'/path
                        dst.parent.mkdir(exist_ok=True,parents=True);dst.write_bytes(best[path])
                    selected=[]
                else:
                    if policy_id(p,cfg)!=policy or api.audit(p,cfg)['source_sha256']!=original['source_sha256']:
                        raise RuntimeError('试排期间工程或配置变化，停止回写')
                    backup=build/'float_originals'/api.runs_hash(source)
                    for path in changed:
                        (backup/path).parent.mkdir(parents=True,exist_ok=True)
                        (backup/path).write_bytes(source[path])
                    try:
                        for path,v in changed.items():(p/path).write_bytes(v)
                        assemble(p,engine,environment)
                        final=api.audit(p,cfg)
                        if final['issues'] or final['score']!=check['score'] or inventory(final)!=inventory(check) or final['objects']!=check['objects'] or final['paragraphs']!=check['paragraphs']:
                            raise RuntimeError('原图回写结果与副本不一致')
                        current=final
                    except Exception:
                        for path in changed:(p/path).write_bytes(source[path])
                        assemble(p,engine,environment)
                        raise
    if not selected:current=original
    excess=[x for x in current['tails'] if not x['terminal'] and exceeded(x)]
    if excess and not tried:
        status.append('超标页没有完成候选复排，检查锁定项与段落边界，须在副本复排')
    if limits:status.append('试排预算已用完，仍有未验证候选 '+', '.join(limits))
    if excess and tried:status.append('保留已测方案中评分最优且符合硬约束的排法，超标页见单独报告。不代表已证明无解。')
    # Keep only actual measured changes in the final report.
    current.update(mode=mode,selected='；'.join(selected) or '原位',trials=trials,search_notes=status,
                   flow_trace=flow_trace,limited=limits,retried=tried,policy_id=policy,baseline=original['score'])
    (build/'flow_candidates.json').write_text(json.dumps(flow_trace,ensure_ascii=False,indent=2),encoding='utf8')
    api.write_report(current,build)
    return current


def review(report):
    """Connect residual warnings to measured chapter attempts, never to a global flag."""
    rows=[]
    for x in report['tails']:
        if x['terminal'] or not exceeded(x):continue
        a=x['page']
        file=x.get('file') or '本章无已登记图表'
        measured=[m for m in report.get('trials',[]) if m['candidate'].startswith(file+' ') and m.get('score')]
        valid=sum(not m['issues'] for m in measured)
        if not measured:reason='尚无有效复排记录。请检查人工固定、锁定和段落边界。'
        elif not valid:reason='已测候选均违反约束，详见候选记录。'
        elif file in report.get('limited',[]):reason='已达到试排预算，仍有未测候选，需复核。'
        else:reason='已比较生成的候选，先按超标页数和超额行数、再按全文页数选优，保留此处预警。'
        rows.append(dict(page=a,file=file,tested=len(measured),valid=valid,reason=reason))
    return rows


def eligible(text,objects,cfg,env,labels):
    blocks=pieces(text)
    units=blocks[::2]
    ref={};meta={}
    for i,unit in enumerate(units):
        clean=re.sub(r'(?<!\\)%[^\n]*','',unit.strip())
        if not env.search(clean):
            for x in REF.finditer(clean):ref.setdefault(x[1],i)
            continue
        ms=list(env.finditer(clean))
        if not ms or env.sub('',clean).strip():continue
        m=ms[0]
        if m[1] not in ('figure','cqutable','table',PAIR):continue
        if len(ms)>1 and (m[1]!=PAIR or not all(v[1]==PAIR and CONT in v[3] for v in ms[1:])):continue
        if re.search(r'\\(?:footnote|input|include|verb|write|ContinuedFloat|FloatBarrier)\b',clean):continue
        label=labels.search(m[3])
        if not label:continue
        key=next(filter(None,label.groups()))
        if key not in objects or key in cfg.get('locked',[]):continue
        if any(v[2] not in (None,'[H]','[htbp]','[ht]','[!htbp]') for v in ms):continue
        if m[2]=='[H]' and not (cfg.get('allow_legacy_h') or '% cqu-auto' in unit.splitlines()[0] or key.startswith(('fig:auto-','tab:auto-'))):continue
        if m[1]!=PAIR and env.fullmatch(unit.strip()) is None:continue
        if m[1]==PAIR and (not unit.strip().startswith(OPEN) or not unit.strip().endswith(END)):continue
        meta[i]=(key,objects[key]['type'])
    return blocks,units,ref,meta


def linked_candidates(text,objects,cfg,env,labels,report,trace=None):
    if not cfg.get('linked_pages',True) or any(k in text for k in
            (r'\cquNearStart',r'\cquDisableAutoFloatBarrier',r'\begin{verbatim}',r'\begin{lstlisting}',r'\begin{minted}')):
        return []
    import linked_layout as linked
    import sys
    ls=sys.modules[__name__]
    _,_,_,meta=eligible(text,objects,cfg,env,labels)
    m=linked.measure(text,objects,meta,cfg,report,ls)
    if not m:
        if trace is not None:trace.append(dict(method='linked',flex=cfg.get('_flex',0),skipped='缺少可靠的连续段落或图表尺寸，沿用局部试排'))
        return []
    return [(name,t) for name,t in linked.plan(m,cfg,ls,trace) if t!=text and not figure_owners(t,env,labels)]

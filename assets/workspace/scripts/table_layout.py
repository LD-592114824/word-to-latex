"""Measure and fit editable CQU body tables. No third-party Python dependencies."""
from __future__ import annotations
import hashlib, argparse, json, math, os, re, shutil, subprocess, tempfile
from pathlib import Path
from types import SimpleNamespace

ENV = re.compile(r'\\begin\{(cqutable|cqulongtable)\}(.*?)\\end\{\1\}',re.S)
COL = re.compile(r'J\{(\d+)\}\{(\d+)\}')
SETTING = re.compile(r'\\setlength\s*\{\\(?:tabcolsep|arrayrulewidth)\}\s*\{[^{}]+\}')
RULE = re.compile(r'\\(?:toprule|midrule|bottomrule|hline)\b')
def initial_columns(count):
    quo,rem=divmod(10000,count)
    return ''.join('J{%d}{0}'%(quo+(j<rem)) for j in range(count))

def args(s,n):
    out=[]
    for _ in range(n):
        i=len(s)-len(s.lstrip())
        if s[i:i+1]!='{': raise ValueError('expected braced argument')
        k=i; depth=1
        while depth and k+1<len(s):
            k+=1
            if s[k]=='\\': k+=1
            elif s[k]=='{': depth+=1
            elif s[k]=='}': depth-=1
        if depth: raise ValueError('unbalanced argument')
        out.append(s[i+1:k]);s=s[k+1:]
    return out,s

def parse(m):
    s=m[2]; long=m[1]=='cqulongtable'
    if long:
        (key,cn,en,spec,header),body=args(s,5)
        start=len(s)-len(args(s,3)[1].lstrip())
        end=len(s)-len(args(s,4)[1])
        body=header+r'\\'+body
        settings=''
    else:
        label=re.search(r'\\label\{([^}]+)\}',s)
        if not label: raise ValueError('missing label')
        key=label[1]
        obj=re.search(r'\\begin\{(tabularx?)\}(.*?)\\end\{\1\}',s,re.S)
        if not obj: raise ValueError('unsupported body')
        aa,body=args(obj[2],2 if obj[1]=='tabularx' else 1)
        if len(aa)==2 and aa[0]!=r'\linewidth':raise ValueError('custom table width')
        spec=aa[-1]; start=obj.start(); end=obj.end()
        settings='\n'.join(SETTING.findall(s[:start]))
    spec=re.sub(r'\s+','',spec)
    bars=spec.count('|')
    if re.fullmatch('Y+',spec): n=len(spec)
    elif (m0:=re.fullmatch(r'\*\{(\d+)\}\{Z\{\1\}\}',spec)): n=int(m0[1])
    elif re.fullmatch(r'\|?J\{\d+\}\{\d+\}(?:\|?J\{\d+\}\{\d+\})*\|?',spec):
        n=len(COL.findall(spec))
    else: raise ValueError('custom column specification')
    if bars and bars!=n+1: raise ValueError('partial grid')
    raw=re.sub(r'(?<!\\)%[^\n]*','',body)
    if re.search(r'\\(?:begin|end|multicolumn|multirow|verb|input|include|footnote|label|noalign|rowcolor|cline|cmidrule|write|ref|cite\w*)\b',raw):
        raise ValueError('complex cells or references')
    rows=[[c.strip() for c in re.split(r'(?<!\\)&',r)] for r in RULE.sub('',raw).split(r'\\') if r.strip()]
    if n<2 or not rows or any(len(r)!=n for r in rows):raise ValueError('check row/column count')
    def render(widths):
        sep='|' if bars else ''
        new=sep+sep.join('J{%d}{%d}'%(w,bars) for w in widths)+sep
        replace='{'+new+'}' if long else r'\begin{tabular}{'+new+'}'+body+r'\end{tabular}'
        return s[:start]+replace+s[end:]
    return SimpleNamespace(key=key,rows=rows,n=n,bars=bars,settings=settings,render=render,
                           orig=spec, long=long, old=[int(w) for w,_ in COL.findall(spec)])

def family(col):
    body=[t.strip() for t in col[1:] if t.strip() not in ('','—','-')]
    if not body: return 'text'
    if all(re.fullmatch(r'\d{4}[./-]\d{1,2}.*',t) for t in body):return 'date'
    if sum(bool(re.fullmatch(r'[+−-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[Ee][+-]?\d+)?(?:\\?%)?',x)) for x in body)>=.8*len(body):
        h=re.sub(r'\s+','',col[0].split(r'\par')[-1])
        unit=re.search(r'(?:/|[（(])([A-Za-zμΩ%°0-9^·\\]+)[）)]?$',h)
        return 'number:'+(unit[1] if unit else ('%' if any('%' in x for x in body) else ''))
    if all(re.fullmatch('[A-Za-z0-9+._/-]+',t) for t in body):return 'identifier'
    if max(map(len,body))<=5:return 'short'
    return 'text'

def groups(t,opt):
    t.kinds=[family(c) for c in zip(*t.rows)]
    if 'groups' in opt:
        gg=[[int(j)-1 for j in g] for g in opt['groups']]
        flat=sum(gg,[])
        if any(not g for g in gg) or any(j<0 or j>=t.n for j in flat) or len(flat)!=len(set(flat)):
            raise ValueError('invalid groups '+t.key)
        return gg+[[j] for j in range(t.n) if j not in flat]
    gg=[]
    for i,k in enumerate(t.kinds):
        if i and k.startswith('number:') and k==t.kinds[i-1]:gg[-1].append(i)
        else: gg.append([i])
    return gg

def resolve_engine():
    x=os.environ.get('XELATEX') or shutil.which('xelatex')
    rt=Path(os.environ.get('LOCALAPPDATA',''))/'word-to-latex/runtime.json'
    if not x and rt.is_file():
        x=Path(json.loads(rt.read_text(encoding='utf-8-sig'))['tex_bin'])/'xelatex.exe'
    if not x:raise FileNotFoundError('XeLaTeX required for table layout')
    return str(x)

# Run probes away from the main auxiliary files. The same preamble, fonts,
# settings and actual cell tokens are used in both measurement and trial passes.
def probe(project,pre,lines,engine,env):
    with tempfile.TemporaryDirectory(prefix='cqu-fit-') as folder:
        q=Path(folder)
        for f in project.iterdir():
            if f.is_file() and f.suffix in ('.cls','.cfg','.sty','.def','.fd'):shutil.copy2(f,q)
        code=pre+r"""
\begin{document}
\normalsize
\newwrite\FitLog
\immediate\openout\FitLog=widths.dat
\newbox\FitBox
\newbox\FitLast
\newcount\FitCount
\def\FitLine#1{\setbox\FitBox=\hbox{#1}\immediate\write\FitLog{W \number\wd\FitBox}}
\long\def\FitTest#1#2{%
\global\FitCount=0
\setbox\FitBox=\vbox{\hsize=#1sp\relax\linewidth=\hsize\centering\parindent=0pt
\let\FitEnd\par\def\par{\ifhmode\FitEnd\global\advance\FitCount by \prevgraf\fi}%
\noindent #2\par\unskip\unpenalty\global\setbox\FitLast=\lastbox}%
\setbox\FitBox=\hbox{\unhbox\FitLast\unskip\unskip\unpenalty}%
\immediate\write\FitLog{L \the\FitCount\space\number\wd\FitBox}}
""" + '\n'.join(lines)+r"""
\immediate\closeout\FitLog
\end{document}
"""
        (q/'fit.tex').write_text(code,encoding='utf8')
        e=dict(env or os.environ)
        e['TEXINPUTS']='.'+os.pathsep+project.resolve().as_posix()+os.pathsep+e.get('TEXINPUTS','')
        r=subprocess.run([engine,'-no-pdf','-no-shell-escape','-halt-on-error','-interaction=nonstopmode','fit.tex'],
                         cwd=q,env=e,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=180)
        if r.returncode:raise RuntimeError('XeLaTeX table trial failed\n'+r.stdout.decode('utf8','replace')[-1300:])
        return (q/'widths.dat').read_text().splitlines(),(q/'fit.log').read_text(encoding='utf8',errors='replace')

def measure(project,pre,tt,engine,env):
    lines=[]
    for t in tt:
        lines += [r'\begingroup\cqutablesetup',t.settings,
                  r'\immediate\write\FitLog{M \number\linewidth\space\number\tabcolsep\space\number\arrayrulewidth\space\number\fontdimen6\font}']
        t.parts=[[re.split(r'\\par\b',c) for c in row] for row in t.rows]
        for row in t.parts:
            for pieces in row:
                for a in pieces:lines.append(r'\FitLine{'+a.strip()+'}')
        lines.append(r'\endgroup')
    data=iter(probe(project,pre,lines,engine,env)[0])
    for t in tt:
        w,sep,rule,em=map(int,next(data).split()[1:])
        t.linewidth=w;t.full=w-t.bars*rule;t.pad=2*sep;t.em=em
        t.widths=[[[int(next(data).split()[1]) for _ in cell] for cell in row] for row in t.parts]
        t.natural=[max(max(c) for c in col) for col in zip(*t.widths)]
        t.minima=[]
        for j,kind in enumerate(t.kinds):
            body=max([max(r[j]) for r in t.widths[1:]] or [0])
            stop=body if kind.startswith('number:') or kind in ('date','identifier') else 0
            t.minima.append(max(stop,min(t.natural[j],em*2)))


def propose(t):
    # Integer parts per 10000. Equal groups use the same rounding wherever
    # possible, assigning any indivisible remainder to ungrouped columns.
    G=t.groups; n=t.n
    wish=[max(t.natural[j] for j in g) for g in G]
    floor=[max(t.minima[j] for j in g) for g in G]
    room=t.full-n*t.pad
    if room<=0:raise ValueError(t.key+' has no usable width')
    def expand(v):
        a=[0]*n
        for g,x in zip(G,v):
            for j in g:a[j]=(x+t.pad)*10000/t.full
        w=[math.floor(x) for x in a]
        spare=10000-sum(w)
        for g in sorted(G,key=lambda g:a[g[0]]-w[g[0]],reverse=True):
            if len(g)<=spare:
                for j in g:w[j]+=1
                spare-=len(g)
        if spare:
            single=next((g[0] for g in G if len(g)==1),None)
            if single is not None:w[single]+=spare
            else:
                for j in range(spare):w[j]+=1
        return tuple(w)
    result={}
    def offer(w):
        if sum(w)==10000 and all(x*t.full/10000-t.pad>0 for x in w): result[tuple(w)]=True
    def total(v):return sum(x*len(g) for x,g in zip(v,G))
    def allocate(base,weights):
        extra=room-total(base)
        return expand([b+extra*x/total(weights) for b,x in zip(base,weights)])
    if t.old and all(max(t.old[j] for j in g)-min(t.old[j] for j in g)<=1 for g in G): offer(t.old)
    equal=expand([room/n]*len(G))
    offer(equal)
    base=floor if total(floor)<=room else [0]*len(G)
    # Explore both uniform breathing room and content-proportional margins.
    for power in (0,.5,1,1.5):
        if total(wish)<=room:offer(allocate(wish,[max(x,1)**power for x in wish]))
        offer(allocate(base,[max(x-y,1)**power for x,y in zip(wish,base)]))
    # Demand at a target line count is a better predictor than character count.
    for k in (1,2,3,4,6,9):
        target=[max(f,x/k) for x,f in zip(wish,base)]
        if total(target)<=room:offer(allocate(target,[1]*len(G)))
        else:
            lo=0;hi=max(target)
            for _ in range(36):
                mid=(lo+hi)/2
                if total([max(f,min(x,mid)) for x,f in zip(target,base)])<=room:lo=mid
                else:hi=mid
            offer(allocate([max(f,min(x,lo)) for x,f in zip(target,base)],[1]*len(G)))
    return list(result)

def neighbours(t,w):
    yield tuple(w)
    for g in t.groups:
        for h in t.groups:
            if g==h: continue
            for step in (0.25,1.05):
                step=max(1,round(t.em*step*10000/t.full/max(len(g),len(h))))
                v=list(w)
                for j in g:v[j]-=step*len(h)
                for j in h:v[j]+=step*len(g)
                if all(x*t.full/10000-t.pad>=min(m,t.em) for x,m in zip(v,t.minima)):yield tuple(v)

def trial(project,pre,tt,engine,env):
    lines=[]; meta=[]
    for i,t in enumerate(tt):
        lines.extend([r'\begingroup\cqutablesetup\hfuzz=0.05pt',t.settings])
        for k,w in enumerate(t.pending):
            widths=[round(t.full*x/10000)-t.pad for x in w]
            meta.append((i,k,t,w,widths))
            lines.append(r'\typeout{FIT-START-%d-%d}'%(i,k))
            for row in t.rows:
                for j,c in enumerate(row):
                    lines.append(r'\FitTest{%d}{%s}'%(widths[j],c))
            # A whole tabular (same columns and cells, no float/caption) tests
            # actual array struts, vertical rules, padding and row heights.
            sep='|' if t.bars else ''
            spec=sep+sep.join('J{%d}{%d}'%(x,t.bars) for x in w)+sep
            lines.append(r'\setbox\FitBox=\hbox{\begin{tabular}{'+spec+'}')
            for row in t.rows:lines.append(' & '.join(row)+r' \\')
            lines.extend([r'\end{tabular}}',r'\immediate\write\FitLog{H \number\dimexpr\ht\FitBox+\dp\FitBox\relax\space\number\wd\FitBox}',r'\typeout{FIT-DONE}'])
        lines.append(r'\endgroup')
    data,log=probe(project,pre,lines,engine,env)
    chunks=re.findall(r'FIT-START-\d+-\d+(.*?)FIT-DONE',log,re.S)
    if len(chunks)!=len(meta):raise RuntimeError('trial count mismatch')
    data=iter(data)
    for (i,k,t,w,widths),chunk in zip(meta,chunks):
        overflow=max([float(x) for x in re.findall(r'Overfull \\[hv]box \(([0-9.]+)pt',chunk)] or [0.])
        extra=single=0
        for row,parts in zip(t.rows,t.parts):
            for j,c in enumerate(row):
                _,count,last=next(data).split()
                dx=max(0,int(count)-len(parts[j]))
                extra+=dx
                if dx and 0<int(last)<1.12*t.em:single+=1
        _,height,actual=next(data).split()
        if abs(int(actual)-t.linewidth)>6554:overflow=max(overflow,abs(int(actual)-t.linewidth)/65536)
        # Prefer matching optical margins at full size. For text that must wrap,
        # penalize tight fits, extra lines, isolated last glyphs and tall rows.
        slack=[(a-b)/t.em for a,b in zip(widths,t.natural)]
        margins=[max(0,s) for s in slack]
        mismatch=sum((s-sum(margins)/len(margins))**2 for s in margins)
        tight=sum(max(0,.15-s)**2 for s in slack if s>=0)
        risk=sum(max(0,(m-a)/t.em) for a,m in zip(widths,t.minima))
        score=int(height)/t.em*6+extra*2+single*9+min(mismatch,50)*.12+tight+100*risk
        t.tested[w]=dict(widths=list(w),score=round(score,5),overfull_pt=overflow,
                         extra_lines=extra,short_tails=single,height_pt=round(int(height)/65536,3))
    for t in tt:
        t.best=min(t.tested,key=lambda v:(t.tested[v]['overfull_pt'],t.tested[v]['score'],v))


def optimize(project,build,engine=None,env=None,apply=False):
    project=Path(project).resolve(); build=Path(build); build.mkdir(exist_ok=True,parents=True)
    cfg=project/'table-layout.json'
    settings=json.loads(cfg.read_text(encoding='utf-8-sig')) if cfg.exists() else {}
    report={'tables':{},'skipped':[]}
    tables=[];files={}
    pre=(project/'main.tex').read_text(encoding='utf-8-sig').split(r'\begin{document}')[0]
    for path in sorted((project/'contents').glob('chapter*.tex')):
        source=path.read_bytes().decode('utf8')
        for m in ENV.finditer(source):
            if re.search(r'(?<!\\)%',source[source.rfind('\n',0,m.start())+1:m.start()]):continue
            where=path.name+':'+str(source.count('\n',0,m.start())+1)
            try:t=parse(m)
            except ValueError as err:
                report['skipped'].append([where,str(err)]);continue
            opt=settings.get(t.key,{})
            if opt.get('lock') or '% cqu-width: lock' in m[2]:
                report['skipped'].append([where,'locked']);continue
            if any(t.key==p.key for p in tables):raise ValueError('duplicate label '+t.key)
            t.groups=groups(t,opt); t.path=path; t.span=m.span(2)
            t.tested={};t.where=where; tables.append(t);files[path]=source
    if tables:
        engine=engine or resolve_engine()
        measure(project,pre,tables,engine,env)
        for t in tables:
            t.pending=propose(t)
        trial(project,pre,tables,engine,env)
        for t in tables:
            t.pending=[v for v in dict.fromkeys(neighbours(t,t.best)) if v not in t.tested][:48]
        if any(t.pending for t in tables):trial(project,pre,tables,engine,env)
    failures=[]
    for t in reversed(tables):
        winner=t.tested[t.best]
        report['tables'][t.key]=dict(file=t.where,types=t.kinds,original=t.orig,body_hash=hashlib.sha256(t.render([0]*t.n).encode()).hexdigest(),
            groups=[[j+1 for j in g] for g in t.groups],measured_bp=[round(x/65536/1.00375,2) for x in t.natural],
            inner_bp=[round((x*t.full/10000-t.pad)/65536/1.00375,2) for x in t.best],
            trials=len(t.tested),selected=winner,candidates=list(t.tested.values()))
        if winner['overfull_pt']>.05:failures.append(t.key)
        a,b=t.span
        files[t.path]=files[t.path][:a]+t.render(t.best)+files[t.path][b:]
    report['applied']=bool(apply and not failures)
    (build/'table_layout.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
    if failures:raise ValueError('Table overflow after trial. Review breaks or lock widths: '+', '.join(failures))
    if apply:
        for path,s in files.items():
            if path.read_bytes()!=s.encode('utf8'):path.write_bytes(s.encode('utf8'))
    for name,res in report['tables'].items():print(name,res['trials'],res['selected'])
    for skip in report['skipped']:print('Table layout skipped:',*skip)
    return report

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('project',nargs='?',type=Path,default=Path.cwd())
    ap.add_argument('--build',type=Path)
    ap.add_argument('--apply',action='store_true')
    a=ap.parse_args()
    optimize(a.project,a.build or a.project/'build',apply=a.apply)

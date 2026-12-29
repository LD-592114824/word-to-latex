"""Run with python -B scripts/test_layout_search.py. No external manuscript."""
import unittest
from pathlib import Path
import float_layout as fl
import layout_search as ls

F=r"""\begin{figure}[H]% cqu-auto
\cqufigureimage{full}{140mm}{x.png}
\cqufigurecaption{题}{题}{Title}
\label{fig:A}
\end{figure}"""
T=r"""\begin{cqutable}
\label{tab:B}
\begin{tabular}{J{5000}{0}J{5000}{0}}
甲 & 乙 \\
\end{tabular}
\end{cqutable}"""
P=r"正文图~\ref{fig:A} 和表~\ref{tab:B}。"
M={'fig:A':dict(type='figure'),'tab:B':dict(type='table')}
def plans(seq,**kwargs):
    return ls.propose('\r\n\r\n'.join(seq),M,kwargs,{},fl.ENV,fl.LABEL,{})
class TestLayout(unittest.TestCase):
    def test_width_steps(self):
        for level,lo,hi,full in ((5,114,147,133),(10,108,150,126)):
            self.assertTrue(fl.single_band('medium',lo,level))
            self.assertFalse(fl.single_band('medium',lo-.001,level))
            self.assertTrue(fl.single_band('medium',hi,level))
            self.assertFalse(fl.single_band('medium',hi+.001,level))
            self.assertTrue(fl.single_band('full',full,level))
            self.assertFalse(fl.single_band('full',full-.001,level))
            self.assertFalse(fl.single_band('full',150.01,level))
        self.assertFalse(fl.single_band('medium',120,12))

    def test_flex_pairs(self):
        for w,z,ok in [(57,5,True),(54,5,False),(54,10,True),(53.9,10,False),(72.1,10,False),(60,15,False)]:
            issues=[]
            fl.figure_columns(r'\begin{cqupairedfigure}[H]'+('{%gmm}'%w)*2+f'[{z}]'+ls.ROW,'pair',issues)
            self.assertEqual(not issues,ok)

    def test_flex_cap(self):
        base=F.replace(r'\cqufigureimage',r'\cquFigureSourceWidth{x.png}{96mm}'+'\n'+r'\cqufigureimage')
        for pct,mm in ((5,100.8),(10,105.6)):
            src=base.replace(r'\cqufigureimage',r'\cquFigureFlex{'+str(pct)+'}\n'+r'\cqufigureimage')
            issues=[]
            cols=fl.figure_columns(src,'x',issues)
            self.assertEqual(ls.fingerprint(base,fl.ENV,fl.LABEL),ls.fingerprint(src,fl.ENV,fl.LABEL))
            obj=dict(key='x',type='figure',columns=cols,count=1,first_image=1)
            fl.check_widths([obj],[f'1|{mm*72.27/25.4}pt|88pt|x.png'],issues)
            self.assertFalse(issues)
            fl.check_widths([obj],[f'1|{(mm+1)*72.27/25.4}pt|88pt|x.png'],issues)
            self.assertTrue(issues)
            self.assertTrue(plans([P,base],allow_resize=True,_flex=pct))

    def test_pair_growth_is_not_cumulative(self):
        group='\n'.join([ls.OPEN+'[H]{60mm}{60mm}[5]',ls.ROW+'{45mm}{x.png}{左}{y.png}{右}',
                         ls.CAP+'{题}{题}{Title}',r'\label{fig:A}',ls.END])
        edits=list(ls.split_options(group,True,10))
        self.assertTrue(edits)
        for _,_,body in edits:
            h=ls.HEAD.match(body)
            self.assertLessEqual(float(h[1])/60*105,100+int(h[3] or 0)+1e-5)

    def test_prose_refs(self):
        self.assertTrue(fl.spacing_issues(r'\mbox{图~\ref{x}和图~\ref{y}}','test'))

    def test_thresholds(self):
        self.assertFalse(ls.exceeded(dict(terminal=False,lines=1.0)))
        self.assertTrue(ls.exceeded(dict(terminal=False,lines=1.00001)))
        self.assertFalse(ls.exceeded(dict(terminal=True,lines=20)))
        self.assertLess(ls.rank([], [dict(terminal=False,lines=1)],3),ls.rank([], [dict(terminal=False,lines=1.01)],2))
        self.assertTrue(fl.check_distance((0,0),(1,50),100)[1])
        self.assertFalse(fl.check_distance((0,0),(1,50.001),100,2)[1])
    def test_display_pair(self):
        self.assertFalse(plans([P,F,'公式引出段。',r'\begin{cquequation}x\end{cquequation}']))
    def test_measured_width(self):
        raw=F.replace('140mm','122mm').replace('full','medium').replace(ls.CAP,r'\cquFigureSourceWidth{x.png}{140mm}'+'\n'+ls.CAP)
        obj={'fig:A':dict(type='figure',page=1,y=120,ref_page=1,width_mm=122,image_bp=244)}
        report=dict(paragraphs=[[1,[0,80],[0,100]]],height=680,top=80,tails=[dict(page=1,terminal=False,tail=38/680,gap_bp=38)])
        plan=ls.propose(P+'\n\n'+raw,obj,dict(allow_resize=True),{},fl.ENV,fl.LABEL,{1:.05},report)
        self.assertIn('137mm',plan[0][1])
    def test_adjust_table(self):
        r=dict(paragraphs=[[1,[0,80],[0,100]]],height=680,top=80,tails=[])
        txt=P+'\n\n'+T
        a=ls.propose(txt,M,dict(allow_table_pitch=True,_pitch_support=True),{},fl.ENV,fl.LABEL,{},r)
        self.assertTrue(any('17bp' in v for _,v in a))
        for _,v in a:self.assertEqual(ls.fingerprint(txt,fl.ENV,fl.LABEL),ls.fingerprint(v,fl.ENV,fl.LABEL))
    def test_heading_subtree(self):
        self.assertTrue(fl.in_figure_scope('section.3.1','subsection.3.1.2'))
        self.assertTrue(fl.in_figure_scope('subsection.3.1.1','subsection.3.1.1'))
        self.assertFalse(fl.in_figure_scope('section.3.1','section.3.10'))
        self.assertFalse(fl.in_figure_scope('subsection.3.1.1','subsection.3.1.2'))
        self.assertFalse(fl.in_figure_scope('subsection.3.1.1','section.3.1'))
        self.assertFalse(fl.in_figure_scope('section.3.1','subsection.4.1.1'))
        self.assertFalse(fl.in_figure_scope('', 'section.3.1'))
    def test_figure_move_boundary(self):
        r=dict(paragraphs=[[1,[0,80],[0,100]]],height=680,top=80,tails=[])
        def check(seq):
            return ls.propose('\n\n'.join(seq),M,dict(allow_cross_section=True),{},fl.ENV,fl.LABEL,{},r)
        parent=r'\section{方法}'
        a=r'\subsection{甲}'
        b=r'\subsection{乙}'
        self.assertTrue(any(txt.endswith(F) for _,txt in check([parent,P,F,a,'新段。'])))
        self.assertFalse(any(txt.endswith(F) for _,txt in check([parent,a,P,F,b,'新段。'])))
        self.assertFalse(any(txt.endswith(F) for _,txt in check([parent,P,F,r'\section{结果}','新段。'])))
        fixed=check([parent,a,P,b,'新段。',F])
        self.assertTrue(any(txt.index(F)<txt.index(b) for _,txt in fixed))
    def test_first_reference_wins(self):
        txt='\n\n'.join([r'\section{方法}',r'\subsection{甲}',P,r'\subsection{乙}',P,F])
        self.assertEqual(ls.figure_owners(txt,fl.ENV,fl.LABEL),{'fig:A'})
    def test_section(self):
        r=dict(paragraphs=[[1,[0,80],[0,100]]],height=680,top=80,tails=[])
        txt='\n\n'.join([P,F,r'\section{下一节}','完整句子。'])
        a=ls.propose(txt,M,dict(allow_cross_section=True),{},fl.ENV,fl.LABEL,{},r)
        self.assertTrue(any(v.endswith(F) for _,v in a))
        self.assertFalse(any(v.endswith('完整句子。') for _,v in a))
    def test_boundary(self):
        self.assertFalse(plans([P,F,r'\section{下一节}','完整句子。']))
        self.assertFalse(plans([P,F,r'\begin{cquequation}x\end{cquequation}']))
        self.assertFalse(plans([P,F,'不能用逗号拆开，']))
        self.assertFalse(plans([P,F,'单独一句。'],locked=['fig:A']))
        self.assertFalse(plans([P,F.replace('% cqu-auto',''),'单独一句。']))
        all_plans=plans([P,'上段。',F,'下段。'])
        self.assertTrue(any('前移' in n for n,_ in all_plans))
        self.assertTrue(any('后移' in n for n,_ in all_plans))
        for n,s in all_plans:
            self.assertLess(s.index(P),s.index(F))
            self.assertLess(s.index('上段'),s.index('下段'))
    def test_combined(self):
        all_plans=plans([P,F,T,'完整的下一段。'])
        self.assertTrue(any('互换' in n for n,_ in all_plans))
        self.assertTrue(any('联合移动' in n for n,_ in all_plans))
        self.assertFalse(any('互换' in n for n,_ in plans([P.split(' 和')[0]+'。',r'另见表~\ref{tab:B}。',F,T])))
    def test_size(self):
        self.assertFalse(plans([P,F]))
        self.assertEqual(len(plans([P,F],allow_resize=True)),2)
        self.assertFalse(plans([P,F.replace('140mm','120mm').replace('full','medium')],allow_resize=True))
    def test_column_bounds(self):
        for tier,w,ok in [('medium',119.999,False),('medium',120,True),('medium',139.999,True),
                          ('medium',140,False),('full',139.999,False),('full',140,True),
                          ('full',150,True),('full',150.001,False),('other',115,False)]:
            issues=[]
            fl.figure_columns(F.replace('full',tier).replace('140mm',str(w)+'mm'),'test',issues)
            self.assertEqual(not issues,ok,(tier,w,issues))
    def test_source_capped_width(self):
        issues=[]
        raw=F.replace('full','medium').replace('140mm','120mm').replace(
             r'\cqufigureimage',r'\cquFigureSourceWidth{x.png}{96mm}'+'\n'+r'\cqufigureimage')
        cols=fl.figure_columns(raw,'x',issues)
        obj=dict(key='x',type='figure',columns=cols,count=1,first_image=1)
        def run(mm):
            fl.check_widths([obj],[f'1|{mm*72.27/25.4}pt|88pt|x.png'],issues)
        run(96)
        self.assertFalse(issues)
        self.assertAlmostEqual(obj['width_mm'],96)
        run(95)
        self.assertTrue(issues)
        self.assertFalse(plans([P,raw],allow_resize=True,min_width_mm=70))
    def test_pair_boundaries(self):
        for a,b,ok in [(72,72,True),(75,69,True),(60,60,True),(73,72,False),(76,61,False),(59,70,False)]:
            raw=ls.OPEN+'[H]{%dmm}{%dmm}'%(a,b)+ls.ROW
            issues=[]
            self.assertEqual(len(fl.figure_columns(raw,'pair',issues)),2)
            self.assertEqual(not issues,ok)
    def test_width_search_never_leaves_bands(self):
        r=dict(top=80,height=600,tails=[dict(page=1,tail=.15,terminal=False)],
               paragraphs=[[1,[0,80],[0,120]]])
        for mm in (120,125,139.9999,140,149,150):
            obj={'fig:A':dict(type='figure',page=1,y=120,ref_page=1,width_mm=mm,image_bp=250)}
            f=F.replace('140mm',str(mm)+'mm').replace('full','medium' if mm<140 else 'full')
            f=f.replace(r'\cqufigureimage',r'\cquFigureSourceWidth{x.png}{150mm}'+'\n'+r'\cqufigureimage')
            txt=P+'\n\n'+f
            pp=ls.propose(txt,obj,dict(allow_resize=True,min_width_mm=70),{},fl.ENV,fl.LABEL,{1:.15},r)
            self.assertTrue(pp)
            for _,v in pp:
                m=ls.SINGLE.search(v)
                self.assertTrue(fl.single_band(m[1],float(m[2])))
                self.assertEqual(ls.fingerprint(txt,fl.ENV,fl.LABEL),ls.fingerprint(v,fl.ENV,fl.LABEL))
    def test_fixed_caption(self):
        raw=F.replace('{题}{题}{Title}','{索引}{图：(a)甲；(b)乙；(c)丙}{Title: (a) A; (b) B; (c) C}')
        self.assertFalse(fl.caption_issues(raw,'test'))
        for cmd in [r'\\',r'\newline ',r'\linebreak ',r'\par ',r'\centering ',r'\fontsize{9bp}{12bp}',r'\mbox{X}',r'\allowbreak ']:
            alt=raw.replace('(b)乙',cmd+'(b)乙')
            self.assertTrue(fl.caption_issues(alt,'test'))
            self.assertNotEqual(ls.fingerprint(raw,fl.ENV,fl.LABEL),ls.fingerprint(alt,fl.ENV,fl.LABEL))
        self.assertTrue(fl.caption_issues(raw.replace(ls.CAP,r'\captionsetup{justification=centering}'+ls.CAP),'test'))
        txt=P+'\n\n'+raw+'\n\n'+'长段落'*30+'。'
        report=dict(top=80,height=600,tails=[dict(page=1,tail=.15,terminal=False)],paragraphs=[[1,[0,80],[0,120]]])
        plans=ls.propose(txt,M,dict(allow_resize=True),{},fl.ENV,fl.LABEL,{1:.15},report)
        self.assertTrue(plans)
        for name,src in plans:
            self.assertIn(raw.splitlines()[2],src)
            self.assertNotIn(r'\captionsetup',src)
    def test_pair_caption_lock(self):
        row=ls.ROW+r'{50mm}{x.pdf}{(a) 甲}{y.pdf}{(b) 乙}'
        self.assertFalse(fl.caption_issues(row,'A'))
        self.assertTrue(fl.caption_issues(row.replace('乙',r'\\乙'),'A'))
        self.assertTrue(fl.caption_issues(ls.CAP+r'{题}{题}[Title]{Forced\\line}','A'))
    def test_prose_is_immutable(self):
        r=dict(top=80,height=600,tails=[dict(page=1,tail=.15,terminal=False)],
               paragraphs=[[1,[0,80],[0,120]]])
        text=P+'\n\n'+F+'\n\n'+'长段落'*30+'。'
        variants=ls.propose(text,M,dict(allow_resize=True),{},fl.ENV,fl.LABEL,{1:.15},r)
        self.assertTrue(variants)
        self.assertFalse(any('自然断行' in name for name,_ in variants))
        for prefix in (r'\looseness=-1\relax ',r'\looseness=1\relax ',r'\emergencystretch=4em '):
            self.assertNotEqual(ls.fingerprint(text,fl.ENV,fl.LABEL),
                                ls.fingerprint(prefix+text,fl.ENV,fl.LABEL))
        for name,v in variants:
            self.assertEqual(ls.fingerprint(text,fl.ENV,fl.LABEL),ls.fingerprint(v,fl.ENV,fl.LABEL))
            self.assertNotIn(r'\\',v)
    def test_spacing_controls(self):
        for cmd in [r'\looseness=1',r'\looseness=-1',r'\tolerance=1800',
                    r'\pretolerance=900',r'\setlength{\spaceskip}{1pt}',
                    r'\ziju{0.1}',r'\addfontfeature{LetterSpace=5}',
                    r'\xeCJKsetup{CJKglue=\hskip 1pt}',r'\textls[80]{字距}']:
            issues=fl.spacing_issues('第一段。\n'+cmd+'第二段。','demo.tex')
            self.assertTrue(issues and 'demo.tex:2' in issues[0],cmd)
    def test_spacing_exclusions(self):
        text=r"""正文 123~mm，中文与 English。
% \looseness=1
\verb|\spaceskip|
\begin{lstlisting}
\tolerance=1800
\end{lstlisting}
\(a\,b\) 和 $x\,y$，\mbox{12~mm}。"""
        self.assertEqual(fl.spacing_issues(text,'demo.tex'),[])
    def test_spacing_scan(self):
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)
            (p/'main.tex').write_text(r'\looseness = -1 正文',encoding='utf8')
            self.assertTrue(any('正文字距' in msg for msg in fl.scan(p)[1]))
    def test_rows(self):
        group='\n'.join([ls.OPEN+'[H]{62mm}{62mm}']+[ls.ROW+'{45mm}{x.png}{('+a+') 左}{y.png}{('+b+') 右}'for a,b in ('ab','cd','ef','gh','ij')]+[ls.CAP+'{题}{题}{Title}',r'\label{fig:A}',ls.END])
        edits=list(ls.split_options(group,True))
        self.assertTrue(all(any(n.startswith(i+'排') for _,n,_ in edits)for i in ['1+4','2+3','3+2','4+1']))
        for _,n,body in edits:
            self.assertEqual(body.count(ls.CAP+'{'),1)
            self.assertEqual(body.count(ls.START),1 if '+' in n else 0)
            self.assertEqual(body.count(ls.ROW),5)
            self.assertEqual(ls.fingerprint(group,fl.ENV,fl.LABEL),ls.fingerprint(body,fl.ENV,fl.LABEL))
            self.assertNotIn('×0.95',n)
    def test_chapter_proof(self):
        report=dict(tails=[dict(terminal=False,lines=8,tail=.26,file='chapter2.tex',page=4)],trials=[dict(candidate='chapter1.tex 移动',score=[0],issues=[])])
        self.assertEqual(ls.review(report)[0]['tested'],0)
        report['trials'][0]['candidate']='chapter2.tex 移动'
        self.assertEqual(ls.review(report)[0]['tested'],1)
    def adaptive(self,gap=100,dist=.7,seq=None,limit=1.5):
        para=seq or ['第%d段。'%i for i in range(1,11)]
        txt='\n\n'.join([P,F]+para)
        obj={'fig:A':dict(type='figure',page=2,y=80,ref_page=1,rows=[dict(page=2,y=80)],last_distance=dist)}
        r=dict(top=80,height=600,tails=[dict(page=1,tail=gap/600,terminal=False)],
              paragraphs=[[i,[1,220+20*i],[1,220+20*i]] for i in range(1,11)])
        trace=[]
        pp=ls.propose(txt,obj,dict(max_pages=limit,paragraph_window=3),{},fl.ENV,fl.LABEL,{1:gap/600},r,trace)
        for _,cand in pp:self.assertEqual(ls.fingerprint(txt,fl.ENV,fl.LABEL),ls.fingerprint(cand,fl.ENV,fl.LABEL))
        return pp,trace
    def test_dynamic_fit(self):
        a,t=self.adaptive()
        self.assertIn('+5段',a[0][0])
        self.assertEqual(len(t),5)
        self.assertIn('+8段',self.adaptive(160)[0][0][0])
        self.assertIn('+2段',self.adaptive(40)[0][0][0])
    def test_margin_and_tail(self):
        a,t=self.adaptive(64,1.499)
        self.assertEqual(len(t),3)
        self.assertEqual(len(self.adaptive(64,.75)[1]),4)
        self.assertEqual(len(self.adaptive(64,.75,limit=.75)[1]),3)
    def test_protected_whole_paragraph(self):
        wrap=r'\begingroup\widowpenalty=10000\relax 完整句子。\par\endgroup'
        a,t=self.adaptive(seq=[wrap,r'\section{边界}','下一段。'])
        self.assertEqual(len(t),1)
        self.assertIn(wrap,a[0][1])
        self.assertFalse(ls.plain(wrap.replace('完整句子。',r'句子。\par 第二段。')))
        self.assertFalse(ls.plain(wrap.replace('完整句子。',r'\begin{equation}x\end{equation}')))
    def test_percent(self):
        self.assertTrue(ls.plain(r'相对误差为 3.4\%。'))
        self.assertFalse(ls.plain('普通句子 % 保留注释。'))
        self.assertFalse(ls.plain(r'不能换行\\% 注释。'))
    def test_tightest_joint_margin(self):
        seq=[P,F,T,'甲。','乙。','丙。']
        ob={k:dict(type=v['type'],page=2,y=80,ref_page=1,rows=[dict(page=2,y=80)],last_distance=(1.499 if k=='fig:A' else .8))for k,v in M.items()}
        r=dict(top=80,height=600,tails=[dict(page=1,tail=24/600,terminal=False)],
            paragraphs=[[i,[1,220+20*i],[1,220+20*i]] for i in range(1,4)])
        trace=[]
        ls.propose('\n\n'.join(seq),ob,{}, {},fl.ENV,fl.LABEL,{},r,trace)
        self.assertEqual([x['paragraphs'] for x in trace if len(x['keys'])==2],[1])
        self.assertEqual([x['paragraphs'] for x in trace if len(x['keys'])==1],[1,2])
    def test_cross_page(self):
        r=dict(height=600,top=80,paragraphs=[[1,[0,650],[1,110]]])
        self.assertEqual(list(ls.flow_lengths(r,(0,90),1)),[80])
if __name__=='__main__' :unittest.main()

"""Rebuild a plain black Word grid from an explicitly selected native PDF region.
Coordinates in PDF points from top left, page number starts at 1. No raster copy.
Only use after checking that the exported PDF matches the source DOCX.
"""
import argparse
import pymupdf as pdf

def grid(page, box):
    box = pdf.Rect(box)
    if page.get_images() and any(page.get_image_rects(im[0]) and
            any(r.intersects(box) for r in page.get_image_rects(im[0])) for im in page.get_images()):
        raise ValueError('选区含图片，请人工复核。')
    rules = []
    for d in page.get_drawings():
        if not box.intersects(d['rect']):
            continue
        if (not box.contains(d['rect']) or d['type']!='f' or d['fill']!=(0.,0.,0.)
                or any(op[0]!='re' for op in d['items'])):
            raise ValueError('复杂线条或底纹需单独处理。')
        rules.extend(op[1] for op in d['items'])
    if not rules or any(min(r.width,r.height)>3 for r in rules):
        raise ValueError('未找到普通黑色表格线。')
    frame = pdf.Rect(rules[0])
    for r in rules:
        frame |= r
    x0, y1 = frame.x0, frame.y1
    out = [r'\begin{table}[h]', r'\begin{cquoriginaltable}',r'\setlength{\unitlength}{1bp}%',
           r'\xeCJKsetup{PunctStyle=plain,CJKecglue={\hskip 0pt}}%',
           r'\fontspec{Times New Roman}%',
           r'\noindent\makebox[\linewidth][c]{%',
           r'\begin{picture}(%.4f,%.4f)%%'%(frame.width,frame.height)]
    for r in rules:
        out.append(r'\put(%.4f,%.4f){\rule{%.4fbp}{%.4fbp}}%%'%(r.x0-x0,y1-r.y1,r.width,r.height))
    fonts = {'SimHei':r'\heiti ', 'SimSun':r'\songti ', 'TimesNewRomanPSMT':'',
             'TimesNewRomanPS-BoldMT':r'\bfseries ', 'TimesNewRomanPS-ItalicMT':r'\itshape '}
    esc = {ord(c):'\\'+c for c in '%#&_{}$'}
    esc.update({92:r'\textbackslash{}',94:r'\textasciicircum{}',126:r'\textasciitilde{}'})
    count = 0
    # Keep the Word grid. Recompute advances around the cell alignment
    # point, since merely changing the font at fixed glyph origins overlaps
    # small source text and tracks large source text too widely.
    target = 10.5
    vertical = [r for r in rules if r.height > r.width]
    horizontal = [r for r in rules if r.width > r.height]
    for b in page.get_text('rawdict',flags=pdf.TEXT_INHIBIT_SPACES,clip=box)['blocks']:
        for line in b['lines']:
            cells = {}
            for s in line['spans']:
                if not any(c['c'].strip() for c in s['chars']):
                    continue
                if s['font'] not in fonts or s['color'] or line['dir']!=(1.,0.) or s['size']<=0:
                    raise ValueError('请核对字体、颜色或旋转文字。')
                for c in s['chars']:
                    if not c['c'].strip():
                        continue
                    x,y=c['origin']
                    if c['c']=='�' or not frame.contains(pdf.Point(x,y)):
                        raise ValueError('选区有无法识别或越界文字。')
                    left=max((r.x1 for r in vertical if r.y0<=y<=r.y1 and r.x1<=x),default=frame.x0)
                    right=min((r.x0 for r in vertical if r.y0<=y<=r.y1 and r.x0>x),default=frame.x1)
                    cells.setdefault((left,right),[]).append((s,c))
            for (left,right),run in cells.items():
                size=run[0][0]['size']
                if any(abs(s['size']-size)>.1 for s,c in run):
                    raise ValueError('同一行含多种字号，请按五号人工重排并核对上下标。')
                lo=min(c['origin'][0] for s,c in run)
                hi=max(c['bbox'][2] for s,c in run)
                pad_l,pad_r=lo-left,right-hi
                anchor=(left+right)/2 if abs(pad_l-pad_r)<1.5 else (lo if pad_l<pad_r else hi)
                scale=target/size
                if anchor+(lo-anchor)*scale < left-.2 or anchor+(hi-anchor)*scale > right+.2:
                    raise ValueError('五号文字超出原列宽，请按原网格换行复核，不要缩小字号。')
                for s,c in run:
                    x,y=c['origin']
                    x=anchor+(x-anchor)*scale
                    if scale>1.01 and any(r.x0<=x<=r.x1 and r.y0<y+target*.17 and r.y1>y-target*.85 for r in horizontal):
                        raise ValueError('五号文字可能碰到横线，请核对行高及换行。')
                    font = r'\fontsize{10.5bp}{20bp}\selectfont '+fonts[s['font']]
                    out.append(r'\put(%.4f,%.4f){%s%s}%%'%(x-x0,y1-y,font,c['c'].translate(esc)))
                    count += 1
    if not count:
        raise ValueError('未检出可编辑文字。')
    out += [r'\end{picture}}%',r'\end{cquoriginaltable}',r'\end{table}']
    return '\n'.join(out)+'\n'

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('pdf')
    ap.add_argument('page',type=int)
    ap.add_argument('box',type=float,nargs=4)
    ap.add_argument('output')
    a=ap.parse_args()
    with pdf.open(a.pdf) as doc:
        tex=grid(doc[a.page-1], a.box)
    with open(a.output,'x',encoding='utf-8') as target:
        target.write(tex)

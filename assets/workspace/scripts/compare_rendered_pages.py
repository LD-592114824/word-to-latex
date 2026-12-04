"""Create page-pair contact sheets and lightweight image-difference metrics for PDF QA."""
from __future__ import annotations
import csv, sys
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageStat

def pages(folder): return sorted(Path(folder).glob("page-*.png"))
def compare(reference, candidate, out):
    ref,cand=pages(reference),pages(candidate); out=Path(out); out.mkdir(parents=True,exist_ok=True)
    rows=[]
    for i,(a,b) in enumerate(zip(ref,cand),1):
        ia,ib=Image.open(a).convert("RGB"),Image.open(b).convert("RGB")
        if ia.size!=ib.size: rows.append((i,"size-mismatch")); continue
        stat=ImageStat.Stat(ImageChops.difference(ia,ib)); rows.append((i,round(sum(stat.mean)/3,3)))
    with (out/"page_diff_metrics.csv").open("w",newline="",encoding="utf-8") as f:
        w=csv.writer(f); w.writerow(("page","mean_rgb_difference")); w.writerows(rows)
    for group in range(0,min(len(ref),len(cand)),4):
        tiles=[]
        for a,b in zip(ref[group:group+4],cand[group:group+4]):
            for img,label in ((Image.open(a).convert("RGB"),"Reference"),(Image.open(b).convert("RGB"),"Candidate")):
                img.thumbnail((360,510)); canvas=Image.new("RGB",(380,545),"white"); canvas.paste(img,((380-img.width)//2,25)); ImageDraw.Draw(canvas).text((10,5),f"p{group+len(tiles)//2+1} {label}",fill="black"); tiles.append(canvas)
        sheet=Image.new("RGB",(760,1090),"#dddddd")
        for j,t in enumerate(tiles): sheet.paste(t,((j%2)*380,(j//2)*545))
        sheet.save(out/f"comparison_{group+1:02d}_{min(group+4,len(ref)):02d}.png")
if __name__=="__main__": compare(*sys.argv[1:4])

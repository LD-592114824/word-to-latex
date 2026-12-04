from __future__ import annotations
import os, sys, shutil, subprocess
from pathlib import Path
def render(pdf,out):
    out=Path(out); out.mkdir(parents=True,exist_ok=True)
    for old_page in out.glob("page-*.png"):
        old_page.unlink()
    try:
        import pymupdf as fitz
    except ImportError:
        pass
    else:
        with fitz.open(pdf) as document:
            count = len(document)
            for index, page in enumerate(document, 1):
                page.get_pixmap(matrix=fitz.Matrix(2, 2), alpha=False).save(out/f"page-{index:03d}.png")
        return count
    candidates=[
        os.environ.get("PDFTOPPM"),
        Path(sys.executable).resolve().parents[1]/"native/poppler/Library/bin/pdftoppm.exe",
        Path.home()/".cache/codex-runtimes/codex-primary-runtime/dependencies/native/poppler/Library/bin/pdftoppm.exe",
    ]
    tool=next((str(candidate) for candidate in candidates if candidate and Path(candidate).is_file()),None)
    if not tool:
        discovered=shutil.which("pdftoppm")
        if discovered and Path(discovered).suffix.lower() not in {".cmd", ".bat"}:
            tool=discovered
    if not tool: raise RuntimeError("缺少 PyMuPDF 与 pdftoppm，无法渲染 PDF 页面")
    subprocess.run([tool,"-png","-r","144",str(pdf),str(out/"page")],check=True)
    return len(list(out.glob("page-*.png")))
if __name__=="__main__": print(render(sys.argv[1],sys.argv[2]))

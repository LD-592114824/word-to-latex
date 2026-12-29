from __future__ import annotations
import os, shutil, subprocess, sys, json
from pathlib import Path
from thesis_dataset import validate_project
from inspect_log import inspect
from paper_profile import THESIS_PDF_PAGES, BLIND_PDF_PAGES, CONFIDENTIAL_PDF_PAGES

import pymupdf

PRINT_RERUN = "CQU print layout requires a rerun"


def prepare_front_print_pages(project: Path) -> None:
    """Keep each nonblank supplied form page on the recto in a duplex PDF."""
    declarations = []
    manifest = project / "cqu-front-pages.tex"
    for name in (*THESIS_PDF_PAGES, *BLIND_PDF_PAGES, *CONFIDENTIAL_PDF_PAGES):
        path = project / "contents" / name
        if not path.is_file():
            continue
        single_pages = []
        duplex_pages = []
        with pymupdf.open(path) as pdf:
            for index, page in enumerate(pdf, 1):
                # An explicit pdfpages blank also handles source pages without a content stream.
                preview = page.get_pixmap(matrix=pymupdf.Matrix(.4, .4),
                                          colorspace=pymupdf.csGRAY, alpha=False)
                number = "{}" if min(preview.samples) == 255 else str(index)
                if number != "{}" and len(duplex_pages) % 2:
                    duplex_pages.append("{}")
                single_pages.append(number)
                duplex_pages.append(number)
            added = len(duplex_pages) - len(pdf)
        if added or "{}" in single_pages:
            single = ",".join(single_pages)
            duplex = ",".join(duplex_pages)
            declarations.append(
                rf"\cquRegisterFrontPrintPages{{contents/{name}}}{{{single}}}{{{duplex}}}{{{added}}}"
            )
    if declarations:
        manifest.write_text("\n".join(declarations) + "\n", encoding="utf-8")
    elif manifest.exists():
        manifest.unlink()

def exe(name):
    explicit = os.environ.get(name.upper())
    candidates = [explicit, shutil.which(name), Path.home()/".local/bin"/name]
    candidates.extend(sorted((Path.home()/".TinyTeX/bin").glob("*/"+name)))
    if os.name == "nt" and os.environ.get("LOCALAPPDATA"):
        candidates.append(Path(os.environ["LOCALAPPDATA"])/"Programs/MiKTeX/miktex/bin/x64"/(name+".exe"))
        config = Path(os.environ["LOCALAPPDATA"])/"word-to-latex/runtime.json"
        if config.is_file():
            configured_bin = json.loads(config.read_text(encoding="utf-8-sig")).get("tex_bin")
            if configured_bin:
                candidates.insert(1, Path(configured_bin)/(name+".exe"))
        for variable in ["APPDATA", "LOCALAPPDATA", "ProgramData"]:
            if os.environ.get(variable):
                base = Path(os.environ[variable])
                for relative in ["TinyTeX/bin/windows", "word-to-latex/TinyTeX/bin/windows"]:
                    candidates.append(base/relative/(name+".exe"))
    for candidate in candidates:
        if candidate and Path(candidate).is_file() and os.access(candidate, os.X_OK):
            return str(candidate)
    raise RuntimeError(f"找不到 {name}；请安装 TeX Live/TinyTeX，或设置 {name.upper()} 为可执行文件的完整路径。")
def compile_project(project, build, config=None):
    project=Path(project); build=Path(build); build.mkdir(parents=True,exist_ok=True)
    validate_project(project)
    prepare_front_print_pages(project)
    engine=exe("xelatex")
    environment = os.environ.copy()
    runtime = project.resolve().parents[1]/"runtime"
    if runtime.is_dir():
        local_fonts = project/"ctexopts.cfg"
        if not local_fonts.exists() and (runtime/"ctexopts.cfg").is_file():
            shutil.copy2(runtime/"ctexopts.cfg", local_fonts)
        environment["TEXINPUTS"] = "."+os.pathsep+str(runtime)+"//"+os.pathsep+environment.get("TEXINPUTS", "")
    # Run once before the cross-reference passes, including prepared projects.
    style=project/'cquthesis.sty'
    if style.is_file() and r'\newcolumntype{J}' in style.read_text(encoding='utf-8-sig'):
        from table_layout import optimize
        optimize(project,build,engine=engine,env=environment,apply=True)
    latex=[engine,"-halt-on-error","-interaction=nonstopmode","-file-line-error","main.tex"]
    results=[]
    def run(command):
        try:
            r = subprocess.run(command, cwd=project, env=environment, stdin=subprocess.DEVNULL,
                               text=True, errors="replace", capture_output=True, timeout=180)
            results.append({"command": command, "returncode": r.returncode, "output": r.stdout + r.stderr})
        except subprocess.TimeoutExpired as e:
            results.append({"command": command, "returncode": 124,
                            "output": "LaTeX command timed out after 180 seconds: " + str(e)})
        return results[-1]["returncode"] == 0

    if run(latex):
        aux = (project / "main.aux").read_text(encoding="utf-8", errors="replace")
        if r"\bibdata{" not in aux or run([exe("bibtex"), "main"]):
            if run(latex):
                if run(latex) and PRINT_RERUN in results[-1]["output"]:
                    for _ in range(3):
                        if not run(latex):
                            break
                        if PRINT_RERUN not in results[-1]["output"]:
                            # Finalize links and page numbers after switching print mode.
                            if not run(latex) or PRINT_RERUN not in results[-1]["output"]:
                                break
    (build/"compile.log").write_text("\n\n".join(x["output"] for x in results),encoding="utf-8")
    validation=inspect(project/"main.log",build)
    if results and not results[-1]['returncode'] and not validation['blocking']:
        from float_layout import optimize as optimize_flow
        flow=optimize_flow(project,build,engine,environment,config)
        validation=inspect(project/"main.log",build)
        if (flow['issues'] or flow['over_pages']) and flow['mode']!='audit':
            validation['blocking']=True
            validation['float_issues']=flow['issues']+['页底余量超过一行，PDF 页 '+str(n) for n in flow['over_pages']]
            (build/'latex_validation.json').write_text(json.dumps(validation,ensure_ascii=False,indent=2),encoding='utf8')
            with (build/'latex_validation.md').open('a',encoding='utf8') as stream:
                stream.write("\n图表排版未通过。参见 float_layout.md\n")
    return results,validation
if __name__=="__main__":
    r,v=compile_project(sys.argv[1],Path(sys.argv[2])); print(r[-1]["returncode"] if r else 1); raise SystemExit(0 if r and r[-1]["returncode"]==0 and not v["blocking"] else 1)

from __future__ import annotations
import os, shutil, subprocess, sys, json
from pathlib import Path
from inspect_log import inspect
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
def compile_project(project, build):
    project=Path(project); build=Path(build); build.mkdir(parents=True,exist_ok=True)
    engine=exe("xelatex")
    environment = os.environ.copy()
    runtime = project.resolve().parents[1]/"runtime"
    if runtime.is_dir():
        local_fonts = project/"ctexopts.cfg"
        if not local_fonts.exists() and (runtime/"ctexopts.cfg").is_file():
            shutil.copy2(runtime/"ctexopts.cfg", local_fonts)
        environment["TEXINPUTS"] = "."+os.pathsep+str(runtime)+"//"+os.pathsep+environment.get("TEXINPUTS", "")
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
                run(latex)
    (build/"compile.log").write_text("\n\n".join(x["output"] for x in results),encoding="utf-8")
    validation=inspect(project/"main.log",build); return results,validation
if __name__=="__main__":
    r,v=compile_project(sys.argv[1],Path(sys.argv[2])); print(r[-1]["returncode"] if r else 1); raise SystemExit(0 if r and r[-1]["returncode"]==0 and not v["blocking"] else 1)

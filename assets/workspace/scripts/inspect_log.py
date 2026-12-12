from __future__ import annotations
import json, re, sys
from pathlib import Path
from figure_index import figure_index_issues
PATTERNS={"fatal":[r"Undefined control sequence",r"Emergency stop",r"Fatal error",r"File not found",r"Missing \\begin",r"Extra \}, or forgotten"],"references":[r"Citation.*undefined",r"Reference.*undefined",r"undefined references",r"multiply defined"],"layout":[r"Overfull \\hbox",r"Overfull \\vbox",r"Underfull \\hbox",r"Float too large"],"print":[r"CQU print layout requires a rerun"]}
def inspect(log,build):
    text=Path(log).read_text(encoding="utf-8",errors="ignore") if Path(log).exists() else ""
    issues=[{"severity":k,"message":line.strip()} for k,ps in PATTERNS.items() for line in text.splitlines() if any(re.search(p,line,re.I) for p in ps)]
    issues.extend({"severity":"figure_index","message":message} for message in
                  figure_index_issues(Path(log).with_suffix(".lof")))
    data={"log":str(log),"issues":issues,"blocking":any(x["severity"] in ("fatal","references","print","figure_index") for x in issues)}
    build.mkdir(exist_ok=True); (build/"latex_validation.json").write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding="utf-8")
    (build/"latex_validation.md").write_text("# LaTeX 日志检查\n\n"+"\n".join(f"- [{x['severity']}] {x['message']}" for x in issues or [{"severity":"ok","message":"未识别到预设错误模式"}]),encoding="utf-8")
    return data
if __name__=="__main__": print(json.dumps(inspect(sys.argv[1],Path(sys.argv[2])),ensure_ascii=False,indent=2))

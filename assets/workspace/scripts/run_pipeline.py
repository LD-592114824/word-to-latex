from __future__ import annotations
import argparse, json, shutil
from pathlib import Path
from thesis_dataset import validate_project
from inspect_docx import inspect
from appendix_parts import blind_project, review_files
from convert_docx import convert
from compile_latex import compile_project
from validate_structure import validate
from render_pdf import render
from paper_profile import make_project, read_profile
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", choices=["preflight", "prepare", "convert", "validate",
                                        "compile", "render", "package", "all"], default="all")
    ap.add_argument("--config", default="migration_config.yaml")
    a = ap.parse_args()
    root = Path(__file__).resolve().parents[1]
    stage = a.stage
    profile = None
    if stage in ("prepare", "convert", "all"):
        try:
            profile = read_profile(root / a.config)
        except (ValueError, OSError) as error:
            ap.error(str(error))
    build = root / "build"
    build.mkdir(exist_ok=True)
    if stage == "prepare":
        print(make_project(root, profile))
        return
    if stage in ("preflight","all"): inspect(root/"input/manuscript.docx",build)
    if stage in ("convert","all"): convert(root, profile=profile)
    if stage in ("validate","all"): validate(root)
    if stage in ("compile","all"):
        r,v=compile_project(root/"output/project",build,root/a.config)
        if r[-1]["returncode"] or v["blocking"]: raise SystemExit("Compilation validation failed; see build/latex_validation.md")
    if stage in ("render","all"):
        pdf=root/"output/project/main.pdf"
        if not pdf.exists(): raise SystemExit("No PDF to render")
        pages=render(pdf,build/"rendered_pages"); (build/"render_report.md").write_text(f"# PDF 渲染\n\n已渲染 {pages} 页到 `build/rendered_pages/`，需逐页视觉复核。\n",encoding="utf-8")
    if stage in ("package","all"):
        out = root / "output"
        project = out / "project"
        validate_project(project)
        if blind_project(project) and review_files(project):
            raise SystemExit("请先移出双盲工程 contents/ 中的附录和致谢文件，再重新编译打包。")
        for source in project.rglob("*.tex"):
            active = (line for line in source.read_text(encoding="utf-8").splitlines()
                      if not line.lstrip().startswith("%"))
            if any(r"\cquEnableFigureReviewDraft" in line or r"\cqufigureredesignnote" in line
                   for line in active):
                raise SystemExit("仍有插图待重新构图。可保留复核 PDF，正式打包前请处置所有待办图组。")
        from float_layout import gate
        gate(project,build,root/a.config)
        from image_fidelity import audit
        audit(root)
        for name in ("float_layout.md","float_layout.json","whitespace_review.md","flow_candidates.json"):
            if (build/name).is_file():shutil.copy2(build/name,out/name)
        shutil.copy2(out/"project/main.pdf",out/"migrated_paper.pdf"); shutil.make_archive(str(out/"migrated_latex_project"),"zip",out,"project")
    (build/"implementation_report.md").write_text("# 实施报告\n\n已实现：Word OOXML 预检、保守语义迁移、模板副本构建、编译与日志检查、PDF 渲染、结构校验和项目打包。\n\n限制：复杂 OMML、Word 浮动文本框、图片裁剪与图题、复杂表格和参考文献条目需人工复核；系统会在报告中保留差异而不静默删除。\n",encoding="utf-8")
if __name__=="__main__": main()

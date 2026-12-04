# 迁移与格式处理说明

1. 已将 Word 初稿正文迁移到模板工程 `contents/chapter1.tex` 至 `contents/chapter5.tex`，章节层级按 `chapter/section/subsection` 重建。
2. 已使用模板封装的 `figure`/`cqusubfigurefigure`、`cqulongtable`、`denotation`、`abbreviate` 等环境，避免在正文中重复手写全局格式。
3. Word 中嵌入的公式对象已转写为可编辑 LaTeX 公式，包括布拉格方程、谢乐公式、XPS 能量守恒关系式和线膨胀系数公式。
4. Word 中图片已导出到 `figures/` 目录，原图题迁移为中英文双语图题，并为正文引用建立了 `fig:` 标签。
5. Word 中的横向对比总表已按 A4 版心拆分为两个模板三线表 `cqutable`，避免九列表格过度压缩。
6. Word 参考文献列表已转换为 `ref/refs.bib`，正文原手写上标引用已替换为 `\cite{...}`。
7. 已生成主要符号表和缩略语表，均保持模板描述列表风格。
8. 已保留模板中的 20 pt 统一行距设置，不在正文文件中设置 `\setstretch{1.312}` 或局部行距。

注意：少量外部文献图片沿用 Word 初稿中提供的图片源文件；若后续用于正式发表或公开发布，请根据图片来源补充授权或替换为自绘图。

9. 课程考核试卷封面已按 Word 首页信息迁移为 `contents/course_cover.tex`，并在 `main.tex` 中作为首页输入。
10. 编译检查：已使用 XeLaTeX + BibTeX（bibtex.original）完成编译，未发现未定义引用或图片路径错误；日志仅保留两处小于 2pt 的轻微 overfull hbox。
11. PDF 视觉检查：已将最终 PDF 渲染为 47 页 PNG 缩略图进行页面级检查，未见明显文字重叠、图片缺失或表格破损。


## 2026-06-29 参考文献修正

- 已确认 Word 初稿参考文献列表共有 18 条，ref/refs.bib 中也保留 18 条。
- 原编译版只显示 10 条的原因是 BibTeX 默认只输出正文中显式 \cite 调用过的文献。
- 已在 main.tex 的 \begin{document} 后加入 \nocite{ref1,...,ref18}，固定输出全部 18 条参考文献并保持 Word 原始编号顺序。
- 已重新编译，main.bbl 中 \bibitem 数量为 18。


## 参考文献引用修复

- 将 `.latexmkrc` 中的 BibTeX 调用由 `bibtex.original` 改为通用的 `bibtex`，避免在 Overleaf 或本地环境中因找不到 `bibtex.original` 导致正文引用显示为 `[?]`。
- 保留 `\nocite{ref1,...,ref18}`，确保 Word 初稿中 18 篇参考文献全部输出。
- 修复正文中误写为 `\\ref{...}` 的图引用，改回标准 `\ref{...}`，避免 PDF 中出现 `reffig:...` 文本。
- 重新执行 XeLaTeX → BibTeX → XeLaTeX → XeLaTeX 编译。


## 追加：本次问题回填到迁移提示词

已将以下经验写入 `PROMPT_WORD_TO_LATEX_MIGRATION.md`：

1. Word 图片可能在界面中设置了裁剪，底层原始图片仍含右侧/四周空白；迁移时需读取并同步 `<a:srcRect .../>` 裁剪信息，避免 LaTeX 中图片视觉不居中。
2. 参考文献不能只写入 `.bib` 或依赖 `\nocite`；需逐一把 Word 正文手写编号引用转换为 `\cite{...}`。
3. 出现 `[?]` 时需检查 BibTeX key、`.bib` 条目、`.bbl` 生成和完整编译链 `XeLaTeX -> BibTeX -> XeLaTeX -> XeLaTeX`。


## 本次更新：课程论文摘要页标题

- 在 `cquthesis.sty` 中新增并模板化 `\cquabstractpagetitle{...}`。
- 重定义摘要页生成逻辑，使课程论文摘要页在“摘 要”前显示中文题名。
- 在 `contents/cover.tex` 中按 Word 原稿视觉效果设置摘要页题名换行。
- 同步将该规则写入 `PROMPT_WORD_TO_LATEX_MIGRATION.md`，便于以后 Word 到 LaTeX 迁移时自动保留课程论文摘要页题名。


## 课程论文摘要页标题判断更新

- 已在 `cquthesis.sty` 中新增 `\cqudocumenttype{coursepaper}` / `\cqudocumenttype{thesis}` 判断。
- 当前文档在 `contents/cover.tex` 中设置为 `\cqudocumenttype{coursepaper}`，因此中文摘要页会在“摘 要”上方显示论文大标题。
- 毕业论文默认或设置为 `\cqudocumenttype{thesis}` 时，不额外显示摘要页论文大标题。
- 已将该规则补充进 `PROMPT_WORD_TO_LATEX_MIGRATION.md`，便于后续 Word 到 LaTeX 迁移时自动判断。

## 课程论文摘要页标题字号与字重修正

- 已将课程论文摘要页论文大标题封装为居中、二号黑体、不额外加粗。
- 仅调整摘要页论文大标题；摘要正文、关键词和“摘 要”标题沿用原模板格式。
- 已同步更新 `PROMPT_WORD_TO_LATEX_MIGRATION.md`，要求以后课程论文摘要页题名使用该模板化样式。
- 为避免长题名被自动拆成三行，标题由模板层的居中盒输出，题名换行由 `\` 明确控制。

## 课程论文摘要页格式二次修正

- 课程论文摘要页在“摘 要”上方显示论文大标题，论文大标题保持居中、二号黑体、不额外加粗。
- “摘 要”标题调整为三号黑体、不额外加粗。
- “摘 要”标题与摘要正文之间保留一行距离，按模板统一 20 pt 基线距控制。
- 摘要正文首段恢复两个中文字符首行缩进，避免第一行顶格。


## 本轮修改：课程论文摘要页标题顶端间距

- 调整 `cquthesis.sty` 中课程论文摘要页标题生成逻辑，使论文大标题与摘要页正文区域顶端只相隔一行。
- 保持论文大标题居中、二号黑体、不额外加粗。
- 保持“摘 要”为三号黑体、不额外加粗，与摘要正文只相隔一行。
- 保持摘要正文首段首行缩进两个中文字符，摘要正文和关键词其余格式不变。
- 同步更新 `PROMPT_WORD_TO_LATEX_MIGRATION.md` 中的课程论文/毕业论文摘要页判断规则。

## 本次补充：跨行标题悬挂对齐

- 已在 `cquthesis.sty` 的模板层启用 `chapter`、`section`、`subsection` 的 `hang = true`。
- 编号与标题文字间距统一由 `\cquHeadingLabelSep` 控制，当前为 `0.5em`，约等于一个英文字符宽度。
- 取消正文标题打印命令中的负 `\hspace`，避免长标题自动换行时第二行不能与第一行标题文字左端对齐。
- 以后标题跨行时，应保持第二行及后续行与第一行标题文字对齐，而不是与数字编号对齐；不要在正文 `.tex` 里手写 `\\`、`\hspace` 或空格来凑标题换行。


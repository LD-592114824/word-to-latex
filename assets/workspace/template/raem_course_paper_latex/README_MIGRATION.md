# Word 初稿迁移与格式处理说明

本工程由用户提供的 Word 初稿《磁流变液与平行流道阀式磁流变阻尼器力学响应特性研究_论文初稿》迁移至重庆大学 LaTeX 模板工程。

主要处理如下：

1. `main.tex` 已改为只包含本论文相关章节，并在导言区设置统一 20 pt 行距控制：`\setlength{\cquunifiedbaselineskip}{20pt}`、`\renewcommand{\normalsize}{\cqunormallinespacing}`、`\setstretch{1.0}`。
2. Word 摘要与关键词已迁移至 `contents/cover.tex`，摘要中未保留参考文献引用。
3. 正文拆分为五个章文件：`introduction.tex`、`mrf_model.tex`、`quasistatic_model.tex`、`dynamic_model.tex`、`conclusion.tex`。
4. Word 中的图片已导出到 `figures/`，正文使用 `figure` 与模板双语图题 `\bicaption` 插入。原 Word 中 EMF 格式的逆模型曲线图已通过 Word 渲染 PDF 后裁剪为 PNG，以提升 XeLaTeX/Overleaf 兼容性。
5. 普通表格已改为模板 `cqutable` 环境，三线表使用 `tabularx` 与 `booktabs`。
6. 公式已从文本公式改为 `equation` 环境，并添加可引用标签。
7. Word 中的编号式结论已改为模板 `cquenum` 环境。
8. 文献已从 Word 的编号式列表整理为 `ref/refs.bib`，正文引用改为 `\cite{...}`。
9. 已新增主要符号对照表与缩略语对照表，分别使用模板 `cqulongtable` 环境。

说明：Word 初稿中的图像均为已有截图或示意图，迁移时保留为图片；本文无真实代码清单，故未新增 `cqulisting`；无算法伪代码，故未新增 `cqualgorithm`。

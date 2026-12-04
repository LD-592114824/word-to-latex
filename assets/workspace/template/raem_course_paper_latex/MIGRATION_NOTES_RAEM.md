# RAEM 课程论文迁移说明

- 已按课程论文处理，在 `contents/cover.tex` 中设置 `\cqudocumenttype{coursepaper}`。
- 已在摘要页“摘 要”上方保留论文中文大标题，并用 `\cquabstractpagetitle{...}` 控制题名换行。
- Word 初稿正文迁移为 6 章结构，目录由 LaTeX 自动生成。
- Word 中两个正文图片已提取为 `figures/raem_framework.png` 与 `figures/raem_result.png`。
- Word 中公式已转写为可编辑 LaTeX 公式环境，未使用公式截图。
- 表 3.1 采用 `cqutable`，表 3.2 采用 `cqulongtable`。
- 正文编号段落采用 `cquenum`，代码片段采用 `cqucode`，函数名采用 `\cqufunc{...}`。
- 数字与单位组合已按模板要求尽量改为 `\cquqty{...}{...}`，避免数字单位跨行断开。
- 参考文献列表已转换为 `ref/refs.bib`，正文手写编号已改为 `\cite{...}`。
- 因 Word 初稿未提供姓名、学号、教师等封面字段，课程封面中相关栏位保留为空白横线，科目填为“现代检测技术前沿”。

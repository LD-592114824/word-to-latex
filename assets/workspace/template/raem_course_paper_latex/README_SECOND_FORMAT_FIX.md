# 二次格式修正说明

本次根据用户反馈继续做模板层修正：

1. 在 `cquthesis.sty` 中将 `\abovedisplayskip`、`\belowdisplayskip`、`\abovedisplayshortskip`、`\belowdisplayshortskip`、`\jot` 统一清零，避免显示公式额外叠加 LaTeX 默认上下空白，使公式与正文的垂直关系主要由 20 pt 基线距控制。
2. 将 `contents/denotation.tex` 改回原模板 `denotation[0mm][20mm]` 描述列表风格，取消三线表/长表格排版。
3. 将 `contents/abbreviate.tex` 改回原模板 `abbreviate[0mm][18mm]` 描述列表风格，取消三线表/长表格排版。
4. 将图 1.1 改为真正的 `subfigure` 子图结构，并在模板中统一设置子图题注为五号、20 pt 基线距、居中，取消子图图片与子图题注之间的额外默认 skip。
5. 在 `cquthesis.sty` 中统一收紧图题、表题和浮动体默认上下间距，避免子图题注与主图题之间出现超过 20 pt 的额外空白。

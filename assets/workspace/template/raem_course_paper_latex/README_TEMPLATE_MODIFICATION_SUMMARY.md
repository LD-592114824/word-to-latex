# 本工程模板修改汇总

本文档汇总本次对话中对 LaTeX 论文模板所做的主要修改，供以后将 Word 初稿迁移到该模板时参考。

## 1. 全文 20 pt 行距机制

- 在 `cquthesis.sty` 中新增统一行距长度：

```latex
\newlength{\cquunifiedbaselineskip}
\setlength{\cquunifiedbaselineskip}{20pt}
```

- 正文性内容，包括正文、摘要、图题、表题、表格、长表格、主要符号表、缩略语表、代码清单、伪代码等，原则上统一采用 20 pt 实际基线距。
- `main.tex` 中保留 20 pt 行距设置，不再使用 `\setstretch{1.312}`。
- `\parskip` 统一设为 `0pt`，避免源码空行额外产生段落空白。

## 2. 数字与单位不换行

- 在模板中新增：

```latex
\cquqty{数值}{单位}
\cqunumunit{数值}{单位}
\cquqtyraw{数值}{单位源码}
```

- 用于防止 `0.15 m`、`6.90 ms`、`0.0005 m^2` 等组合在 PDF 中被拆行。
- 例如：

```latex
\cquqty{0.15}{m}
\cquqty{0.0005}{m^2}
\cquqty{2}{m}$\times$\cquqty{2}{m}
```

## 3. 函数名、文件名、代码标识符

- 在模板中新增：

```latex
\cqufunc{...}
```

- 用于正文中的函数名、类名、文件名、程序标识符，例如：

```latex
\cqufunc{RAEMSystem}
\cqufunc{ransac_ground_segmentation()}
```

- 使用该命令后，下划线 `_` 不需要手动转义。

## 4. 正文编号段落

- 新增并规范 `cquenum` 环境，用于 Word 中常见的“1. xxx；2. xxx；3. xxx”这类正文编号段落。
- 编号点号与后面第一个文字之间约为一个半角空格。
- 不建议在正文编号段落中直接使用默认 `enumerate`。

## 5. 表格模板化

### 普通三线表

- 不跨页普通表格使用 `cqutable`。
- 表格内部建议使用 `tabularx` 和 `Y` 列。
- 自动使用模板内统一字号、行距、三线表风格。

### 长表格

- 可能跨页的表格使用 `cqulongtable`。
- 不要将长表格放入 `table` 浮动体中。
- 长表格同样包含中文表题和英文表题。

### 浮动页顶部对齐

- 已新增浮动页顶部对齐设置：

```latex
\cqutopalignfloatpage
```

- 当 `FloatBarrier` 迫使表格/图片跳到下一页单独显示时，浮动体从正文区域上端开始，而不是在页面中部垂直居中。

## 6. 图、子图与题注

- 图题、表题、子图题注统一为五号、20 pt 基线距、居中。
- 图片整体与上下文之间恢复约 20 bp 的浮动体空白。
- 子图排版已模板化：
  - 偶数个子图：两两一排，左右平分页面；
  - 奇数个子图：最后独立出来的一个子图在所在行居中；
  - 子图格式与当前图 1.1 保持一致。

新增命令：

```latex
\begin{cqusubfigurefigure}[htbp]
...
\end{cqusubfigurefigure}

\cqusubfigpair{图1}{子图1标题}{子图1标签}{图2}{子图2标题}{子图2标签}
\cqusubfigsingle{图}{子图标题}{子图标签}
\cqusubfigrowgap
```

## 7. 公式排版规则

本工程最终采用 IEEE/工科期刊式公式排版风格。

### 公式间距

- 正文性内容仍为 20 pt 行距。
- 独立公式不强行套用 20 pt 行距，而采用显示公式块排版逻辑。
- 当前模板设置为：

```latex
\setlength{\abovedisplayskip}{5pt}
\setlength{\belowdisplayskip}{5pt}
\setlength{\abovedisplayshortskip}{5pt}
\setlength{\belowdisplayshortskip}{5pt}
\setlength{\jot}{3pt}
```

- normal display skip 与 short display skip 已统一，避免公式前一行长短不同导致公式到上文距离不一致。
- 已取消 `plus/minus` 弹性间距，减少分页时公式上下空白被拉伸的情况。

### 公式水平位置

- 公式在正文版心内居中，公式编号在右侧。
- 已在模板层取消 `fleqn` 和 `leqno` 影响。

### 公式环境使用规则

- 单条编号公式：使用 `equation`。
- 相邻、编号不同、只希望每行公式分别居中：使用 `gather`，不要使用 `align`。
- 一个公式编号内部由多行组成：使用 `equation + aligned`，并让每行左端对齐，即在每行最前面放 `&`，不要按中间等号对齐。
- 只有确实需要等号或关系符纵向对齐的推导，才使用 `align`。
- 公式环境前后不要留空行。LaTeX 源码中的空行表示段落结束，会额外增加视觉空白。
- 对个别含高分式、视觉上方留白偏大的公式，模板提供：

```latex
\cqudisplaypullup
```

仅在视觉上确有异常时使用，不建议手写 `\vspace`。

## 8. 主要符号表与缩略语表

- 主要符号对照表使用原模板 `denotation` 描述列表风格，不使用三线表。
- 缩略语对照表使用原模板 `abbreviate` 风格，不使用三线表。
- 列宽、左边距、行距已按原模板效果调整。

## 9. 代码清单与短代码

- 真实代码、需要编号和题名的代码使用 `cqulisting`。
- 短代码片段、不需要编号和题名时使用 `cqucode`。
- 代码清单支持中文题名、英文题名和行号引用。

## 10. 伪代码算法

- 算法原理、流程逻辑、递归过程、控制策略使用 `cqualgorithm`。
- 避免在伪代码中滥用 `\BlankLine`，以免引入额外空白。

## 11. 参考文献

- Word 中已有参考文献列表应尽量转换为 `.bib`。
- 正文引用使用 `\cite{...}`。
- 摘要中不要保留参考文献引用。
- 参考文献顺序应尽量与正文首次引用顺序一致，除非学校或模板另有要求。

## 12. 后续迁移时的总原则

- 优先使用模板已封装命令，不要在各个正文 `.tex` 文件中重复手写字号、行距、标题、图表、公式等格式。
- 若必须修改格式，优先修改 `cquthesis.sty` 中的模板命令。
- 迁移后必须编译检查，并进行 PDF 视觉抽查。

## 跨行标题悬挂对齐

- `cquthesis.sty` 已启用章、节、小节标题的悬挂缩进：长标题自动换行时，第二行及后续行与第一行标题文字左端对齐，而不是与数字编号左端对齐。
- 编号与标题文字的间距由 `\cquHeadingLabelSep` 统一控制，当前值为 `0.5em`。
- 正文中只写 `\chapter{...}`、`\section{...}`、`\subsection{...}`，不要在标题中手写 `\\`、`\hspace` 或空格来调整跨行对齐。


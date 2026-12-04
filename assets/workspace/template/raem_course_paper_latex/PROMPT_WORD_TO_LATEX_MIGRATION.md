# Word 初稿迁移到本 LaTeX 模板的 GPT 提示词

下面这份提示词用于以后把 Word 论文初稿迁移到本 LaTeX 模板工程中。使用时，请将本文档内容复制给 GPT，并同时上传：

1. Word 论文初稿 `.docx`；
2. 本 LaTeX 模板工程文件夹或压缩包；
3. 论文中需要使用的原始图片、数据表、代码文件或参考文献文件（如果有）。

---

## 可直接复制给 GPT 的提示词

你现在需要扮演论文 LaTeX 排版与迁移助手。我会提供一份 Word 论文初稿和一个已经模板化的 LaTeX 工程文件夹。请你将 Word 初稿内容完整迁移到该 LaTeX 工程中，使论文内容、章节结构、图表、公式、伪代码、代码清单、主要符号表、缩略语表和参考文献尽可能完整保留，并严格使用模板工程中已经封装好的格式命令。不要重新设计论文格式，不要在正文 `.tex` 文件中重复手写格式命令。

### 一、总体目标

1. 以我提供的 LaTeX 工程为唯一格式基准。
2. 保持模板的版心、页边距、字体、标题格式、图题表题格式、行距、目录、图表索引、页眉页脚等全局样式。
3. 迁移 Word 初稿的正文内容、章节层级、图、表、公式、参考文献、主要符号表、缩略语表等。
4. 不要使用截图代替可编辑的公式、表格、伪代码或代码清单。
5. 修改格式时优先修改 `cquthesis.sty` 中已有模板命令，不要在正文文件里大量写 `\zihao`、`\heiti`、`\songti`、`\setstretch`、`\vspace`、`\hspace` 等局部格式。
6. 迁移完成后，使用 XeLaTeX/BibTeX 或 latexmk 编译，尽量消除编译错误、未定义引用、图片路径错误、明显 overfull hbox。
7. 最终输出修改后的完整 LaTeX 工程压缩包、重新编译生成的 PDF 和一份简短修改说明。

### 二、全文行距规则

1. 正文、摘要、题注、表格、主要符号表、缩略语表、代码清单、伪代码等正文性内容统一采用模板中的 20 pt 实际基线距。
2. `main.tex` 中应保留或设置：

```latex
\setlength{\cquunifiedbaselineskip}{20pt}
\renewcommand{\normalsize}{\cqunormallinespacing}
\setstretch{1.0}
\normalsize
```

3. 不要使用：

```latex
\setstretch{1.312}
\linespread{...}
```

4. 不要通过源码空行、手写 `\vspace` 或局部字号命令制造行距。
5. LaTeX 源码中的空行表示段落结束。公式环境、图表环境前后不要随意留空行，以免产生额外视觉空白。


### 章节标题跨行对齐补充规则

1. 当 `\chapter`、`\section`、`\subsection` 标题过长发生自动换行时，第二行及后续行必须与第一行的标题文字左端对齐，而不是与数字编号左端对齐。
2. 该效果应在 `cquthesis.sty` 模板层通过 CTeX 标题的 `hang = true` 或等价悬挂缩进机制统一实现。
3. 编号与标题文字之间的距离统一由模板参数控制，例如 `\cquHeadingLabelSep`，不要在正文标题中手写 `\hspace`、空格或 `\\` 来凑对齐。
4. 正文迁移时标题只写结构命令，例如 `\section{标题}`、`\subsection{标题}`；不要在正文 `.tex` 文件中写局部标题格式或手动换行。

### 三、章节标题迁移规则

1. Word 一级章标题迁移为：

```latex
\chapter{标题}
```

2. Word 二级标题迁移为：

```latex
\section{标题}
```

3. Word 三级标题迁移为：

```latex
\subsection{标题}
```

4. 不要手写 `\heiti`、`\zihao`、`\hspace` 等标题格式，标题格式由模板控制。

### 四、普通正文迁移规则

1. 普通段落直接写成 LaTeX 正文，不要人为加入多余空行。
2. 英文缩写、变量名、程序类名、函数名、文件名等代码标识符使用：

```latex
\cqufunc{RAEMSystem}
\cqufunc{ransac_ground_segmentation()}
```

3. 数学变量和公式使用 LaTeX 数学模式，例如 `$R_0$`、`$d_{\max}$`、`$\mathcal{P}$`。
4. 正文中的数字与物理单位组合必须使用 `\cquqty`，不要直接写普通文本：

```latex
0.15 m      -> \cquqty{0.15}{m}
0.01 m      -> \cquqty{0.01}{m}
0.99 cm     -> \cquqty{0.99}{cm}
6.90 ms     -> \cquqty{6.90}{ms}
0.0005 m^2  -> \cquqty{0.0005}{m^2}
2 m × 2 m   -> \cquqty{2}{m}$\times$\cquqty{2}{m}
```

5. 以上规则适用于正文、摘要、图题、表题、表格单元格、算法说明文字。公式内部如果已经是规范数学排版，可保持公式写法。

### 五、正文编号段落迁移规则

Word 正文中常见的 “1. xxx；2. xxx；3. xxx” 这类编号段落，不要直接使用默认 `enumerate`，应使用模板中的 `cquenum` 环境：

```latex
\begin{cquenum}
  \item \cqufunc{ransac_ground_segmentation()}：用于 RANSAC 地面点分割；
  \item \cqufunc{mle_elevation_estimation()}：用于网格高程与经验方差估计；
  \item \cqufunc{quadtree_optimization()}：用于递归执行四叉树细分。
\end{cquenum}
```

### 六、表格迁移规则

#### 1. 普通表格

不跨页的普通三线表使用 `cqutable`：

```latex
\begin{cqutable}
\cqubicaption{中文表题}{English Table Title}
\label{tab:your_label}
\begin{tabularx}{\linewidth}{YYY}
\toprule
列名1 & 列名2 & 列名3 \\
\midrule
内容1 & 内容2 & 内容3 \\
内容4 & 内容5 & 内容6 \\
\bottomrule
\end{tabularx}
\end{cqutable}
```

要求：

- 表题必须包含中文 caption 和英文 subcaption；
- 表格尽量使用 `tabularx`，总宽度为 `\linewidth`；
- 使用 `booktabs` 三线表：`\toprule`、`\midrule`、`\bottomrule`；
- 不要在表格里手动设置字号和行距。

#### 2. 长表格

可能跨页的表格使用 `cqulongtable`：

```latex
\begin{cqulongtable}
{tab:long_table_label}
{中文表题}
{English Table Title}
{*{4}{Z{4}}}
{表头1 & 表头2 & 表头3 & 表头4}
数据1 & 数据2 & 数据3 & 数据4 \\
数据5 & 数据6 & 数据7 & 数据8 \\
\end{cqulongtable}
```

要求：

- 长表格同样包含中文 caption 和英文 subcaption；
- 跨页时保持续表标题和重复表头；
- 不要将长表格放入 `table` 浮动体中。

### 七、图片与多子图迁移规则

1. Word 中图片应导出为独立图片文件，放入工程图片目录。
2. 普通图片使用 `figure` 环境插入，图题包含中文 caption 和英文 caption，格式参考模板已有写法。
3. 不要把源代码、表格或伪代码截图作为图片插入。
4. 迁移 Word 图片时，不能只提取 `word/media` 中的原始图片文件，还必须检查 Word 底层 XML 中图片是否设置了裁剪参数，例如 `<a:srcRect l="..." t="..." r="..." b="..."/>`。如果 Word 中图片经过裁剪显示，LaTeX 中必须同步应用该裁剪效果，优先重新导出裁剪后的图片文件，或在 `\includegraphics` 中使用 `trim=左 下 右 上, clip`。否则原始图片中被 Word 隐藏的空白边、无关区域或水印可能重新出现，导致图像视觉不居中、比例不一致或内容错误。
5. 判断图片是否居中时，不仅检查 `figure` 环境是否有 `\centering`，还要检查图片文件本身的有效内容边界。若题注居中而图像本体视觉偏左/偏右，优先怀疑图片画布存在多余空白或 Word 裁剪信息未迁移，不要用 `\hspace` 强行移动图片。
6. Word 中经过裁剪、压缩、旋转或设置透明背景的图片，迁移后应与 Word/PDF 原稿逐图对照，重点检查有效内容、留白、比例、位置和清晰度是否一致。
7. 若一个图中包含多个子图，使用模板化多子图命令。

#### 1. 两个子图

偶数个子图时，两两一排，左右平分页面：

```latex
\begin{cqusubfigurefigure}[htbp]
\cqusubfigpair{fig_a.png}{子图 A 标题}{fig:a}{fig_b.png}{子图 B 标题}{fig:b}
\bicaption[中文主图题]{中文主图题}[English caption]{English caption}
\label{fig:main}
\end{cqusubfigurefigure}
```

#### 2. 三个子图

奇数个子图时，最后独立出来的一个子图在所在行居中：

```latex
\begin{cqusubfigurefigure}[htbp]
\cqusubfigpair{fig_a.png}{子图 A 标题}{fig:a}{fig_b.png}{子图 B 标题}{fig:b}
\cqusubfigrowgap
\cqusubfigsingle{fig_c.png}{子图 C 标题}{fig:c}
\bicaption[中文主图题]{中文主图题}[English caption]{English caption}
\label{fig:main}
\end{cqusubfigurefigure}
```

#### 3. 四个或更多子图

四个子图时，两排，每排两个；五个子图时，前四个两两排布，第五个居中。依此类推。

```latex
\begin{cqusubfigurefigure}[htbp]
\cqusubfigpair{fig_a.png}{子图 A 标题}{fig:a}{fig_b.png}{子图 B 标题}{fig:b}
\cqusubfigrowgap
\cqusubfigpair{fig_c.png}{子图 C 标题}{fig:c}{fig_d.png}{子图 D 标题}{fig:d}
\cqusubfigrowgap
\cqusubfigsingle{fig_e.png}{子图 E 标题}{fig:e}
\bicaption[中文主图题]{中文主图题}[English caption]{English caption}
\label{fig:main}
\end{cqusubfigurefigure}
```

### 八、公式迁移规则

本模板采用 IEEE/工科期刊式公式排版风格。

#### 1. 通用规则

1. Word 行内公式转为 `$...$`。
2. Word 独立公式转为 `equation`、`gather` 或 `aligned` 等 LaTeX 数学环境。
3. 需要编号和引用的公式必须添加 `\label{equ:xxx}`。
4. 正文引用公式使用 `\eqref{equ:xxx}`。
5. 不要把公式截图插入正文。
6. 公式环境前后不要留空行。
7. 不要手写 `\vspace` 调整公式间距。

#### 2. 公式环境选择

单条编号公式使用 `equation`：

```latex
\begin{equation}
E=mc^2.
\label{equ:example}
\end{equation}
```

相邻、编号不同、且希望每条公式各自逐行居中时，使用 `gather`，不要使用 `align`：

```latex
\begin{gather}
\nabla\cdot\mathbf{v}=0,
\label{equ:continuity}\\
\rho\left(\frac{\partial \mathbf{v}}{\partial t}+\mathbf{v}\cdot\nabla\mathbf{v}\right)
=-\nabla p+\nabla\cdot\boldsymbol{\tau}+\rho\mathbf{f}.
\label{equ:momentum}
\end{gather}
```

一个公式编号内部由多行组成时，使用 `equation + aligned`，并让每行左端对齐。不要用中间等号对齐：

```latex
\begin{equation}
\begin{aligned}
&u_i(y)=\frac{G_i}{2\eta}\left(h_i^2-y^2\right)
-\frac{\tau_{y,i}}{\eta}\left(h_i-|y|\right),\quad y_{0,i}\leq |y|\leq h_i,\\
&u_{p,i}=u_i(y_{0,i}),\quad |y|<y_{0,i}.
\end{aligned}
\label{equ:velocity-profile}
\end{equation}
```

只有当推导关系确实需要等号或关系符纵向对齐时，才使用 `align`。

#### 3. 个别视觉异常公式

若个别含高分式公式视觉上方留白明显偏大，模板提供：

```latex
\cqudisplaypullup
```

仅在确有视觉异常时，在公式前使用一次；不要改用手写 `\vspace`。

### 九、代码清单迁移规则

真实代码、需要编号和题名、需要引用行号的代码使用 `cqulisting`：

```latex
\begin{cqulisting}[language=Python]
{中文代码清单标题}
{English Code Listing Title}
{lst:your_listing_label}
def weighted_elevation_estimation(z, sigma_z_sq):
    weights = 1.0 / (sigma_z_sq + 1e-6) /*@ \label{line:weights} @*/
    elevation = np.sum(z * weights) / np.sum(weights) /*@ \label{line:elevation} @*/
    return elevation
\end{cqulisting}
```

正文引用：

```latex
加权高程估计的核心实现如\refcqulisting{lst:your_listing_label} 所示，
其中\refcqulistingline{lst:your_listing_label}{line:weights} 给出了权重计算方式。
```

短代码片段、不需要编号和 caption 时，可用 `cqucode`。

### 十、伪代码算法迁移规则

算法原理、流程逻辑、递归过程、控制策略等使用 `cqualgorithm`：

```latex
\begin{cqualgorithm}[htbp]
{alg:your_algorithm_label}
{算法中文标题}
{输入变量说明}
{输出变量说明}
初始化变量\;
\For{循环条件}{
    \If{判断条件}{
        执行操作\;
    }
    \Else{
        执行其他操作\;
    }
}
\KwRet{返回结果}
\end{cqualgorithm}
```

不要在伪代码中随意使用 `\BlankLine`。

### 十一、主要符号表与缩略语表

1. 主要符号表使用原模板 `denotation` 描述列表风格，不要改为三线表。
2. 缩略语表使用原模板 `abbreviate` 描述列表风格，不要改为三线表。
3. 保持模板中的列宽、左边距和 20 pt 行距。

### 十二、参考文献迁移规则

1. 如果 Word 中已有参考文献列表，应尽量转换为 `.bib`。
2. 正文引用使用 `\cite{...}`。
3. 摘要中不要引用参考文献。
4. 参考文献顺序应与正文首次引用顺序一致，除非模板或学校要求另有规定。
5. 迁移时注意把 Word 中的 `[1]`、`[2-4]` 等手写编号改为真正的 `\cite{...}`。
6. 不能只把 Word 末尾参考文献列表写进 `.bib`。必须逐章扫描正文中所有手写引用编号，并建立“Word 编号—BibTeX key—正文 `\cite` 位置”的对应关系。
7. BibTeX 默认只输出正文中被 `\cite` 或 `\nocite` 调用过的文献。若 Word 末尾有 18 篇而 LaTeX 只输出 10 篇，通常说明正文中只有 10 篇被成功转换为 `\cite`，或部分引用 key 写错。
8. `\nocite{...}` 只能作为保留 Word 末尾未引用文献的临时补救措施，不能替代正文引用迁移。正式迁移应尽量把 Word 正文中出现的 `[1]`、`[5]`、`[2-4]` 等全部转换为真实 `\cite{ref1}`、`\cite{ref5}`、`\cite{ref2,ref3,ref4}`。
9. 编译必须完整执行 `XeLaTeX -> BibTeX -> XeLaTeX -> XeLaTeX`，或使用配置正确的 `latexmk`。如果正文出现 `[?]`，说明该处文献引用没有被成功解析，需检查：`\cite{...}` 的 key 是否存在于 `.bib`、BibTeX 是否实际运行、`.bbl` 是否生成、是否需要从头重新编译。
10. 最终检查时，应搜索 PDF 和源码中是否残留 `[?]`、`??`、`Citation ... undefined`、`There were undefined references`、`I didn't find a database entry for ...` 等提示。



### 十四、课程论文/毕业论文摘要页标题判断规则

1. 迁移前必须判断文档类型：课程论文/课程报告与毕业论文应区别处理。
2. 若为课程论文或课程报告，应在模板层设置：

```latex
\cqudocumenttype{coursepaper}
```

此时中文摘要页在“摘 要”上方显示论文中文大标题。该论文大标题必须居中对齐，采用二号黑体字号，不额外加粗；不要使用 `\bfseries` 或其他加粗命令。`摘 要` 标题采用三号黑体、不额外加粗；`摘 要` 与摘要正文之间相隔一行（按模板统一 20 pt 基线距理解）；摘要正文首段必须缩进两个中文字符，不能出现首行顶格。关键词等其余摘要部分保持模板原有格式不变。可按 Word 原稿视觉效果手动换行：

```latex
\cquabstractpagetitle{第一行\\第二行}
```

3. 若为毕业论文，应设置或保持默认：

```latex
\cqudocumenttype{thesis}
```

此时中文摘要页不在“摘 要”上方额外显示论文大标题，避免破坏毕业论文模板摘要页格式。
4. 该判断必须封装在模板文件 `cquthesis.sty` 中，正文只调用 `\makeabstract`，不要在正文 `.tex` 中手写摘要标题格式。
5. 课程论文摘要页标题应优先使用 `\cqusetup` 中的 `ctitle`；仅当 Word 原稿标题需要特定换行时，才使用 `\cquabstractpagetitle{...}`。
6. 该标题样式应封装在 `cquthesis.sty` 的 `\cqu@makeabstract` 或相关模板命令中，正文文件只填写题名内容，不要在摘要正文中手写 `\zihao{2}`、`\heiti`、`\centering`、`\bfseries`、`\vspace` 等局部格式命令。
7. 当课程论文题名较长且需要两行显示时，应在 `\cquabstractpagetitle{...}` 中使用 `\\` 指定换行；模板层应采用居中标题盒或等效方式输出该题名，避免 LaTeX 自动把第一行拆成三行或出现视觉偏移。

### 十三、最终检查要求

迁移完成后，请检查：

1. 是否能完整编译生成 PDF；
2. 是否存在未定义引用 `??`；
3. 是否存在未定义文献引用，PDF 中是否仍有 `[?]`；
4. Word 末尾参考文献数量与 LaTeX 输出数量是否一致；若数量不一致，是否是正文 `\cite` 漏迁移或 key 错误导致；
5. 是否存在图片路径错误；
6. Word 中被裁剪过的图片是否同步迁移了裁剪效果，是否存在原图隐藏空白重新出现导致的视觉不居中；
7. 是否存在明显 overfull hbox；
8. 普通表格是否使用 `cqutable`；
9. 长表格是否使用 `cqulongtable`；编译生成 PDF 后必须渲染对应页面做视觉检查。若表格跨页，不要手工拆成两个表格，而应保留单个 `cqulongtable`，让上一页尽可能排满，剩余部分进入下一页，并在续页顶部显示“续表”和重复表头；若自动分页只把末尾少量行挤到下一页但未显示续表标题，可在同一个 `cqulongtable` 内、第一条续页数据前插入分页点触发续表标题，仍不得拆成两个表格；
10. 代码清单是否使用 `cqulisting`，且代码清单题注应复刻表格题注：中文题名和英文题名使用与表格相同的双语标题格式，标题两行按 20 pt 基线距排版，题名到代码上边线不额外叠加空白；
11. 伪代码算法是否使用 `cqualgorithm`；
12. 正文编号段落是否使用 `cquenum`；
13. 函数名、类名、文件名是否使用 `\cqufunc{...}`；
14. 数字与单位是否使用 `\cquqty{...}{...}`；
15. 相邻、编号不同的公式是否使用 `gather` 逐行居中；
16. 同一编号内部多行公式是否左端对齐；
17. 子图是否使用 `cqusubfigpair` / `cqusubfigsingle`；
18. 主要符号表和缩略语表是否保持原模板描述列表风格；
19. 表格或图片跳页时是否从页面上端开始显示；
20. 目录、图表索引、主要符号表、缩略语表是否正常生成。

最终请输出：

1. 修改后的完整 LaTeX 工程压缩包；
2. 重新编译生成的 PDF；
3. 简短说明，列出主要迁移和格式处理情况。

---

## 额外提醒

- 本模板已经封装了大量格式命令。迁移时请优先查找并使用模板命令，不要重复造格式。
- 若发现 Word 初稿中的图片、公式或表格不清晰，应说明不确定之处，不要臆造数据。
- 如果 Word 中的某些图片是外部文献图，除非用户提供授权或要求，否则只应保留图位和来源说明，不要擅自嵌入低清截图。


### 课程论文摘要页标题规则

当 Word 初稿属于课程论文、课程报告或研究生课程考核论文时，摘要页不应只显示“摘 要”，还应在“摘 要”之前居中显示论文中文题名。迁移时应在模板层使用或补充 `\cquabstractpagetitle{...}` 一类命令，由 `\makeabstract` 统一生成，不要在正文摘要内容中手写标题。

要求：

1. 摘要页论文大标题内容优先使用 Word 摘要页或封面中的中文题名。
2. 论文大标题置于“摘 要”上方，与摘要页正文区域顶端只相隔一行，居中显示，采用二号黑体、不额外加粗。
3. “摘 要”标题采用三号黑体、不额外加粗；“摘 要”与摘要正文之间只保留一行距离。
4. 摘要正文第一段必须首行缩进两个中文字符，不能出现首行顶格；摘要正文、关键词等其余格式沿用模板原有设置。
5. 若 Word 中题名已经有人工换行，应尽量保留相同视觉换行；若没有人工换行，则由 LaTeX 在正文宽度标题盒中自动换行并逐行居中。
6. 该标题只出现在摘要页正文区域，不应改变目录中的“摘要”条目名称，不应影响页眉页脚。
7. 不要把题名作为图片插入，也不要通过大量 `\vspace`、`\hspace` 或局部字号命令在摘要正文中硬凑版式。


### 封面与课程论文摘要页补充规则

1. 后续模板迁移默认不生成、不保留课程封面或论文封面；题名、摘要、关键词等元信息应放入 `contents/frontmatter_setup.tex` 或等价前置设置文件，不要再使用 `contents/cover.tex`、`contents/course_cover.tex` 等封面文件。
2. 课程论文摘要页上方的大标题采用 Word 式居中排版：标题盒宽度等于正文版心，自动换行不得超过正文宽度；写满的行自然接近正文左右边界，未写满的末行仍居中显示。不要使用字间拉伸式真正两端对齐，也不要用 `\makebox[\textwidth][s]{...}` 把短行强行撑满。
3. 正文中出现代码片段时，若是需要保留的真实代码，应自动依据上下文命名为代码清单，使用与表格类似的中英文双语题注。代码清单题注必须复刻表格题注格式：中文题名与英文题名居中显示，双语题注行距按模板 20 pt 基线距控制，题注到代码上边线不额外叠加空白；代码正文行距同样按 20 pt 控制。若代码清单检测到跨页，应使用 `cqulonglisting` 或等价续代码清单模板，并在后续页显示“续代码清单/Continued Listing”。
4. 对跨页表格必须使用续表格式；若自动长表格续表头失效，应拆分为同一表号的“表 x.x”和“续表 x.x”，续表重复表头，且不重复进入表格索引。


### 表题与代码清单标题行距补充规则

1. 普通表格、长表格、代码清单、跨页代码清单的双语标题行距，统一以当前模板中表 3.1 的视觉效果为基准。
2. 代码清单标题不得直接依赖 `listings` 自带 caption 的默认行距，应使用模板封装的 caption/captionof 机制，使“代码清单 x.x 中文标题”和“Listing x.x English Title”两行的字号、行距、居中方式与表格标题一致。
3. 长表格不得手工拆成两个独立表格。若编译后视觉检查发现跨页，应使用单个 `cqulongtable`，让上一页尽量填满，剩余部分自然跨页，并由模板给续页添加“续表 x.x / Continued Table x.x”和重复表头。
4. 编译完成后必须渲染 PDF 检查长表格分页：如果只有一两行被挤到下一页，应优先调整长表格的前置间距或允许其自然排满上一页，不要用手工拆表或强制分页制造续表。

### 代码清单与表格题注行距补充规则

所有代码清单标题与表格标题的双语题注视觉行距，应以当前模板中普通表格题注（例如表 3.1）的格式为基准：中文题名与英文题名采用紧凑双行题注间距，英文题名到代码/表格上边线的距离也应与普通表格保持一致。不要把代码清单标题简单套用正文 20 pt 基线距；代码清单标题应使用模板封装的 `\cqulistingbicaption` / `cqulisting` / `cqulonglisting`，不得在正文中手写 `\vspace`、局部字号或手动标题。


### 二十、长表格与续表题注视觉检查补充规则

1. 普通表格标题、长表格首页标题、长表格续表标题、代码清单标题的中英文双语题注行距，统一以当前模板中普通表格题注（例如表 3.1）为视觉基准。
2. 长表格 `cqulongtable` 的首页标题应使用与普通表格相同的 `caption` 机制；续页标题应使用 `caption*` 或模板等价机制，不能用额外的 `parbox`、`shortstack`、手写 `\vspace` 去模拟标题，否则容易造成行距不一致。
3. 表格内容较长时必须保留为单个 `cqulongtable`。允许自然跨页，跨页后续页顶部必须显示“续表 x.x / Continued Table x.x”并重复表头；不得拆成两个独立表格。
4. 编译生成 PDF 后必须渲染查看跨页效果：若长表格跨页，检查上一页是否尽量排满、续页是否有续表标题和重复表头、续表标题行距是否与表 3.1 视觉一致。必要时只允许在同一个 `cqulongtable` 内插入分页提示触发续表，不得分表。

# 代码清单模板说明

本工程已在 `cquthesis.sty` 中模板化 `cqulisting` 和 `cqucode` 环境，用于正式论文正文中的真实源代码展示。

本轮修改直接参考了用户上传的 `Tadashi-arXiv-2410.03210v1-LaTeX.zip` 源码。该论文的代码清单并未使用 `minted` 或 `tcolorbox`，而是使用 LaTeX 标准兼容性更好的 `listings` 包。

## 1. Tadashi 源码中的关键设置

Tadashi 源码在 `main.tex` 中使用：

```tex
\usepackage[final]{listings}

\definecolor{codegray}{rgb}{0.5,0.5,0.5}

\lstset{
    keywordstyle=\bfseries,
    numberstyle=\tiny\color{codegray},
    basicstyle=\ttfamily\footnotesize,
    captionpos=b,
    escapeinside={/*@}{@*/},
    breakatwhitespace=false,
    breaklines=false,
    keepspaces=true,
    numbers=left,
}
```

在具体代码清单中，它进一步使用：

```tex
\begin{lstlisting}[
  float,
  floatplacement=h,
  frame=lines,
  basicstyle=\ttfamily\small,
  language=Python,
  caption={... line~\ref{ln:rndtran} ... line~\ref{ln:update} ...},
  label={lst:rrl}]
...
loop_idx, tr, args = net.transform(ln) /*@\label{ln:rndtran}@*/
...
# net.update(...) /*@\label{ln:update}@*/
\end{lstlisting}
```

其格式特点是：

- 使用 `listings` 包；
- 代码清单标题在上方，即 `captionpos=t`，并复刻表格题注格式；
- 使用 `frame=lines`，仅保留上下横线；
- 左侧行号为灰色 `\tiny`；
- 行号位于上下横线外部左侧，不占用代码正文区域；
- 代码正文为等宽字体，关键词加粗；
- 通过 `escapeinside={/*@}{@*/}` 在代码行内插入隐藏 `\label`，正文可以引用具体行号；
- 正文引用形式类似 `Listing~\ref{lst:rrl} line~\ref{ln:rndtran}`。

## 2. 本工程中的中文化封装

本工程将上述风格封装为：

```tex
\begin{cqulisting}[language=Python]{基于高程噪声方差的加权高程估计}{Weighted elevation estimation based on elevation noise variance}{lst:mle-elevation}
weights = 1.0 / (sigma_z_sq + 1e-6) /*@ \label{line:mle-weights} @*/
elevation = np.sum(z * weights) / np.sum(weights) /*@ \label{line:mle-elevation} @*/
\end{cqulisting}
```

编译后显示为“代码清单 2.1”，并且可以在正文中引用具体行号。

## 3. 正文引用方式

引用代码清单编号：

```tex
加权高程估计的核心代码如\refcqulisting{lst:mle-elevation} 所示。
```

引用具体行号：

```tex
\refcquline{line:mle-weights}根据高程噪声方差构造点云权重。
```

同时引用代码清单编号和行号：

```tex
权重构造过程见\refcqulistingline{lst:mle-elevation}{line:mle-weights}。
```

## 4. 插入普通代码块

适合不需要标题和编号的短代码：

```tex
\begin{cqucode}[language=Python]
print("hello")
\end{cqucode}
```

## 5. 样式核心设置位置

代码清单样式集中定义在 `cquthesis.sty` 的 `cqulistingstyle` 中；代码清单题注复刻表格题注，中文题名与英文题名按 20 pt 基线距排版，题注到代码上边线不额外叠加空白。本轮根据 Tadashi 源码重点采用了：

```tex
frame=lines,
numbers=left,
numberstyle=\tiny\color{cqucodelinenumber},
captionpos=b,
keywordstyle=\bfseries,
escapeinside={/*@}{@*/},
breaklines=false,
xleftmargin=0pt,
framexleftmargin=0pt,
```

其中，`frame=lines` 使代码块只保留上下横线；`xleftmargin=0pt` 与 `framexleftmargin=0pt` 保证上下横线与正文文本区域左右边界对齐；`numbers=left` 与 `numberstyle=\tiny` 使行号显示在横线外部左侧。

## 6. 可选微调

如果某段代码较长，担心超出版心，可以临时开启自动换行：

```tex
\begin{cqulisting}[language=Python,breaklines=true]{中文标题}{English Title}{lst:label}
...
\end{cqulisting}
```

如果希望某段代码更紧凑，可以覆盖字号：

```tex
\begin{cqulisting}[language=Python,basicstyle=\cqucodefont\footnotesize]{中文标题}{English Title}{lst:label}
...
\end{cqulisting}
```


### 二十、长表格与续表题注视觉检查补充规则

1. 普通表格标题、长表格首页标题、长表格续表标题、代码清单标题的中英文双语题注行距，统一以当前模板中普通表格题注（例如表 3.1）为视觉基准。
2. 长表格 `cqulongtable` 的首页标题应使用与普通表格相同的 `caption` 机制；续页标题应使用 `caption*` 或模板等价机制，不能用额外的 `parbox`、`shortstack`、手写 `\vspace` 去模拟标题，否则容易造成行距不一致。
3. 表格内容较长时必须保留为单个 `cqulongtable`。允许自然跨页，跨页后续页顶部必须显示“续表 x.x / Continued Table x.x”并重复表头；不得拆成两个独立表格。
4. 编译生成 PDF 后必须渲染查看跨页效果：若长表格跨页，检查上一页是否尽量排满、续页是否有续表标题和重复表头、续表标题行距是否与表 3.1 视觉一致。必要时只允许在同一个 `cqulongtable` 内插入分页提示触发续表，不得分表。

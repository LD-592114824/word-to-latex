# 表格插入代码模板

本工程已在 `cquthesis.sty` 中封装表格样式。正文中插入三线表时，推荐使用如下模板：

```latex
\begin{cqutable}
\cqubicaption{中文表题}{English Table Title}
\label{tab:your_label}

\begin{tabularx}{\linewidth}{YY}
\toprule
列名1 & 列名2 \\
\midrule
内容1 & 内容2 \\
内容3 & 内容4 \\
\bottomrule
\end{tabularx}
\end{cqutable}
```

多列表格时，有几列就写几个 `Y`，例如三列写 `{YYY}`，四列写 `{YYYY}`。`Y` 表示等宽居中列，表格总宽度为正文宽度 `\linewidth`。

注意：普通数值、单位和乘号建议使用文本模式，例如：

```latex
2 m × 2 m
0.500 m
```

不要写成：

```latex
$2\,\mathrm{m} \times 2\,\mathrm{m}$
$0.500\,\mathrm{m}$
```

否则数字会进入数学字体，可能导致表格中数字字体不统一。


### 二十、长表格与续表题注视觉检查补充规则

1. 普通表格标题、长表格首页标题、长表格续表标题、代码清单标题的中英文双语题注行距，统一以当前模板中普通表格题注（例如表 3.1）为视觉基准。
2. 长表格 `cqulongtable` 的首页标题应使用与普通表格相同的 `caption` 机制；续页标题应使用 `caption*` 或模板等价机制，不能用额外的 `parbox`、`shortstack`、手写 `\vspace` 去模拟标题，否则容易造成行距不一致。
3. 表格内容较长时必须保留为单个 `cqulongtable`。允许自然跨页，跨页后续页顶部必须显示“续表 x.x / Continued Table x.x”并重复表头；不得拆成两个独立表格。
4. 编译生成 PDF 后必须渲染查看跨页效果：若长表格跨页，检查上一页是否尽量排满、续页是否有续表标题和重复表头、续表标题行距是否与表 3.1 视觉一致。必要时只允许在同一个 `cqulongtable` 内插入分页提示触发续表，不得分表。

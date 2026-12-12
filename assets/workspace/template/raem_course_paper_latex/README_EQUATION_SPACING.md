# 公式间距与 Times New Roman 数学排版

本页是新稿公式的现行规则，优先于历史调整记录。用 XeLaTeX 编译。每个独立编号用一个 cquequation，无编号用 cquequation*。模板保留 AMS 的编号和引用锚点。以下长度均用 bp，即 PDF 的磅。

| 相邻内容 | 正常基线距 | 最小盒间净空 |
|---|---|---|
| 同一条等式续行或连等推导 | 18 | 3 |
| 共用编号的独立成员或分段条件 | 20 | 4 |
| 同页正文和公式 | 随字形变化 | 固定 10 |
| 同页相邻独立公式 | 随字形变化 | 固定 12，只算一次 |

组内实际基线距取目标值与“上行深度 + 下行高度 + 最小净空”中较大者。正常正文仍为原有行距。外部净空从上下内容盒的边界算起，和 PDF 上两个可见笔画的距离可能有差别。页首、页尾无需补白，图表和标题保留本身的分隔。去掉局部负间距、额外换行长度和整体压缩。主分式保留显示样式，嵌套分式及上下标随数学层级缩小。

~~~latex
\begin{cquequation}\label{eq:single}
u(k)=K_pe(k)
\end{cquequation}
\begin{cquequation}\label{eq:system}
\cqumathsystem{%
& K_P=K_{P0}+\Delta K_P\\
& K_i=K_{i0}+\Delta K_i
}
\end{cquequation}
\begin{cquequation}\label{eq:continued}
\cqumathaligned[b]{%
y &= a+b+c\\
  & \cqucontinueoperator{+}d+e
}
\end{cquequation}
~~~


同一等式续行用 \cqumathaligned[b]，右端编号对准末行。连等推导各行均用 &=。共用编号的独立成员用 \cqumathaligned[c]、\cqumathgathered 或 \cqumathsystem，分段条件用 \cqumathcases，写成 & 表达式 && \quad 条件。编号与整组数学轴对齐。相同结构的多行分式使用星号形式统一各行盒高度和深度，异构行保留局部自适应。

~~~latex
\begin{cquequation}
\cqumathsystem*{
 & f_p=\frac{\left|\Delta K_p\right|_{\max}}{L_p}\\
 & f_i=\frac{\left|\Delta K_i\right|_{\max}}{L_i}\\
 & f_d=\frac{\left|\Delta K_d\right|_{\max}}{L_d}
}
\end{cquequation}
\begin{cquequation}
\cqumathsystem{
 & M_s\ddot z_s=F_1+F_2\\
 & \cqusystemcontinuation{M_s\ddot z_s}{+}F_3+F_4\\
 & I_y\ddot\theta=M_y
}
\end{cquequation}
~~~

混合组中用 \cqusystemcontinuation{成员左侧原式}{运算符}，或在等号列用 \cqucontinueoperator{运算符}，续行的等号也需标记。外层用普通双反斜线换行。混合组和星号组的行会预量尺寸，标签放到外层，内层矩阵等含换行的内容须以花括号分组。不要在行内放计数器和写文件命令。不得整组缩小以容纳编号。

## 数学字体

cqu-math-fonts.sty 和 cqu-algorithm-fonts.sty 复用 Times New Roman 的常规、斜体、粗体和粗斜体。无完整字体时报错。行内与行间均保持数学模式，拉丁及小写希腊变量默认斜体，大写希腊字母按常用数学约定默认正体。使用 \sin、\max、\operatorname、\mathrm{kg}、\mathbf 和 \boldsymbol 等保留语义。上下标按数学字号层级排版。

新罗马不是完整的 OpenType MATH 字体。常用符号和导数点使用其字形，特殊字母表、缺失符号、大运算符、根号及需要拼接或伸缩的定界符保留数学字体。不要把公式整体改成 \text 或逐字替换运算符。编译后检查 PDF 字体和上下限、点号、括号，检查日志缺字和越界。按首末行的实际基线测量组内行距，按盒边界核对外部间隔，核查每个编号和续行的位置。

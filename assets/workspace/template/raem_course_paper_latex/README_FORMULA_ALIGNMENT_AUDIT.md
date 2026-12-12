# 公式逐行居中排版核查说明

## 核查目标

针对“相邻的、但编号不同的公式均采用逐行居中方式”的要求，对工程中的显示公式环境进行了源码级检查。

## 核查结论

当前工程已经满足该要求：

- 相邻且编号不同的公式组使用 `gather` 环境，使每一行公式都按自身宽度在正文版心内居中，公式编号仍位于右侧。
- 工程中未发现 `\begin{align}` 或 `\begin{align*}` 这类会按 `&` 对齐点牵引整组公式的环境。
- 单条编号公式仍使用 `equation` 环境。
- 共用一个编号的方程组用 `equation + aligned[c]` 或 `equation + gathered[c]`，编号在整个公式组的右侧中部。
- 单条等式因长度而换行时，用 `equation + aligned[b]`。首行用 `&=`，续行用 `&\cqucontinueoperator{+}` 等写法，使行首运算符和首行等号同列。公式整体居中，编号与最后一行同高。

## 已确认的公式环境类型

- `gather`：用于相邻但编号不同的连续公式。
- `equation`：用于单条编号公式。
- `equation + aligned[b]`：用于单条等式续行，整体居中，编号与末行同高。
- `equation + aligned[c]`：用于共用编号的方程组。左大括号组也可用 `\cqumathsystem`。
- `equation + cases`：用于分段表达式，编号在整个分段块右侧中部。

## 后续写作规则

1. 如果连续出现多个公式，并且每个公式都需要独立编号，同时希望每一行单独居中，应使用：

```latex
\begin{gather}
公式一
\label{equ:first}\\
公式二
\label{equ:second}
\end{gather}
```

2. 如果确实是连续推导，且需要按等号或关系符纵向对齐，才使用 `align`。

3. 共用一个编号的方程组可用：

```latex
\begin{equation}
\begin{aligned}[c]
...
\end{aligned}
\label{equ:xxx}
\end{equation}
```

4. 公式环境前后不要额外留空行，避免源码空行被 LaTeX 解释为段落结束，产生额外垂直间距。

# 方程组的行对齐与编号位置

本说明适用于多个数学关系共用一个编号的方程组。

## 修改原则

- 相邻但编号不同的独立公式：继续使用 `gather`，逐行居中。
- 方程组共用一个编号：使用 `equation + aligned[c]`，编号位于整组右侧中部。需要各行左端对齐时，将 `&` 放在每行最左侧。需要左括号时，可用 `\cqumathsystem`。
- 单条等式因长度而续行：使用 `equation + aligned[b]`，整体居中，编号与末行同高。

## 示例

```latex
\begin{equation}
\begin{aligned}[c]
&u_i(y)=...,\\
&u_{p,i}=...
\end{aligned}
\label{equ:velocity-profile}
\end{equation}
```

这样处理后，公式组仍作为一个整体居中，但每一行的左端在公式组内部对齐，不再按等号对齐。

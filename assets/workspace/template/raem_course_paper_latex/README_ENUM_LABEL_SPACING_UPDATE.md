# 正文编号段落编号间距修正说明

本次修改对象：`cquthesis.sty` 中的 `cquenum` 正文编号段落环境，以及默认 `enumerate` 的兜底样式。

## 修改原因

之前模板中使用：

```tex
labelwidth=2.2em,
labelsep=0.4em,
```

这会使编号盒子过宽，导致 `1.`、`2.` 等编号与后续正文之间距离过大。

## 修改后设置

```tex
\newlength{\cquenumlabelsep}
\setlength{\cquenumlabelsep}{0.5em}

labelwidth=\widthof{9.},
labelsep=\cquenumlabelsep,
```

其中 `labelwidth=\widthof{9.}` 表示编号盒子宽度按一位数字编号的实际宽度计算，`labelsep=0.5em` 表示编号点号与后面正文之间约保留一个半角空格。

## 使用建议

正文编号段落仍推荐使用：

```tex
\begin{cquenum}
  \item \cqufunc{function_name()}：说明文字；
  \item \cqufunc{another_function()}：说明文字。
\end{cquenum}
```

模板也对默认 `enumerate` 做了相同兜底设置，避免 Word 转 LaTeX 时误用 `enumerate` 导致明显缩进问题。

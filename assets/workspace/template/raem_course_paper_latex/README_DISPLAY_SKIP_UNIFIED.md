# 显示公式上下间距统一修正

本次修改针对公式到上文距离不一致的问题。

## 原因
LaTeX 会根据公式前一行正文长度自动选择不同的显示公式上方间距：

- `\abovedisplayskip`：公式前一行较长时使用；
- `\abovedisplayshortskip`：公式前一行较短时使用。

上一版中二者数值不同，因此像公式 2.6 这种前一行较长的公式会显得比其他公式距离上文更远。

## 修改
在 `cquthesis.sty` 的 `\cqudisplaymathspacing` 中，将 normal/short display skip 统一为：

```latex
\setlength{\abovedisplayskip}{5pt plus 1pt minus 1pt}
\setlength{\belowdisplayskip}{5pt plus 1pt minus 1pt}
\setlength{\abovedisplayshortskip}{5pt plus 1pt minus 1pt}
\setlength{\belowdisplayshortskip}{5pt plus 1pt minus 1pt}
\setlength{\jot}{3pt}
```

这样无论公式前一行长短，显示公式与上下文之间的视觉距离都更加一致，同时仍保留 IEEE/工科期刊式的小量公式上下留白。

## 后续写作规则
公式环境前后不要额外留空行；相邻且编号不同、需要逐行居中的公式使用 `gather`；确实需要对齐推导关系时才使用 `align`。

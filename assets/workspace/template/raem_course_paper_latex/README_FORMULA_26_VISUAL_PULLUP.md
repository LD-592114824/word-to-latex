# 公式 2.6 上方视觉间距微调说明

在 `cquthesis.sty` 中新增了模板命令：

```latex
\newcommand{\cqudisplaypullup}{\vspace{-6pt}}
```

并在 `contents/mrf_model.tex` 中仅对公式 2.6 前使用一次。

原因：公式 2.6 含有多个 `\frac` 分式，公式盒子内部的数学排版高度导致从上一行正文墨迹到底部公式墨迹之间的视觉白区偏大。即使 `\abovedisplayskip` 与 `\abovedisplayshortskip` 已固定为相同值，视觉墨迹间距仍会受公式自身高度与数学轴位置影响。

本命令用于模板化局部微调，避免在正文中直接散写 `\vspace`。其它公式仍采用统一的 IEEE/工科期刊式显示公式间距。

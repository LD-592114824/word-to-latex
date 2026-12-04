# IEEE/工科期刊式公式水平位置修改说明

本版在上一版“IEEE/工科期刊式公式间距”的基础上，进一步统一了显示公式相对于左右版心的位置。

目标版式：

- 单行 `equation` 公式在正文版心内水平居中；
- 公式编号位于右侧版心边界附近；
- 多行 `align` 公式作为一个公式组在正文版心内排布，等号/关系符按 `&` 对齐，编号仍在右侧；
- 不采用 `fleqn` 左缩进公式，也不采用 `leqno` 左侧编号。

模板层修改位于 `cquthesis.sty`：

```latex
\makeatletter
\newcommand{\cquieeemathposition}{%
  \@fleqnfalse%
  \tagsleft@false%
  \@mathmargin\@centering%
}
\makeatother
```

并在 `\AtBeginDocument` 以及常用显示公式环境 `equation`、`align`、`gather`、`multline` 进入时调用。

注意：这里的“居中”是相对于正文版心 `\linewidth`，不是相对于物理纸张边缘。对于学位论文，版心由页边距决定；IEEE/工科期刊式公式也是相对于其正文栏/正文版心排布。

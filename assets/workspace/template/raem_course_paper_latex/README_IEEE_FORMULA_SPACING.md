# IEEE/工科期刊式公式间距修改说明

本版将显示公式间距从“公式行单倍行距”方案调整为更接近 IEEE/工科 SCI 期刊的 display math 排版逻辑：

- 正文、摘要、题注、表格、符号表、缩略语表等正文性内容继续使用 `12pt / 20pt` 基线距；
- 独立公式不强行套用 20pt 行距，也不使用 Word 单倍行距的 `12pt / 14.4pt` 方案；
- 显示公式上下保留小量 display math 间距；
- 连续多行公式优先放入同一个 `align`、`gather`、`multline` 等环境；
- 源码中公式环境前后不要额外留空行，空行会被 LaTeX 解释为段落结束，从而额外增大公式与正文之间的距离。

当前模板参数位于 `cquthesis.sty`：

```latex
\newcommand{\cqudisplaymathspacing}{%
  \setlength{\abovedisplayskip}{6pt plus 2pt minus 2pt}%
  \setlength{\belowdisplayskip}{6pt plus 2pt minus 2pt}%
  \setlength{\abovedisplayshortskip}{3pt plus 2pt minus 1pt}%
  \setlength{\belowdisplayshortskip}{5pt plus 2pt minus 2pt}%
  \setlength{\jot}{3pt}%
}
```

说明：

- `\abovedisplayskip` / `\belowdisplayskip` 控制普通独立公式与上下正文之间的距离；
- `\abovedisplayshortskip` / `\belowdisplayshortskip` 控制短行后接公式时的上下距离；
- `\jot` 控制 `align` 等多行公式内部相邻公式行之间的附加距离；
- 不建议在正文中手写 `\vspace` 或用空行调公式间距。

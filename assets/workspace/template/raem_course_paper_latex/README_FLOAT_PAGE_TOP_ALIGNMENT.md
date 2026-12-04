# 浮动页顶部对齐修正说明

## 问题

当 `FloatBarrier` 阻止后续正文越过表格/图片时，如果某个表格在当前页放不下，LaTeX 可能把它排到下一页的浮动页。默认浮动页可能出现垂直居中效果，导致表格 3.1 这类表格位于页面中部，而不是从页面上端开始。

## 修正

在 `cquthesis.sty` 中新增模板级设置：

```latex
\makeatletter
\newcommand{\cqutopalignfloatpage}{%
  \setlength{\@fptop}{0bp}%
  \setlength{\@fpsep}{20bp plus 2bp minus 2bp}%
  \setlength{\@fpbot}{0bp plus 1fil}%
}
\AtBeginDocument{\cqutopalignfloatpage}
\makeatother
```

其中 `\@fptop` 控制浮动页顶部到第一个浮动体之间的距离，设为 `0bp` 后，浮动页中的第一个表格/图片会贴近正文区域上端；`\@fpbot` 保留可伸缩底部空间，将剩余空白留在页面下部。

## 使用规则

继续正常使用 `cqutable`、`figure` 等浮动体环境，无需在正文中手写 `\vspace` 或局部调整。

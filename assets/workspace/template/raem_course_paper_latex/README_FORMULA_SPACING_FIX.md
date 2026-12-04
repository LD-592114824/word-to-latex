# 公式间距修正说明

本次修正针对“显示公式与上下文之间行间距不统一”的问题，仅在模板层 `cquthesis.sty` 中调整公式环境的显示间距，不在正文 `.tex` 中逐个添加 `\vspace`。

主要修改：

1. 将上一版 `\abovedisplayskip`、`\belowdisplayskip`、`\abovedisplayshortskip`、`\belowdisplayshortskip` 全部置零的做法改为固定值：
   - `\abovedisplayskip = 4bp`
   - `\belowdisplayskip = 8bp`
   - `\abovedisplayshortskip = 4bp`
   - `\belowdisplayshortskip = 8bp`
   - `\jot = 4bp`
2. 取消 `plus/minus` 伸缩量，避免同一页内显示公式间距被 TeX 自动拉伸或压缩。
3. 对 `equation`、`align`、`gather`、`multline` 等常用公式环境增加模板钩子，进入环境前重新应用统一公式间距，防止局部字号或列表环境重置 display skip。
4. 本次未修改正文公式源码，也未改动图片浮动体间距、主要符号表、缩略语表和子图 caption 设置。

已重新编译并渲染抽查第 3 章含公式页面，未发现未定义引用或缺失文献引用。

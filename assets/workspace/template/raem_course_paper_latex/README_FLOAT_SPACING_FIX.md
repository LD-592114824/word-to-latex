# 浮动体与正文间距恢复说明

本次仅恢复图片/表格浮动体整体（对象 + 各级 caption）与上下文正文之间的模板原有空白。

修改位置：`cquthesis.sty`

```latex
\setlength{\textfloatsep}{20bp plus 2bp minus 2bp}
\setlength{\intextsep}{20bp}
\setlength{\floatsep}{20bp}
```

保留上一轮对子图内部间距的设置：图片与子级 caption、子级 caption 与主 caption 之间不额外叠加默认 skip，仍由 caption/subcaption 的模板参数控制。

正文普通图表可按 README_FLOAT_LAYOUT.md 局部解除前后屏障，现有间距不变。

## 相邻独立图表

- 同页上下相邻的两块独立图表共用一行固定空白（20 bp）。图接图、图接表、表接图和表接表都适用。两侧间距只计一次，页底对齐时不得拉伸或压缩这段空白。跨页时页末和页首不另补这行。同一组图内的分图、续图、表内行、题注和本体仍按各自规则排版。使用模板的相邻间距处理，禁止用空段或手写垂直间距补齐。编译后核对相邻对象的外框，表接图时从表格底线下缘量至下一图的图像框上缘。

连续 [H] 共用 \cquAdjacentFloatSep。普通浮动体沿用 \floatsep。同页相邻验收时使用外框，不将题注的行深、字形留白或图片自带白边误算成间距。

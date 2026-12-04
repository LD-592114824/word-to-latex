# 浮动体与正文间距恢复说明

本次仅恢复图片/表格浮动体整体（对象 + 各级 caption）与上下文正文之间的模板原有空白。

修改位置：`cquthesis.sty`

```latex
\setlength{\textfloatsep}{20bp plus 2bp minus 2bp}
\setlength{\intextsep}{20bp plus 2bp minus 2bp}
\setlength{\floatsep}{20bp plus 2bp minus 2bp}
```

保留上一轮对子图内部间距的设置：图片与子级 caption、子级 caption 与主 caption 之间不额外叠加默认 skip，仍由 caption/subcaption 的模板参数控制。

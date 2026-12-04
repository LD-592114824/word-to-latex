# 章节标题命令模板化说明

本版本已经把论文标题格式封装到 `cquthesis.sty` 中。以后在正文 `.tex` 文件里不需要再手写冗长的字体、字号和位移命令。

## 推荐写法

```latex
\chapter[RAEM 道路预瞄算法原理]
\section[算法总体框架]\label{section 2-1}
\subsection[磁流变阻尼器建模与半主动悬架控制研究]
```

上述写法会自动展开为当前论文使用的格式，例如章节标题会自动使用：

```latex
\chapter[\hspace{0pt}标题]{{\heiti\zihao{3}\hspace{-5pt}标题}}
```

## 仍兼容标准 LaTeX 写法

```latex
\chapter{正文标题}
\chapter[目录短标题]{正文长标题}
\section{正文标题}
\section[目录短标题]{正文长标题}
```

## 可调参数位置

打开 `cquthesis.sty`，搜索：

```latex
\cquChapterTitleHspace
\cquSectionTitleHspace
\cquSubsectionTitleHspace
\cquSectionNumberBaselineAdjust
\cquSubsectionNumberBaselineAdjust
```

其中：

- `\cquChapterTitleHspace` 控制章标题文字的左右微调，当前为 `-5pt`；
- `\cquSectionTitleHspace` 控制 section 标题文字的左右微调，当前为 `-8pt`；
- `\cquSubsectionTitleHspace` 控制 subsection 标题文字的左右微调，当前为 `-8pt`；
- `\cquSectionNumberBaselineAdjust` 控制 section 数字编号上下微调，当前为 `-0.5pt`；
- `\cquSubsectionNumberBaselineAdjust` 控制 subsection 数字编号上下微调，当前为 `-0.5pt`。

负值表示向下或向左调整，正值表示向上或向右调整。

## 跨行标题悬挂对齐

- `cquthesis.sty` 已启用章、节、小节标题的悬挂缩进：长标题自动换行时，第二行及后续行与第一行标题文字左端对齐，而不是与数字编号左端对齐。
- 编号与标题文字的间距由 `\cquHeadingLabelSep` 统一控制，当前值为 `0.5em`。
- 正文中只写 `\chapter{...}`、`\section{...}`、`\subsection{...}`，不要在标题中手写 `\\`、`\hspace` 或空格来调整跨行对齐。


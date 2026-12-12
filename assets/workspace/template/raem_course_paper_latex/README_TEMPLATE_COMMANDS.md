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



## 研究生论文二级标题段前距

研究生论文主体按固定 20 磅行距计算空行。一级标题后空一行，到下方正文或二级标题的文字基线距为 40 bp。二级标题与同页上方普通正文末行的文字基线距为 40 bp（20 bp 常规行距加 20 bp 段前距）。紧跟一级标题时二级标题段前为 0，避免重复空行。页首不补段前空行。二级标题到下行及三级标题常规基线距均为 20 bp。1 bp 对应 Word 1 磅。空一行按固定 20 磅计算，不能用文档网格行距代替。以标题文字为测量点，保留编号基线微调。图表、公式、列表及附录独立核对，不强制套用正文基线差。不得在迁移正文中插空段或手写间距。

## 研究生附录首项间距

研究生论文的“附录”章标题与同页首个实际分项标题首行的文字基线距固定为 40 磅（40 bp）。缺项递补、仅有学位论文数据集时也适用。编译后按中文文字基线核对，不在原稿内容中插空段或手写间距。保留后续分项间距及数据集标题与表格整体分页规则。

## 研究生学位论文目录缩进

研究生论文目录按重庆大学 2023 年格式标准第 3.2.5 节的文字要求排至三级。中文用宋体，西文用 Times New Roman。一级四号加粗，无缩进。二级（含附录 A.、B. 等）五号加粗，左缩进 1 字符（10.5 bp）。三级五号常规，左缩进 2 字符（21 bp）。各级整段左缩进，右缩进及额外首行缩进均为 0，换行与本条编号左缘对齐。两端对齐，段前、段后为 0，固定行距 20 bp。按当页版心左缘实测编号位置和续行起点，核对页码右对齐。不要照搬标准文件样张的缩进，也不要在条目中手工加空格或改正文标题缩进。

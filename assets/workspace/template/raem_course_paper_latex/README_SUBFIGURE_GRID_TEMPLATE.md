# 多子图排版模板化说明

本工程已在 `cquthesis.sty` 中新增多子图排版命令，用于统一处理 2 个、3 个、4 个、5 个及更多子图的布局。

## 排版规则

- 偶数个子图：每排两个，左右平分页面，子图和子图题注均在各自半页区域内居中。
- 奇数个子图：前面的子图仍两两一排，最后独立出来的一个子图在所在行居中。
- 子图 caption 的字号、行距、编号格式、居中方式沿用模板当前 `subcaption` 设置。
- 主图题继续使用 `\bicaption`。

## 推荐写法

两个子图：

```latex
\begin{cqusubfigurefigure}[htbp]
\cqusubfigpair{fig_a.png}{子图 A 标题}{fig:a}{fig_b.png}{子图 B 标题}{fig:b}
\bicaption[中文主图题]{中文主图题}[English main caption]{English main caption}
\label{fig:main}
\end{cqusubfigurefigure}
```

三个子图：

```latex
\begin{cqusubfigurefigure}[htbp]
\cqusubfigpair{fig_a.png}{子图 A 标题}{fig:a}{fig_b.png}{子图 B 标题}{fig:b}
\cqusubfigrowgap
\cqusubfigsingle{fig_c.png}{子图 C 标题}{fig:c}
\bicaption[中文主图题]{中文主图题}[English main caption]{English main caption}
\label{fig:main}
\end{cqusubfigurefigure}
```

四个子图：

```latex
\begin{cqusubfigurefigure}[htbp]
\cqusubfigpair{fig_a.png}{子图 A 标题}{fig:a}{fig_b.png}{子图 B 标题}{fig:b}
\cqusubfigrowgap
\cqusubfigpair{fig_c.png}{子图 C 标题}{fig:c}{fig_d.png}{子图 D 标题}{fig:d}
\bicaption[中文主图题]{中文主图题}[English main caption]{English main caption}
\label{fig:main}
\end{cqusubfigurefigure}
```

五个子图：在四个子图写法后再加一行 `\cqusubfigsingle{fig_e.png}{子图 E 标题}{fig:e}` 即可。

默认每个子图盒宽为 `0.46\linewidth`，图片宽为子图盒的 `\linewidth`。若某组图需要稍微缩小图片，可使用可选参数：

```latex
\cqusubfigpair[0.46\linewidth][0.95\linewidth]{fig_a.png}{子图 A 标题}{fig:a}{fig_b.png}{子图 B 标题}{fig:b}
\cqusubfigsingle[0.46\linewidth][0.95\linewidth]{fig_c.png}{子图 C 标题}{fig:c}
```

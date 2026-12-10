# 伪代码算法模板说明

本工程已在 `cquthesis.sty` 中将伪代码算法格式模板化，新增了统一环境 `cqualgorithm`。该环境基于 `algorithm2e`，适用于算法原理、递归流程、控制策略、融合流程等内容；真实可运行的 Python/MATLAB/Stata/C++ 代码仍建议使用 `cqucode` 环境。

## 推荐用法

```tex
\begin{cqualgorithm}[htbp]
{alg:example}
{算法名称}
{输入变量说明}
{输出变量说明}
初始化变量\;
\For{循环条件}{
    \If{判断条件}{
        执行操作\;
    }
    \Else{
        执行其他操作\;
    }
}
\KwRet{返回结果}
\end{cqualgorithm}
```

## 参数说明

```tex
\begin{cqualgorithm}[浮动位置]{标签}{算法标题}{输入说明}{输出说明}
```

- `[浮动位置]`：可选参数，默认 `htbp`；
- `{标签}`：用于正文交叉引用，例如 `alg:quadtree-raem`，正文中写 `算法~\ref{alg:quadtree-raem}`；
- `{算法标题}`：显示在算法标题行中；
- `{输入说明}`：自动生成“输入：...”；
- `{输出说明}`：自动生成“输出：...”。

## 当前模板效果

- 算法编号随章节自动编号，例如“算法 2.1”；
- 标题、输入、输出关键词均已中文化；
- 默认采用 `ruled` 上下横线、`vlined` 缩进竖线和左侧行号；
- 算法题注及正文使用 10.5 pt 字号与 20 TeX pt 基线距。独立公式和控制块结束处可出现额外间距；
- 伪代码框与同页相邻正文上下各留约一行。固定位置 `[H]` 的框外沿用普通表格的 `\intextsep`（约 20 bp）。浮动算法沿用表格的浮动间距。检查公式后和正文中间的算法时，以算法框外的留白为准；
- 行号自动生成，缩进层级自动生成竖线；
- 关键词 `\For`、`\If`、`\Else`、`\While` 等由 `algorithm2e` 自动加粗。

## 西文与数学字体

- `cqualgorithm` 通过同目录的 `cqu-algorithm-fonts.sty` 为西文题注、输入输出、行号、关键词和正文选用 Times New Roman。算法外继续使用论文的字体配置。
- 数学中的数字、拉丁和希腊变量、`\min` 等运算名称也使用 Times New Roman。直接输入 `$x_k$`、`$\alpha$` 和 `$\boldsymbol{d}_k$` 即可保留标量斜体、向量粗斜体及上下标。需用正体或粗正体时可用 `\mathrm` 或 `\mathbf`。
- XeLaTeX 需要可识别的 Times New Roman 常规、斜体、粗体、粗斜体字面。任一字面缺失时，编译到伪代码会报错，需安装该字面后重新编译。
- 专用运算符、定界符和重音使用模板数学符号字库。字体收录的花体字形（如 `\mathcal{L}`）使用 Times New Roman。字体缺少某个花体字形时，模板给出警告并保留原数学字形。

## 已修改示例

第 2.5 节“四叉树分辨率自适应优化”已改为使用模板化环境：

```tex
\begin{cqualgorithm}[htbp]
{algorithm 2-1}
{四叉树分辨率自适应优化}
{初始网格区域 $R_{0}$，地面点云集合 $\mathcal{P}$，最大深度 $d_{\max}$，方差阈值 $\delta_{\operatorname{variance}}$}
{自适应叶节点集合 $\mathcal{L}$，分辨率自适应 DEM}
...
\end{cqualgorithm}
```

后续新增算法时，只需要改五个参数和算法正文，不需要重复书写 `algorithm`、`\cqualgfont`、`\caption`、`\KwIn`、`\KwOut` 等格式设置。

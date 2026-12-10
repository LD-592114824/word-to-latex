# 论文部件和身份选项

生成工程时，先确认课程论文或学位论文。学位论文再确认本科、学术硕士、专业硕士、学术博士或专业博士。凡是用户已经明确给出的选项，直接记录在 `migration_config.yaml`。

| 情况 | 配置与排版 |
| --- | --- |
| 课程论文 | `type: course_paper`。中文摘要页上方排题名，正文页眉为“重庆大学研究生课程论文”。 |
| 本科毕业设计或论文 | `degree: bachelor`。`undergraduate_style` 为 `science_engineering`（理工类编号）或 `humanities`（文科类编号）。题名页有学号，并可列出助理指导教师和校外指导教师。页眉为“重庆大学本科学生毕业设计（论文）”。 |
| 学术硕士、学术博士 | `master_academic` 或 `doctor_academic`。题名页填写学科门类和学科名称，有学院确认的合作导师时填对应字段。页眉使用对应的硕士或博士学位论文名称。 |
| 专业硕士、专业博士 | `master_professional` 或 `doctor_professional`。题名页填写专业学位类别，适用时列专业领域和兼职导师。英文题名页使用专业学位用语。同一级别的学术学位与专业学位共用页眉称谓。 |
| 盲审 | `blind_review: true`。按需提供经核对的 `input/blind-outer-cover.pdf` 和 `input/blind-title-pages.pdf`。内置题名页自动处理姓名、学号、导师和答辩委员会主席字段。成果、数据集、致谢和签署声明按盲审版省略。复核正文、自引、图表、附录、文件属性以及实际分发的材料。 |
| 经确认的涉密论文 | `confidential: true`。按学校要求提供 `input/confidential-outer-cover.pdf`、`input/confidential-title-pages.pdf` 和 `input/confidential-approved-declaration.pdf`。缺少学校表单时，先按草稿处理，正式输出前核对密级、期限及声明版本。 |

同等学力、国际生、联合培养或学院有特殊表单时，以其提供的题名页或格式文件为准。根据原稿和本专业的要求整理成果附件。学硕可按原材料列学术成果，专硕可列原稿实有的工程实践、应用验证或实践成果。正文事实和结果以原稿为准。

## 添加已有内容

`examples/components/` 里有可复制的填写底稿。把确实需要的文件复制到 `contents/` 后编辑，或在生成工程前放到工作副本的 `input/`。正文和空白示例分开管理。

| 文件 | 用途 |
| --- | --- |
| `denotation.tex` | 主要符号对照表，含目录条目。 |
| `abbreviate.tex` | 缩略语对照表，含目录条目。需要按缩写字母排序时，可用 `python tools/sort_abbreviations.py contents/abbreviate.tex abbreviate.sorted.tex`。 |
| `appendix.tex` | 原稿的代码、推导、补充图表及其他附录。每个 `\chapter` 自动编号为附录 A、B、C，图表和公式也使用附录编号。 |
| `achievements.tex` | 在学期间真实取得的论文、专利、科研项目或实践成果。 |
| `dataset.tex` | 论文题名、关键词、作者、导师等著录信息的空白数据集。由学院提供的表格可直接替换。 |
| `ack.tex` | 原稿致谢正文。模板生成致谢标题、页眉与目录条目。 |

编译顺序为参考文献、附录、成果、数据集、致谢。原稿有扩展部件时保留其内容。`prepare` 方式可适配富文本、图表和公式的位置。旧转换脚本可识别参考文献后的明确附录、成果、数据集和致谢标题，仍需按原稿复核。

## 索引与编译

- `latex.english_indexes: true` 生成英文图与表索引。图题使用 `\bicaption`，表题使用 `\cqubicaption` 或模板的长表环境。
- `latex.equation_index: true` 生成重要算式索引。在需索引的带编号公式之后写 `\listeq{中文题名}[English title]`。同时打开英文索引时，已填写英文名的公式也进入英文算式索引。
- `latex.bibliography_style` 在 `gbt7714-numerical` 与 `cqunumerical` 中选择。`latex.print_mode` 支持 `auto`、`oneside` 和 `twoside`。用 `latexmk -xelatex main.tex` 或技能的编译阶段生成 PDF。

原版和本模板共用 CQUThesis 的定理、证明、参考文献和主要排版工具。这里接入的是可复用的结构、版式和选项。原论文的正文、实验图、引文库、署名题名页和签名扫描件保留在原包中。

来源见 [My-Doctoral-Dissertation](https://github.com/neardws/My-Doctoral-Dissertation)、[重庆大学研究生导师工作手册中的题名页分类](https://graduate.cqu.edu.cn/__local/7/2E/5E/59770DF02EF1859BBE07794A7CB_96E744CA_3143940.pdf#page=120)及[附录与送审说明](https://graduate.cqu.edu.cn/__local/7/2E/5E/59770DF02EF1859BBE07794A7CB_96E744CA_3143940.pdf#page=125)。

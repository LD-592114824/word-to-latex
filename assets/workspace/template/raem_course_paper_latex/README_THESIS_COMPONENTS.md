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

## 独创性声明和使用授权书

重庆大学 2023 年修订标准第 3.1.1 节将这两份表单列在英文题名页之后、中文摘要之前。第 3.2.3 节规定采用研究生管理信息系统的公开、缓公开或涉密版本，由作者和导师亲笔签名，并按论文公开情况填写。

- 在 `document.declaration_version` 记录 `public`（公开）、`embargoed`（缓公开）或 `confidential`（涉密）。涉密还应按学校已确认的提交方式启用 `document.confidential`。
- 公开或缓公开的签署 PDF 放到 `input/approved-declaration.pdf`，涉密放到 `input/confidential-approved-declaration.pdf`。已生成的工程也可放到 `contents/` 下相同位置。双面版将每张单面表单从右页起排。技能的 `compile` 阶段识别已经留空的背页，并补上缺少的背页。
- 公开排版稿用 `\cquauthpage` 调用以 `authscan.pdf` 重建的样张，包括两个标题、签名和日期栏、下方信息栏及页底说明。表单写入本稿题名和学位，签名、日期和个人信息留空。页底说明采用 2023 年规定的前置顺序。缓公开和涉密使用学校表单，盲审省略声明。
- 正式归档使用 `document.submission: archive`，并确认 `declaration_version`。提供学校统一外封面和作者、导师已亲笔签署的声明 PDF。核对表单版本、签署内容和论文公开状态。

## 添加已有内容

`examples/components/` 里有可复制的填写底稿。把确实需要的文件复制到 `contents/` 后编辑，或在生成工程前放到工作副本的 `input/`。正文和空白示例分开管理。

| 文件 | 用途 |
| --- | --- |
| `denotation.tex` | 主要符号对照表，含目录条目。 |
| `abbreviate.tex` | 缩略语对照表，含目录条目。需要按缩写字母排序时，可用 `python tools/sort_abbreviations.py contents/abbreviate.tex abbreviate.sorted.tex`。 |
| `appendix.tex` | 原稿的代码、推导和补充图表。入口生成一个“附录”章，用 `\cquAppendixSection` 分节，目录及节标题显示 A.、B.、C.。图、表、式、算法和代码清单按节使用 A.1、B.1 等编号。 |
| `achievements.tex` | 在学期间真实取得的论文、专利、科研项目或实践成果。 |
| `dataset.tex` | 取得学校附件 4 后按原表字段、顺序和说明填写，作为附录小节。 |
| `ack.tex` | 原稿致谢正文。模板生成致谢标题、页眉与目录条目。 |

两张对照表以参考模板 `main.pdf` 第 15、17 页的标题和首行位置为基准。两列默认从版心左缘和左缘右方 20 mm 起排。原稿需要更宽的词条列时，可使用现有的两个长度参数调整词条缩进和列宽。双面版按每页的版心左缘核对，条目沿用 20 pt 基线距。

编译顺序为参考文献、附录、致谢。成果和数据集属于同一个附录章。研究生附录正文为五号宋体、20 磅，致谢恢复正文格式。较长的 A、B 节可另起页，短节可以接排。旧工程中每项使用 `\chapter` 的内容文件仍按附录小节组合。

## 索引与编译

- 前置部分默认只生成中文图表索引，`latex.english_indexes` 设为 `false`。正文双语图题使用 `\bicaption`，双语表题使用 `\cqubicaption` 或模板的长表环境。
- `latex.equation_index: true` 生成重要算式索引。在需索引的带编号公式之后写 `\listeq{中文题名}[English title]`。同时打开英文索引时，已填写英文名的公式也进入英文算式索引。
- `latex.bibliography_style` 在 `gbt7714-numerical` 与 `cqunumerical` 中选择。`latex.print_mode` 支持 `auto`、`oneside` 和 `twoside`。用 `latexmk -xelatex main.tex` 或技能的编译阶段生成 PDF。

原版和本模板共用 CQUThesis 的定理、证明、参考文献和主要排版工具。这里接入的是可复用的结构、版式和选项。原论文的正文、实验图、引文库、署名题名页和签名扫描件保留在原包中。

来源见 [My-Doctoral-Dissertation](https://github.com/neardws/My-Doctoral-Dissertation)、[重庆大学研究生导师工作手册中的题名页分类](https://graduate.cqu.edu.cn/__local/7/2E/5E/59770DF02EF1859BBE07794A7CB_96E744CA_3143940.pdf#page=120)及[附录与送审说明](https://graduate.cqu.edu.cn/__local/7/2E/5E/59770DF02EF1859BBE07794A7CB_96E744CA_3143940.pdf#page=125)。

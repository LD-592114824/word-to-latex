# 课程论文与学位论文的格式选择

## 生成工作工程

先和用户确认格式，将选择写入工作副本的 `migration_config.yaml`，然后运行 `python scripts/run_pipeline.py --stage prepare`。Windows 启动脚本也支持 `-Stage prepare`。

| 用户选择 | `document.type` | `document.degree` |
| --- | --- | --- |
| 课程论文 | `course_paper` | 留空 |
| 本科毕业设计或论文 | `thesis` | `bachelor` |
| 学术硕士 | `thesis` | `master_academic` |
| 专业硕士 | `thesis` | `master_professional` |
| 学术博士 | `thesis` | `doctor_academic` |
| 专业博士 | `thesis` | `doctor_professional` |

本科还要选 `document.undergraduate_style`。理工类用 `science_engineering`，文科类用 `humanities`。学硕填学科门类和学科名称，专硕填专业学位类别，适用时列专业领域和兼职导师。两种硕士的页眉均为“重庆大学硕士学位论文”。其他身份分支及送审、涉密用法见 [论文部件和身份选项](README_THESIS_COMPONENTS.md)。

课程论文沿用技能的标题加摘要布局。学位论文先生成中英文题名页，再分别排中文摘要和英文摘要，页眉使用相应学位的名称。`prepare` 生成空工程。根据原稿填入摘要、图表、公式和文献，将正文章节的 `\include{contents/chapter1}` 等入口放在 `main.tex` 的 `\mainmatter` 之后。源工作目录的 `input/references.bib` 存在时会复制到新工程。

## 题名页和提交材料

参考项目 `My-Doctoral-Dissertation` 的 `cover.pdf` 来自 `doc/cover.doc`。它有四页，依次是中文题名页、空白背页、英文题名页、空白背页。原项目另行编译正文 PDF，再与题名页合并。

研究生的 `\makecover` 按参考 PDF 的页面坐标设置题名、校徽、中文信息区及英文居中行，复用项目校徽。中文题名 22 bp，学位名称 26 bp，信息栏 16 bp，单行字段基线间隔 40 bp。英文题名 22 bp 加粗，提交说明和学位、学科行 15 bp，作者、导师、授位日期 18 bp 加粗。学硕、学博填写学科门类和学科名称，专硕、专博填写专业学位类别和适用的专业领域。本科使用本科题名页的校徽和学号栏。

在生成工程的 `contents/cover-info.tex` 填写本稿题名、人员、学科及授位日期。学校指定英文授予学位名称时，填写 `edegree`。英文页按参考样式保留学位、英文专业或领域、作者、导师、日期，中文题名页同时列研究方向和答辩委员会主席。题名较长时核对换行和校徽间距。

生成研究生题名页时，`latex.cover_blank_backs` 默认开启。电子版可设为 `false`；已生成的工程可在导言区设置 `\cqucoverblankbacksfalse` 后重编译。

有学校或学院提供的 PDF 时，可在 `prepare` 前放进工作副本的 `input/`，或者直接放进生成工程的 `contents/`。使用以下文件名即可由入口文件按顺序纳入：

- `outer-cover.pdf` 是装订外封面。
- `title-pages.pdf` 使用本稿已经制作好的题名页。模板按 PDF 自身的页序导入，包括其中的空白页。
- `approved-declaration.pdf` 是使用者提供的独创性声明和授权书。

参考包里的博士 PDF 仅供测量版式。导入题名 PDF 前核对该稿的题名、学位、人员、适用的提交用途和页序。送审和归档所需材料以用户提供的学院模板或学校系统文件为准。

## 封面以外的差异

- 参考源码共用正文尺寸、字体、标题层级、目录、图表、公式和参考文献体系。学位会改变页眉名称。旧版 `printmode=auto` 使用本科大于 70 页、研究生大于 60 页切换双面排版的逻辑。这个内置阈值属于参考源码，正式打印时按学院和学校规范决定单双面，可在 `main.tex` 选择 `printmode=oneside` 或 `printmode=twoside`。
- 本科可用 `liberalformat` 切换部分标题的编号与目录缩进。学院有另行提供的本科模板时，先核对它的前置材料、摘要、正文和编号要求。
- 重庆大学研究生院公开收录的 2023 年格式要求中，中文版硕士学位论文的中文摘要一般为 600–800 字，博士一般为 1200–1500 字。字号、版心、正文、目录和文献格式的大部分要求共用。按学术或专业学位要求检查应附的成果材料，按送审或归档版本检查匿名信息、声明和致谢。排版迁移时记录原稿缺项，保留真实内容。

来源见 [My-Doctoral-Dissertation](https://github.com/neardws/My-Doctoral-Dissertation) 与[重庆大学研究生导师工作手册收录的学位论文格式要求](https://graduate.cqu.edu.cn/__local/7/2E/5E/59770DF02EF1859BBE07794A7CB_96E744CA_3143940.pdf#page=118)。

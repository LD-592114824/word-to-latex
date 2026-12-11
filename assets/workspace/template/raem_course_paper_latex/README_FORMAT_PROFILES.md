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

在 `contents/cover-info.tex` 填写本稿题名、人员、学科及授位日期。学硕填写 `emastertrack=arts` 或 `science`。学校核定的英文授予学位名称填 `edegree`，工程类领域单填 `cengineeringfield/eengineeringfield`，导师角色填 `csupervisorrole/esupervisorrole`。英文题名固定 20 磅行距。核对中英文研究方向、答辩委员会主席、导师职称和授位日期。

`latex.cover_blank_backs` 默认随单双面切换。生成的双面题名页各有一张空白背页，单面题名页连续排版。需要在单面文件保留题名页背面时可显式设为 `true`。

有学校或学院提供的 PDF 时，可在 `prepare` 前放进工作副本的 `input/`，或者直接放进生成工程的 `contents/`。使用以下文件名即可由入口文件按顺序纳入：

- `outer-cover.pdf` 是装订外封面。
- `title-pages.pdf` 使用本稿已经制作好的题名页。模板按 PDF 自身的页序导入，包括其中的空白页。
- `approved-declaration.pdf` 是当前论文的独创性声明和使用授权书，位于英文题名页之后、中文摘要之前。详见[论文部件和身份选项](README_THESIS_COMPONENTS.md#独创性声明和使用授权书)。

参考包里的博士 PDF 仅供测量版式。导入题名 PDF 前核对该稿的题名、学位、人员、适用的提交用途和页序。送审和归档所需材料以用户提供的学院模板或学校系统文件为准。

## 封面以外的差异

- 研究生学位论文使用 `latex.print_mode: auto`。从中文摘要计到文末，模板补的空白背页不计。恰好 70 页按本技能约定为单面，超过 70 页切换为双面。使用技能的 `compile` 阶段或重复 XeLaTeX，直至单双面切换提示消失。
- 学位论文使用 `openright`。双面版的内侧边距为 35 mm、外侧 25 mm，正文与各章从右页开始，需要时由模板补完全空白的背页。单面版固定左 35 mm、右 25 mm，每章另起页。学校或学院指定打印方式时可显式选择 `oneside` 或 `twoside`。
- 研究生入口启用 `graduateformat`。版心上 30 mm、下 25 mm，页码距纸底约 15 mm。摘要起连续使用大写罗马页码，绪论起改用连续阿拉伯页码。核对双面参考文献的目录页码和跳转目标。
- 每份提供的 PDF 表单保留原页序，并从正面起排。技能的 `compile` 阶段识别已留的空白背页，在双面版中给漏留背面的题名或声明页补齐。更换这些 PDF 后用该阶段更新分页文件。
- 本科可用 `liberalformat` 切换部分标题的编号与目录缩进。学院有另行提供的本科模板时，先核对它的前置材料、摘要、正文和编号要求。
- 重庆大学研究生院公开收录的 2023 年格式要求中，中文版硕士学位论文的中文摘要一般为 600–800 字，博士一般为 1200–1500 字。字号、版心、正文、目录和文献格式的大部分要求共用。按学术或专业学位要求检查应附的成果材料，按送审或归档版本检查匿名信息、声明和致谢。排版迁移时记录原稿缺项，保留真实内容。

来源见 [My-Doctoral-Dissertation](https://github.com/neardws/My-Doctoral-Dissertation) 与[重庆大学研究生导师工作手册收录的学位论文格式要求](https://graduate.cqu.edu.cn/__local/7/2E/5E/59770DF02EF1859BBE07794A7CB_96E744CA_3143940.pdf#page=118)。
